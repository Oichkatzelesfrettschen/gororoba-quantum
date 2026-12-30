#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Fit a rotating disk's line-of-sight velocity field and test its signs and position angle under controls.

Convention, stated once: velocity is positive away from the observer; the position
angle is measured from north through east to the receding side; sky offsets come
from the header's WCS through astropy, so a header that mirrors the columns changes
the offsets the fit uses. The model is a tanh rotation curve projected through an
inclination, convolved with a Gaussian beam in flux-weighted form, sampled through a
mask, and fitted with scipy.optimize.least_squares over four starting position angles.

Seeds: disk k takes the uint16 value at index k of the ANU QRNG draw
docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json; the code holds no seed literal.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any

import astropy.units as u
import numpy as np
from astropy.convolution import Gaussian2DKernel, convolve_fft
from astropy.coordinates import SkyCoord
from astropy.wcs import WCS
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402

PIXEL_ARCSEC = 0.5
NPIX = 120
NOISE_RMS_KMS = 5.0
MASK_FRACTION = 0.3
FWHM_TO_SIGMA = 1.0 / (2.0 * math.sqrt(2.0 * math.log(2.0)))
DRAW = Path(__file__).resolve().parents[1] / "anu_qrng" / "draw-2026-12-27T230831Z.json"
N_DISKS = 100
N_STARTS = 4
# Step of each parameter for the slopes. Where the smoothed brightness is near 1e-12, the rounding of the FFT moves the
# model by about 1e-4 km/s, and the default steps of 1e-8 turn that into slopes thousands of times too steep.
STEPS = (1e-3, 1e-5, 1e-5, 1e-3, 1e-4)


@dataclass(frozen=True)
class Disk:
    vsys: float
    pa_rad: float
    inc_rad: float
    vmax: float
    rturn: float
    beam_fwhm: float
    mask: np.ndarray
    noise: np.ndarray


def draw_values(count: int) -> list[int]:
    """Return the first count uint16 values of the retained ANU draw, in index order."""
    record = json.loads(DRAW.read_text(encoding="utf-8"))
    if record.get("type") != "uint16":
        raise ValueError(f"draw {DRAW.name} is not uint16")
    values = [int(v) for v in record["values"]]
    if len(values) < count:
        raise ValueError(f"draw {DRAW.name} holds {len(values)} values, {count} needed")
    return values[:count]


def make_wcs(npix: int = NPIX) -> WCS:
    """Tangent-plane header with east to the left: CDELT1 negative, columns increase to the west."""
    w = WCS(naxis=2)
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    w.wcs.crval = [150.0, 20.0]
    w.wcs.crpix = [npix / 2.0 + 0.5, npix / 2.0 + 0.5]
    w.wcs.cdelt = [-PIXEL_ARCSEC / 3600.0, PIXEL_ARCSEC / 3600.0]
    return w


def sky_offsets(w: WCS, npix: int = NPIX) -> tuple[np.ndarray, np.ndarray]:
    """East and north offsets in arcsec of every pixel from the header's reference sky position."""
    cols, rows = np.meshgrid(np.arange(npix), np.arange(npix))
    center = SkyCoord(w.wcs.crval[0] * u.deg, w.wcs.crval[1] * u.deg)
    coords = w.pixel_to_world(cols, rows)
    d_east, d_north = center.spherical_offsets_to(coords)
    return d_east.to_value(u.arcsec), d_north.to_value(u.arcsec)


