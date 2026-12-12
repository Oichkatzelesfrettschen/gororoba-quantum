#!/usr/bin/env python3
"""Equivalence of the vendored TGLC ePSF star model and stock tglc 0.8.1 on one synthetic TESS cutout.

reference --out FILE   runs stock tglc 0.8.1 (its own environment) and writes the arrays below.
candidate --out FILE   runs gororoba_quantum/tess and imports no tglc.
compare REF CAND       prints each comparison row and exits 0 only when every row passes inside THRESHOLDS.

Both producing modes build the same cutout from --seed: a 40 x 40 pixel, 60 frame cube with 150 Gaia-like rows
(three of them excluded by magnitude or position), a persistent bad pixel, a transient NaN pixel, saturated
pixels and two bad frames. No network or catalogue query runs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

# Index 1 of docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json; the allocation row of
# docs/evidence/qrng_seeds/allocations.json binds the value.
SYNTHETIC_CUTOUT_SEED = 6764
NY = NX = 40
NT = 60
NSTAR = 150
SECTOR = 39
RA0, DEC0 = 150.0, 2.0
BAD_FRAMES = (17, 41)
FACTOR, PSF_SIZE, EDGE_COMPRESSION = 2, 11, 1e-4
POWER, SATURATION_LIMIT, SATURATION_DILATION = 1.4, 80000.0, 1

# Set before the first comparison; a failing threshold is a finding, never retuned.
THRESHOLDS = {
    "gaia_position_pixel": 1e-6,
    "tess_flux_ratio_relative": 1e-12,
    "design_matrix_relative_l2": 1e-5,
    "e_psf_relative_l2": 1e-5,
    "subtracted_cube_scaled": 1e-5,
    # Added with the fit-mask rows; recorded in the evidence README before their first comparison.
    "tess_mag_absolute": 1e-12,
}
ARRAYS = (
    "fail",
    "persistent",
    "fit_mask",
    "gaia_x",
    "gaia_y",
    "tess_flux_ratio",
    "tess_mag",
    "A",
    "e_psf",
    "sub",
    "cube",
    "valid",
)
# The dtype of each numeric array _pack writes. A narrower float demotes the quotient of a relative L2 row to its own
# precision, so a compared pair of another dtype is a FAIL row before any metric runs.
WRITTEN_DTYPES = {
    "gaia_x": np.dtype(np.float64),
    "gaia_y": np.dtype(np.float64),
    "tess_flux_ratio": np.dtype(np.float64),
    "tess_mag": np.dtype(np.float64),
    "A": np.dtype(np.float64),
    "e_psf": np.dtype(np.float64),
    "sub": np.dtype(np.float32),
    "cube": np.dtype(np.float32),
}


def synthetic_cutout(seed: int) -> dict[str, Any]:
    from astropy.table import Table
    from astropy.wcs import WCS, Sip

    rng = np.random.default_rng(seed)
    scale = 21.0 / 3600.0
    angle = 0.31
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN-SIP", "DEC--TAN-SIP"]
    wcs.wcs.crval = [RA0, DEC0]
    wcs.wcs.crpix = [20.5, 20.5]
    wcs.wcs.cd = scale * np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    a = np.zeros((3, 3))
    b = np.zeros((3, 3))
    a[2, 0], a[1, 1], a[0, 2] = 2.0e-5, -1.5e-5, 1.0e-5
    b[2, 0], b[1, 1], b[0, 2] = -1.0e-5, 2.5e-5, 0.5e-5
    wcs.sip = Sip(a, b, None, None, wcs.wcs.crpix)
    header = wcs.to_header(relax=True)
    wcs = WCS(header)

    x = rng.uniform(-7.0, 46.0, NSTAR)
    y = rng.uniform(-7.0, 46.0, NSTAR)
    ra, dec = wcs.all_pix2world(x, y, 0)
    g = rng.uniform(9.0, 19.0, NSTAR)
    bp_rp = rng.normal(1.0, 0.4, NSTAR)
    pmra = rng.normal(0.0, 60.0, NSTAR)
    pmdec = rng.normal(0.0, 60.0, NSTAR)
    ref_epoch = np.full(NSTAR, 2016.0)
    bp = g + 0.5 * bp_rp
    rp = g - 0.5 * bp_rp
    g_cat = g.copy()
    g_cat[3], g_cat[4] = np.nan, 26.0
    bp[5] = np.nan
    pmra[6], pmdec[7] = np.nan, np.nan
    ref_epoch[8] = np.nan
    catalog = Table(
        {
            "DESIGNATION": [f"Gaia DR3 {1000 + i}" for i in range(NSTAR)],
            "phot_g_mean_mag": g_cat,
            "phot_bp_mean_mag": bp,
            "phot_rp_mean_mag": rp,
            "ra": ra,
            "dec": dec,
            "pmra": pmra,
            "pmdec": pmdec,
            "ref_epoch": ref_epoch,
        }
    )

    time = 1990.0 + np.arange(NT) * (200.0 / 86400.0)
    yy, xx = np.mgrid[0:NY, 0:NX].astype(float)
    sigma = 1.1
    scene = np.zeros((NY, NX))
    for i in range(NSTAR):
        if not np.isfinite(g_cat[i]) or g_cat[i] >= 25:
            continue
        amplitude = 2.0e5 * 10 ** (-0.4 * (g[i] - 9.0)) / (2 * np.pi * sigma**2)
        scene += amplitude * np.exp(-((xx - x[i]) ** 2 + (yy - y[i]) ** 2) / (2 * sigma**2))
    background = 60.0 + 0.4 * (xx - 20) - 0.3 * (yy - 20)
    cube = np.empty((NT, NY, NX))
    for t in range(NT):
        level = 1.0 + 0.02 * np.sin(0.21 * t)
        mean = level * scene + background + 0.5 * t
        cube[t] = mean + rng.normal(0.0, 1.0, (NY, NX)) * np.sqrt(np.maximum(mean, 1.0)) * 0.1
    cube = cube.astype(np.float32)
    cube[:, 12, 7] = np.nan
    cube[5, 20, 21] = np.nan
    cube[3:, 25, 25] = 95000.0
    cube[:, 30, 10] = np.where(np.arange(NT) % 2 == 0, 90000.0, cube[:, 30, 10])
    cube[BAD_FRAMES[0]] = np.nan
    cube[BAD_FRAMES[1]] = 0.0
    cube[BAD_FRAMES[1], 12, 7] = np.nan
    quality = np.zeros(NT, dtype=np.int32)
    quality[list(BAD_FRAMES)] = 1
    return {"catalog": catalog, "cube": cube, "time": time, "quality": quality, "header": header.tostring(sep="\n")}


def inputs_digest(data: dict[str, Any]) -> str:
    digest = hashlib.sha256()
    for name in ("cube", "time", "quality"):
        digest.update(np.ascontiguousarray(data[name]).tobytes())
    for name in data["catalog"].colnames:
        column = data["catalog"][name]
        if column.dtype.kind in "US":
            digest.update("\n".join(str(value) for value in column).encode())
        else:
            digest.update(np.asarray(column, dtype=float).tobytes())
    digest.update(data["header"].encode())
    return digest.hexdigest()


def _versions(extra: dict[str, str]) -> dict[str, str]:
    import astropy
    import scipy

    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "astropy": astropy.__version__,
        **extra,
    }


def _pack(data, source_gaia, sector, A, e_psf, sub, fail, persistent, fit_mask, meta) -> dict[str, Any]:
    cube = data["cube"]
    valid = np.isfinite(cube) & (cube < SATURATION_LIMIT) & ~persistent[None]
    return {
        "fail": fail,
        "persistent": persistent,
        "fit_mask": fit_mask,
        "gaia_x": np.asarray(source_gaia[f"sector_{sector}_x"]),
        "gaia_y": np.asarray(source_gaia[f"sector_{sector}_y"]),
        "tess_flux_ratio": np.asarray(source_gaia["tess_flux_ratio"]),
        "tess_mag": np.asarray(source_gaia["tess_mag"]),
        "A": A,
        "e_psf": e_psf,
        "sub": sub,
        "cube": cube,
        "valid": valid,
        "inputs_sha256": np.array(inputs_digest(data)),
        "meta": np.array(json.dumps(meta, sort_keys=True)),
    }


class _FrameSubtract:
    """One frame of the pilot's subtraction; a module-level class, so parallel.ordered_map can pickle it."""

    def __init__(self, A, size):
        self.model, self.size = A[: size * size], size

    def __call__(self, item):
        frame, params = item
        return frame - (self.model @ params).reshape(self.size, self.size)


