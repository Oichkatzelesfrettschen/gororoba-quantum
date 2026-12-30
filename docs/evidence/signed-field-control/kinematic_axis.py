#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Model-free kinematic axes of stellar and H-alpha velocity fields, and a three-way verdict on a disagreeing pair.

  kinematic_axis.py --out FILE              synthetic calibration and the galaxies outside the sealed five
  kinematic_axis.py --unseal --out FILE     the sealed five alone
  kinematic_axis.py [--unseal] --check FILE recompute and compare with a record
  the galaxy runs need MANGA_MAPS_ROOT, the held MaNGA directory

The axis is the global kinematic position angle of Krajnovic et al. 2006, appendix C (MNRAS 366, 787): for each
trial angle the field is compared with its bi-antisymmetrized copy, symmetric about the major axis and antisymmetric
about the minor axis. No rotation curve, inclination or beam model enters. Angles run from north through east to the
receding side, so a difference of 180 degrees is counter-rotation.

Verdicts: T, gas and stars turn about axes that differ; D, a field has no single ordered rotation, or the two
model-free axes agree although the tanh disk fits do not; undecided, neither is established.
Predictions: PREDICTION-disagreeing-disks.md. Seeds come from the draw of signed_field.py; no literal seed.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import signed_field as sf
from astropy.convolution import convolve_fft

import parallel

HERE = Path(__file__).resolve().parent

# The five galaxies that agree under none of the eight fits of held_record.json. Their maps stay closed without
# --unseal. The run stops if the record names another set.
SEALED = ("10213-6102", "10214-12704", "10215-1902", "10215-6101", "10217-1902")

ANGLE_STEP_DEG = 1.0
# DAP velocity errors understate the scatter of bright spaxels (gas chi-square per pixel runs to thousands in
# real_record.json); 10 km/s is the floor of held_inclination.py.
FLOOR_KMS = 10.0
# A residual past two errors counts by its size and not by its square, as in held_inclination.py.
KNEE = 2.0
# A looked-up mirror point needs valid pixels carrying a quarter of its bilinear weight: one of its four neighbors at
# equal weights. With 30 percent of pixels masked at random, a half leaves under half of the complete mirror sets.
MIN_MIRROR_WEIGHT = 0.25
# Line-of-sight speeds of disk galaxies stay below about 500 km/s after the systemic velocity; a pixel past it is
# not rotation of this galaxy.
EXTREME_KMS = 500.0
# Ha flux over its error. Three is the usual detection threshold; the DAP mask does not apply it.
GAS_SNR = 3.0
# g-band signal to noise of the spaxel. Below three an absorption-line velocity is poorly constrained.
STAR_SNR = 3.0
ANNULI = 3

# Order checks. A field that fails one has no single axis to compare.
MIN_BEAMS = 8.0  # four quadrants of the field need two beams each; fewer leaves the field undecided
MIN_ENTERED = 0.3  # three mirrors each present 7 times in 10 leave a third of the pixels; less is a lopsided field
ODD_SHARE_MIN = 0.75  # noise splits its variance evenly (0.5); rotation is odd; 0.75 is three odd to one even
RESIDUAL_RATIO_MAX = 0.5  # residual scatter at most half the rotation amplitude; noise alone gives about one
AMPLITUDE_MIN_KMS = 20.0  # twice the error floor; below it the odd part is not told apart from the floor
EXTREME_SHARE_MAX = 0.05  # one pixel in twenty is a beam or more of wild data in a field near the coverage limit
TWIST_MAX_DEG = 30.0  # an annulus axis that moves by the disagreement threshold leaves no single axis to compare
# Comparison: the disagreement threshold of signed_field.py, item D of its prediction.
APART_DEG = 30.0