def disk_geometry(
    vsys: float, pa: float, inc: float, vmax: float, rturn: float, east: np.ndarray, north: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Line-of-sight velocity and deprojected radius for a tanh disk (position angle in radians)."""
    s = east * math.sin(pa) + north * math.cos(pa)
    t = east * math.cos(pa) - north * math.sin(pa)
    radius = np.hypot(s, t / math.cos(inc))
    radius = np.maximum(radius, 1e-6)
    v = vsys + vmax * np.tanh(radius / rturn) * math.sin(inc) * (s / radius)
    return v, radius


def smeared_velocity(params: np.ndarray, east: np.ndarray, north: np.ndarray, kernel: Gaussian2DKernel) -> np.ndarray:
    """Flux-weighted beam-smeared velocity: smooth(I v) / smooth(I) with I = exp(-R / rturn)."""
    vsys, pa, inc, vmax, rturn = params
    v, radius = disk_geometry(vsys, pa, inc, vmax, rturn, east, north)
    weight = np.exp(-radius / rturn)
    num = convolve_fft(weight * v, kernel, boundary="fill", fill_value=0.0, normalize_kernel=True)
    den = convolve_fft(weight, kernel, boundary="fill", fill_value=0.0, normalize_kernel=True)
    return num / np.maximum(den, 1e-12)


def beam_kernel(beam_fwhm: float) -> Gaussian2DKernel:
    return Gaussian2DKernel(x_stddev=beam_fwhm * FWHM_TO_SIGMA / PIXEL_ARCSEC)


def make_truth(index: int, value: int) -> Disk:
    """Draw one disk's parameters, mask and correlated noise from the QRNG value of its index."""
    rng = np.random.default_rng(value)
    vsys = rng.uniform(-50.0, 50.0)
    pa = rng.uniform(0.0, 2.0 * math.pi)
    inc = math.radians(rng.uniform(30.0, 70.0))
    vmax = rng.uniform(150.0, 250.0)
    rturn = rng.uniform(3.0, 8.0)
    beam_fwhm = rturn * rng.uniform(0.5, 2.0)
    mask = rng.random((NPIX, NPIX)) < MASK_FRACTION
    white = rng.standard_normal((NPIX, NPIX))
    correlated = convolve_fft(white, beam_kernel(beam_fwhm), normalize_kernel=True)
    correlated *= NOISE_RMS_KMS / correlated.std()
    return Disk(vsys, pa, inc, vmax, rturn, beam_fwhm, mask, correlated)


def model_map(disk: Disk, east: np.ndarray, north: np.ndarray) -> np.ndarray:
    params = np.array([disk.vsys, disk.pa_rad, disk.inc_rad, disk.vmax, disk.rturn])
    return smeared_velocity(params, east, north, beam_kernel(disk.beam_fwhm))


def observed_map(disk: Disk, east: np.ndarray, north: np.ndarray) -> np.ndarray:
    return model_map(disk, east, north) + disk.noise


def fit_from(
    data: np.ndarray,
    mask: np.ndarray,
    beam_fwhm: float,
    east: np.ndarray,
    north: np.ndarray,
    sigma: np.ndarray | None,
    inclination: tuple[float, float] | None,
    robust: float | None,
    pa0: float,
) -> Any:
    """Least-squares fit from one starting position angle.

    `inclination` is a value and a width in radians: width zero holds the value, a positive width draws the fit toward
    it as one Gaussian term, and None leaves the inclination free. `robust` is the misfit, in errors, past which a
    pixel counts by its size and no longer by its square; None keeps least squares. The result always lists all five
    parameters.
    """
    if inclination is not None and (inclination[1] < 0.0 or (robust is not None and inclination[1] > 0.0)):
        raise ValueError("the width is zero or positive, and a drawn inclination takes least squares")
    kernel = beam_kernel(beam_fwhm)
    valid = ~mask
    obs = data[valid]
    scale = NOISE_RMS_KMS if sigma is None else sigma[valid]

    def residual(p: np.ndarray) -> np.ndarray:
        model = smeared_velocity(p, east, north, kernel)
        misfit = (model[valid] - obs) / scale
        if inclination is None or inclination[1] == 0.0:
            return misfit
        return np.append(misfit, (p[2] - inclination[0]) / inclination[1])

    def slopes(p: np.ndarray) -> np.ndarray:
        moves = np.diag(STEPS)
        return np.stack([(residual(p + h) - residual(p - h)) / (2 * h.sum()) for h in moves], axis=1)

    lower = [-1000.0, -np.inf, math.radians(5.0), 0.0, 0.5]
    upper = [1000.0, np.inf, math.radians(85.0), 1000.0, 50.0]
    start = np.array([float(np.median(obs)), pa0, math.radians(50.0), 200.0, 5.0])
    scales = np.array([10.0, 0.1, 0.1, 10.0, 1.0])
    # A slice, since an index array would copy the slopes in another memory order and move the last bits of a free fit.
    free: slice | np.ndarray = slice(None)
    if inclination is not None:
        start[2] = inclination[0]
        if inclination[1] == 0.0:
            free = np.array([0, 1, 3, 4])

    def whole(q: np.ndarray) -> np.ndarray:
        p = start.copy()
        p[free] = q
        return p

    fit = least_squares(
        lambda q: residual(whole(q)),
        start[free],
        jac=lambda q: slopes(whole(q))[:, free],
        bounds=(np.array(lower)[free], np.array(upper)[free]),
        x_scale=scales[free],
        xtol=1e-6,
        ftol=1e-6,
        gtol=1e-6,
        max_nfev=200,
        loss="linear" if robust is None else "soft_l1",
        f_scale=1.0 if robust is None else robust,
    )
    at_bound = np.zeros(5, dtype=int)
    at_bound[free] = fit.active_mask
    if inclination is not None:
        jacobian = np.zeros((len(fit.fun), 5))
        jacobian[:, free] = fit.jac
        fit.jac = jacobian
    fit.x, fit.active_mask = whole(fit.x), at_bound
    return fit


def fit_disk(
    data: np.ndarray,
    mask: np.ndarray,
    beam_fwhm: float,
    east: np.ndarray,
    north: np.ndarray,
    sigma: np.ndarray | None = None,
    inclination: tuple[float, float] | None = None,
    robust: float | None = None,
) -> dict[str, Any]:
    """The fit of least cost over the starting position angles."""
    angles = np.radians(np.arange(0.0, 360.0, 360.0 / N_STARTS))
    start_at = partial(fit_from, data, mask, beam_fwhm, east, north, sigma, inclination, robust)
    fits = parallel.ordered_map(start_at, list(angles), min_items=2)
    best = min(fits, key=lambda fit: fit.cost)
    jac = best.jac
    cov = np.linalg.pinv(jac.T @ jac)
    pa_sigma = math.degrees(math.sqrt(max(cov[1, 1], 0.0)))
    pa_deg = math.degrees(best.x[1]) % 360.0
    return {
        "vsys": float(best.x[0]),
        "pa_deg": pa_deg,
        "inc_deg": math.degrees(best.x[2]),
        "vmax": float(best.x[3]),
        "rturn": float(best.x[4]),
        "pa_sigma_deg": pa_sigma,
        "cost": float(best.cost),
        "converged": bool(best.success),
        "at_bound": bool(np.any(best.active_mask != 0)),
    }


def wrap_deg(delta: float) -> float:
    return (delta + 180.0) % 360.0 - 180.0


def run_disk(item: tuple[int, int]) -> dict[str, Any]:
    index, value = item
    east, north = sky_offsets(make_wcs())
    disk = make_truth(index, value)
    truth_pa = math.degrees(disk.pa_rad) % 360.0
    data = observed_map(disk, east, north)
    controls = {
        "unmutated": (data, disk.mask, truth_pa),
        "velocity_flipped": (2.0 * disk.vsys - data, disk.mask, truth_pa + 180.0),
        "columns_mirrored": (data[:, ::-1], disk.mask[:, ::-1], -truth_pa),
        "both_mirrored": ((2.0 * disk.vsys - data)[:, ::-1], disk.mask[:, ::-1], 180.0 - truth_pa),
    }
    out: dict[str, Any] = {
        "index": index,
        "value": value,
        "truth_pa_deg": truth_pa,
        "truth_inc_deg": math.degrees(disk.inc_rad),
        "truth_rturn": disk.rturn,
        "beam_fwhm": disk.beam_fwhm,
    }
    for name, (dmap, dmask, expected) in controls.items():
        fit = fit_disk(dmap, dmask, disk.beam_fwhm, east, north)
        out[name] = {
            **fit,
            "expected_pa_deg": expected % 360.0,
            "pa_error_deg": abs(wrap_deg(fit["pa_deg"] - expected)),
        }
    base = out["unmutated"]
    base["receding_ok"] = abs(wrap_deg(base["pa_deg"] - truth_pa)) < 90.0
    base["abs_pa_error_deg"] = abs(wrap_deg(base["pa_deg"] - truth_pa))
    base["z"] = wrap_deg(base["pa_deg"] - truth_pa) / max(base["pa_sigma_deg"], 1e-9)
    out["both_mirrored"]["unchanged_pa_within_5"] = abs(wrap_deg(out["both_mirrored"]["pa_deg"] - truth_pa)) < 5.0
    return out


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    base = [r["unmutated"] for r in records]
    receding = sum(1 for b in base if b["receding_ok"])
    median_err = float(np.median([b["abs_pa_error_deg"] for b in base]))
    z = np.abs([b["z"] for b in base])
    coverage = int(np.sum(z < 1.0))
    mutations = {}
    for name in ("velocity_flipped", "columns_mirrored", "both_mirrored"):
        mutations[name] = {"matches_expected_within_5deg": int(sum(r[name]["pa_error_deg"] < 5.0 for r in records))}
    mutations["both_mirrored"]["unchanged_within_5deg_brief_wording"] = int(
        sum(r["both_mirrored"]["unchanged_pa_within_5"] for r in records)
    )
    return {
        "n": len(records),
        "A_receding_side_correct": receding,
        "A_median_abs_pa_error_deg": median_err,
        "B_mutations": mutations,
        "C_coverage_one_sigma": coverage,
        "C_sigma_inflation_for_68pct": float(np.percentile(z, 68.0)),
        "mean_inclination_deg": float(np.mean([r["truth_inc_deg"] for r in records])),
    }


REAL_BEAM_FWHM = 2.5
MAPS_ROOT = Path(os.environ.get("MANGA_MAPS_ROOT", "."))  # the held MaNGA directory, read only
HA_CHANNEL = 23  # zero-based index of Ha-6564 in EMLINE_GVEL (header key C24)


def read_maps(path: Path) -> dict[str, np.ndarray]:
    """Stellar and H-alpha velocity fields, masks and on-sky offsets of one DAP SPX MAPS file (read-only)."""
    from astropy.io import fits

    with fits.open(path, memmap=False) as hdul:
        sky = hdul["SPX_SKYCOO"].data.astype(float)
        east, north = sky[0], sky[1]  # FITS stores the coordinate axis first: (2, 74, 74)
        out: dict[str, np.ndarray] = {"east": east, "north": north}
        for label, name, channel in (("stellar", "STELLAR_VEL", None), ("gas", "EMLINE_GVEL", HA_CHANNEL)):
            vel = hdul[name].data.astype(float)
            ivar = hdul[name + "_IVAR"].data.astype(float)
            flag = hdul[name + "_MASK"].data
            if channel is not None:
                vel, ivar, flag = vel[channel], ivar[channel], flag[channel]  # line axis first: (35, 74, 74)
            bad = (flag != 0) | (ivar <= 0) | ~np.isfinite(vel)
            out[label + "_v"] = np.where(bad, 0.0, vel)
            out[label + "_mask"] = bad
            out[label + "_sigma"] = np.where(bad, 1.0, 1.0 / np.sqrt(np.where(ivar > 0, ivar, 1.0)))
    return out


def real_galaxy(entry: dict[str, Any]) -> dict[str, Any]:
    maps = read_maps(MAPS_ROOT / entry["file"])
    res: dict[str, Any] = {"plateifu": entry["plateifu"], "inc_from_ba_deg": entry["inc_deg"]}
    for label in ("stellar", "gas"):
        fit = fit_disk(
            maps[label + "_v"],
            maps[label + "_mask"],
            REAL_BEAM_FWHM,
            maps["east"],
            maps["north"],
            sigma=maps[label + "_sigma"],
        )
        res[label] = fit
    res["pa_diff_deg"] = abs(wrap_deg(res["stellar"]["pa_deg"] - res["gas"]["pa_deg"]))
    res["agree_within_30"] = res["pa_diff_deg"] < 30.0
    return res


def run_real(out: Path) -> dict[str, Any]:
    listing = json.loads((Path(__file__).resolve().parent / "real_galaxies.json").read_text(encoding="utf-8"))
    records = parallel.ordered_map(real_galaxy, listing["galaxies"], min_items=2)
    agree = sum(1 for r in records if r["agree_within_30"])
    summary = {
        "n": len(records),
        "agree_within_30": agree,
        "galaxies_with_an_unconverged_fit": sum(
            not (r["stellar"]["converged"] and r["gas"]["converged"]) for r in records
        ),
        "galaxies_at_a_bound": sum(r["stellar"]["at_bound"] or r["gas"]["at_bound"] for r in records),
        "median_pa_diff_deg": float(np.median([r["pa_diff_deg"] for r in records])),
    }
    out.write_text(
        json.dumps({"summary": summary, "galaxies": records}, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--n", type=int, default=N_DISKS, help="number of synthetic disks")
    parser.add_argument("--out", type=Path, help="write the JSON record here")
    parser.add_argument("--real", action="store_true", help="fit the MaNGA galaxies of real_galaxies.json")
    args = parser.parse_args(argv)
    if args.real:
        print(json.dumps(run_real(args.out), indent=1, sort_keys=True))
        return 0
    records = parallel.ordered_map(run_disk, list(enumerate(draw_values(args.n))), min_items=2)
    summary = summarize(records)
    text = json.dumps({"summary": summary, "disks": records}, indent=1, sort_keys=True)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