class _StockFrameFit:
    """Stock tglc fit_psf of one frame; a module-level class, so parallel.ordered_map can pickle it."""

    def __init__(self, A, src, over):
        self.A, self.src, self.over = A, src, over

    def __call__(self, frame):
        from tglc.effective_psf import fit_psf

        return fit_psf(
            self.A,
            self.src,
            self.over,
            power=POWER,
            time=frame,
            saturation_limit=SATURATION_LIMIT,
            saturation_dilation=SATURATION_DILATION,
        )


def _subtract(cube, A, e_psf, size):
    # The pilot's subtraction, written out here so the reference path shares no numerical code with the candidate;
    # parallel.py maps the frames and holds only standard-library code.
    sub = np.full(cube.shape, np.nan, np.float32)
    fail = ~np.isfinite(e_psf).all(1)
    fitted = np.flatnonzero(~fail)
    frames = parallel.ordered_map(_FrameSubtract(A, size), [(cube[j], e_psf[j]) for j in fitted])
    for j, frame in zip(fitted, frames, strict=True):
        sub[j] = frame
    return sub, fail


def _fit_masks(src, source_pixel_mask, low_flux_threshold) -> np.ndarray:
    """Pixels each frame's fit excludes (True), spelled as fit_psf forms them from the stack's own helpers.

    A frame with no usable pixel excludes every pixel, since fit_psf returns NaN parameters for it.
    """
    rows = []
    for j in range(len(src.flux)):
        excluded = source_pixel_mask(src, j, SATURATION_LIMIT, SATURATION_DILATION).flatten()
        flux = src.flux[j].flatten()
        usable = ~excluded
        rows.append(
            np.ones_like(excluded) if not usable.any() else excluded | (flux < low_flux_threshold(flux, usable))
        )
    return np.array(rows)