SYNTHETIC_DISKS = 40
# MaNGA hexagon diameters in arcsec (19, 37, 61, 91 and 127 fibers), cycled over the synthetic disks.
IFU_DIAMETERS = (12.0, 17.0, 22.0, 27.0, 32.0)
BEAM_AREA_FACTOR = math.pi / (4.0 * math.log(2.0))  # Gaussian beam area over FWHM squared
# Correlated noise of the MaNGA-like arm: an assumed velocity error three times that of signed_field.py.
MANGA_NOISE_KMS = 15.0
# Stars lag the gas through their random motions; a ratio of 0.7 is assumed for the synthetic pairs.
STAR_SPEED_RATIO = 0.7
PLANTED_TURNS = (40.0, 90.0, 180.0)
FAILURES = ("block", "noise", "warp", "warp_one_sided")
BLOCK_SHARE = 0.15
BLOCK_KMS = 1000.0
NOISE_ONLY_KMS = 100.0
WARP_DEG = 60.0


class SealedError(RuntimeError):
    """A sealed galaxy was asked for without --unseal."""


def check_seal(plateifu: str, file: str, unseal: bool) -> None:
    """Raise before any file of a sealed galaxy is opened, by its identifier or by the file name."""
    if not unseal and any(key == plateifu or f"manga-{key}-" in Path(file).name for key in SEALED):
        raise SealedError(f"{plateifu} is sealed; its maps open with --unseal alone")


def turn_between(first: float, second: float) -> float:
    """Absolute difference of two directed angles in degrees, from 0 to 180."""
    return abs((first - second + 180.0) % 360.0 - 180.0)


def pixel_frame(east: np.ndarray, north: np.ndarray) -> np.ndarray:
    """The affine map from sky offsets to (column, row), fitted to the coordinate arrays."""
    rows, cols = np.indices(east.shape)
    design = np.stack([east.ravel(), north.ravel(), np.ones(east.size)], axis=1)
    solved = np.linalg.lstsq(design, np.stack([cols.ravel(), rows.ravel()], axis=1).astype(float), rcond=None)[0]
    return np.asarray(solved)


