"""Sector 19 blind search, stage 2: one whole CCD (camera 1, CCD 4 by default) from its calibrated full-frame images.

Options, anywhere after the command: --sector N selects sector 19 (the default) or 45, with its margins and its null
seed; --ccd N selects CCD 1 to 4 and --camera N camera 1 to 4 for every command (bin
writes BINNED/field.json, and every command that reads BINNED refuses a directory of another camera or CCD; compare
reads the stage 1 tiles, which are of camera 1); --variant V selects the stage 3 background of
search3 and admit3 (BACKGROUND3 by default; V4kN is V4 less N temporal modes; V4bN is V4 with a box median of N by N
pixels in place of 15 by 15, N one of 5, 7, 9, 11, 13, 17, 19, 21). For V4 or V4bN append any of the following in
order. Use -weighted for inverse frame variance, -closed for separate temporal windows per orbit, and -shell
for a null per distance shell or -balanced to pool those same tracks. Each nondefault variant keeps its passes in
OUT/search3-V-MODE; --gpu makes residual solve on the GPU, as gresidual does; --prefetch makes search and search3
prepare the next core on a worker thread while the GPU scores the current one. Use --batch-wcs on search or
search3 to project up to 64 velocities together. Compare rounded tracks on the input WCS first. Iterative
distortion corrections can depend on the other points in a batch. Use a fresh output for a different projection.

Subcommands, run on the compute workstation from the repository's Python environment:
  bin FFI_DIR BINNED              three-hour means of the QUALITY 0 frames of the CCD -> BINNED/ (tess.ffi_field)
  compare BINNED TNO2_OUT         the binned square at the stage 1 crop origin against read_field of its TESScut tiles
  tiles BINNED OUT                the grid of 140-pixel star-model tiles over the science pixels -> OUT/tiles.json
  cones OUT K...                  the Gaia DR3 cone of each tile K (remote_field_photometry.assemble_cone) -> OUT/cones/
                                  from ESA or, with --gaia irsa, from the copy at IRSA
  residual BINNED OUT K...        star-subtracted cube of each tile K (the stage 1 star model) -> OUT/tiles/tK.npz
  gresidual BINNED OUT K...       the same cube with each frame's least squares solved on the GPU
  gcompare BINNED OUT K...        the GPU cube of tile K against its retained CPU cube
  mosaic BINNED OUT               the full-CCD residual cube, each pixel from the tile whose centre is nearest
                                  -> OUT/mosaic.npy, OUT/grids.npy
  admit BINNED OUT EVIDENCE       R, candidates, vetting, identification and the scored predictions
  admit3 BINNED OUT EVIDENCE      the same on the stage 3 passes and their normalized score. Variants with a
                                  hyphen write under EVIDENCE/VARIANT to separate their thresholds.
  gpucheck                        the GPU stack against shift_sum on a random cube
  gcleancheck BINNED OUT I J      the GPU window medians against clean_cube on core I, J
  search BINNED OUT MODE [I J...] MODE forward, reverse, inject or flux (flux-calibrated injections): the core
                                  squares (all 64, or the cores I J given in pairs) searched on
                                  the GPU -> OUT/search-MODE/core-I-J.tsv and .npz
  search3 BINNED OUT MODE [I J...] the same with the stage 3 detector (BACKGROUND3 and the empirical random-path null;
                                  peaks on the normalized score) -> OUT/search3-MODE/, with the best peaks of each
                                  of the four distance shells in OUT/search3-MODE/shells-core-I-J.tsv; MODE grid7 is
                                  the flux grid of factors 1, 1.5, 2 and 3 of GRID7_UNIT_FLUX at 33 to 80 au; MODE of
                                  search and search3 may list modes joined by commas (forward,cd9,cds9): the forward,
                                  flip, cdP and cdsP modes of a list share one preparation of the core, reverse and
                                  the revdP modes another, and each mode writes the folder and files a single-mode
                                  run writes

PREDICTIONS-blind-s19-ccd.md holds the detector, null, admission rule and predictions, committed before the mosaic
existed. TESS vectors come from blind_search_s19.py vectors OUT 19.
"""

from __future__ import annotations

import functools
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import blind_search_s19 as s19  # noqa: E402
import remote_field_photometry as rfp  # noqa: E402

from tess.blind_search import (  # noqa: E402
    MAD_TO_SIGMA,
    apparent_radec,
    centre_kernel,
    clean_cube,
    distance_grid,
    huber_kappa,
    local_peaks,
    matched_filter,
    score_images,
    shift_sum,
    velocity_grid,
    weighted_score_images,
)
from tess.ffi_field import bin_frames, frame_wcs, square  # noqa: E402
from tess.field_reader import read_field  # noqa: E402

SECTOR = 19
CAMERA = 1
CCD = 4
TILE = 140
# Fifteen tiles a side cover the 2048 science columns and rows with overlaps of 3 to 4 pixels.
TILES_PER_SIDE = 15
CORE = 256
# Reflex motion runs along columns: 2010 WD81 moves 73 columns and 2 rows over the sector, and a body at 30 au about
# 143 columns, so a core needs 72 columns of track on either side and few rows.
MARGIN_COLUMNS = 80
MARGIN_ROWS = 24
# The margins of a core by sector, (columns, rows). In sector 45 the detector is turned and the reflex motion runs along
# rows: the paths of the search reach 96 rows and 32 columns from the middle of their core, and the filter 5 px more.
# The 15 px box of the V4 background reaches 7 px further still, so at the ends of the longest paths from a core's edge
# its median holds fewer pixels.
# The paths of sector 19 reach 97 columns there, so its margin of 80 drops the ends of 4 to 13 percent of them near a
# core's edge; it stays, since the retained passes used it.
MARGINS = {19: (80, 24), 45: (40, 104)}
MIN_SIDE_SAMPLES = 4
VARIANCE_FLOOR = 0.1
PEAKS_PER_CORE = 200
INJECT_OFFSETS = ((64, 64, 2.0), (192, 64, 1.0), (64, 192, 1.0), (192, 192, 0.5))
INJECT_DISTANCES = (35.0, 50.0, 70.0, 90.0)
# The ePSF grid of a tile is scaled by its brightest star (star_source tess_flux_ratio = flux / max flux), so an
# injected source takes its flux in e/s from the unit-sum kernel. 2010 WD81 measured 1.19 to 1.67 e/s on its own track
# (injected copies of 0.025 to 0.035 of 2.0437e-5 grid units in a tile of kernel sum 2.334e6 score as it does).
WD81_FLUX = 1.43
# Seeds from the ANU QRNG draw docs/evidence/anu_qrng/draw-2026-12-20T224850Z.json, indices 0 and 1:
# the empirical null's trial-track sample and the white-noise cube of gpucheck.
NULL_TRACK_SEED = 31426
NOISE_SEED = 47287
# The CCD 3 passes take their empirical null from ANU QRNG draw docs/evidence/anu_qrng/draw-2026-12-21T032937Z.json,
# index 0 (PREDICTIONS-blind-s19-ccd3-variants.md); CCD 4 keeps NULL_TRACK_SEED, which its retained passes used.
CCD3_NULL_TRACK_SEED = 50013
# Sector 45 camera 1 CCD 3 (PREDICTIONS-second-sector.md): index 4 of
# docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json.
S45_NULL_TRACK_SEED = 17310
# The empirical null of a pixel needs this many supported trial-track scores pooled in its box; fewer leave it NaN.
NULL_MIN_SAMPLES = 64
ENGINE = "fused"
# How a chunk's run partial sums are built: "kernel" in one Triton launch, "loop" as Python slice additions.
PARTIALS = "kernel"
# Threads of the matched filter's per-bin scipy correlations; the arrays equal the single call's bit for bit.
MATCHED_FILTER_WORKERS = 2
# The stage 3 background variant, selected by PREDICTIONS-decorrelated-background.md and PREDICTIONS-han-background.md
# (the only variant with a fixed-trial width of at most 1.5 and the largest injected significance).
BACKGROUND3 = "V2k30"
FLUX_OFFSETS = ((40, 128, 2.0), (128, 40, 1.0), (216, 128, 1.0), (128, 216, 0.5))
FLUX_DISTANCES = (40.0, 60.0, 80.0, 33.0)
# The flux grid crosses every factor with every distance: offset m of core c takes GRID_DISTANCES[(m + c) % 4], so each
# factor meets each distance in 16 cores (FLUX_DISTANCES[k % 4] ties each factor to one distance).
GRID_DISTANCES = (33.0, 45.0, 60.0, 80.0)
# The grid7 flux unit in e/s: the median amplitude of the one catalogued body on its own track in the CCD 4 cube
# (PREDICTIONS-blind-s19-ccd3-variants.md, Flux grid), the unit of GRID7_FACTORS.
GRID7_UNIT_FLUX = 0.91
GRID7_FACTORS = (1.0, 1.5, 2.0, 3.0)
GRID7_DISTANCES = (33.0, 45.0, 60.0, 80.0)
# The track grid's 14 distances fall into four shells of consecutive distance indices, each with its own threshold.
SHELLS = 4
SHELL_FIRST = (0, 2, 6, 10)
# The stage 3 background variants: V0v, V1, V4 and V4w, V2kN, V3kN and V4kN with N >= 1 temporal modes removed, and
# V4bN, V4 with an N by N box median (V4 itself is the 15 by 15 case).
BOX_SIZES = (5, 7, 9, 11, 13, 17, 19, 21)
VARIANTS = re.compile(r"V0v|V1|V4w?|V4b(?:" + "|".join(map(str, BOX_SIZES)) + r")|V[234]k[1-9][0-9]*")
SEARCH3 = "search3"
MODES = ("forward", "reverse", "inject", "flux", "grid", "grid7")
# A Cayley-Dickson shuffle null: mode cdP or cdsP (unsigned or signed) for a unit P that keeps at least half the
# bins live (every P from 1 to 255 at 189 bins); cd_shuffle refuses any other unit.
CD_MODE = re.compile(r"^cds?([1-9][0-9]{0,2})$")
# Controls of the shuffle null: flip reverses the finished score images on the forward time axis, and revdP is the
# reversed pass without the bins that unit P's shuffle leaves empty.
REVD_MODE = re.compile(r"^revd([1-9][0-9]{0,2})$")


def cd_shuffle(n_bins, p, signed):
    """Source bin and sign of each bin q under left multiplication by the unit e_p of the Cayley-Dickson algebra of
    dimension 2^k >= n_bins: bin q takes the score images of bin p XOR q, times cd_sign(2^k, p, q) when signed, and
    a bin whose partner lies outside the n_bins is empty (source -1). e_p (e_p e_q) = -e_q gives
    cd_sign(p, q) = -cd_sign(p, p XOR q), so a signed realization sums a static residual to zero over each pair."""
    from cd_core import cd_sign

    dim = 1 << max(1, (n_bins - 1).bit_length())
    if not 1 <= p < dim:
        raise SystemExit(f"cd unit {p} outside 1 to {dim - 1}")
    source = np.array([p ^ q if (p ^ q) < n_bins else -1 for q in range(n_bins)], dtype=np.int64)
    if 2 * int((source >= 0).sum()) < n_bins:
        raise SystemExit(f"cd unit {p} leaves {int((source >= 0).sum())} of {n_bins} bins live, below half")
    sign = np.array([cd_sign(dim, p, q) if signed else 1 for q in range(n_bins)], dtype=np.float64)
    return source, sign


def apply_cd_shuffle(u, f, w, source, sign):
    """The shuffled (u, f, w) of cd_shuffle's source and sign: u and f carry the sign, w does not."""
    take = np.clip(source, 0, None)
    live = (source >= 0)[:, None, None]
    s = sign[:, None, None]
    return (
        np.where(live, s * u[take], 0.0),
        np.where(live, s * f[take], 0.0),
        np.where(live, w[take], 0.0),
    )


def apply_order_control(u, f, w, mode):
    """The score images (u, f, w) of a control mode: reversed in time for flip; for revdP, images of the reversed cube
    with zeros where the original bin has no partner under unit P."""
    if mode == "flip":
        return u[::-1].copy(), f[::-1].copy(), w[::-1].copy()
    unit = REVD_MODE.match(mode)
    if not unit:
        raise ValueError(f"{mode} is no order control")
    source, _ = cd_shuffle(len(u), int(unit.group(1)), signed=False)
    keep = (source >= 0)[::-1, None, None]
    return np.where(keep, u, 0.0), np.where(keep, f, 0.0), np.where(keep, w, 0.0)


def set_sector(value):
    """Select the sector every command works on, with the margins of its cores: 19 (the default) or 45."""
    global SECTOR, MARGIN_COLUMNS, MARGIN_ROWS
    if str(value) not in {str(s) for s in MARGINS}:
        raise SystemExit(f"--sector takes one of {sorted(MARGINS)}, not {value!r}")
    SECTOR = int(value)
    MARGIN_COLUMNS, MARGIN_ROWS = MARGINS[SECTOR]


def null_track_seed():
    """The seed of the empirical null of the selected field. A field of sector 45 without a recorded draw is refused."""
    if SECTOR == 19:
        return CCD3_NULL_TRACK_SEED if CCD == 3 else NULL_TRACK_SEED
    if (SECTOR, CAMERA, CCD) != (45, 1, 3):
        raise SystemExit(f"no null seed is recorded for sector {SECTOR} camera {CAMERA} CCD {CCD}")
    return S45_NULL_TRACK_SEED


def set_ccd(value):
    """Select the CCD every command works on: an integer 1 to 4 (CCD 4 is the default)."""
    global CCD
    if str(value) not in ("1", "2", "3", "4"):
        raise SystemExit(f"--ccd takes 1, 2, 3 or 4, not {value!r}")
    CCD = int(value)


def set_camera(value):
    """Select the camera every command works on: an integer 1 to 4 (camera 1 is the default)."""
    global CAMERA
    if str(value) not in ("1", "2", "3", "4"):
        raise SystemExit(f"--camera takes 1, 2, 3 or 4, not {value!r}")
    CAMERA = int(value)


def _field_record(binned):
    return Path(binned) / "field.json"


def check_field(binned):
    """Refuse a binned directory that belongs to another camera or CCD than the selected one.

    bin writes field.json; a directory binned before it existed has none and counts as camera 1, CCD 4.
    """
    import json

    path = _field_record(binned)
    if not path.exists():
        if (SECTOR, CAMERA, CCD) != (19, 1, 4):
            raise SystemExit(
                f"{binned}: no field.json, so the directory is not known to hold "
                f"sector {SECTOR} camera {CAMERA} CCD {CCD}"
            )
        return
    held = json.loads(path.read_text())
    if (held["sector"], held["camera"], held["ccd"]) != (SECTOR, CAMERA, CCD):
        raise SystemExit(
            f"{binned} holds sector {held['sector']} camera {held['camera']} CCD {held['ccd']}, "
            f"not {'' if held['sector'] == SECTOR else f'sector {SECTOR} '}camera {CAMERA} CCD {CCD}"
        )


def bin_cmd(ffi_dir, binned):
    import json

    paths = sorted(Path(ffi_dir).glob(f"tess*-s{SECTOR:04}-{CAMERA}-{CCD}-*_ffic.fits"))
    start = time.time()
    record = bin_frames(paths, Path(binned))
    _field_record(binned).write_text(json.dumps({"sector": SECTOR, "camera": CAMERA, "ccd": CCD}) + "\n")
    print(record, f"{time.time() - start:.0f} s", sep="\t")