def run_reference(seed: int) -> dict[str, Any]:
    import tglc
    import tglc.ffi_cut as fc
    from astropy.io import fits
    from astropy.table import Table
    from tglc.astrometry import persistent_bad_pixels
    from tglc.effective_psf import _source_pixel_mask, get_psf

    data = synthetic_cutout(seed)
    cube, time, quality = data["cube"], data["time"], data["quality"]
    n = len(time)
    cols = [
        fits.Column(name="TIME", format="D", array=time),
        fits.Column(name="FLUX", format=f"{NY * NX}E", dim=f"({NX},{NY})", array=cube.reshape(n, -1)),
        fits.Column(
            name="FLUX_ERR", format=f"{NY * NX}E", dim=f"({NX},{NY})", array=np.zeros((n, NY * NX), np.float32)
        ),
        fits.Column(name="QUALITY", format="J", array=quality),
        fits.Column(name="CADENCENO", format="J", array=np.arange(1, n + 1, dtype=np.int32)),
    ]
    primary = fits.PrimaryHDU()
    primary.header["SECTOR"], primary.header["CAMERA"], primary.header["CCD"] = SECTOR, 1, 1
    hdul = fits.HDUList(
        [
            primary,
            fits.BinTableHDU.from_columns(cols),
            fits.ImageHDU(header=fits.Header.fromstring(data["header"], sep="\n")),
        ]
    )
    catalog = data["catalog"]

    class _Job:
        def get_results(self):
            return catalog.copy(copy_data=True)

    fc.Tesscut.get_cutouts = lambda **kw: [hdul]
    fc.Tesscut.get_sectors = lambda **kw: Table({"sector": [SECTOR], "camera": [1], "ccd": [1]})
    fc.Catalogs.query_object = lambda *a, **k: Table({"ra": [RA0], "dec": [DEC0], "designation": ["centre"]})
    fc.Gaia.cone_search_async = lambda *a, **k: _Job()
    fc.tic_advanced_search_position_rows = lambda **k: Table({"ID": np.array([], dtype=np.int64)})
    fc.convert_gaia_id = lambda tic, **k: tic
    src = fc.Source_cut(f"{RA0} {DEC0}", size=NX, sector=SECTOR, limit_mag=16, ffi="SPOC")

    A, _, over, _, _ = get_psf(src, factor=FACTOR, psf_size=PSF_SIZE, edge_compression=EDGE_COMPRESSION)
    e_psf = np.array(parallel.ordered_map(_StockFrameFit(A, src, over), list(range(n)), min_items=8))
    sub, fail = _subtract(np.asarray(src.flux), A, e_psf, src.size)
    persistent = persistent_bad_pixels(np.asarray(src.flux))
    fit_mask = _fit_masks(src, _source_pixel_mask, lambda flux, usable: 0.8 * np.median(flux[usable]))
    meta = _versions({"producer": "reference", "tglc": tglc.__version__})
    return _pack(data, src.gaia, SECTOR, A, e_psf, sub, fail, persistent, fit_mask, meta)