def look_up(
    values: np.ndarray, weights: np.ndarray, frame: np.ndarray, east: np.ndarray, north: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Bilinear values at sky points over the valid neighbors, and where they carry enough weight."""
    col, row = (np.stack([east, north, np.ones_like(east)], axis=1) @ frame).T
    ny, nx = values.shape
    col0, row0 = np.floor(col).astype(int), np.floor(row).astype(int)
    fc, fr = col - col0, row - row0
    total = np.zeros_like(east)
    weight = np.zeros_like(east)
    for dr, wr in ((0, 1.0 - fr), (1, fr)):
        for dc, wc in ((0, 1.0 - fc), (1, fc)):
            r, c = row0 + dr, col0 + dc
            inside = (r >= 0) & (r < ny) & (c >= 0) & (c < nx)
            w = np.where(inside, wr * wc, 0.0) * weights[np.clip(r, 0, ny - 1), np.clip(c, 0, nx - 1)]
            total += w * values[np.clip(r, 0, ny - 1), np.clip(c, 0, nx - 1)]
            weight += w
    good = weight >= MIN_MIRROR_WEIGHT
    return total / np.where(good, weight, 1.0), good


def robust_location(sample: np.ndarray, error: np.ndarray) -> float:
    """Center of a sample under the soft-l1 loss, by reweighting from the median."""
    center = float(np.median(sample))
    for _ in range(5):
        z = (sample - center) / (error * KNEE)
        weight = 1.0 / (error**2 * np.sqrt(1.0 + z**2))
        center = float(np.sum(weight * sample) / np.sum(weight))
    return center


def soft_loss(residual: np.ndarray, error: np.ndarray) -> float:
    z = residual / (error * KNEE)
    return float(np.mean(2.0 * KNEE**2 * (np.sqrt(1.0 + z**2) - 1.0)))


def axis_of_field(
    velocity: np.ndarray,
    mask: np.ndarray,
    sigma: np.ndarray,
    east: np.ndarray,
    north: np.ndarray,
    beam_fwhm: float,
) -> dict[str, Any]:
    """The global axis of one field, its spread over annuli and half splits, and its order measures."""
    valid = ~mask
    frame = pixel_frame(east, north)
    pixel_area = 1.0 / abs(float(np.linalg.det(frame[:2])))
    beam_area = BEAM_AREA_FACTOR * beam_fwhm**2
    rows, cols = np.nonzero(valid)
    beams = len(rows) * pixel_area / beam_area
    out: dict[str, Any] = {"pixels": len(rows), "beams": beams}
    if beams < 1.0:
        return {**out, "pa_deg": None, "failed": [], "short": ["beams"]}
    e, n, v = east[rows, cols], north[rows, cols], velocity[rows, cols]
    error = np.hypot(sigma[rows, cols], FLOOR_KMS)
    radius = np.hypot(e, n)
    values = np.where(valid, velocity, 0.0)
    weights = valid.astype(float)

    edges = np.quantile(radius, np.linspace(0.0, 1.0, ANNULI + 1))
    edges[-1] = np.inf
    subsets = {"all": np.ones(len(v), dtype=bool)}
    for k in range(ANNULI):
        subsets[f"annulus_{k}"] = (radius >= edges[k]) & (radius < edges[k + 1])
    middle = float(np.median(radius))
    subsets["inner"], subsets["outer"] = radius < middle, radius >= middle
    subsets["even"], subsets["odd"] = (rows + cols) % 2 == 0, (rows + cols) % 2 == 1

    angles = np.arange(0.0, 180.0, ANGLE_STEP_DEG)
    loss = {name: np.full(len(angles), np.inf) for name in subsets}
    center = {name: np.zeros(len(angles)) for name in subsets}
    sense = {name: np.zeros(len(angles)) for name in subsets}
    entered = np.zeros(len(angles))
    # The mirror through the center does not depend on the trial angle.
    point, point_ok = look_up(values, weights, frame, -e, -n)
    for i, angle in enumerate(angles):
        sin, cos = math.sin(math.radians(angle)), math.cos(math.radians(angle))
        x, y = e * sin + n * cos, e * cos - n * sin
        major, major_ok = look_up(values, weights, frame, x * sin - y * cos, x * cos + y * sin)
        minor, minor_ok = look_up(values, weights, frame, -x * sin + y * cos, -x * cos - y * sin)
        full = major_ok & minor_ok & point_ok
        entered[i] = float(np.mean(full))
        model = (v + major - minor - point) / 4.0
        rest = v - model
        for name, subset in subsets.items():
            use = subset & full
            # A split needs one beam of complete mirror sets.
            if use.sum() * pixel_area < beam_area:
                continue
            center[name][i] = robust_location(rest[use], error[use])
            loss[name][i] = soft_loss(rest[use] - center[name][i], error[use])
            sense[name][i] = float(np.sum(model[use] * x[use] / np.maximum(radius[use], 1e-6)))

    axes: dict[str, float | None] = {}
    for name in subsets:
        if not np.isfinite(loss[name]).any():
            axes[name] = None
            continue
        best = int(np.argmin(loss[name]))
        axes[name] = float(angles[best] + (0.0 if sense[name][best] >= 0.0 else 180.0))
    pa = axes["all"]
    if pa is None:
        return {**out, "pa_deg": None, "failed": [], "short": ["entered"]}
    best = int(np.argmin(loss["all"]))
    systemic = float(center["all"][best])

    # The bi-antisymmetric field at the best angle, for the amplitude and the residual scatter.
    sin, cos = math.sin(math.radians(angles[best])), math.cos(math.radians(angles[best]))
    x, y = e * sin + n * cos, e * cos - n * sin
    major, major_ok = look_up(values, weights, frame, x * sin - y * cos, x * cos + y * sin)
    minor, minor_ok = look_up(values, weights, frame, -x * sin + y * cos, -x * cos - y * sin)
    full = major_ok & minor_ok & point_ok
    model = (v + major - minor - point) / 4.0
    amplitude = float(np.percentile(np.abs(model[full]), 90.0))
    scatter = float(1.4826 * np.median(np.abs(v[full] - model[full] - systemic)))

    own = np.clip(v - systemic, -EXTREME_KMS, EXTREME_KMS)
    other = np.clip(point - systemic, -EXTREME_KMS, EXTREME_KMS)
    odd = float(np.sum((own - other)[point_ok] ** 2))
    even = float(np.sum((own + other)[point_ok] ** 2))
    odd_share = odd / (odd + even) if odd + even > 0.0 else 0.0

    wild = np.abs(v - systemic) > EXTREME_KMS
    place = None
    if wild.any():
        place = {
            "median_radius_arcsec": float(np.median(radius[wild])),
            "centroid_pa_deg": math.degrees(math.atan2(float(e[wild].mean()), float(n[wild].mean()))) % 360.0,
        }
    splits = {name: axes[name] for name in subsets if name != "all"}
    spread = max((turn_between(a, pa) for a in splits.values() if a is not None), default=None)
    rings = [a for name, a in splits.items() if name.startswith("annulus") and a is not None]
    twist = max((turn_between(a, b) for a in rings for b in rings), default=None) if len(rings) > 1 else None
    out.update(
        pa_deg=pa,
        splits_deg=splits,
        spread_deg=spread,
        twist_deg=twist,
        vsys_kms=systemic,
        entered=float(entered[best]),
        odd_share=odd_share,
        amplitude_kms=amplitude,
        scatter_kms=scatter,
        residual_ratio=scatter / max(amplitude, 1e-9),
        extreme_share=float(np.mean(wild)),
        extreme_place=place,
    )
    failed, short = order_checks(out)
    return {**out, "failed": failed, "short": short}


def order_checks(field: dict[str, Any]) -> tuple[list[str], list[str]]:
    """The order checks a field fails, and the reasons its data are too few to say."""
    short = []
    if field["beams"] < MIN_BEAMS:
        short.append("beams")
    if field["entered"] < MIN_ENTERED:
        short.append("entered")
    if field["twist_deg"] is None:
        short.append("annuli")
    failed = []
    if field["odd_share"] < ODD_SHARE_MIN:
        failed.append("odd_share")
    if field["residual_ratio"] > RESIDUAL_RATIO_MAX:
        failed.append("residual_ratio")
    if field["amplitude_kms"] < AMPLITUDE_MIN_KMS:
        failed.append("amplitude")
    if field["extreme_share"] > EXTREME_SHARE_MAX:
        failed.append("extreme_share")
    if field["twist_deg"] is not None and field["twist_deg"] > TWIST_MAX_DEG:
        failed.append("twist")
    return failed, short


def decide(stars: dict[str, Any], gas: dict[str, Any]) -> dict[str, Any]:
    """T, D or undecided from the two fields, with the reading that would decide an undecided case."""
    fields = (("stellar", stars), ("gas", gas))
    difference = None
    margin = None
    if stars["pa_deg"] is not None and gas["pa_deg"] is not None:
        difference = turn_between(stars["pa_deg"], gas["pa_deg"])
        margin = math.hypot(stars["spread_deg"] or 0.0, gas["spread_deg"] or 0.0)
    out: dict[str, Any] = {"axis_difference_deg": difference, "combined_spread_deg": margin}
    short = [f"{name}:{reason}" for name, field in fields for reason in field["short"]]
    failed = [f"{name}:{reason}" for name, field in fields for reason in field["failed"]]
    # A failed check on a field with enough data is a D. On a field with too few data it is not.
    proven = [f"{name}:{reason}" for name, field in fields if not field["short"] for reason in field["failed"]]
    if proven:
        return {**out, "verdict": "D", "why": proven}
    if short or failed or difference is None or margin is None:
        return {
            **out,
            "verdict": "undecided",
            "why": short + failed,
            "would_decide": "a deeper or wider field (more spaxels above the signal cut) for the field named",
        }
    if difference - margin >= APART_DEG:
        return {**out, "verdict": "T", "why": ["axes apart beyond their spread"]}
    if difference + margin < APART_DEG:
        return {**out, "verdict": "D", "why": ["both fields ordered and their axes agree within 30 degrees"]}
    return {
        **out,
        "verdict": "undecided",
        "why": ["difference within its spread of 30 degrees"],
        "would_decide": "a second gas tracer or a higher signal-to-noise cube that narrows the axis spread",
    }


def read_fields(plateifu: str, file: str, unseal: bool) -> dict[str, Any]:
    """Stellar and H-alpha fields of one DAP SPX MAPS file with their signal cuts, read-only and sealed."""
    check_seal(plateifu, file, unseal)
    from astropy.io import fits

    with fits.open(sf.MAPS_ROOT / file, memmap=False) as hdul:
        sky = hdul["SPX_SKYCOO"].data.astype(float)
        out: dict[str, Any] = {"east": sky[0], "north": sky[1]}
        flux = hdul["EMLINE_GFLUX"].data.astype(float)[sf.HA_CHANNEL]
        flux_ivar = hdul["EMLINE_GFLUX_IVAR"].data.astype(float)[sf.HA_CHANNEL]
        flux_mask = hdul["EMLINE_GFLUX_MASK"].data[sf.HA_CHANNEL]
        faint = {
            "stellar": ~(hdul["BIN_SNR"].data.astype(float) >= STAR_SNR),
            "gas": ~(flux * np.sqrt(np.maximum(flux_ivar, 0.0)) >= GAS_SNR) | (flux_mask != 0),
        }
        for label, name, channel in (("stellar", "STELLAR_VEL", None), ("gas", "EMLINE_GVEL", sf.HA_CHANNEL)):
            vel = hdul[name].data.astype(float)
            ivar = hdul[name + "_IVAR"].data.astype(float)
            flag = hdul[name + "_MASK"].data
            if channel is not None:
                vel, ivar, flag = vel[channel], ivar[channel], flag[channel]
            bad = (flag != 0) | (ivar <= 0) | ~np.isfinite(vel)
            out[label] = {
                "velocity": np.where(bad, 0.0, vel),
                "mask_dap": bad,
                "mask": bad | faint[label],
                "sigma": np.where(bad, 1.0, 1.0 / np.sqrt(np.where(ivar > 0, ivar, 1.0))),
            }
        width = hdul["EMLINE_GSIGMA"].data.astype(float)[sf.HA_CHANNEL]
        instrument = hdul["EMLINE_INSTSIGMA"].data.astype(float)[sf.HA_CHANNEL]
        out["gas"]["dispersion"] = np.sqrt(np.maximum(width**2 - instrument**2, 0.0))
        out["stellar"]["dispersion"] = hdul["STELLAR_SIGMA"].data.astype(float)
    return out


def galaxy(item: tuple[dict[str, Any], bool]) -> dict[str, Any]:
    entry, unseal = item
    maps = read_fields(entry["plateifu"], entry["file"], unseal)
    out: dict[str, Any] = {"plateifu": entry["plateifu"]}
    for label in ("stellar", "gas"):
        field = maps[label]
        args = (field["sigma"], maps["east"], maps["north"], sf.REAL_BEAM_FWHM)
        out[label] = axis_of_field(field["velocity"], field["mask"], *args)
        uncut = axis_of_field(field["velocity"], field["mask_dap"], *args)
        out[label]["without_signal_cut"] = {k: uncut.get(k) for k in ("pixels", "pa_deg", "failed", "short")}
        spread = field["dispersion"][~field["mask"]]
        spread = spread[np.isfinite(spread)]
        out[label]["median_dispersion_kms"] = float(np.median(spread)) if spread.size else None
        out[label]["share_dispersion_past_250_kms"] = float(np.mean(spread > 250.0)) if spread.size else None
    out.update(decide(out["stellar"], out["gas"]))
    return out


def warped_map(disk: sf.Disk, east: np.ndarray, north: np.ndarray, outer: float, at_center: float) -> np.ndarray:
    """The smeared disk of signed_field.py with its position angle turning by WARP_DEG from center to radius outer.

    at_center is the angle of the center in units of WARP_DEG from the disk's: -0.5 turns evenly about the disk's
    angle, 0 leaves the center on it and turns the edge by the whole warp.
    """
    radius = np.hypot(east, north)
    pa = disk.pa_rad + math.radians(WARP_DEG) * (np.clip(radius / outer, 0.0, 1.0) + at_center)
    s = east * np.sin(pa) + north * np.cos(pa)
    t = east * np.cos(pa) - north * np.sin(pa)
    plane = np.maximum(np.hypot(s, t / math.cos(disk.inc_rad)), 1e-6)
    v = disk.vsys + disk.vmax * np.tanh(plane / disk.rturn) * math.sin(disk.inc_rad) * (s / plane)
    kernel = sf.beam_kernel(disk.beam_fwhm)
    weight = np.exp(-plane / disk.rturn)
    num = convolve_fft(weight * v, kernel, boundary="fill", fill_value=0.0, normalize_kernel=True)
    den = convolve_fft(weight, kernel, boundary="fill", fill_value=0.0, normalize_kernel=True)
    return np.asarray(num / np.maximum(den, 1e-12))


def smooth_noise(rng: np.random.Generator, beam_fwhm: float, rms: float) -> np.ndarray:
    white = rng.standard_normal((sf.NPIX, sf.NPIX))
    smooth = convolve_fft(white, sf.beam_kernel(beam_fwhm), normalize_kernel=True)
    return np.asarray(smooth * (rms / smooth.std()))


def synthetic(item: tuple[str, int, int]) -> dict[str, Any]:
    """Every planted case of one drawn disk in one arm.

    Arm native is make_truth's footprint, beam and 5 km/s noise. Arm manga cuts the field to a MaNGA hexagon's
    circle and takes a 2.5 arcsec beam with MANGA_NOISE_KMS of noise; the drawn disk and mask stay.
    """
    arm, index, value = item
    east, north = sf.sky_offsets(sf.make_wcs())
    disk = sf.make_truth(index, value)
    streams = [np.random.default_rng(s) for s in np.random.SeedSequence(value).spawn(4)]
    mask, rms, outer = disk.mask, sf.NOISE_RMS_KMS, sf.NPIX * sf.PIXEL_ARCSEC / 2.0
    if arm == "manga":
        outer = IFU_DIAMETERS[index % len(IFU_DIAMETERS)] / 2.0
        mask = disk.mask | (np.hypot(east, north) > outer)
        rms, disk = MANGA_NOISE_KMS, replace(disk, beam_fwhm=sf.REAL_BEAM_FWHM)
    sigma = np.full(east.shape, rms)

    def measure(data: np.ndarray) -> dict[str, Any]:
        return axis_of_field(data, mask, sigma, east, north, disk.beam_fwhm)

    stars_disk = replace(disk, vmax=disk.vmax * STAR_SPEED_RATIO)
    stars = measure(sf.model_map(stars_disk, east, north) + smooth_noise(streams[0], disk.beam_fwhm, rms))
    gas_noise = smooth_noise(streams[1], disk.beam_fwhm, rms)
    gas_clean = sf.model_map(disk, east, north) + gas_noise
    truth = math.degrees(disk.pa_rad) % 360.0

    def judge(data: np.ndarray, planted: float) -> dict[str, Any]:
        gas = measure(data)
        axis_error = None if gas["pa_deg"] is None else turn_between(gas["pa_deg"], truth + planted)
        keep = ("failed", "short", "spread_deg", "twist_deg", "odd_share", "residual_ratio", "extreme_share")
        return {**decide(stars, gas), "gas_axis_error_deg": axis_error, "gas": {k: gas.get(k) for k in keep}}

    cases = {"aligned": judge(gas_clean, 0.0)}
    for turn in PLANTED_TURNS:
        turned = replace(disk, pa_rad=disk.pa_rad + math.radians(turn))
        cases[f"turned_{turn:.0f}"] = judge(sf.model_map(turned, east, north) + gas_noise, turn)
    wild = gas_clean.copy()
    footprint = sf.NPIX**2 if arm == "native" else math.pi * (outer / sf.PIXEL_ARCSEC) ** 2
    side = int(round(math.sqrt(BLOCK_SHARE * footprint)))
    row, col = (streams[2].integers(sf.NPIX // 2 - side, sf.NPIX // 2, size=2)).tolist()
    wild[row : row + side, col : col + side] = streams[2].uniform(-BLOCK_KMS, BLOCK_KMS, (side, side))
    cases["block"] = judge(wild, 0.0)
    cases["noise"] = judge(disk.vsys + smooth_noise(streams[3], disk.beam_fwhm, NOISE_ONLY_KMS), 0.0)
    cases["warp"] = judge(warped_map(disk, east, north, outer, -0.5) + gas_noise, 0.0)
    cases["warp_one_sided"] = judge(warped_map(disk, east, north, outer, 0.0) + gas_noise, 0.0)
    stars_error = None if stars["pa_deg"] is None else turn_between(stars["pa_deg"], truth)
    return {"arm": arm, "index": index, "value": value, "stellar_axis_error_deg": stars_error, "cases": cases}


def upper_bound_95(count: int, total: int) -> float:
    """One-sided 95 percent upper limit of a binomial share (Clopper-Pearson)."""
    from scipy.stats import beta

    return 1.0 if count >= total else float(beta.ppf(0.95, count + 1, total - count))


def rates(rows: list[dict[str, Any]]) -> dict[str, Any]:
    cases = list(rows[0]["cases"])
    out: dict[str, Any] = {}
    for case in cases:
        verdicts = [row["cases"][case]["verdict"] for row in rows]
        errors = [row["cases"][case]["gas_axis_error_deg"] for row in rows]
        known = [x for x in errors if x is not None]
        out[case] = {k: verdicts.count(k) for k in ("T", "D", "undecided")}
        out[case]["gas_fails_a_check"] = sum(bool(row["cases"][case]["gas"]["failed"]) for row in rows)
        reasons = sorted({x for row in rows for x in row["cases"][case]["gas"]["failed"]})
        out[case]["checks_failed"] = {x: sum(x in row["cases"][case]["gas"]["failed"] for row in rows) for x in reasons}
        if case == "aligned" or case.startswith("turned"):
            out[case]["median_gas_axis_error_deg"] = float(np.median(known))
    false_t = out["aligned"]["T"]
    out["aligned"]["false_T_upper_95"] = upper_bound_95(false_t, len(rows))
    out["failures_called_T"] = sum(out[case]["T"] for case in FAILURES)
    return out


def calibrate(listing: list[dict[str, Any]], free: list[dict[str, Any]]) -> dict[str, Any]:
    values = sf.draw_values(SYNTHETIC_DISKS)
    items = [(arm, index, value) for arm in ("native", "manga") for index, value in enumerate(values)]
    disks = parallel.ordered_map(synthetic, items, min_items=2)
    chosen = [(entry, False) for entry in listing if entry["plateifu"] not in SEALED]
    real = parallel.ordered_map(galaxy, chosen, min_items=2)
    agreeing = {row["plateifu"] for row in free if row["agree_within_30"]}
    summary: dict[str, Any] = {arm: rates([d for d in disks if d["arm"] == arm]) for arm in ("native", "manga")}
    for name, keep in (("agreeing", True), ("others", False)):
        rows = [r for r in real if (r["plateifu"] in agreeing) is keep]
        summary[name] = {k: sum(r["verdict"] == k for r in rows) for k in ("T", "D", "undecided")}
        summary[name]["galaxies"] = len(rows)
    summary["agreeing"]["false_T_upper_95"] = upper_bound_95(summary["agreeing"]["T"], summary["agreeing"]["galaxies"])
    return {"summary": summary, "synthetic": disks, "galaxies": real}


def build(unseal: bool) -> dict[str, Any]:
    listing = json.loads((HERE / "real_galaxies.json").read_text(encoding="utf-8"))["galaxies"]
    free = json.loads((HERE / "real_record.json").read_text(encoding="utf-8"))["galaxies"]
    held = json.loads((HERE / "held_record.json").read_text(encoding="utf-8"))["summary"]
    if tuple(held["agree_under_no_fit"]) != SEALED:
        raise ValueError("held_record.json names other galaxies than the sealed list")
    if not unseal:
        return calibrate(listing, free)
    chosen = [(entry, True) for entry in listing if entry["plateifu"] in SEALED]
    if len(chosen) != len(SEALED):
        raise ValueError("real_galaxies.json lacks a sealed galaxy")
    rows = parallel.ordered_map(galaxy, chosen, min_items=2)
    summary = {r["plateifu"]: {"verdict": r["verdict"], "why": r["why"]} for r in rows}
    return {"summary": summary, "galaxies": rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--out", type=Path, help="write the JSON record here")
    target.add_argument("--check", type=Path, help="recompute and compare with this record")
    parser.add_argument("--unseal", action="store_true", help="open the maps of the five sealed galaxies")
    args = parser.parse_args(argv)
    record = build(args.unseal)
    text = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise ValueError(f"{args.check.name} differs from the recomputed record")
    else:
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps(record["summary"], indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