def compare(binned, tno2_out):
    import json

    plan = json.loads((Path(tno2_out) / str(SECTOR) / "plan.json").read_text())
    left, bottom = plan["square"]
    tiles = [Path(tno2_out) / str(SECTOR) / f"tile{k}.zip" for k in range(4)]
    reference, wcs_ref = read_field(tiles, SECTOR, CAMERA, plan["ccd"], size=140, crop_origin=(left, bottom))
    field, wcs = square(Path(binned), left, bottom, 140)
    print("bins", len(reference["time"]), len(field["time"]))
    common = np.intersect1d(np.round(reference["time"], 6), np.round(field["time"], 6))
    print(
        "common bin times",
        len(common),
        "max time difference",
        float(np.max(np.abs(reference["time"] - field["time"])))
        if len(reference["time"]) == len(field["time"])
        else "-",
    )
    if len(reference["time"]) == len(field["time"]):
        ratio = field["flux"] / reference["flux"]
        print("flux ratio quantiles", np.quantile(ratio, [0.001, 0.5, 0.999]).round(6).tolist())
        print("max abs flux difference", float(np.max(np.abs(field["flux"] - reference["flux"]))))
        print(
            "mask agreement",
            float(np.mean(field["mask"] == reference["mask"])),
            int(field["mask"].sum()),
            int(reference["mask"].sum()),
        )
    pix = np.array([[0.0, 0.0], [70.0, 70.0], [139.0, 139.0]])
    print(
        "WCS separation arcsec",
        (np.abs(wcs.all_pix2world(pix, 0) - wcs_ref.all_pix2world(pix, 0)) * 3600).max(0).round(3).tolist(),
    )


def tiles_cmd(binned, out):
    import json

    from astropy.io import fits

    check_field(binned)
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    lefts = np.rint(np.linspace(c0, c1 - TILE + 1, TILES_PER_SIDE)).astype(int)
    bottoms = np.rint(np.linspace(r0, r1 - TILE + 1, TILES_PER_SIDE)).astype(int)

    wcs = frame_wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    tiles = []
    for bottom in bottoms:
        for left in lefts:
            # Zero-based frame pixel of the tile centre.
            ra, dec = wcs.all_pix2world([[left - 1 + (TILE - 1) / 2, bottom - 1 + (TILE - 1) / 2]], 0)[0]
            tiles.append(
                {"k": len(tiles), "left": int(left), "bottom": int(bottom), "ra": float(ra), "dec": float(dec)}
            )
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "tiles.json").write_text(json.dumps(tiles, indent=1) + "\n")
    print(len(tiles), "tiles; lefts", lefts.tolist(), "bottoms", bottoms.tolist())


def _tiles(out):
    import json

    return json.loads((Path(out) / "tiles.json").read_text())


def cones_cmd(out, ks):
    folder = Path(out) / "cones"
    (folder / "queries").mkdir(parents=True, exist_ok=True)
    tiles = _tiles(out)
    for k in ks:
        tile = tiles[k]
        start = time.time()
        result = rfp.assemble_cone(folder, f"t{k:03}", tile["ra"], tile["dec"])
        print(k, *result, f"{time.time() - start:.0f} s", sep="\t", flush=True)


def rank_margin(s, rows, n):
    """Smallest over largest singular value of each frame's R factor, in units of the rank cutoff max(rows, n) eps:
    the rank verdict holds above 1."""
    return s[:, -1] / (s[:, 0] * np.maximum(rows, n) * float(np.finfo(np.float64).eps))


def gpu_residual(src, batch=16, report=None):
    """gls_forced_recovery.residual with each frame's weighted least squares solved on the GPU.

    fit_psf drops masked pixel rows and divides the kept rows by |flux|^power; a zero weight on a dropped row gives the
    same minimizer, so every frame solves min |W (A x - b)| through a batched QR factor. The rank verdict compares the
    singular values of R, those of W A, against the cutoff max(m, n) eps that _fit_linear_model gives gelsy.

    A dict passed as report receives rank_margin_min and rank_under (frames at or under the cutoff) over the frames
    that carry a margin (finite weights and at least n rows), and frames, their count.
    """
    import torch

    from tess.effective_psf import _low_flux_threshold, _source_pixel_mask, get_psf

    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    count, npix, n = len(src.flux), src.size**2, matrix.shape[1]
    accepted = np.flatnonzero(np.asarray(src.quality) == 0)
    weights = np.zeros((len(accepted), matrix.shape[0]))
    values = np.zeros((len(accepted), matrix.shape[0]))
    for row, j in enumerate(accepted):
        flux = src.flux[j].flatten()
        drop = _source_pixel_mask(src, j, 80000.0, 1, None).flatten()
        if not (~drop).any():
            weights[row] = np.nan
            continue
        drop |= flux < _low_flux_threshold(flux, ~drop)
        power = flux.dtype.type(1.4) if np.issubdtype(flux.dtype, np.floating) else 1.4
        with np.errstate(divide="ignore"):
            weight = 1.0 / np.asarray(np.abs(flux) ** power, dtype=np.float64)
        # _fit_linear_model drops a row whose scaled value or matrix entries are not finite; a zero weight drops it.
        keep = ~drop & np.isfinite(flux) & np.isfinite(weight)
        weights[row, :npix][keep] = weight[keep]
        values[row, :npix][keep] = flux[keep]
        weights[row, npix:] = 1.0
    a_gpu = torch.from_numpy(matrix).to("cuda")
    params = np.full((count, n), np.nan)
    eps = float(np.finfo(np.float64).eps)
    margins = []
    for start in range(0, len(accepted), batch):
        w = torch.from_numpy(np.nan_to_num(weights[start : start + batch])).to("cuda")
        b = torch.from_numpy(values[start : start + batch]).to("cuda")
        # The R factor of [W A | W b] holds R of W A and, in its last column, Q^T W b.
        r = torch.linalg.qr(torch.cat([a_gpu[None] * w[:, :, None], (b * w)[:, :, None]], 2), mode="r")[1]
        x = torch.linalg.solve_triangular(r[:, :n, :n], r[:, :n, n:], upper=True)[:, :, 0].cpu().numpy()
        s = np.linalg.svd(r[:, :n, :n].cpu().numpy(), compute_uv=False)
        rows = (weights[start : start + batch] > 0).sum(1)
        full = (s[:, -1] > s[:, 0] * np.maximum(rows, n) * eps) & (rows >= n) & np.isfinite(x).all(1)
        carries = np.isfinite(weights[start : start + batch]).all(1) & (rows >= n)
        margins.append(rank_margin(s, rows, n)[carries])
        x[~full] = np.nan
        x[~np.isfinite(weights[start : start + batch]).all(1)] = np.nan
        params[accepted[start : start + batch]] = x
    fitted = np.isfinite(params).all(1)
    margin = np.concatenate(margins) if margins else np.zeros(0)
    summary = {
        "rank_margin_min": float(margin.min()) if margin.size else float("nan"),
        "rank_under": int(np.sum(margin <= 1.0)),
        "frames": int(margin.size),
    }
    if report is not None:
        report.update(summary)
    model = (a_gpu[:npix] @ torch.from_numpy(np.nan_to_num(params)).to("cuda").T).T.cpu().numpy()
    res = np.full(src.flux.shape, np.nan, np.float32)
    res[fitted] = (src.flux[fitted] - model[fitted].reshape(-1, src.size, src.size)).astype(np.float32)
    if (~fitted).any() or not np.isfinite(res).all():
        raise ValueError(
            f"star model failed; rank margin minimum {summary['rank_margin_min']:.3g}, "
            f"{summary['rank_under']} of {summary['frames']} tile-bins at or under the cutoff"
        )
    a = res.astype(float)
    a[src.pixel_mask] = np.nan
    return a, np.nanmedian(params[:, :529], axis=0).reshape(23, 23)