def run_candidate(seed: int) -> dict[str, Any]:
    from astropy.io import fits
    from astropy.wcs import WCS

    from tess.astrometry import persistent_bad_pixels
    from tess.effective_psf import _low_flux_threshold, _source_pixel_mask, get_psf
    from tess.star_source import source_from_arrays
    from tess.star_subtract import fit_cube, subtract_star_model

    data = synthetic_cutout(seed)
    wcs = WCS(fits.Header.fromstring(data["header"], sep="\n"))
    src = source_from_arrays(data["catalog"], data["cube"], data["time"], data["quality"], wcs, SECTOR, size=NX)
    A, _, over, _, _ = get_psf(src, factor=FACTOR, psf_size=PSF_SIZE, edge_compression=EDGE_COMPRESSION)
    e_psf = fit_cube(
        A, src, over, power=POWER, saturation_limit=SATURATION_LIMIT, saturation_dilation=SATURATION_DILATION
    )
    sub, fail = subtract_star_model(src.flux, A, e_psf, src.size)
    persistent = persistent_bad_pixels(src.flux)
    fit_mask = _fit_masks(src, _source_pixel_mask, _low_flux_threshold)
    if any(name == "tglc" or name.startswith("tglc.") for name in sys.modules):
        raise SystemExit("candidate imported tglc")
    meta = _versions({"producer": "candidate"})
    return _pack(data, src.gaia, SECTOR, A, e_psf, sub, fail, persistent, fit_mask, meta)


def _rel_l2(ref: np.ndarray, cand: np.ndarray) -> float:
    """norm(cand - ref) / norm(ref); NaN for differing shapes, an empty or zero-norm ref or a non-finite value."""
    if ref.shape != cand.shape or ref.size == 0 or not (np.isfinite(ref).all() and np.isfinite(cand).all()):
        return float("nan")
    norm = float(np.linalg.norm(ref))
    return float(np.linalg.norm(cand - ref)) / norm if norm > 0 else float("nan")


def _max_abs_diff(ref: np.ndarray, cand: np.ndarray) -> float:
    """Largest |cand - ref|; NaN when the shapes differ, an array is empty or either array holds a non-finite value."""
    if ref.shape != cand.shape or ref.size == 0 or not (np.isfinite(ref).all() and np.isfinite(cand).all()):
        return float("nan")
    return float(np.max(np.abs(cand - ref)))


def _max_relative_diff(ref: np.ndarray, cand: np.ndarray) -> float:
    """Largest |cand - ref| / |ref|; NaN under the same conditions as _max_abs_diff or when ref holds a zero."""
    if not np.isfinite(_max_abs_diff(ref, cand)) or (ref == 0).any():
        return float("nan")
    return float(np.max(np.abs(cand - ref) / np.abs(ref)))


_DIGEST_PATTERN = re.compile(r"[0-9a-f]{64}")


def _is_digest(value: np.ndarray) -> bool:
    """True for a scalar string of 64 lowercase hexadecimal characters, the form inputs_digest writes."""
    return value.ndim == 0 and value.dtype.kind == "U" and _DIGEST_PATTERN.fullmatch(str(value)) is not None


def _equal(ref: np.ndarray, cand: np.ndarray) -> bool:
    return ref.shape == cand.shape and bool(np.array_equal(ref, cand))


def _mask_layout(arrays: dict[str, np.ndarray], shape: tuple[int, ...]) -> bool:
    """True when the four masks are Boolean and the residual cube has the shape of the input cube.

    The masks index and combine arrays of the cube's shape; an integer array of equal values passes an equality test
    and then indexes frames by value.
    """
    frames, rows, columns = shape
    expected = {"fail": (frames,), "persistent": (rows, columns), "fit_mask": (frames, rows * columns)}
    expected["valid"] = shape
    return arrays["sub"].shape == shape and all(
        arrays[name].dtype == np.bool_ and arrays[name].shape == layout for name, layout in expected.items()
    )