def _tile_source(binned, out, tile):
    from astropy.table import Table

    field, wcs = square(Path(binned), tile["left"], tile["bottom"], TILE)
    name = f"t{tile['k']:03}"
    count = int((Path(out) / "cones" / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
    catalog = Table.read(Path(out) / "cones" / f"{name}-full.csv", format="ascii.csv")
    catalog.rename_column("designation", "DESIGNATION")
    if not len(catalog) == count == len(set(catalog["DESIGNATION"])):
        raise ValueError("cone disagrees with its count")
    return field, rfp.built_source(catalog, field, wcs, SECTOR), len(catalog)


def gcompare_cmd(binned, out, ks):
    """GPU residual of tile K against its retained CPU residual, in units of each pixel's robust scatter."""
    check_field(binned)
    tiles = _tiles(out)
    for k in ks:
        _, src, _ = _tile_source(binned, out, tiles[k])
        start = time.time()
        a, grid = gpu_residual(src)
        seconds = time.time() - start
        kept = np.load(Path(out) / "tiles" / f"t{k:03}.npz")
        ref = kept["residual"].astype(float)
        live = np.isfinite(ref).any(0)
        ref_live = ref[:, live]
        sigma = 1.4826 * np.nanmedian(np.abs(ref_live - np.nanmedian(ref_live, 0)), 0)
        diff = np.abs(a.astype(np.float32)[:, live] - ref_live) / sigma
        same_mask = bool(np.array_equal(np.isnan(a), np.isnan(ref)))
        print(
            k,
            f"{seconds:.1f} s",
            f"masks equal {same_mask}",
            f"max |GPU - CPU| / sigma {np.nanmax(diff):.3e}",
            f"99.9% {np.nanquantile(diff, 0.999):.3e}",
            f"grid max rel {np.max(np.abs(grid - kept['grid'])) / np.max(np.abs(kept['grid'])):.3e}",
            sep="\t",
            flush=True,
        )


def residual_cmd(binned, out, ks, gpu=False):
    from gls_forced_recovery import residual

    check_field(binned)
    tiles = _tiles(out)
    (Path(out) / "tiles").mkdir(parents=True, exist_ok=True)
    for k in ks:
        tile = tiles[k]
        start = time.time()
        name = f"t{k:03}"
        field, src, stars = _tile_source(binned, out, tile)
        report = {}
        a, grid = gpu_residual(src, report=report) if gpu else residual(src)
        np.savez(
            Path(out) / "tiles" / f"{name}.npz",
            residual=a.astype(np.float32),
            grid=grid,
            time=field["time"],
            left=tile["left"],
            bottom=tile["bottom"],
        )
        margin = (
            [f"rank margin min {report['rank_margin_min']:.3g}", f"{report['rank_under']} of {report['frames']} under"]
            if gpu
            else []
        )
        print(k, stars, f"{time.time() - start:.0f} s", *margin, sep="\t", flush=True)


def mosaic_cmd(binned, out):
    import json

    check_field(binned)
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    nx, ny = c1 - c0 + 1, r1 - r0 + 1
    times = np.load(Path(binned) / "time.npy")
    tiles = _tiles(out)
    lefts = sorted({t["left"] for t in tiles})
    bottoms = sorted({t["bottom"] for t in tiles})
    column_tile = np.argmin(np.abs(np.arange(nx)[:, None] - (np.array(lefts) - c0 + (TILE - 1) / 2)[None]), axis=1)
    row_tile = np.argmin(np.abs(np.arange(ny)[:, None] - (np.array(bottoms) - r0 + (TILE - 1) / 2)[None]), axis=1)
    mosaic = np.lib.format.open_memmap(Path(out) / "mosaic.npy", "w+", np.float32, (len(times), ny, nx))
    grids = np.empty((len(tiles), 23, 23))
    for tile in tiles:
        loaded = np.load(Path(out) / "tiles" / f"t{tile['k']:03}.npz")
        if not np.array_equal(loaded["time"], times):
            raise ValueError(f"tile {tile['k']} has other bins")
        columns = np.flatnonzero(column_tile == lefts.index(tile["left"]))
        rows = np.flatnonzero(row_tile == bottoms.index(tile["bottom"]))
        lx, ly = columns - (tile["left"] - c0), rows - (tile["bottom"] - r0)
        if lx.min() < 0 or ly.min() < 0 or lx.max() >= TILE or ly.max() >= TILE:
            raise ValueError(f"tile {tile['k']} does not cover its pixels")
        mosaic[:, rows[0] : rows[-1] + 1, columns[0] : columns[-1] + 1] = loaded["residual"][
            :, ly[0] : ly[-1] + 1, lx[0] : lx[-1] + 1
        ]
        grids[tile["k"]] = loaded["grid"]
    mosaic.flush()
    np.save(Path(out) / "grids.npy", grids)
    print("mosaic", mosaic.shape, "finite fraction", float(np.isfinite(mosaic[len(times) // 2]).mean()))


class GpuStack:
    """Shift-and-add of the per-bin images u, f, w and support on the GPU, with the two TESS orbits summed apart.

    stack(dx, dy)[o, a, y, x] = sum over bins t of orbit o of image a at (y + dy[t], x + dx[t]), zero outside the
    frame, the sum shift_sum forms. The tensors of __init__ and stack live on device; the batched routes need CUDA.
    """

    device = "cuda"

    def __init__(self, u, f, w, support, split, pad):
        import torch

        self.torch = torch
        count, height, width = f.shape
        self.data = torch.zeros((4, count, height + 2 * pad, width + 2 * pad), dtype=torch.float32, device=self.device)
        # Each image goes over as float64 and is cast to float32 on the device before nan_to_num, the order of the
        # host route (round to nearest even in both), so the bits are the host route's without three host copies.
        for plane, image in enumerate((u, f, w, support)):
            cast = torch.from_numpy(np.ascontiguousarray(image, dtype=np.float64)).to(self.device).to(torch.float32)
            self.data[plane, :, pad : pad + height, pad : pad + width] = torch.nan_to_num(
                cast, nan=0.0, posinf=0.0, neginf=0.0
            )
        self.count, self.height, self.width, self.pad, self.split = count, height, width, pad, split

    def stack(self, dx, dy):
        if np.max(np.abs(dx)) > self.pad or np.max(np.abs(dy)) > self.pad:
            raise ValueError("shift beyond the padding")
        h, w, p = self.height, self.width, self.pad
        acc = self.torch.zeros((2, 4, h, w), dtype=self.torch.float32, device=self.device)
        for t in range(self.count):
            y, x = p + int(dy[t]), p + int(dx[t])
            acc[0 if t < self.split else 1] += self.data[:, t, y : y + h, x : x + w]
        return acc

    def runs(self, group=5):
        """Runs of at most group consecutive bins, none crossing the orbit split, as (first, end) pairs."""
        return [
            (a, min(a + group, end))
            for begin, end in ((0, self.split), (self.split, self.count))
            for a in range(begin, end, group)
        ]

    def build_partials(self, buffer, runs, keys, counts, block=1024):
        """Fill buffer[q] with the partial sum of pattern q of its run in one launch: bit-equal to the slice additions
        of the loop route, which PARTIALS = "loop" keeps as the reference."""
        tables = tuple(self.torch.from_numpy(a).to("cuda") for a in pattern_tables(runs, keys, counts))
        self.launch_partials(buffer, tables, sum(counts), tables[2].shape[1], block)

    def launch_partials(self, buffer, tables, total, group, block=1024):
        hp, wp = self.data.shape[2], self.data.shape[3]
        plane = hp * wp
        _partials_kernel()[(total, triton_cdiv(plane, block))](
            self.data, buffer, *tables, total, self.count * plane, plane, hp, wp, BLOCK=block, GROUP=group
        )

    def loop_partials(self, buffer, runs, keys, counts):
        """The partial sums of build_partials as a Python loop of slice additions, the route it is checked against."""
        hp, wp = self.data.shape[2], self.data.shape[3]
        buffer.zero_()
        first = 0
        for (a, e), (patterns, _), size in zip(runs, keys, counts, strict=True):
            stack = buffer[first : first + size]
            for index, pattern in enumerate(patterns.reshape(size, e - a, 2)):
                for t, (rx, ry) in zip(range(a, e), pattern, strict=True):
                    y0, y1, x0, x1 = max(0, -ry), min(hp, hp - ry), max(0, -rx), min(wp, wp - rx)
                    stack[index, :, y0:y1, x0:x1] += self.data[:, t, y0 + ry : y1 + ry, x0 + rx : x1 + rx]
            first += size

    def partial_chunks(self, everything, runs, budget_bytes):
        """(start, chunk, keys, partials) per chunk of tracks whose run partial sums fit in budget_bytes."""
        torch = self.torch
        p = self.pad
        hp, wp = self.height + 2 * p, self.width + 2 * p
        start, block = 0, 4096
        self.buffer = None
        while start < len(everything):
            chunk = everything[start : start + block]
            keys = [
                np.unique((chunk[:, a:e] - chunk[:, a : a + 1]).reshape(len(chunk), -1), axis=0, return_inverse=True)
                for a, e in runs
            ]
            if sum(len(k[0]) for k in keys) * 4 * hp * wp * 4 > budget_bytes and block > 1:
                block //= 2
                continue
            # One buffer of (pattern, image, row, column) holds every run's partials; each run takes a view. Chunks
            # differ in size, so the buffer is a view of one pool of budget_bytes: fresh tensors of new sizes each
            # leave a cached block behind (6.3 GiB allocated reserved 44 GiB on one core).
            counts = [len(k[0]) for k in keys]
            elements = sum(counts) * 4 * hp * wp
            if getattr(self, "pool", None) is None or self.pool.numel() < elements:
                self.pool = None
                self.pool = torch.empty(max(elements, int(budget_bytes // 4)), dtype=torch.float32, device="cuda")
            buffer = self.pool[:elements].view(sum(counts), 4, hp, wp)
            kernel = PARTIALS == "kernel" and self.data.is_cuda and 4 * self.count * hp * wp < 2**31
            (self.build_partials if kernel else self.loop_partials)(buffer, runs, keys, counts)
            partials, first = [], 0
            for size in counts:
                partials.append(buffer[first : first + size])
                first += size
            self.buffer = buffer
            yield start, chunk, keys, partials
            # The caller drops its references before the next chunk, so one buffer lives at a time.
            del buffer, partials
            self.buffer = None
            start += len(chunk)

    def stacks(self, shifts, group=5, budget_bytes=6e9, batch=64, window=None):
        """stack(dx, dy) of every (count, 2) column-row shift array in shifts, in order and in batches of at most batch
        tracks along a new leading axis, from shared partial sums.

        Bins split into runs of at most group bins inside one orbit. A run's partial sum at padded position (Y, X) is
        sum over its bins t of the image at (Y + dy[t] - dy[a], X + dx[t] - dx[a]), a the run's first bin, so tracks
        with one relative pattern on a run share it, and a track's stack is the sum over runs of the partial at
        (y + dy[a], x + dx[a]). window = (y0, y1, x0, x1) returns the stacks of that block of output pixels only.
        """
        torch = self.torch
        h, w, p = self.height, self.width, self.pad
        hp, wp = h + 2 * p, w + 2 * p
        wy0, wy1, wx0, wx1 = window if window is not None else (0, h, 0, w)
        if not (0 <= wy0 < wy1 <= h and 0 <= wx0 < wx1 <= w):
            raise ValueError("window outside the image")
        oh, ow = wy1 - wy0, wx1 - wx0
        runs = self.runs(group)
        everything = np.stack(shifts)
        if np.max(np.abs(everything)) > p:
            raise ValueError("shift beyond the padding")
        for _, chunk, keys, partials in self.partial_chunks(everything, runs, budget_bytes):
            flats = [stack.permute(1, 0, 2, 3).reshape(4, -1) for stack in partials]
            del partials
            # A window's flat index in a run's (pattern, row, column) partials is its pattern's base plus its anchor
            # plus the fixed offsets of a height x width block in rows of padded width.
            offsets = (torch.arange(oh, device="cuda")[:, None] * wp + torch.arange(ow, device="cuda")[None]).reshape(
                -1
            )
            for first in range(0, len(chunk), batch):
                rows = chunk[first : first + batch]
                acc = torch.zeros((2, 4, len(rows), oh * ow), dtype=torch.float32, device="cuda")
                for (a, _), (_, inverse), flat in zip(runs, keys, flats, strict=True):
                    start_index = (
                        inverse[first : first + batch].reshape(-1) * hp * wp
                        + (p + wy0 + rows[:, a, 1]) * wp
                        + (p + wx0 + rows[:, a, 0])
                    )
                    index = torch.from_numpy(start_index).to("cuda", non_blocking=True)[:, None] + offsets
                    acc[0 if a < self.split else 1] += flat[:, index]
                acc = acc.reshape(2, 4, len(rows), oh, ow).permute(2, 0, 1, 3, 4)
                yield acc
            del flats


def pattern_tables(runs, keys, counts):
    """The first bin, the bin count and the (column, row) offsets of each bin of every pattern of a chunk, in the order
    of its partial sums: int32 arrays of shape (n,), (n,) and (n, group, 2), offsets zero past a short run."""
    group = max(e - a for a, e in runs)
    total = sum(counts)
    first = np.empty(total, dtype=np.int32)
    bins = np.empty(total, dtype=np.int32)
    rel = np.zeros((total, group, 2), dtype=np.int32)
    at = 0
    for (a, e), (patterns, _), size in zip(runs, keys, counts, strict=True):
        first[at : at + size], bins[at : at + size] = a, e - a
        rel[at : at + size, : e - a] = patterns.reshape(size, e - a, 2)
        at += size
    return first, bins, rel


def _require_unfused_triton():
    # Triton 3.9 warns unless multiply-add contraction is chosen; contraction off keeps the batched route's rounding.
    # Triton reads the flag when it loads; a module loaded earlier with fusion on would make the kernel round
    # differently from the batched torch route.
    if "triton" in sys.modules and os.environ.get("TRITON_DEFAULT_FP_FUSION") != "0":
        raise RuntimeError("triton was imported before TRITON_DEFAULT_FP_FUSION=0 was set")
    os.environ["TRITON_DEFAULT_FP_FUSION"] = "0"


@functools.cache
def _partials_kernel():
    _require_unfused_triton()
    import triton
    import triton.language as tl

    @triton.jit
    def build_partials(
        data,
        out,
        first,
        count,
        rel,
        total,
        tplane,
        plane,
        hp,
        wp,
        BLOCK: tl.constexpr,
        GROUP: tl.constexpr,
    ):
        # Program (q, block) sums the bins of partial q at BLOCK flat pixels of a padded image, the four images in
        # turn: a left-to-right float32 sum from +0.0 in bin order, as the slice additions of the loop route form it.
        # A term outside the padded image is the +0.0 the loop route never adds; an acc of -0.0 cannot arise, since
        # +0.0 + (-0.0) is +0.0, so adding that +0.0 leaves the sum's bits unchanged.
        q = tl.program_id(0)
        at = tl.program_id(1) * BLOCK + tl.arange(0, BLOCK)
        live = at < plane
        y = at // wp
        x = at - y * wp
        start = tl.load(first + q)
        bins = tl.load(count + q)
        a0 = tl.zeros((BLOCK,), tl.float32)
        a1 = tl.zeros((BLOCK,), tl.float32)
        a2 = tl.zeros((BLOCK,), tl.float32)
        a3 = tl.zeros((BLOCK,), tl.float32)
        for k in tl.static_range(GROUP):
            rx = tl.load(rel + (q * GROUP + k) * 2)
            ry = tl.load(rel + (q * GROUP + k) * 2 + 1)
            yy = y + ry
            xx = x + rx
            ok = live & (k < bins) & (yy >= 0) & (yy < hp) & (xx >= 0) & (xx < wp)
            src = ((start + k) * hp + yy) * wp + xx
            a0 += tl.load(data + src, mask=ok, other=0.0)
            a1 += tl.load(data + src + tplane, mask=ok, other=0.0)
            a2 += tl.load(data + src + 2 * tplane, mask=ok, other=0.0)
            a3 += tl.load(data + src + 3 * tplane, mask=ok, other=0.0)
        dst = q.to(tl.int64) * 4 * plane + at
        tl.store(out + dst, a0, mask=live)
        tl.store(out + dst + plane, a1, mask=live)
        tl.store(out + dst + 2 * plane, a2, mask=live)
        tl.store(out + dst + 3 * plane, a3, mask=live)

    return build_partials


def _triton_kernel():
    _require_unfused_triton()
    import triton
    import triton.language as tl

    @triton.jit
    def best_tracks(
        buffer,
        plane,
        bases,
        n_tracks,
        n_runs,
        n_first_orbit,
        wp,
        ow,
        min_cover,
        inv_sqrt_kappa,
        track_offset,
        best_r,
        trial_r,
        plain_r,
        orbit1_r,
        orbit2_r,
        share_r,
        best_p,
        trial_p,
        robust_p,
        shell_of,
        shell_plane,
        shell_r,
        shell_t,
        shell_o1,
        shell_o2,
        shell_sh,
        BLOCK: tl.constexpr,
    ):
        row = tl.program_id(0)
        xs = tl.program_id(1) * BLOCK + tl.arange(0, BLOCK)
        live = xs < ow
        pixel = (row * wp + xs).to(tl.int64)
        out = row * ow + xs
        br = tl.load(best_r + out, mask=live, other=float("-inf"))
        tr = tl.load(trial_r + out, mask=live, other=-1)
        pr = tl.load(plain_r + out, mask=live, other=0.0)
        o1 = tl.load(orbit1_r + out, mask=live, other=0.0)
        o2 = tl.load(orbit2_r + out, mask=live, other=0.0)
        sh = tl.load(share_r + out, mask=live, other=0.0)
        bp = tl.load(best_p + out, mask=live, other=float("-inf"))
        tp = tl.load(trial_p + out, mask=live, other=-1)
        rp = tl.load(robust_p + out, mask=live, other=0.0)
        sb0 = tl.load(shell_r + 0 * shell_plane + out, mask=live, other=float("-inf"))
        st0 = tl.load(shell_t + 0 * shell_plane + out, mask=live, other=-1)
        so1_0 = tl.load(shell_o1 + 0 * shell_plane + out, mask=live, other=0.0)
        so2_0 = tl.load(shell_o2 + 0 * shell_plane + out, mask=live, other=0.0)
        ssh0 = tl.load(shell_sh + 0 * shell_plane + out, mask=live, other=0.0)
        sb1 = tl.load(shell_r + 1 * shell_plane + out, mask=live, other=float("-inf"))
        st1 = tl.load(shell_t + 1 * shell_plane + out, mask=live, other=-1)
        so1_1 = tl.load(shell_o1 + 1 * shell_plane + out, mask=live, other=0.0)
        so2_1 = tl.load(shell_o2 + 1 * shell_plane + out, mask=live, other=0.0)
        ssh1 = tl.load(shell_sh + 1 * shell_plane + out, mask=live, other=0.0)
        sb2 = tl.load(shell_r + 2 * shell_plane + out, mask=live, other=float("-inf"))
        st2 = tl.load(shell_t + 2 * shell_plane + out, mask=live, other=-1)
        so1_2 = tl.load(shell_o1 + 2 * shell_plane + out, mask=live, other=0.0)
        so2_2 = tl.load(shell_o2 + 2 * shell_plane + out, mask=live, other=0.0)
        ssh2 = tl.load(shell_sh + 2 * shell_plane + out, mask=live, other=0.0)
        sb3 = tl.load(shell_r + 3 * shell_plane + out, mask=live, other=float("-inf"))
        st3 = tl.load(shell_t + 3 * shell_plane + out, mask=live, other=-1)
        so1_3 = tl.load(shell_o1 + 3 * shell_plane + out, mask=live, other=0.0)
        so2_3 = tl.load(shell_o2 + 3 * shell_plane + out, mask=live, other=0.0)
        ssh3 = tl.load(shell_sh + 3 * shell_plane + out, mask=live, other=0.0)
        for n in range(n_tracks):
            u1 = tl.zeros((BLOCK,), tl.float32)
            f1 = tl.zeros((BLOCK,), tl.float32)
            w1 = tl.zeros((BLOCK,), tl.float32)
            s1 = tl.zeros((BLOCK,), tl.float32)
            u2 = tl.zeros((BLOCK,), tl.float32)
            f2 = tl.zeros((BLOCK,), tl.float32)
            w2 = tl.zeros((BLOCK,), tl.float32)
            s2 = tl.zeros((BLOCK,), tl.float32)
            for r in range(n_first_orbit):
                at = tl.load(bases + n * n_runs + r) + pixel
                u1 += tl.load(buffer + at, mask=live, other=0.0)
                f1 += tl.load(buffer + at + plane, mask=live, other=0.0)
                w1 += tl.load(buffer + at + 2 * plane, mask=live, other=0.0)
                s1 += tl.load(buffer + at + 3 * plane, mask=live, other=0.0)
            for r in range(n_first_orbit, n_runs):
                at = tl.load(bases + n * n_runs + r) + pixel
                u2 += tl.load(buffer + at, mask=live, other=0.0)
                f2 += tl.load(buffer + at + plane, mask=live, other=0.0)
                w2 += tl.load(buffer + at + 2 * plane, mask=live, other=0.0)
                s2 += tl.load(buffer + at + 3 * plane, mask=live, other=0.0)
            tw = w1 + w2
            ok = ((s1 + s2) >= min_cover) & (tw > 0)
            root = tl.sqrt(tl.where(ok, tw, 1.0))
            robust = tl.where(ok, (u1 + u2) * inv_sqrt_kappa / root, float("-inf"))
            plain = tl.where(ok, (f1 + f2) / root, float("-inf"))
            o1v = u1 * inv_sqrt_kappa / tl.sqrt(tl.maximum(w1, 1e-30))
            o2v = u2 * inv_sqrt_kappa / tl.sqrt(tl.maximum(w2, 1e-30))
            shv = w1 / tl.maximum(tw, 1e-30)
            sid = tl.load(shell_of + n + track_offset)
            hit = (robust > sb0) & (sid == 0)
            sb0 = tl.where(hit, robust, sb0)
            st0 = tl.where(hit, n + track_offset, st0)
            so1_0 = tl.where(hit, o1v, so1_0)
            so2_0 = tl.where(hit, o2v, so2_0)
            ssh0 = tl.where(hit, shv, ssh0)
            hit = (robust > sb1) & (sid == 1)
            sb1 = tl.where(hit, robust, sb1)
            st1 = tl.where(hit, n + track_offset, st1)
            so1_1 = tl.where(hit, o1v, so1_1)
            so2_1 = tl.where(hit, o2v, so2_1)
            ssh1 = tl.where(hit, shv, ssh1)
            hit = (robust > sb2) & (sid == 2)
            sb2 = tl.where(hit, robust, sb2)
            st2 = tl.where(hit, n + track_offset, st2)
            so1_2 = tl.where(hit, o1v, so1_2)
            so2_2 = tl.where(hit, o2v, so2_2)
            ssh2 = tl.where(hit, shv, ssh2)
            hit = (robust > sb3) & (sid == 3)
            sb3 = tl.where(hit, robust, sb3)
            st3 = tl.where(hit, n + track_offset, st3)
            so1_3 = tl.where(hit, o1v, so1_3)
            so2_3 = tl.where(hit, o2v, so2_3)
            ssh3 = tl.where(hit, shv, ssh3)
            better = robust > br
            br = tl.where(better, robust, br)
            tr = tl.where(better, n + track_offset, tr)
            pr = tl.where(better, plain, pr)
            o1 = tl.where(better, o1v, o1)
            o2 = tl.where(better, o2v, o2)
            sh = tl.where(better, shv, sh)
            better = plain > bp
            bp = tl.where(better, plain, bp)
            tp = tl.where(better, n + track_offset, tp)
            rp = tl.where(better, robust, rp)
        tl.store(best_r + out, br, mask=live)
        tl.store(trial_r + out, tr, mask=live)
        tl.store(plain_r + out, pr, mask=live)
        tl.store(orbit1_r + out, o1, mask=live)
        tl.store(orbit2_r + out, o2, mask=live)
        tl.store(share_r + out, sh, mask=live)
        tl.store(best_p + out, bp, mask=live)
        tl.store(trial_p + out, tp, mask=live)
        tl.store(robust_p + out, rp, mask=live)
        tl.store(shell_r + 0 * shell_plane + out, sb0, mask=live)
        tl.store(shell_t + 0 * shell_plane + out, st0, mask=live)
        tl.store(shell_o1 + 0 * shell_plane + out, so1_0, mask=live)
        tl.store(shell_o2 + 0 * shell_plane + out, so2_0, mask=live)
        tl.store(shell_sh + 0 * shell_plane + out, ssh0, mask=live)
        tl.store(shell_r + 1 * shell_plane + out, sb1, mask=live)
        tl.store(shell_t + 1 * shell_plane + out, st1, mask=live)
        tl.store(shell_o1 + 1 * shell_plane + out, so1_1, mask=live)
        tl.store(shell_o2 + 1 * shell_plane + out, so2_1, mask=live)
        tl.store(shell_sh + 1 * shell_plane + out, ssh1, mask=live)
        tl.store(shell_r + 2 * shell_plane + out, sb2, mask=live)
        tl.store(shell_t + 2 * shell_plane + out, st2, mask=live)
        tl.store(shell_o1 + 2 * shell_plane + out, so1_2, mask=live)
        tl.store(shell_o2 + 2 * shell_plane + out, so2_2, mask=live)
        tl.store(shell_sh + 2 * shell_plane + out, ssh2, mask=live)
        tl.store(shell_r + 3 * shell_plane + out, sb3, mask=live)
        tl.store(shell_t + 3 * shell_plane + out, st3, mask=live)
        tl.store(shell_o1 + 3 * shell_plane + out, so1_3, mask=live)
        tl.store(shell_o2 + 3 * shell_plane + out, so2_3, mask=live)
        tl.store(shell_sh + 3 * shell_plane + out, ssh3, mask=live)

    return best_tracks


def shell_edges():
    """Distances that separate the shells: the geometric midpoints between the last distance of a shell and the first
    of the next."""
    grid = distance_grid()
    return np.array([np.sqrt(grid[a - 1] * grid[a]) for a in SHELL_FIRST[1:]])


def shell_of_distance(delta):
    """Shell index 0 to 3 of a distance in au."""
    return int(np.searchsorted(shell_edges(), delta))


def fused_search(
    gpu, shifts, window, kappa, min_cover, group=5, budget_bytes=6e9, block=128, shell_of=None, num_warps=4
):
    """Per output pixel, the first track of largest robust score and of largest plain score, in one Triton kernel.

    shell_of gives each track's shell, 0 to SHELLS - 1 (every track in shell 0 when omitted); the kernel also keeps,
    per shell, the first track of largest robust score with its two orbit scores and its orbit share, as the arrays
    shell_robust, shell_trial, shell_orbit1, shell_orbit2 and shell_share of leading axis SHELLS. The normalized score
    of a pixel is an increasing function of its robust score, so the best normalized score of a shell is that track.

    Each program holds a row segment of output pixels and walks every track and run, adding the four partial images
    in registers; the strict comparisons keep the first maximal track, as the sequential update does.
    """
    torch = gpu.torch
    kernel = _triton_kernel()
    p = gpu.pad
    hp, wp = gpu.height + 2 * p, gpu.width + 2 * p
    wy0, wy1, wx0, wx1 = window
    if not (0 <= wy0 < wy1 <= gpu.height and 0 <= wx0 < wx1 <= gpu.width):
        raise ValueError("window lies outside the image")
    # The kernel offsets planes by int32 multiples of hp * wp.
    if 4 * hp * wp >= 2**31:
        raise ValueError("the padded image is too large for int32 plane offsets")
    oh, ow = wy1 - wy0, wx1 - wx0
    runs = gpu.runs(group)
    first_orbit = sum(1 for a, _ in runs if a < gpu.split)
    everything = np.stack(shifts)
    if np.max(np.abs(everything)) > p:
        raise ValueError("shift beyond the padding")
    shell_ids = np.zeros(len(shifts), dtype=np.int32) if shell_of is None else np.asarray(shell_of, dtype=np.int32)
    if shell_ids.shape != (len(shifts),) or shell_ids.min() < 0 or shell_ids.max() >= SHELLS:
        raise ValueError("shell_of needs one shell index 0 to 3 per track")
    shell_state = {
        "shell_robust": torch.full((SHELLS, oh, ow), -np.inf, device="cuda"),
        "shell_trial": torch.full((SHELLS, oh, ow), -1, dtype=torch.int32, device="cuda"),
        "shell_orbit1": torch.full((SHELLS, oh, ow), np.nan, device="cuda"),
        "shell_orbit2": torch.full((SHELLS, oh, ow), np.nan, device="cuda"),
        "shell_share": torch.full((SHELLS, oh, ow), np.nan, device="cuda"),
    }
    state = {
        "robust": torch.full((oh, ow), -np.inf, device="cuda"),
        "trial_r": torch.full((oh, ow), -1, dtype=torch.int32, device="cuda"),
        "plain_at_r": torch.full((oh, ow), np.nan, device="cuda"),
        "orbit1": torch.full((oh, ow), np.nan, device="cuda"),
        "orbit2": torch.full((oh, ow), np.nan, device="cuda"),
        "share_r": torch.full((oh, ow), np.nan, device="cuda"),
        "plain": torch.full((oh, ow), -np.inf, device="cuda"),
        "trial_p": torch.full((oh, ow), -1, dtype=torch.int32, device="cuda"),
        "robust_at_p": torch.full((oh, ow), np.nan, device="cuda"),
    }
    plane = hp * wp
    for start, chunk, keys, partials in gpu.partial_chunks(everything, runs, budget_bytes):
        del partials
        run_first = np.cumsum([0] + [len(k[0]) for k in keys])[:-1]
        bases = np.stack(
            [
                (run_first[r] + keys[r][1].reshape(-1)) * 4 * plane
                + (p + wy0 + chunk[:, a, 1]) * wp
                + (p + wx0 + chunk[:, a, 0])
                for r, (a, _) in enumerate(runs)
            ],
            axis=1,
        ).astype(np.int64)
        kernel[(oh, triton_cdiv(ow, block))](
            gpu.buffer,
            plane,
            torch.from_numpy(np.ascontiguousarray(bases)).to("cuda"),
            len(chunk),
            len(runs),
            first_orbit,
            wp,
            ow,
            float(min_cover),
            float(1.0 / np.sqrt(kappa)),
            start,
            *state.values(),
            torch.from_numpy(shell_ids).to("cuda"),
            oh * ow,
            *shell_state.values(),
            BLOCK=block,
            num_warps=num_warps,
        )
    return {name: tensor.cpu().numpy() for name, tensor in {**state, **shell_state}.items()}


def torch_search(gpu, shifts, window, kappa, min_cover, shell_of=None):
    """The maps of fused_search from batched PyTorch gathers, the route fused_search is checked against."""
    torch = gpu.torch
    height, width = window[1] - window[0], window[3] - window[2]
    shell_ids = np.zeros(len(shifts), dtype=np.int64) if shell_of is None else np.asarray(shell_of, dtype=np.int64)
    if shell_ids.shape != (len(shifts),) or shell_ids.min() < 0 or shell_ids.max() >= SHELLS:
        raise ValueError("shell_of needs one shell index 0 to 3 per track")
    shell_ids = torch.from_numpy(shell_ids).to("cuda")
    shell_best = torch.full((SHELLS, height, width), -np.inf, device="cuda")
    shell_trial = torch.full((SHELLS, height, width), -1, dtype=torch.int64, device="cuda")
    shell_orbit = torch.full((SHELLS, 2, height, width), np.nan, device="cuda")
    shell_share = torch.full((SHELLS, height, width), np.nan, device="cuda")
    best_r = torch.full((height, width), -np.inf, device="cuda")
    best_p = torch.full((height, width), -np.inf, device="cuda")
    trial_r = torch.full((height, width), -1, dtype=torch.int64, device="cuda")
    trial_p = torch.full((height, width), -1, dtype=torch.int64, device="cuda")
    plain_at_r = torch.full((height, width), np.nan, device="cuda")
    robust_at_p = torch.full((height, width), np.nan, device="cuda")
    orbit_r = torch.full((2, height, width), np.nan, device="cuda")
    share_r = torch.full((height, width), np.nan, device="cuda")
    base = 0
    for acc in gpu.stacks(shifts, window=window):
        total = acc.sum(1)
        ok = (total[:, 3] >= min_cover) & (total[:, 2] > 0)
        root = torch.sqrt(torch.where(ok, total[:, 2], torch.ones_like(total[:, 2])))
        robust = torch.where(ok, total[:, 0] / (np.sqrt(kappa) * root), -torch.inf)
        plain = torch.where(ok, total[:, 1] / root, -torch.inf)
        # torch.max over the batch returns the first maximal track, the one a sequential strict update keeps.
        top, at = robust.max(0)
        better = top > best_r
        pick = at[None, None].expand(1, 2, height, width)
        best_r = torch.where(better, top, best_r)
        trial_r = torch.where(better, base + at, trial_r)
        plain_at_r = torch.where(better, plain.gather(0, at[None])[0], plain_at_r)
        orbit_all = acc[:, :, 0] / (np.sqrt(kappa) * torch.sqrt(torch.clamp(acc[:, :, 2], min=1e-30)))
        orbit_r = torch.where(better[None], orbit_all.gather(0, pick)[0], orbit_r)
        share_all = acc[:, 0, 2] / torch.clamp(total[:, 2], min=1e-30)
        share_r = torch.where(better, share_all.gather(0, at[None])[0], share_r)
        member = shell_ids[base : base + len(acc)]
        for shell in range(SHELLS):
            inside = torch.where((member == shell)[:, None, None], robust, torch.full_like(robust, -torch.inf))
            top_s, at_s = inside.max(0)
            hit = top_s > shell_best[shell]
            shell_best[shell] = torch.where(hit, top_s, shell_best[shell])
            shell_trial[shell] = torch.where(hit, base + at_s, shell_trial[shell])
            pick_s = at_s[None, None].expand(1, 2, height, width)
            shell_orbit[shell] = torch.where(hit[None], orbit_all.gather(0, pick_s)[0], shell_orbit[shell])
            shell_share[shell] = torch.where(hit, share_all.gather(0, at_s[None])[0], shell_share[shell])
        top, at = plain.max(0)
        better = top > best_p
        best_p = torch.where(better, top, best_p)
        trial_p = torch.where(better, base + at, trial_p)
        robust_at_p = torch.where(better, robust.gather(0, at[None])[0], robust_at_p)
        base += len(acc)
    named = (
        ("robust", best_r),
        ("trial_r", trial_r),
        ("plain_at_r", plain_at_r),
        ("orbit1", orbit_r[0]),
        ("orbit2", orbit_r[1]),
        ("share_r", share_r),
        ("plain", best_p),
        ("trial_p", trial_p),
        ("robust_at_p", robust_at_p),
        ("shell_robust", shell_best),
        ("shell_trial", shell_trial),
        ("shell_orbit1", shell_orbit[:, 0]),
        ("shell_orbit2", shell_orbit[:, 1]),
        ("shell_share", shell_share),
    )
    return {name: tensor.cpu().numpy() for name, tensor in named}


def empirical_null(gpu, shifts, window, kappa, min_cover, count=24, radius=50, seed=NULL_TRACK_SEED):
    """Per output pixel, the mean and standard deviation of the robust score of count trial tracks drawn from shifts,
    pooled over the pixels within radius along each axis, as maps over the window.

    The analytic normalization of the robust score assumes independent bins; scores of fixed tracks measure the scale
    that the residual's temporal and spatial correlation sets, pixel by pixel.
    """
    rng = np.random.default_rng(seed)
    picks = rng.choice(len(shifts), size=min(count, len(shifts)), replace=False)
    moments = _track_moments(gpu, shifts, window, kappa, min_cover, picks)
    return _pooled_null(*moments, radius, mode="nearest")


def _track_moments(gpu, shifts, window, kappa, min_cover, picks):
    total = np.zeros((window[1] - window[0], window[3] - window[2]))
    square = np.zeros_like(total)
    weight = np.zeros_like(total)
    # A direct stack per track: count tracks need no shared partial sums, and the partial-sum buffer of
    # GpuStack.stacks would hold gigabytes for them.
    y0, y1, x0, x1 = window
    for k in sorted(picks):
        summed = gpu.stack(shifts[k][:, 0], shifts[k][:, 1]).sum(0)[:, y0:y1, x0:x1]
        ok = (summed[3] >= min_cover) & (summed[2] > 0)
        root = gpu.torch.sqrt(gpu.torch.clamp(summed[2], min=1e-30))
        robust = gpu.torch.where(ok, summed[0] / (np.sqrt(kappa) * root), gpu.torch.zeros_like(root))
        total += robust.cpu().numpy()
        square += (robust * robust).cpu().numpy()
        weight += ok.cpu().numpy()
    return total, square, weight


def _pooled_null(total, square, weight, radius, mode="constant"):
    from scipy.ndimage import uniform_filter

    size = 2 * radius + 1
    # uniform_filter returns box means; times the box area they are pooled sample counts and sums.
    area = float(size * size)
    count_pooled = uniform_filter(weight, size, mode=mode) * area
    if mode == "constant":
        count_pooled = np.rint(count_pooled)
    live = count_pooled >= NULL_MIN_SAMPLES
    mean = np.where(live, uniform_filter(total, size, mode=mode) * area / np.maximum(count_pooled, 1.0), np.nan)
    second = np.where(live, uniform_filter(square, size, mode=mode) * area / np.maximum(count_pooled, 1.0), np.nan)
    variance = second - mean * mean
    return mean, np.where(live & (variance > 0), np.sqrt(np.abs(variance)), np.nan)


def shell_samples(shells, count=24):
    """Choose the midpoints of equal intervals in trial order within each shell."""
    labels = np.asarray(shells)
    if labels.ndim != 1 or count < 1 or not np.isin(labels, np.arange(SHELLS)).all():
        raise ValueError("invalid shell labels or sample count")
    groups = []
    for shell in range(SHELLS):
        members = np.flatnonzero(labels == shell)
        n = min(count, len(members))
        if not n:
            raise ValueError(f"empty distance shell {shell + 1}")
        groups.append(members[((2 * np.arange(n) + 1) * len(members)) // (2 * n)])
    return groups


def stratified_null(gpu, shifts, window, kappa, min_cover, shells, *, balanced, radius=50):
    """Use the same tracks and edge support for the stratified and pooled comparisons."""
    if len(shells) != len(shifts):
        raise ValueError("expected one shell per track")
    groups = shell_samples(shells)
    moments = [_track_moments(gpu, shifts, window, kappa, min_cover, picks) for picks in groups]
    mean, scale = zip(*(_pooled_null(*m, radius) for m in moments), strict=True)
    # A pooled sample can pass the count cut even when one shell has too little support.
    live = np.isfinite(scale).all(axis=0) & np.isfinite(mean).all(axis=0)
    if balanced:
        pooled = [np.sum(part, axis=0) for part in zip(*moments, strict=True)]
        center, spread = _pooled_null(*pooled, radius)
        return np.where(live, center, np.nan)[None], np.where(live, spread, np.nan)[None]
    return np.where(live, mean, np.nan), np.where(live, scale, np.nan)


def normalized_winners(maps, mean, scale):
    """Standardization is increasing within each supported shell. Gather every field at the new winner."""
    raw = maps["shell_robust"]
    valid = np.isfinite(raw) & np.isfinite(mean) & np.isfinite(scale) & (scale > 0)
    with np.errstate(over="ignore", invalid="ignore"):
        scores = np.divide(raw - mean, scale, out=np.full(raw.shape, -np.inf), where=valid)
    valid &= np.isfinite(scores)
    scores[~valid] = -np.inf
    winner = np.argmax(scores, axis=0, keepdims=True)
    live = valid.any(axis=0)

    def gather(field, missing=np.nan):
        return np.where(live, np.take_along_axis(field, winner, axis=0)[0], missing)

    return {
        "shell_snr": scores,
        "snr": gather(scores),
        "trial_snr": gather(maps["shell_trial"], -1),
        "robust_snr": gather(raw),
        "orbit1_snr": gather(maps["shell_orbit1"]),
        "orbit2_snr": gather(maps["shell_orbit2"]),
        "share_snr": gather(maps["shell_share"]),
    }


def triton_cdiv(a, b):
    return -(-a // b)


def gpucheck():
    # A deterministic cube from a sine table: the check compares two summations of the same numbers.
    count, height, width = 40, 60, 70
    grid = np.arange(count * height * width, dtype=np.float64).reshape(count, height, width)
    images = [np.sin(0.37 * grid + k) for k in range(4)]
    dx = np.rint(8 * np.sin(np.arange(count) * 0.3)).astype(int)
    dy = np.rint(5 * np.cos(np.arange(count) * 0.2)).astype(int)
    stacker = GpuStack(*images, split=17, pad=10)
    acc = stacker.stack(dx, dy).sum(0).cpu().numpy()
    worst = max(float(np.max(np.abs(acc[k] - shift_sum(images[k], dx, dy)))) for k in range(4))
    # Tracks that share some run patterns and differ in others, through blocks small enough to split the list.
    tracks = [
        np.stack([dx - (k % 3) * (np.arange(count) > 20), dy - (k % 2) * (np.arange(count) % 7 == 0)], 1)
        for k in range(6)
    ]
    batches = stacker.stacks(tracks, group=4, budget_bytes=3e7, batch=4)
    grouped_all = [g for chunk in batches for g in chunk.cpu().numpy()]
    for track, grouped in zip(tracks, grouped_all, strict=True):
        direct = stacker.stack(track[:, 0], track[:, 1]).cpu().numpy()
        worst = max(worst, float(np.max(np.abs(grouped - direct))))
        total = grouped.sum(0)
        worst = max(
            worst,
            max(float(np.max(np.abs(total[k] - shift_sum(images[k], track[:, 0], track[:, 1])))) for k in range(4)),
        )
    windowed = [g for chunk in stacker.stacks(tracks, group=4, batch=4, window=(7, 50, 11, 64)) for g in chunk.cpu()]
    for grouped, sub in zip(grouped_all, windowed, strict=True):
        worst = max(worst, float(np.max(np.abs(grouped[:, :, 7:50, 11:64] - sub.numpy()))))
    print(f"largest difference {worst:.3e} on sums of {count} terms in [-1, 1]")
    if worst > 1e-4:
        raise SystemExit("the GPU stack disagrees with shift_sum")
    # The fused kernel against the batched route, on positive weights and a support mask that drops some trials.
    weights = 1.5 + np.sin(0.11 * grid)
    support = (np.sin(0.05 * grid + 1.0) > -0.6).astype(np.float64)
    scorer = GpuStack(images[0], images[1], weights, support, split=17, pad=14)
    many = [
        np.stack([dx + (k % 5) - 2 - (k % 3) * (np.arange(count) > 25), dy + (k // 5) % 3 - 1], 1) for k in range(40)
    ]
    window = (5, 55, 3, 67)
    shells = np.arange(len(many)) * SHELLS // len(many)
    fused = fused_search(scorer, many, window, 1.3, 0.8 * count, group=4, budget_bytes=2e7, shell_of=shells)
    batched = torch_search(scorer, many, window, 1.3, 0.8 * count, shell_of=shells)
    noise = np.random.default_rng(NOISE_SEED).standard_normal((count, height, width))
    white = GpuStack(noise, noise, np.ones_like(noise), np.ones_like(noise), split=17, pad=14)
    mean, scale = empirical_null(white, many, (14, 46, 14, 56), 1.0, 0.8 * count, count=40, radius=10)
    print(f"empirical null on unit white noise: mean {np.median(mean):+.3f}, scale {np.median(scale):.3f}")
    if abs(np.median(mean)) > 0.15 or abs(np.median(scale) - 1.0) > 0.1:
        raise SystemExit("the empirical null misreads unit white noise")
    sparse, _ = empirical_null(white, many, (14, 46, 14, 56), 1.0, 2.0 * count, count=40, radius=10)
    if np.isfinite(sparse).any():
        raise SystemExit("the empirical null reports a scale where no trial track has support")
    try:
        fused_search(scorer, many, (5, height + 1, 3, 67), 1.3, 0.8 * count)
    except ValueError:
        print("fused window beyond the image: refused")
    else:
        raise SystemExit("the fused kernel read a window beyond the image")
    crossed = __import__("collections").Counter((f, d) for *_, f, d in grid_injections(0, 0))
    print("flux grid cells (factor, au): tracks", dict(sorted(crossed.items())))
    if sorted(set(crossed.values())) != [16, 32] or len(crossed) != 12:
        raise SystemExit("the flux grid does not cross every factor with every distance")
    crossed7 = __import__("collections").Counter((f, d) for *_, f, d in grid7_injections(0, 0))
    if sorted(set(crossed7.values())) != [16] or len(crossed7) != len(GRID7_FACTORS) * len(GRID7_DISTANCES):
        raise SystemExit("the grid7 flux grid does not hold 16 tracks in each factor and distance cell")
    for name in fused:
        a, b = fused[name], batched[name]
        if name.startswith("trial"):
            mismatch = int(np.sum(a != b))
            print(f"fused {name}: {mismatch} of {a.size} track indices differ")
            if mismatch:
                raise SystemExit("the fused kernel picks other tracks")
        else:
            same = np.isfinite(a) == np.isfinite(b)
            both = np.isfinite(a) & np.isfinite(b)
            gap = float(np.max(np.abs(a[both] - b[both]), initial=0.0))
            print(f"fused {name}: largest difference {gap:.3e}")
            if not same.all() or gap > 1e-4:
                raise SystemExit("the fused kernel disagrees with the batched route")


def _gpu_nanmedian(x):
    """numpy.nanmedian over axis 0: the mean of the two middle finite-or-infinite samples, NaN for no sample."""
    torch = __import__("torch")
    ordered = torch.sort(x, 0).values
    count = (~torch.isnan(x)).sum(0, keepdim=True)
    low = torch.gather(ordered, 0, torch.clamp((count - 1) // 2, min=0))
    high = torch.gather(ordered, 0, torch.clamp(count // 2, min=0))
    return torch.where(count > 0, (low + high) / 2, torch.nan)[0]


def gpu_clean_cube(a, t, *, t_min_days=1.5, t_max_days=5.0, variance_floor=1e-6, min_side_samples=1):
    """tess.blind_search.clean_cube with its window medians on the GPU; torch.sort puts NaN after every number."""
    import torch

    if a.ndim != 3 or len(t) != a.shape[0] or not (np.isfinite(t).all() and np.all(np.diff(t) > 0)):
        raise ValueError("inconsistent cube and time geometry")
    if min_side_samples < 1 or not variance_floor > 0:
        raise ValueError("invalid window rule")
    cube = torch.from_numpy(np.asarray(a, dtype=np.float64)).to("cuda")
    finite = torch.isfinite(cube)
    residual = np.full(a.shape, np.nan, dtype=np.float64)
    variance = np.full(a.shape, np.nan, dtype=np.float64)
    for index in range(len(t)):
        lag = t - t[index]
        window = (np.abs(lag) >= t_min_days) & (np.abs(lag) <= t_max_days)
        left, right = window & (lag < 0), window & (lag > 0)
        if left.sum() < min_side_samples or right.sum() < min_side_samples:
            continue
        support = (
            finite[index]
            & (finite[torch.from_numpy(left).to("cuda")].sum(0) >= min_side_samples)
            & (finite[torch.from_numpy(right).to("cuda")].sum(0) >= min_side_samples)
        )
        if not bool(support.any()):
            continue
        samples = cube[torch.from_numpy(window).to("cuda")]
        background = _gpu_nanmedian(samples)
        mad = MAD_TO_SIGMA * _gpu_nanmedian(torch.abs(samples - background))
        support_np, mad_np = support.cpu().numpy(), mad.cpu().numpy()
        positive = mad_np[support_np & (mad_np > 0)]
        if positive.size == 0:
            continue
        floor = variance_floor * float(np.median(positive * positive))
        residual[index][support_np] = (cube[index] - background).cpu().numpy()[support_np]
        variance[index][support_np] = np.maximum(mad_np[support_np] ** 2, floor)
    return residual, variance


def pixel_variance(residual, floor=VARIANCE_FLOOR):
    """(1.4826 MAD over bins)^2 per pixel, floored at floor times the median positive value; NaN where residual is."""
    # A pixel saturated in every bin has no median; it keeps NaN, which nanmedian would warn about.
    some = np.isfinite(residual).any(0)
    centre = np.full(residual.shape[1:], np.nan, residual.dtype)
    centre[some] = np.nanmedian(residual[:, some], 0)
    scale = np.full(residual.shape[1:], np.nan, residual.dtype)
    scale[some] = MAD_TO_SIGMA * np.nanmedian(np.abs(residual[:, some] - centre[some]), 0)
    variance = scale * scale
    positive = variance[np.isfinite(variance) & (variance > 0)]
    if positive.size == 0:
        raise ValueError("no pixel has a positive variance")
    variance = np.maximum(np.nan_to_num(variance, nan=np.inf), floor * float(np.median(positive)))
    return np.where(np.isfinite(residual), variance[None], np.nan)


def column_median_subtract(residual):
    """Each bin's column median over rows subtracted, NaN kept."""
    # A column with no finite row in a bin (a saturation run) has no median; it keeps NaN, which nanmedian would warn
    # about.
    columns = np.swapaxes(residual, 1, 2)
    some = np.isfinite(columns).any(2)
    median = np.full(some.shape, np.nan, residual.dtype)
    median[some] = np.nanmedian(columns[some], 1)
    return residual - median[:, None, :]


def box_median_subtract(residual, half):
    """Each bin's NaN-aware median over a (2 half + 1) square box subtracted, on the GPU, NaN kept."""
    import torch

    cube = torch.from_numpy(np.asarray(residual, dtype=np.float32)).to("cuda")
    out = np.empty(residual.shape, dtype=np.float64)
    size = 2 * half + 1
    for t in range(cube.shape[0]):
        padded = torch.nn.functional.pad(cube[t][None, None], (half, half, half, half), value=float("nan"))
        patches = padded.unfold(2, size, 1).unfold(3, size, 1)[0, 0].reshape(cube.shape[1], cube.shape[2], -1)
        out[t] = (cube[t] - torch.nanmedian(patches, -1).values).double().cpu().numpy()
    return np.where(np.isfinite(residual), out, np.nan)


def temporal_modes_subtract(residual, k):
    """The projection of every pixel's series onto the top k temporal singular vectors of the square removed."""
    import torch

    filled = torch.from_numpy(np.nan_to_num(np.asarray(residual, dtype=np.float64))).to("cuda")
    flat = filled.reshape(filled.shape[0], -1)
    vectors = torch.linalg.svd(flat, full_matrices=False).U[:, :k]
    flat = flat - vectors @ (vectors.T @ flat)
    return np.where(np.isfinite(residual), flat.reshape(filled.shape).cpu().numpy(), np.nan)


def check_variant(variant):
    """The variant name, or ValueError when stage3_background has no such background."""
    base = variant.split("-")[0]
    suffix = variant[len(base) :]
    usable = base == "V4" or base.startswith("V4b")
    if not VARIANTS.fullmatch(base) or (
        suffix and (not usable or not re.fullmatch(r"(?:-weighted)?(?:-closed)?(?:-shell|-balanced)?", suffix))
    ):
        raise ValueError(f"unknown background variant {variant}")
    return variant


def window_clean():
    """gpu_clean_cube with a CUDA device, else clean_cube: the two return the same arrays."""
    torch = sys.modules.get("torch")
    if torch is None:
        try:
            torch = __import__("torch")
        except ImportError:
            return clean_cube
    return gpu_clean_cube if torch.cuda.is_available() else clean_cube


def orbit_split(times):
    """A unique break longer than twice the median cadence separates the two windows."""
    gaps = np.diff(times)
    if len(gaps) < 2 or not np.isfinite(gaps).all() or np.any(gaps <= 0):
        raise ValueError("invalid orbit gaps")
    if gaps.max() <= 2 * np.median(gaps) or np.count_nonzero(np.isclose(gaps, gaps.max())) != 1:
        raise ValueError("ambiguous orbit gap")
    return int(gaps.argmax()) + 1


def track_key(shifts, delta, variant):
    """A shared integer path participates in each shell with a separate calibration."""
    if variant and variant.endswith(("-shell", "-balanced")):
        return shell_of_distance(delta), shifts.tobytes()
    return shifts.tobytes()


def stage3_background(cube, times, variant):
    """The residual and variance of a selection variant (PREDICTIONS-decorrelated-background.md and
    PREDICTIONS-han-background.md); V4kN is V4 less its top N temporal modes, and V4bN is V4 with an N by N box
    median."""
    variant, *options = check_variant(variant).split("-")
    clean = window_clean()
    if variant == "V4" or variant.startswith(("V4k", "V4b")):

        def temporal(part):
            return clean(
                cube[part],
                times[part],
                t_max_days=3.0,
                min_side_samples=MIN_SIDE_SAMPLES,
                variance_floor=VARIANCE_FLOOR,
            )[0]

        if "closed" in options:
            split = orbit_split(times)
            residual = np.concatenate((temporal(slice(split)), temporal(slice(split, None))))
        else:
            residual = temporal(slice(None))
    else:
        residual, _ = clean(cube, times, min_side_samples=MIN_SIDE_SAMPLES, variance_floor=VARIANCE_FLOOR)
    if variant in ("V4", "V4w"):
        residual = box_median_subtract(column_median_subtract(residual), 7)
    elif variant.startswith("V4b"):
        residual = box_median_subtract(column_median_subtract(residual), (int(variant[3:]) - 1) // 2)
    elif variant == "V1":
        residual = box_median_subtract(residual, 15)
    elif variant.startswith("V4k"):
        residual = temporal_modes_subtract(box_median_subtract(column_median_subtract(residual), 7), int(variant[3:]))
    elif variant.startswith("V2k"):
        residual = temporal_modes_subtract(residual, int(variant[3:]))
    elif variant.startswith("V3k"):
        residual = temporal_modes_subtract(box_median_subtract(residual, 15), int(variant[3:]))
    elif variant != "V0v":
        raise ValueError(f"unknown background variant {variant}")
    return residual, pixel_variance(residual)


def _core_cube(binned, out, i, j):
    import json

    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    _, _, sx0, sx1, sy0, sy1 = core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    times = np.load(Path(binned) / "time.npy")
    return np.array(np.load(Path(out) / "mosaic.npy", mmap_mode="r")[:, sy0:sy1, sx0:sx1], dtype=np.float64), times


def gcleancheck(binned, out, i, j):
    """gpu_clean_cube against clean_cube on one core's cube."""
    cube, times = _core_cube(binned, out, i, j)
    start = time.time()
    gpu = gpu_clean_cube(cube, times, min_side_samples=MIN_SIDE_SAMPLES, variance_floor=VARIANCE_FLOOR)
    middle = time.time()
    cpu = clean_cube(cube, times, min_side_samples=MIN_SIDE_SAMPLES, variance_floor=VARIANCE_FLOOR)
    for name, x, y in (("residual", gpu[0], cpu[0]), ("variance", gpu[1], cpu[1])):
        same = np.array_equal(np.isnan(x), np.isnan(y))
        live = ~np.isnan(y)
        print(name, "NaN masks equal", same, "max |GPU - CPU|", float(np.max(np.abs(x[live] - y[live]))), sep="\t")
    print(f"GPU {middle - start:.1f} s, CPU {time.time() - middle:.1f} s")


def core_geometry(i, j, nx, ny):
    cx0, cy0 = i * CORE, j * CORE
    return (
        cx0,
        cy0,
        max(0, cx0 - MARGIN_COLUMNS),
        min(nx, cx0 + CORE + MARGIN_COLUMNS),
        max(0, cy0 - MARGIN_ROWS),
        min(ny, cy0 + CORE + MARGIN_ROWS),
    )


def injections(c0, r0):
    """Raw detector column and row at t0, amplitude factor and distance of every injected track."""
    out = []
    for j in range(8):
        for i in range(8):
            for m, (ox, oy, factor) in enumerate(INJECT_OFFSETS):
                k = 4 * (8 * j + i) + m
                out.append((i * CORE + ox + c0, j * CORE + oy + r0, factor, INJECT_DISTANCES[k % 4]))
    return out


def flux_injections(c0, r0):
    """Raw detector column and row at t0, flux factor of 2010 WD81 and distance of every flux-calibrated track."""
    out = []
    for j in range(8):
        for i in range(8):
            for m, (ox, oy, factor) in enumerate(FLUX_OFFSETS):
                k = 4 * (8 * j + i) + m
                out.append((i * CORE + ox + c0, j * CORE + oy + r0, factor, FLUX_DISTANCES[k % 4]))
    return out


def grid_injections(c0, r0):
    """Raw detector column and row at t0, flux factor of 2010 WD81 and distance of every flux-grid track."""
    out = []
    for j in range(8):
        for i in range(8):
            for m, (ox, oy, factor) in enumerate(FLUX_OFFSETS):
                out.append((i * CORE + ox + c0, j * CORE + oy + r0, factor, GRID_DISTANCES[(m + 8 * j + i) % 4]))
    return out


def grid7_injections(c0, r0):
    """Raw detector column and row at t0, factor of GRID7_UNIT_FLUX and distance of every grid7 track.

    Core c = 8 j + i takes FLUX_OFFSETS position m at distance GRID7_DISTANCES[(m + c) % 4], as grid_injections, and
    factor GRID7_FACTORS[(m + c // 4) % 4]; each (factor, distance) cell then holds 16 tracks and no factor sits at
    one position.
    """
    out = []
    for j in range(8):
        for i in range(8):
            core = 8 * j + i
            for m, (ox, oy, _) in enumerate(FLUX_OFFSETS):
                out.append(
                    (
                        i * CORE + ox + c0,
                        j * CORE + oy + r0,
                        GRID7_FACTORS[(m + core // 4) % 4],
                        GRID7_DISTANCES[(m + core) % 4],
                    )
                )
    return out


def _unit(ra_deg, dec_deg):
    ra, dec = np.radians(ra_deg), np.radians(dec_deg)
    return np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def search_prefix(detector="stage2", variant=None):
    """search for stage 2; search3 for stage 3 on BACKGROUND3; search3-VARIANT otherwise."""
    if detector != "stage3":
        return "search"
    variant = check_variant(variant or BACKGROUND3)
    return SEARCH3 if variant == BACKGROUND3 else f"{SEARCH3}-{variant}"


def search_folder(out, mode, detector="stage2", variant=None):
    """OUT/PREFIX-MODE of search_prefix."""
    return Path(out) / f"{search_prefix(detector, variant)}-{mode}"


@dataclass
class PreparedCore:
    """What the modes of one preparation share on a core: the per-bin images u, f and w before any shuffle, the bins,
    the distinct trial tracks with their shells, and the geometry that places a peak. search_prepared reads these and
    changes none of them."""

    u: np.ndarray
    f: np.ndarray
    w: np.ndarray
    times: np.ndarray
    split: int
    trials: list[tuple[float, np.ndarray, np.ndarray]]
    shells: list[int]
    pad: int
    window: tuple[int, int, int, int]
    column0: int
    row0: int
    east: np.ndarray
    north: np.ndarray


def preparation_key(mode):
    """forward, flip and every cdP and cdsP read the unmodified cube and bins and differ after the matched filter, so
    they share one preparation; reverse and every revdP share the reversed one; every other mode edits the cube or the
    bins first and prepares alone."""
    if mode in ("forward", "flip") or CD_MODE.match(mode):
        return "forward"
    return "reverse" if REVD_MODE.match(mode) else mode


def cd_unit(mode):
    """(unit, signed) of a mode cdP or cdsP, None for any other mode."""
    cd = CD_MODE.match(mode)
    return (int(cd.group(1)), mode.startswith("cds")) if cd else None


def invert_tracks(wcs, sky):
    """Apply the Astropy inverse distortion stopping test separately to each trajectory.

    Astropy 8 WCS.all_world2pix stops when every point in its input moves by less than
    1e-4 pixel. A slower neighbor can push a converged path over a rounding boundary.
    Keep the last iterate of each finished path and delegate exceptional blocks to Astropy.
    """
    flat = sky.reshape(-1, 2)
    if not wcs.has_distortion:
        return s19.track_pixels(wcs, flat).reshape(sky.shape)
    target = wcs.wcs_world2pix(flat, 0).reshape(sky.shape)
    xy = target.copy()
    active = np.ones(len(sky), dtype=bool)
    previous = np.full(sky.shape[:2], np.inf)
    for _ in range(20):
        step = wcs.pix2foc(xy.reshape(-1, 2), 0).reshape(sky.shape) - target
        norm2 = np.sum(step * step, axis=-1)
        large = norm2 >= 1e-4**2
        if not np.isfinite(norm2).all() or np.any(active[:, None] & large & (norm2 >= previous)):
            break
        np.subtract(xy, step, out=xy, where=active[:, None, None])
        active &= large.any(axis=1)
        if not active.any():
            return xy
        previous = norm2
    return np.stack([s19.track_pixels(wcs, path) for path in sky])


def projected_tracks(wcs, times, tess, t0, tess0, n0, delta, speeds, centre, batch_wcs=False):
    """Preserve velocity order and the final short block before integer-track deduplication."""
    if not batch_wcs:
        for v in speeds:
            pix = s19.track_pixels(wcs, apparent_radec(times, tess, t0, tess0, n0, delta, v))
            yield v, np.rint(pix - centre).astype(int)
        return
    for start in range(0, len(speeds), 64):
        block = speeds[start : start + 64]
        sky = apparent_radec(times, tess, t0, tess0, n0, delta, block)
        pixels = invert_tracks(wcs, sky)
        yield from zip(block, np.rint(pixels - centre).astype(int), strict=True)


def east_velocity(direction, distance, arcsec_per_day):
    """Residual tangential velocity at the injection epoch in au per day."""
    east, _ = s19._tangent(direction)
    return distance * np.deg2rad(arcsec_per_day / 3600.0) * east


def prepare_core(binned, out, mode, i, j, detector="stage2", variant=None, batch_wcs=False, *, grid7_rates=None):
    """The PreparedCore of core i, j for the modes that share preparation_key(mode): the cube with the mode's edits,
    its background, the matched filter, the score images and the distinct trial tracks."""
    import json

    from astropy.io import fits

    if grid7_rates is not None and mode != "grid7":
        raise ValueError("residual rates require grid7")
    check_field(binned)
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    nx, ny = c1 - c0 + 1, r1 - r0 + 1
    cx0, cy0, sx0, sx1, sy0, sy1 = core_geometry(i, j, nx, ny)
    times = np.load(Path(binned) / "time.npy")
    cube = np.array(np.load(Path(out) / "mosaic.npy", mmap_mode="r")[:, sy0:sy1, sx0:sx1], dtype=np.float64)
    frame = frame_wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    centre = np.array([cx0 - sx0 + (CORE - 1) / 2, cy0 - sy0 + (CORE - 1) / 2])
    n0 = _unit(*wcs.all_pix2world(centre[None, :], 0)[0])
    t0 = 0.5 * (times[0] + times[-1])
    s19.reversal_null_guard(Path(out), SECTOR, t0, n0)
    tiles = _tiles(out)
    core_raw = np.array([cx0 + c0 + (CORE - 1) / 2, cy0 + r0 + (CORE - 1) / 2])
    nearest = min(tiles, key=lambda t: np.hypot(t["left"] + 69.5 - core_raw[0], t["bottom"] + 69.5 - core_raw[1]))
    grid = np.load(Path(out) / "grids.npy")[nearest["k"]]
    tess = s19.tess_positions(Path(out), SECTOR, times)
    tess0 = s19.tess_positions(Path(out), SECTOR, np.array([t0]))[0]
    if mode in ("flux", "grid", "grid7"):
        per_flux = 1.0 / float(centre_kernel(grid).sum())
        unit = GRID7_UNIT_FLUX if mode == "grid7" else WD81_FLUX
        place = {"flux": flux_injections, "grid": grid_injections, "grid7": grid7_injections}[mode]
        sites = place(c0, r0)
        if grid7_rates is not None:
            if set(grid7_rates) != {(x, y) for x, y, *_ in sites}:
                raise ValueError("expected one residual rate per grid7 site")
            if not all(np.isfinite(rate) for rate in grid7_rates.values()):
                raise ValueError("nonfinite residual rate")
        for col, row, factor, delta in sites:
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = _unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            velocity = np.zeros(3) if grid7_rates is None else east_velocity(n_inj, delta, grid7_rates[col, row])
            track = s19.track_pixels(wcs, apparent_radec(times, tess, t0, tess0, n_inj, delta, velocity))
            cube = s19.inject(cube, grid, times, [track], factor * unit * per_flux)
    if mode == "inject":
        for col, row, factor, delta in injections(c0, r0):
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = _unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            track = s19.track_pixels(wcs, apparent_radec(times, tess, t0, tess0, n_inj, delta, np.zeros(3)))
            cube = s19.inject(cube, grid, times, [track], factor * s19.WD81_AMPLITUDE)
    if preparation_key(mode) == "reverse":
        times, cube = 2.0 * t0 - times[::-1], cube[::-1].copy()
        tess = s19.tess_positions(Path(out), SECTOR, times)
    split = int(np.argmax(np.diff(times))) + 1
    if detector == "stage3":
        if variant is None and BACKGROUND3 is None:
            raise SystemExit("the stage 3 background is unset until its selection record decides it")
        residual, variance = stage3_background(cube, times, variant or BACKGROUND3)
    else:
        residual, variance = window_clean()(
            cube, times, min_side_samples=MIN_SIDE_SAMPLES, variance_floor=VARIANCE_FLOOR
        )
    f, w = matched_filter(residual, variance, centre_kernel(grid), workers=MATCHED_FILTER_WORKERS)
    if detector == "stage3" and "weighted" in (variant or BACKGROUND3).split("-"):
        u, f, w = weighted_score_images(f, w)
    else:
        u = score_images(f, w)
    span = float(times[-1] - times[0])
    trials, seen = [], set()
    for delta in distance_grid():
        speeds = velocity_grid(n0, delta, span)
        for v, shifts in projected_tracks(wcs, times, tess, t0, tess0, n0, delta, speeds, centre, batch_wcs):
            key = track_key(shifts, delta, variant)
            if key not in seen:
                seen.add(key)
                trials.append((float(delta), v, shifts))
    pad = int(max(np.max(np.abs(s[2])) for s in trials)) + 1
    east, north = s19._tangent(n0)
    return PreparedCore(
        u=u,
        f=f,
        w=w,
        times=times,
        split=split,
        trials=trials,
        shells=[shell_of_distance(delta) for delta, *_ in trials],
        pad=pad,
        window=(cy0 - sy0, cy0 - sy0 + CORE, cx0 - sx0, cx0 - sx0 + CORE),
        column0=cx0 + c0,
        row0=cy0 + r0,
        east=east,
        north=north,
    )


def search_prepared(prep, out, mode, i, j, detector="stage2", variant=None):
    """Score one mode on a PreparedCore and write its core files. A shuffle returns new arrays, so prep serves the next
    mode as it served this one."""
    u, f, w = prep.u, prep.f, prep.w
    unit = cd_unit(mode)
    if unit:
        u, f, w = apply_cd_shuffle(u, f, w, *cd_shuffle(len(prep.times), *unit))
    elif mode == "flip" or REVD_MODE.match(mode):
        u, f, w = apply_order_control(u, f, w, mode)
    support = (w > 0).astype(np.float64)
    gpu = GpuStack(u, f, w, support, prep.split, prep.pad)
    engine = fused_search if ENGINE == "fused" else torch_search
    trials = prep.trials
    shift_list = [shifts for *_, shifts in trials]
    maps = engine(gpu, shift_list, prep.window, huber_kappa(), s19.MIN_COVERAGE * len(prep.times), shell_of=prep.shells)
    options = check_variant(variant or BACKGROUND3).split("-")[1:] if detector == "stage3" else []
    stratified = "shell" in options or "balanced" in options
    if stratified:
        null_mean, null_scale = stratified_null(
            gpu,
            shift_list,
            prep.window,
            huber_kappa(),
            s19.MIN_COVERAGE * len(prep.times),
            prep.shells,
            balanced="balanced" in options,
        )
        maps.update(normalized_winners(maps, null_mean, null_scale))
    elif detector == "stage3":
        null_mean, null_scale = empirical_null(
            gpu,
            shift_list,
            prep.window,
            huber_kappa(),
            s19.MIN_COVERAGE * len(prep.times),
            seed=null_track_seed(),
        )
        maps["snr"] = (maps["robust"] - null_mean) / null_scale
        maps["shell_snr"] = (maps["shell_robust"] - null_mean) / null_scale
    east, north = prep.east, prep.north
    cx0, cy0 = prep.column0, prep.row0
    lines = [
        "core\trank\tstatistic\tvalue\tcolumn\trow\tdelta_au\tv_east_au_day\tv_north_au_day\tother\t"
        "orbit1\torbit2\tshare1\n"
    ]
    statistics = (("robust", "trial_r", "plain_at_r"), ("plain", "trial_p", "robust_at_p"))
    if stratified:
        statistics = (("snr", "trial_snr", "robust_snr"), *statistics)
    elif detector == "stage3":
        statistics = (("snr", "trial_r", "robust"), *statistics)
    for statistic, key, other in statistics:
        values = maps[statistic]
        peaks = local_peaks(values, np.isfinite(values), limit=PEAKS_PER_CORE)
        for rank, (value, x, y) in enumerate(peaks, start=1):
            delta, v, _ = trials[int(maps[key][y, x])]
            if key == "trial_snr":
                o1, o2, s1 = maps["orbit1_snr"][y, x], maps["orbit2_snr"][y, x], maps["share_snr"][y, x]
            elif key == "trial_r":
                o1, o2, s1 = maps["orbit1"][y, x], maps["orbit2"][y, x], maps["share_r"][y, x]
            else:
                o1, o2, s1 = np.nan, np.nan, np.nan
            lines.append(
                f"{i},{j}\t{rank}\t{statistic}\t{value:.4f}\t{x + cx0}\t{y + cy0}\t{delta:.3f}\t"
                f"{float(v @ east):.6e}\t{float(v @ north):.6e}\t{float(maps[other][y, x]):.4f}\t{o1:.4f}\t{o2:.4f}\t"
                f"{s1:.4f}\n"
            )
    folder = search_folder(out, mode, detector, variant)
    folder.mkdir(exist_ok=True)
    if detector == "stage3":
        # The overall rows stay in core-I-J.tsv as written before shells existed; the shell rows follow in
        # shells-core-I-J.tsv with a trailing shell column (1 to 4), written first so a core file implies both.
        shell_lines = [lines[0].rstrip("\n") + "\tshell\n"]
        for shell in range(SHELLS):
            values = maps["shell_snr"][shell]
            peaks = local_peaks(values, np.isfinite(values), limit=PEAKS_PER_CORE)
            for rank, (value, x, y) in enumerate(peaks, start=1):
                delta, v, _ = trials[int(maps["shell_trial"][shell][y, x])]
                shell_lines.append(
                    f"{i},{j}\t{rank}\tsnr\t{value:.4f}\t{x + cx0}\t{y + cy0}\t{delta:.3f}\t"
                    f"{float(v @ east):.6e}\t{float(v @ north):.6e}\t{float(maps['shell_robust'][shell][y, x]):.4f}\t"
                    f"{maps['shell_orbit1'][shell][y, x]:.4f}\t{maps['shell_orbit2'][shell][y, x]:.4f}\t"
                    f"{maps['shell_share'][shell][y, x]:.4f}\t{shell + 1}\n"
                )
        (folder / f"shells-core-{i}-{j}.tsv").write_text("".join(shell_lines))
    calibration = {}
    if stratified:
        calibration = dict(null_mean=null_mean, null_scale=null_scale, snr=maps["snr"], trial_snr=maps["trial_snr"])
    np.savez_compressed(
        folder / f"core-{i}-{j}.npz",
        robust=maps["robust"].astype(np.float32),
        plain=maps["plain"].astype(np.float32),
        **calibration,
    )
    (folder / f"core-{i}-{j}.tsv").write_text("".join(lines))


def release_gpu():
    """Return the cached CUDA blocks of a finished mode, so the next mode of a batch starts from an empty pool as a
    new process would."""
    torch = sys.modules.get("torch")
    if torch is not None and torch.cuda.is_available() and torch.cuda.is_initialized():
        import gc

        gc.collect()
        torch.cuda.empty_cache()


def score_unit(prep, out, members, i, j, detector="stage2", variant=None, report=None):
    """search_prepared of each mode of members on prep, then the GPU pool released as a new process would start; the
    distinct-track count. report(mode, count, seconds) follows each mode."""
    for mode in members:
        start = time.time()
        search_prepared(prep, out, mode, i, j, detector, variant)
        if report:
            report(mode, len(prep.trials), time.time() - start)
        release_gpu()
    return len(prep.trials)


def search_core_modes(binned, out, modes, i, j, detector="stage2", variant=None, report=None):
    """Search core i, j once per mode of modes and write each mode's core files as a single-mode run does.

    Modes that share a preparation_key prepare once, in the order their keys first appear; report(mode, count, seconds)
    follows each preparation (mode None) and each mode with its distinct-track count and wall time. Returns the
    distinct-track count of each mode, in the order of modes."""
    groups = {}
    for mode in modes:
        groups.setdefault(preparation_key(mode), []).append(mode)
    counts = {}
    for members in groups.values():
        start = time.time()
        prep = prepare_core(binned, out, members[0], i, j, detector, variant)
        if report:
            report(None, len(prep.trials), time.time() - start)
        counts.update(dict.fromkeys(members, score_unit(prep, out, members, i, j, detector, variant, report)))
        del prep
    return [counts[mode] for mode in modes]


def search_core(binned, out, mode, i, j, detector="stage2", variant=None):
    """search_core_modes of one mode: its distinct-track count."""
    return search_core_modes(binned, out, [mode], i, j, detector, variant)[0]


def split_modes(spec):
    """The modes of a MODE argument: one mode, or several joined by commas."""
    modes = spec.split(",")
    for mode in modes:
        if mode not in MODES and mode != "flip" and not CD_MODE.match(mode) and not REVD_MODE.match(mode):
            raise SystemExit(
                "MODE is forward, reverse, inject, flux, grid, grid7, cdP, cdsP, flip or revdP, or several joined by "
                "commas"
            )
    if len(set(modes)) != len(modes):
        raise SystemExit(f"MODE {spec} repeats a mode")
    return modes


def _print_progress(i, j, modes, members, shared, mode, count, seconds):
    """The log line of one search_core_modes report: a lone mode prints the line a single-mode run always printed. A
    preparation that serves more than one of members prints its own line. The seconds are each stage's own time, so
    under prefetch a core's preparation overlaps the previous core's scoring and the sum exceeds the wall time."""
    if mode is None:
        shared.append(seconds)
        if len(members) > 1:
            print(f"core {i},{j}\t{count} distinct tracks\t{seconds:.0f} s\tshared preparation", flush=True)
        return
    torch = __import__("torch")
    reserved = torch.cuda.max_memory_reserved() / 2**30 if torch.cuda.is_available() else 0.0
    if len(modes) == 1:
        print(
            f"core {i},{j}\t{count} distinct tracks\t{seconds + sum(shared):.0f} s\t{reserved:.1f} GiB reserved",
            flush=True,
        )
    else:
        print(f"core {i},{j}\t{mode}\t{seconds:.0f} s\t{reserved:.1f} GiB reserved", flush=True)


def preparation_units(out, modes, cores, detector="stage2", variant=None):
    """(i, j, todo, members) in the order a sequential run prepares: for each core, the modes without a core file
    (todo), then each preparation_key's modes (members) once. A core's files are read as its first unit is drawn. A
    repeated core is searched once: the sequential route skips it because its files exist, and the prefetch route draws
    the next unit before the current one writes them."""
    for i, j in dict.fromkeys(tuple(c) for c in cores):
        todo = [m for m in modes if not (search_folder(out, m, detector, variant) / f"core-{i}-{j}.tsv").exists()]
        groups = {}
        for mode in todo:
            groups.setdefault(preparation_key(mode), []).append(mode)
        for members in groups.values():
            yield i, j, todo, members


def search_cores(binned, out, modes, cores, detector="stage2", variant=None, prefetch=False, batch_wcs=False):
    """Each mode of modes on each core, one prepare_core per preparation unit and one search_prepared per mode.

    prefetch=False prepares a unit when its turn comes, as search_core_modes does. prefetch=True prepares the next
    unit on one worker thread while this thread scores the current one: the host stages of a preparation (column
    median, variance, matched filter, score images, track enumeration) overlap the previous core's GPU stage, and its
    two GPU stages (window medians, box median) run on the same card beside that stage's partial-sum pool, so peak
    device memory exceeds the sequential run's. The worker holds one preparation: unit k + 2 starts after unit k + 1 is
    taken. Each unit makes the same two calls on the same arguments in either case, so the files are the sequential
    run's. An exception of a preparation raises when its unit is taken, after the earlier units have written; an
    interrupt waits for the running preparation."""
    shared = {}

    def prepare(unit):
        i, j, _, members = unit
        start = time.time()
        return prepare_core(binned, out, members[0], i, j, detector, variant, batch_wcs), time.time() - start

    units = preparation_units(out, modes, cores, detector, variant)
    # The worker's CUDA work (the window medians and box medians of a preparation) and the scoring thread's kernels
    # share the device's default stream, which PyTorch keeps one per device for every host thread, so they run in
    # issue order. A preparation hands over host arrays only, each read back through a synchronizing copy.
    pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="prepare") if prefetch else None
    try:
        unit = next(units, None)
        future = pool.submit(prepare, unit) if pool and unit else None
        while unit is not None:
            i, j, todo, members = unit
            prep, seconds = future.result() if future else prepare(unit)
            if pool:
                unit = next(units, None)
                future = pool.submit(prepare, unit) if unit else None
            report = functools.partial(_print_progress, i, j, todo, members, shared.setdefault((i, j), []))
            report(None, len(prep.trials), seconds)
            score_unit(prep, out, members, i, j, detector, variant, report)
            del prep
            if not pool:
                unit = next(units, None)
    finally:
        if pool:
            pool.shutdown(wait=True, cancel_futures=True)


def search_cmd(binned, out, mode, cores, detector="stage2", variant=None, prefetch=False, batch_wcs=False):
    """Each mode of MODE (one, or several joined by commas) on each core; a mode whose core file exists is skipped."""
    modes = split_modes(mode)
    units = [unit for unit in map(cd_unit, modes) if unit]
    units += [(int(m.group(1)), False) for m in map(REVD_MODE.match, modes) if m]
    if units:
        bins = len(np.load(Path(binned) / "time.npy"))
        for unit in units:
            cd_shuffle(bins, *unit)
    search_cores(binned, out, modes, cores, detector, variant, prefetch, batch_wcs)


KNOWN = HERE / "blind-s19-ccd" / "known-bodies.tsv"
WD81_SCORE = 13.72
WD81_V = 21.271
FAINT = ("(2000 YD2)", "(1998 WS31)", "(2004 TE282)", "(2004 TX357)")
KA1 = ("84922 (2003 VS2)", "19521 Chaos (1998 WH24)", "(2010 WD81)")
KA2 = ("(2018 RW137)", "143991 (2003 YO179)")


def known_path():
    """The catalogued bodies of the selected CCD: the retained camera 1 CCD 4 table, blind-s19-ccdN/known-bodies.tsv
    for another CCD of camera 1, or blind-s19-camM-ccdN/known-bodies.tsv for another camera;
    sector-45/known-bodies.tsv for sector 45."""
    if SECTOR != 19:
        if (SECTOR, CAMERA, CCD) != (45, 1, 3):
            raise SystemExit(f"no table of catalogued bodies for sector {SECTOR} camera {CAMERA} CCD {CCD}")
        return HERE / "sector-45" / "known-bodies.tsv"
    if CAMERA != 1:
        return HERE / f"blind-s19-cam{CAMERA}-ccd{CCD}" / "known-bodies.tsv"
    return KNOWN if CCD == 4 else HERE / f"blind-s19-ccd{CCD}" / "known-bodies.tsv"


def shell_maxima(rows):
    """Largest value of each shell (index 0 to 3) among the shell rows; -inf for a shell without a row."""
    best = [-np.inf] * SHELLS
    for r in rows:
        shell = int(r["shell"]) - 1
        best[shell] = max(best[shell], float(r["value"]))
    return best


def _peaks(out, mode, prefix="search", pattern="core-*.tsv"):
    """(header, rows) of the 64 core files of OUT/PREFIX-MODE matching pattern; None when pattern is the shell files
    and the folder holds none."""
    rows = []
    folder = Path(out) / f"{prefix}-{mode}"
    paths = sorted(folder.glob(pattern))
    if not paths and pattern != "core-*.tsv":
        return None
    expected = {pattern.replace("*", f"{i}-{j}") for i in range(8) for j in range(8)}
    if {p.name for p in paths} != expected:
        raise SystemExit(f"{folder}: incomplete set of 64 cores ({len(paths)} files)")
    header = None
    for path in paths:
        lines = path.read_text().splitlines()
        if not lines:
            raise ValueError(f"{path}: incomplete core")
        header = header or lines[0]
        if lines[0] != header:
            raise ValueError(f"{path} has another header")
        core = ",".join(path.stem.split("-")[-2:])
        batch = [dict(zip(header.split("\t"), line.split("\t"), strict=True)) for line in lines[1:]]
        if any(r["core"] != core or not np.isfinite(float(r["value"])) for r in batch):
            raise ValueError(f"{path}: invalid core or score")
        if pattern == "shells-core-*.tsv":
            labels = {int(r["shell"]) for r in batch}
            if any(r["statistic"] != "snr" for r in batch) or not labels.issubset(range(1, SHELLS + 1)):
                raise ValueError(f"{path}: invalid shell row")
            if mode == "reverse" and len(labels) != SHELLS:
                raise ValueError(f"{path}: incomplete reversed shells")
        elif not any(r["statistic"] == ("snr" if prefix.startswith(SEARCH3) else "robust") for r in batch):
            raise ValueError(f"{path}: incomplete core scores")
        rows.extend(batch)
    return header, rows


def admit_cmd(binned, out, evidence, detector="stage2", variant=None):
    """Admission, vetting, identification and the scored predictions of PREDICTIONS-blind-s19-ccd.md, or with
    detector stage3 of PREDICTIONS-blind-s19-ccd-stage3.md on the normalized score.

    A stage 3 pass that carries shell rows also yields the shell thresholds R_s, the largest reversed shell maximum, and
    the single R, their largest; a grid7 track counts as recovered under the threshold of the shell that holds its
    distance and, beside it, under R.
    """
    import gzip
    import math

    check_field(binned)
    prefix, statistic = (search_prefix(detector, variant), "snr") if detector == "stage3" else ("search", "robust")
    experimental = detector == "stage3" and variant and "-" in variant
    evidence = Path(evidence) / variant if experimental else Path(evidence)
    peaks, shell_rows, exports = {}, {}, {}
    modes = [m for m in MODES if (Path(out) / f"{prefix}-{m}").is_dir()]
    if "forward" not in modes or "reverse" not in modes:
        raise SystemExit(f"{out}: the forward and reversed {prefix} passes are both required")
    for mode in modes:
        header, rows = _peaks(out, mode, prefix)
        peaks[mode] = [r for r in rows if r["statistic"] == statistic]
        exports[f"peaks-{mode}.tsv.gz"] = header, rows
        if detector == "stage3":
            found = _peaks(out, mode, prefix, "shells-core-*.tsv")
            if found is None:
                if experimental:
                    raise ValueError(f"{prefix}-{mode}: missing shell tables")
                continue
            header, rows = found
            shell_rows[mode] = rows
            exports[f"peaks-shells-{mode}.tsv.gz"] = header, rows
    if shell_rows and set(shell_rows) != set(modes):
        raise ValueError("incomplete shell tables across search modes")
    evidence.mkdir(parents=True, exist_ok=True)
    for filename, (header, rows) in exports.items():
        with gzip.open(evidence / filename, "wt", compresslevel=9) as handle:
            handle.write(header + "\n" + "".join("\t".join(r.values()) + "\n" for r in rows))
    reverse = np.sort([float(r["value"]) for r in peaks["reverse"]])[::-1]
    threshold = float(reverse[0])
    shell_limit = None
    if "reverse" in shell_rows and "forward" in shell_rows:
        shell_limit = shell_maxima(shell_rows["reverse"])
        if abs(max(shell_limit) - threshold) > 5e-5:
            raise SystemExit(f"the largest shell threshold {max(shell_limit):.4f} differs from R {threshold:.4f}")
        (evidence / "thresholds.tsv").write_text(
            "shell\tR_s\n"
            + "".join(f"{s + 1}\t{v:.4f}\n" for s, v in enumerate(shell_limit))
            + f"all\t{threshold:.4f}\n"
        )
    base, scale = float(reverse[49]), float(np.mean(reverse[:50] - reverse[49]))
    table = known_path().read_text().splitlines()
    known = [dict(zip(table[0].split("\t"), line.split("\t"), strict=True)) for line in table[1:]]

    def nearest(row):
        # A field whose census holds no slow body names none and leaves the distance infinite.
        if not known:
            return "-", math.inf
        best = min(
            known,
            key=lambda k: math.hypot(float(k["column"]) - float(row["column"]), float(k["row"]) - float(row["row"])),
        )
        return best["name"], math.hypot(
            float(best["column"]) - float(row["column"]), float(best["row"]) - float(row["row"])
        )

    lines = [
        "core\tcolumn\trow\tscore\tplain\tdelta_au\tv_east_au_day\tv_north_au_day\treversed_above\t"
        "tail_expected\torbit1\torbit2\torbit1_needed\torbit2_needed\tvetted\tnearest_known\t"
        "nearest_px\tidentification\tV_from_WD81_scale\n"
    ]
    for row in sorted(peaks["forward"], key=lambda r: -float(r["value"])):
        value = float(row["value"])
        if value <= threshold:
            break
        share = float(row["share1"])
        # The orbit scores are on the robust scale; a stage 3 row carries its robust score in "other".
        robust_value = float(row["other"]) if detector == "stage3" else value
        need = [max(2.0, 0.5 * robust_value * math.sqrt(s)) for s in (share, 1.0 - share)]
        vetted = float(row["orbit1"]) >= need[0] and float(row["orbit2"]) >= need[1]
        name, distance = nearest(row)
        ident = "unvetted" if not vetted else f"recovery of {name}" if distance <= 2.0 else "new candidate"
        # The magnitude scale is the stage 1 robust score of WD81; the stage 3 statistic is on another scale.
        magnitude = WD81_V - 2.5 * math.log10(value / WD81_SCORE) if detector != "stage3" and value > 0 else math.nan
        lines.append(
            f"{row['core']}\t{row['column']}\t{row['row']}\t{value:.3f}\t{row['other']}\t{row['delta_au']}\t"
            f"{row['v_east_au_day']}\t{row['v_north_au_day']}\t{int(np.sum(reverse > value))}\t"
            f"{50 * math.exp(-(value - base) / scale):.3g}\t{row['orbit1']}\t{row['orbit2']}\t{need[0]:.3f}\t"
            f"{need[1]:.3f}\t{vetted}\t{name}\t{distance:.2f}\t{ident}\t"
            f"{magnitude:.2f}\n"
        )
    (evidence / "admission.tsv").write_text("".join(lines))

    def near_in(rows, column, row):
        found = [r for r in rows if math.hypot(float(r["column"]) - column, float(r["row"]) - row) <= 2.0]
        return max(found, key=lambda r: float(r["value"])) if found else None

    def near(mode, column, row):
        return near_in(peaks[mode], column, row)

    body_lines = [
        "name\tV\tcolumn\trow\tpredicted_score\tpeak_score\tpeak_rank_in_core\tpeak_plain\t"
        "peak_delta_au\tabove_R\tratio_to_predicted\n"
    ]
    verdict = {}
    for body in known:
        if body["on_science_pixels"] != "true":
            continue
        hit = near("forward", float(body["column"]), float(body["row"]))
        score = float(hit["value"]) if hit else float("nan")
        verdict[body["name"]] = (hit, score)
        body_lines.append(
            f"{body['name']}\t{body['V']}\t{body['column']}\t{body['row']}\t{body['predicted_score']}\t"
            f"{score:.3f}\t{hit['rank'] if hit else '-'}\t{hit['other'] if hit else '-'}\t"
            f"{hit['delta_au'] if hit else '-'}\t{bool(hit) and score > threshold}\t"
            f"{score / float(body['predicted_score']):.3f}\n"
        )
    (evidence / "known-bodies-recovered.tsv").write_text("".join(body_lines))

    import json

    record = json.loads((Path(binned) / "bins.json").read_text())
    c0, r0 = record["columns"][0], record["rows"][0]
    inj_lines = ["column\trow\tfactor\tdelta_au\tpeak_score\trecovered\n"]
    tally = {}
    for column, row, factor, delta in injections(c0, r0) if "inject" in peaks else ():
        hit = near("inject", column, row)
        score = float(hit["value"]) if hit else float("nan")
        recovered = bool(hit) and score > threshold
        tally.setdefault(factor, []).append(recovered)
        inj_lines.append(f"{column}\t{row}\t{factor}\t{delta}\t{score:.3f}\t{recovered}\n")
    (evidence / "injections.tsv").write_text("".join(inj_lines))
    flux_tally = {}
    if "flux" in peaks:
        flux_lines = ["column\trow\tfactor_of_WD81_flux\tdelta_au\tpeak_score\trecovered\n"]
        for column, row, factor, delta in flux_injections(c0, r0):
            hit = near("flux", column, row)
            score = float(hit["value"]) if hit else float("nan")
            recovered = bool(hit) and score > threshold
            flux_tally.setdefault(factor, []).append(recovered)
            flux_lines.append(f"{column}\t{row}\t{factor}\t{delta}\t{score:.3f}\t{recovered}\n")
        (evidence / "injections-flux.tsv").write_text("".join(flux_lines))
    grid_tally = {}
    if "grid" in peaks:
        grid_lines = ["column\trow\tfactor_of_WD81_flux\tdelta_au\tpeak_score\trecovered\n"]
        for column, row, factor, delta in grid_injections(c0, r0):
            hit = near("grid", column, row)
            score = float(hit["value"]) if hit else float("nan")
            recovered = bool(hit) and score > threshold
            grid_tally.setdefault((factor, delta), []).append(recovered)
            grid_lines.append(f"{column}\t{row}\t{factor}\t{delta}\t{score:.3f}\t{recovered}\n")
        (evidence / "injections-grid.tsv").write_text("".join(grid_lines))

    grid7_tally = {}
    if "grid7" in peaks:
        grid7_lines = [
            "column\trow\tfactor_of_0.91_e_s\tdelta_au\tshell\tpeak_score_shell\tpeak_score\t"
            "recovered_shell\trecovered_single\n"
        ]
        for column, row, factor, delta in grid7_injections(c0, r0):
            shell = shell_of_distance(delta)
            hit = near("grid7", column, row)
            score = float(hit["value"]) if hit else float("nan")
            single = bool(hit) and score > threshold
            if shell_limit is not None and "grid7" in shell_rows:
                own = [r for r in shell_rows["grid7"] if int(r["shell"]) == shell + 1]
                hit_shell = near_in(own, column, row)
                score_shell = float(hit_shell["value"]) if hit_shell else float("nan")
                by_shell = bool(hit_shell) and score_shell > shell_limit[shell]
            else:
                score_shell, by_shell = float("nan"), None
            grid7_tally.setdefault((factor, delta), []).append((by_shell, single))
            grid7_lines.append(
                f"{column}\t{row}\t{factor}\t{delta}\t{shell + 1}\t{score_shell:.3f}\t{score:.3f}\t"
                f"{by_shell}\t{single}\n"
            )
        (evidence / "injections-grid7.tsv").write_text("".join(grid7_lines))

    candidates = len(lines) - 1
    print(f"R = {threshold:.3f} (largest reversed {statistic} peak); NU-1 (10 <= R <= 16): {10 <= threshold <= 16}")
    print(f"reversed tail: top 50 from {base:.3f}, exponential scale {scale:.3f}")
    print(f"forward robust peaks above R: {candidates}")
    print("KA-1:", {n: (round(verdict[n][1], 2), verdict[n][1] > threshold) for n in KA1 if n in verdict})
    print("KA-2:", {n: verdict[n][0]["rank"] if verdict[n][0] else None for n in KA2 if n in verdict})
    ratios = {b["name"]: verdict[b["name"]][1] / float(b["predicted_score"]) for b in known if b["name"] in verdict}
    print("KA-3 (score / S within 0.5 to 2):", {n: round(r, 3) for n, r in ratios.items() if np.isfinite(r)})
    print("KA-4:", {n: bool(verdict[n][0]) and verdict[n][1] > threshold for n in FAINT if n in verdict})
    for factor in sorted(tally):
        print(f"IN-1 factor {factor}: {sum(tally[factor])} of {len(tally[factor])} recovered")
    for factor in sorted(flux_tally):
        print(
            f"IN-2 factor {factor} of the WD81 flux: {sum(flux_tally[factor])} of {len(flux_tally[factor])} recovered"
        )
    for factor, delta in sorted(grid_tally):
        cell = grid_tally[(factor, delta)]
        print(f"grid factor {factor} at {delta} au: {sum(cell)} of {len(cell)} recovered")
    if shell_limit is not None:
        print(
            "shell thresholds R_s:",
            ", ".join(f"S{s + 1} {v:.3f}" for s, v in enumerate(shell_limit)),
            f"; R {threshold:.3f}",
        )
    for factor, delta in sorted(grid7_tally):
        cell = grid7_tally[(factor, delta)]
        by_shell = "-" if cell[0][0] is None else f"{sum(c[0] for c in cell)}"
        print(
            f"grid7 factor {factor} at {delta} au (shell S{shell_of_distance(delta) + 1}): "
            f"{by_shell} of {len(cell)} by shell threshold, {sum(c[1] for c in cell)} by R"
        )
    if grid7_tally:
        low = [c for (factor, _), cells in grid7_tally.items() if factor <= 2.0 for c in cells]
        shell_count = "-" if low[0][0] is None else f"{sum(c[0] for c in low)}"
        print(
            f"grid7 factors 1, 1.5 and 2: {shell_count} of {len(low)} by shell thresholds, "
            f"{sum(c[1] for c in low)} by R"
        )


def take_option(args, name, flag=False):
    """(value, rest) of the option NAME in args: the word after it, or True for a flag; None when it is absent."""
    if name not in args:
        return None, args
    at = args.index(name)
    if flag:
        return True, args[:at] + args[at + 1 :]
    if at + 1 >= len(args):
        raise SystemExit(f"{name} needs a value")
    return args[at + 1], args[:at] + args[at + 2 :]


def main():
    command, *args = sys.argv[1:] or ["-"]
    sector, args = take_option(args, "--sector")
    gaia, args = take_option(args, "--gaia")
    ccd, args = take_option(args, "--ccd")
    camera, args = take_option(args, "--camera")
    variant, args = take_option(args, "--variant")
    gpu, args = take_option(args, "--gpu", flag=True)
    prefetch, args = take_option(args, "--prefetch", flag=True)
    batch_wcs, args = take_option(args, "--batch-wcs", flag=True)
    if batch_wcs and command not in ("search", "search3"):
        raise SystemExit("--batch-wcs applies to search and search3")
    if prefetch and command not in ("search", "search3"):
        raise SystemExit("--prefetch applies to search and search3")
    if gaia is not None:
        import remote_field_selection

        if command != "cones":
            raise SystemExit("--gaia applies to cones")
        remote_field_selection.set_gaia_service(gaia)
    if sector is not None:
        set_sector(sector)
        if command == "compare" and SECTOR != 19:
            raise SystemExit("compare reads the stage 1 tiles of sector 19")
    if ccd is not None:
        set_ccd(ccd)
    if camera is not None:
        set_camera(camera)
        if command == "compare" and CAMERA != 1:
            raise SystemExit("compare reads the stage 1 tiles of camera 1")
    if variant is not None:
        if command not in ("search3", "admit3"):
            raise SystemExit("--variant applies to search3 and admit3")
        try:
            check_variant(variant)
        except ValueError as error:
            raise SystemExit(str(error)) from None
    if gpu and command != "residual":
        raise SystemExit("--gpu applies to residual")
    if command == "bin" and len(args) == 2:
        bin_cmd(*args)
    elif command == "compare" and len(args) == 2:
        compare(*args)
    elif command == "tiles" and len(args) == 2:
        tiles_cmd(*args)
    elif command == "cones" and len(args) >= 2:
        cones_cmd(args[0], [int(k) for k in args[1:]])
    elif command == "residual" and len(args) >= 3:
        residual_cmd(args[0], args[1], [int(k) for k in args[2:]], gpu=bool(gpu))
    elif command == "gresidual" and len(args) >= 3:
        residual_cmd(args[0], args[1], [int(k) for k in args[2:]], gpu=True)
    elif command == "gcompare" and len(args) >= 3:
        gcompare_cmd(args[0], args[1], [int(k) for k in args[2:]])
    elif command == "mosaic" and len(args) == 2:
        mosaic_cmd(*args)
    elif command == "admit" and len(args) == 3:
        admit_cmd(*args)
    elif command == "admit3" and len(args) == 3:
        admit_cmd(*args, detector="stage3", variant=variant)
    elif command == "gpucheck" and not args:
        gpucheck()
    elif command == "gcleancheck" and len(args) == 4:
        gcleancheck(args[0], args[1], int(args[2]), int(args[3]))
    elif command in ("search", "search3") and len(args) % 2 == 1 and len(args) >= 3:
        pairs = [int(v) for v in args[3:]]
        cores = list(zip(pairs[::2], pairs[1::2], strict=True)) or [(i, j) for j in range(8) for i in range(8)]
        search_cmd(
            args[0],
            args[1],
            args[2],
            cores,
            "stage3" if command == "search3" else "stage2",
            variant,
            bool(prefetch),
            bool(batch_wcs),
        )
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