def compare(ref_path: str, cand_path: str) -> int:
    ref = dict(np.load(ref_path, allow_pickle=False))
    cand = dict(np.load(cand_path, allow_pickle=False))
    rows: list[tuple[str, str, bool]] = []
    inputs_equal = (
        _is_digest(ref["inputs_sha256"])
        and _is_digest(cand["inputs_sha256"])
        and bool(ref["inputs_sha256"] == cand["inputs_sha256"])
    )
    rows.append(("inputs sha256 equal", str(ref["inputs_sha256"])[:16], inputs_equal))
    cube_shape = ref["cube"].shape
    layout = (
        len(cube_shape) == 3
        and min(cube_shape) > 0
        and cand["cube"].shape == cube_shape
        and _mask_layout(ref, cube_shape)
        and _mask_layout(cand, cube_shape)
    )
    rows.append(("masks Boolean and shaped by the nonempty cube", f"cube {cube_shape}", layout))
    if not layout:
        return _report(ref, cand, rows)
    odd = [
        f"{name} {ref[name].dtype}/{cand[name].dtype}"
        for name, dtype in WRITTEN_DTYPES.items()
        if ref[name].dtype != dtype or cand[name].dtype != dtype
    ]
    rows.append(
        ("numeric arrays carry the written dtypes", ", ".join(odd) or "float64 and float32 as written", not odd)
    )
    if odd:
        return _report(ref, cand, rows)
    # The digest covers the declared inputs; the cube is the one input both archives hold, so it is compared directly.
    same_cube = ref["cube"].tobytes() == cand["cube"].tobytes()
    rows.append(("archived input cube bytes equal", f"{ref['cube'].size} values", same_cube))
    if not same_cube:
        return _report(ref, cand, rows)
    for name in ("fail", "persistent", "fit_mask"):
        rows.append(
            (f"{name} mask exactly equal", f"{int(ref[name].sum())} set in reference", _equal(ref[name], cand[name]))
        )
    if ref["gaia_x"].shape != cand["gaia_x"].shape:
        rows.append(("model row count equal", f"{ref['gaia_x'].shape} vs {cand['gaia_x'].shape}", False))
    else:
        # A NaN difference is a failure: every comparison against NaN is False, and no max() of Python floats runs.
        dx = _max_abs_diff(ref["gaia_x"], cand["gaia_x"])
        dy = _max_abs_diff(ref["gaia_y"], cand["gaia_y"])
        limit = THRESHOLDS["gaia_position_pixel"]
        rows.append(("gaia model position max |dx|, |dy| (pixel)", f"{dx:.3e}, {dy:.3e}", dx <= limit and dy <= limit))
        ratio = _max_relative_diff(ref["tess_flux_ratio"], cand["tess_flux_ratio"])
        rows.append(("tess_flux_ratio max relative", f"{ratio:.3e}", ratio <= THRESHOLDS["tess_flux_ratio_relative"]))
        mag = _max_abs_diff(ref["tess_mag"], cand["tess_mag"])
        rows.append(("tess_mag max absolute (mag)", f"{mag:.3e}", mag <= THRESHOLDS["tess_mag_absolute"]))
    if ref["A"].shape == cand["A"].shape:
        rel = _rel_l2(ref["A"], cand["A"])
        rows.append(("design matrix A relative L2", f"{rel:.3e}", rel <= THRESHOLDS["design_matrix_relative_l2"]))
        ok = ~ref["fail"]
        if ref["e_psf"].shape == cand["e_psf"].shape and ok.any() and not np.isnan(cand["e_psf"][ok]).any():
            rel = _rel_l2(ref["e_psf"][ok], cand["e_psf"][ok])
            rows.append(("e_psf relative L2 (fitted frames)", f"{rel:.3e}", rel <= THRESHOLDS["e_psf_relative_l2"]))
        else:
            rows.append(("e_psf comparable", "shape or finite-frame mismatch", False))
        shapes = {name: (ref[name].shape, cand[name].shape) for name in ("sub", "valid", "fail")}
        if all(a == b for a, b in shapes.values()) and ref["sub"].shape[0] == ok.shape[0]:
            failed_nan = bool(np.isnan(ref["sub"][~ok]).all() and np.isnan(cand["sub"][~ok]).all())
            rows.append(("failed-frame subtracted cube all NaN in both", f"{int((~ok).sum())} frames", failed_nan))
            rows.append(
                (
                    "residual selection exactly equal",
                    f"{int(ref['valid'].sum())} pixels",
                    _equal(ref["valid"], cand["valid"]),
                )
            )
            sel = ok[:, None, None] & ref["valid"] & cand["valid"]
            count = int(sel.sum())
            rows.append(("residual selection nonempty", f"{count} pixels", count > 0))
            if count:
                scaled = np.abs(cand["sub"][sel].astype(float) - ref["sub"][sel]) / np.maximum(
                    np.abs(ref["cube"][sel]), 1.0
                )
                worst = float(np.max(scaled))
            else:
                worst = float("nan")
            rows.append(
                (
                    "subtracted cube max |diff| / max(|cube|, 1)",
                    f"{worst:.3e}",
                    worst <= THRESHOLDS["subtracted_cube_scaled"],
                )
            )
        else:
            rows.append(("residual arrays comparable", f"shapes {shapes}", False))
    else:
        rows.append(("design matrix shape equal", f"{ref['A'].shape} vs {cand['A'].shape}", False))
    return _report(ref, cand, rows)


def _report(ref: dict[str, Any], cand: dict[str, Any], rows: list[tuple[str, str, bool]]) -> int:
    print("reference:", ref["meta"])
    print("candidate:", cand["meta"])
    for label, value, passed in rows:
        print(f"{'PASS' if passed else 'FAIL'}  {label}: {value}")
    return 0 if all(passed for _, _, passed in rows) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in ("reference", "candidate"):
        p = sub.add_parser(mode)
        p.add_argument("--out", required=True)
        qrng_seeds.add_seed_argument(p, "--seed", default=SYNTHETIC_CUTOUT_SEED, help="qrng:<draw>#<index>")
    p = sub.add_parser("compare")
    p.add_argument("ref")
    p.add_argument("cand")
    args = parser.parse_args()
    if args.mode == "compare":
        return compare(args.ref, args.cand)
    arrays = run_reference(args.seed) if args.mode == "reference" else run_candidate(args.seed)
    np.savez(args.out, **arrays)
    print(f"wrote {args.out}: seed {args.seed_source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
