#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The gas axis of a galaxy from summed spectra on its sides, with no cut on the signal of a spaxel.

  side_spectra.py controls --cubes DIR --out FILE    open galaxies whose map axes are known
  side_spectra.py short --cubes DIR --out FILE       the three whose H-alpha is too shallow for the maps
  side_spectra.py systemic --cubes DIR --out FILE    the axis of 10215-6101 against the systemic velocity allowed
  side_spectra.py channels --cubes DIR --out FILE    noise and excess by channel around H-alpha of the three
  all need MANGA_MAPS_ROOT, the held MaNGA directory

The starlight model of the DAP is taken off every spaxel. The rest is summed with inverse-variance weights in eight
wedges of 45 degrees. One model fits all eight spectra around H-alpha and [N II]: the line center of a wedge at angle a
is v0 + K cos(a - axis), the width is shared, and each wedge has its own line fluxes and continuum. The likelihood over
the axis gives its interval. Prediction: PREDICTION-side-spectra.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import kinematic_axis as ka
import numpy as np
import signed_field as sf

import parallel

HERE = Path(__file__).resolve().parent
SHORT = ("10213-6102", "10215-6101", "10217-1902")
CUBE = "manga-{}-LOGCUBE-SPX-MILESHC-MASTARSSP.fits.gz"
C_KMS = 299792.458
HALPHA, NII, NII_WEAK = 6564.608, 6585.27, 6549.86  # vacuum, Angstrom
OIII, OIII_WEAK = 5008.24, 4960.295
# The first line sets the velocity scale; each group of lines shares one free flux at fixed ratios.
TRACERS = {
    "halpha": (((HALPHA, 1.0),), ((NII, 1.0), (NII_WEAK, 1.0 / 2.96))),
    "oiii": (((OIII, 1.0), (OIII_WEAK, 1.0 / 2.98)),),
}
WEDGES = 8
CENTER_CUT = 1.25  # arcsec, half the beam
WINDOW_KMS = 2600.0
LINE_KMS = 700.0  # the noise is measured farther than this from every line
AXES = np.arange(0.0, 360.0, 5.0)
SPEEDS = np.arange(0.0, 401.0, 10.0)
CENTERS = np.arange(-300.0, 301.0, 20.0)
WIDTHS = (60.0, 90.0, 130.0, 190.0, 270.0)
DETECT = 25.0  # chi-square gained by the rotation, two parameters
WEDGE_DETECT = 9.0  # chi-square gained by the lines of one wedge
SIDE_DEG = 60.0  # emission within this angle of either end of the axis
FIT_MAX = 2.0  # chi-square per channel of a fit that describes the spectra
SKY_WINDOW_KMS = 700.0
SKY_NOISE = 1.15
INTERVAL = 3.84
CONTROLS = 8
ONE_SIDED = "10215-6101"


def wedge_spectra(
    path: Path, east: np.ndarray, north: np.ndarray, z: float, tracer: str = "halpha"
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Rest-frame velocity from the first line, summed line spectra and their errors by wedge."""
    from astropy.io import fits

    with fits.open(path, memmap=False) as hdul:
        wave = hdul["WAVE"].data.astype(float)
        speed = C_KMS * (wave / (1.0 + z) / TRACERS[tracer][0][0][0] - 1.0)
        near = np.abs(speed) <= WINDOW_KMS
        flux, ivar, stars = (hdul[k].data[near].astype(float) for k in ("FLUX", "IVAR", "STELLAR"))
        # STELLAR_MASK flags the channels of the emission lines, left out of the starlight fit; the model holds there.
        # A spaxel without a fit has a model of zero.
    speed = speed[near]
    good = (ivar > 0) & np.isfinite(flux)
    noise = np.divide(1.0, ivar, out=np.zeros_like(ivar), where=good)
    rest = np.where(good, flux - np.where(np.isfinite(stars), stars, 0.0), 0.0)
    radius = np.hypot(east, north)
    covered = good.mean(0) > 0.9
    weight = np.where(covered & (radius >= CENTER_CUT), np.median(ivar, 0), 0.0)
    angle = np.degrees(np.arctan2(east, north)) % 360.0
    wedge = (np.round(angle / (360.0 / WEDGES)).astype(int)) % WEDGES
    spectra, errors = [], []
    first = TRACERS[tracer][0][0][0]
    lines = [line for group in TRACERS[tracer] for line, _ in group]
    quiet = np.min([np.abs(speed - C_KMS * (line / first - 1.0)) for line in lines], 0) > LINE_KMS
    for k in range(WEDGES):
        w = np.where(wedge == k, weight, 0.0) * good
        total = w.sum((1, 2))
        spectrum = (w * rest).sum((1, 2)) / np.maximum(total, 1e-30)
        # The weights hold one value per spaxel, and the noise changes by channel under the sky lines.
        formal = np.sqrt((w**2 * noise).sum((1, 2))) / np.maximum(total, 1e-30)
        trend = np.polynomial.Polynomial.fit(speed[quiet], spectrum[quiet], 1)
        # Neighboring spaxels share light, so the formal error is too small; the line-free channels give the factor.
        factor = 1.4826 * np.median(np.abs(spectrum[quiet] - trend(speed[quiet])) / formal[quiet])
        spectra.append(spectrum)
        errors.append(formal * max(float(factor), 1.0))
    return speed, np.stack(spectra), np.stack(errors)


def loss_table(
    speed: np.ndarray,
    spectra: np.ndarray,
    errors: np.ndarray,
    width: float,
    tracer: str = "halpha",
    centers: np.ndarray = CENTERS,
) -> tuple[np.ndarray, np.ndarray]:
    """Chi-square of every wedge at each trial velocity of its lines, fluxes and continuum solved exactly."""
    from scipy.optimize import nnls

    trials = np.arange(centers[0] - SPEEDS[-1], centers[-1] + SPEEDS[-1] + 1.0, 10.0)
    first = TRACERS[tracer][0][0][0]
    table = np.empty((WEDGES, len(trials)))
    level = [np.ones_like(speed), speed / WINDOW_KMS]
    for j, v in enumerate(trials):
        shapes = [
            sum(
                share
                * np.exp(
                    -0.5 * ((speed - (C_KMS * (line / first - 1.0) + line / first * v)) / (line / first * width)) ** 2
                )
                for line, share in group
            )
            for group in TRACERS[tracer]
        ]
        # Emission alone: the line fluxes are nonnegative and the continuum has either sign.
        design = np.stack([*shapes, *level, *(-c for c in level)], 1)
        for k in range(WEDGES):
            table[k, j] = nnls(design / errors[k][:, None], spectra[k] / errors[k])[1] ** 2
    return trials, table


def rotation(
    speed: np.ndarray, spectra: np.ndarray, errors: np.ndarray, tracer: str = "halpha", centers: np.ndarray = CENTERS
) -> dict[str, Any]:
    """The axis of largest likelihood, its interval and the gain over a line without rotation."""
    angles = np.arange(WEDGES) * 360.0 / WEDGES
    best: dict[str, Any] = {"chi2": np.inf}
    profile = np.full(len(AXES), np.inf)
    still = np.inf
    free = np.full(WEDGES, np.inf)
    for width in WIDTHS:
        trials, table = loss_table(speed, spectra, errors, width, tracer, centers)
        free = np.minimum(free, table.min(1))
        for i, axis in enumerate(AXES):
            lean = np.cos(np.radians(angles - axis))
            place = centers[:, None, None] + SPEEDS[None, :, None] * lean
            index = np.rint((place - trials[0]) / (trials[1] - trials[0])).astype(int)
            chi2 = table[np.arange(WEDGES), index].sum(-1)
            still = min(still, float(chi2[:, 0].min()))
            low = float(chi2.min())
            profile[i] = min(profile[i], low)
            if low < best["chi2"]:
                a, b = np.unravel_index(int(np.argmin(chi2)), chi2.shape)
                best = {"chi2": low, "axis_deg": float(axis), "v0_kms": float(centers[a]), "k_kms": float(SPEEDS[b])}
                best["width_kms"] = width
    bare = []
    for spectrum, error in zip(spectra, errors, strict=True):
        design = np.stack([np.ones_like(speed), speed / WINDOW_KMS], 1) / error[:, None]
        solved, *_ = np.linalg.lstsq(design, spectrum / error, rcond=None)
        bare.append(float(((spectrum / error - design @ solved) ** 2).sum()))
    lines = np.array(bare) - free
    apart = np.array([ka.turn_between(a, best["axis_deg"]) for a in angles])
    shining = lines >= WEDGE_DETECT
    inside = AXES[profile <= best["chi2"] + INTERVAL]
    away = np.array([ka.turn_between(a, best["axis_deg"]) for a in inside])
    return {
        **best,
        "channels": int(speed.size) * WEDGES,
        "rotation_gain": still - best["chi2"],
        "gain_of_free_velocities": best["chi2"] - float(free.sum()),
        "line_gain_by_wedge": [round(float(v), 2) for v in lines],
        "both_sides": bool((shining & (apart <= SIDE_DEG)).any() and (shining & (apart >= 180.0 - SIDE_DEG)).any()),
        "interval_half_deg": max(float(away.max()), float(AXES[1])),
        "profile": [round(float(p - best["chi2"]), 3) for p in profile],
    }


def decide(gas: dict[str, Any], stars: dict[str, Any]) -> dict[str, Any]:
    """T, D or undecided at the 30 degrees of kinematic_axis.py, from the gas interval and the spread of the stars."""
    apart = ka.turn_between(gas["axis_deg"], stars["pa_deg"])
    margin = float(np.hypot(gas["interval_half_deg"], stars["spread_deg"] or 0.0))
    out = {"axis_difference_deg": apart, "margin_deg": margin}
    if gas["chi2"] / gas["channels"] > FIT_MAX:
        return {**out, "verdict": "undecided", "why": "the fit does not describe the spectra"}
    if gas["k_kms"] >= SPEEDS[-1]:
        return {**out, "verdict": "undecided", "why": "the speed of the fit stops at the end of its range"}
    if gas["rotation_gain"] < DETECT:
        return {**out, "verdict": "undecided", "why": "no rotation of the gas is detected"}
    if not gas["both_sides"]:
        return {**out, "verdict": "undecided", "why": "the gas shines on one side of its axis"}
    if stars["short"] or stars["failed"]:
        return {**out, "verdict": "undecided", "why": "the stellar field fails its own checks"}
    if apart - margin >= ka.APART_DEG:
        return {**out, "verdict": "T", "why": "axes apart beyond the interval"}
    if apart + margin < ka.APART_DEG:
        return {**out, "verdict": "D", "why": "axes agree within 30 degrees"}
    return {**out, "verdict": "undecided", "why": "the interval holds 30 degrees"}


def sky_share(path: Path, maps: dict[str, Any], z: float) -> dict[str, float]:
    """How many of the spaxels above the H-alpha cut have their line on a night-sky line, where the noise is raised."""
    from astropy.io import fits

    with fits.open(path, memmap=False) as hdul:
        wave, ivar = hdul["WAVE"].data.astype(float), hdul["IVAR"].data.astype(float)
    speed = C_KMS * (wave / (1.0 + z) / HALPHA - 1.0)
    near = np.abs(speed) <= SKY_WINDOW_KMS
    covered = (ivar > 0).mean(0) > 0.9
    noise = np.median(1.0 / np.sqrt(np.where(ivar[near] > 0, ivar[near], np.nan))[:, covered], 1)
    raised = noise > SKY_NOISE * np.median(noise)
    velocity = maps["gas"]["velocity"][~maps["gas"]["mask"]]
    velocity = velocity[np.abs(velocity) <= SKY_WINDOW_KMS]
    on_sky = raised[np.argmin(np.abs(speed[near][None] - velocity[:, None]), 1)]
    return {"spaxels": len(velocity), "on_sky_lines": float(on_sky.mean()), "channels_raised": float(raised.mean())}


def channel_table(path: Path, east: np.ndarray, north: np.ndarray, z: float) -> list[dict[str, float]]:
    """Noise and excess over starlight around H-alpha in the inner 40 and outer 30 percent of the spaxels by radius."""
    from astropy.io import fits

    with fits.open(path, memmap=False) as hdul:
        wave = hdul["WAVE"].data.astype(float)
        near = np.abs(C_KMS * (wave / (1.0 + z) / HALPHA - 1.0)) <= 1050.0
        flux, ivar, stars = (hdul[k].data[near].astype(float) for k in ("FLUX", "IVAR", "STELLAR"))
        covered = (hdul["IVAR"].data > 0).mean(0) > 0.9
    radius = np.hypot(east, north)
    inner = covered & (radius < np.percentile(radius[covered], 40))
    outer = covered & (radius > np.percentile(radius[covered], 70))
    noise = np.array([np.median(1.0 / np.sqrt(v[covered & (v > 0)])) for v in ivar])
    rows = []
    for k, wavelength in enumerate(wave[near]):
        means = [float((ivar[k][m] * (flux[k] - stars[k])[m]).sum() / ivar[k][m].sum()) for m in (inner, outer)]
        rows.append(
            {
                "wavelength": round(float(wavelength), 2),
                "noise_over_median": round(float(noise[k] / np.median(noise)), 3),
                "inner": round(means[0], 5),
                "outer": round(means[1], 5),
            }
        )
    return rows


def limited(item: tuple[tuple[np.ndarray, np.ndarray, np.ndarray], str, float]) -> dict[str, Any]:
    spectra, tracer, limit = item
    fit = rotation(*spectra, tracer, np.arange(-limit, limit + 1.0, 20.0))
    keys = ("axis_deg", "interval_half_deg", "k_kms", "v0_kms", "rotation_gain")
    return {"tracer": tracer, "limit_kms": limit, **{k: fit[k] for k in keys}}


def systemic(cubes: Path, entry: dict[str, Any]) -> list[dict[str, Any]]:
    """The fitted axis when the systemic velocity of the gas is held to a range about that of the stars."""
    maps = ka.read_fields(entry["plateifu"], entry["file"], True)
    path, z = cubes / CUBE.format(entry["plateifu"]), redshift(entry)
    spectra = {t: wedge_spectra(path, maps["east"], maps["north"], z, t) for t in sorted(TRACERS)}
    tasks = [(found, t, limit) for t, found in spectra.items() for limit in (60.0, 100.0, 300.0, 600.0)]
    return list(parallel.ordered_map(limited, tasks, min_items=2))


def galaxy(item: tuple[dict[str, Any], Path, bool, str]) -> dict[str, Any]:
    entry, cubes, unseal, tracer = item
    name = entry["plateifu"]
    maps = ka.read_fields(name, entry["file"], unseal)
    where = (maps["east"], maps["north"], sf.REAL_BEAM_FWHM)
    fields = {
        k: ka.axis_of_field(maps[k]["velocity"], maps[k]["mask"], maps[k]["sigma"], *where) for k in ("stellar", "gas")
    }
    path, z = cubes / CUBE.format(name), redshift(entry)
    gas = rotation(*wedge_spectra(path, maps["east"], maps["north"], z, tracer), tracer)
    kept = {k: {key: f.get(key) for key in ("pa_deg", "spread_deg", "failed", "short")} for k, f in fields.items()}
    found = {
        "plateifu": name,
        "map_axes": kept,
        "spectra": gas,
        "sky": sky_share(path, maps, z),
        **decide(gas, fields["stellar"]),
    }
    if kept["gas"]["pa_deg"] is not None:
        found["from_map_gas_axis_deg"] = ka.turn_between(gas["axis_deg"], kept["gas"]["pa_deg"])
    return found


def redshift(entry: dict[str, Any]) -> float:
    from astropy.io import fits

    with fits.open(sf.MAPS_ROOT / entry["file"], memmap=False) as hdul:
        return float(hdul[0].header["SCINPVEL"]) / C_KMS


def control_names(listed: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The first CONTROLS open galaxies of the list whose maps give both axes and a D for agreement."""
    record = json.loads((HERE / "line-cut-open.json").read_text())["galaxies"]
    agree = {
        r["plateifu"]
        for r in record
        if r["halpha_cut"]["verdict"] == "D"
        and not r["halpha_cut"]["gas"]["failed"]
        and r["halpha_cut"]["gas"]["pa_deg"] is not None
    }
    return [g for g in listed if g["plateifu"] in agree][:CONTROLS]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("group", choices=("controls", "short", "names", "systemic", "channels"))
    parser.add_argument("--cubes", type=Path)
    parser.add_argument("--tracer", choices=sorted(TRACERS), default="halpha")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    listed = json.loads((HERE / "real_galaxies.json").read_text())["galaxies"]
    chosen = [g for g in listed if g["plateifu"] in SHORT] if args.group == "short" else control_names(listed)
    if args.group == "names":
        print("\n".join(g["plateifu"] for g in chosen))
        return
    if args.group in ("systemic", "channels"):
        three = [g for g in listed if g["plateifu"] in SHORT]
        if args.group == "systemic":
            found: Any = {g["plateifu"]: systemic(args.cubes, g) for g in three if g["plateifu"] == ONE_SIDED}
        else:
            found = {}
            for g in three:
                maps = ka.read_fields(g["plateifu"], g["file"], True)
                path = args.cubes / CUBE.format(g["plateifu"])
                found[g["plateifu"]] = channel_table(path, maps["east"], maps["north"], redshift(g))
        args.out.write_text(json.dumps(found, indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        return
    rows = parallel.ordered_map(
        galaxy, [(g, args.cubes, args.group == "short", args.tracer) for g in chosen], min_items=2
    )
    record = {"group": args.group, "tracer": args.tracer, "galaxies": rows}
    args.out.write_text(json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    for r in rows:
        s = r["spectra"]
        print(
            r["plateifu"],
            r["verdict"],
            r["why"],
            f"gain {s['rotation_gain']:.0f}",
            s["axis_deg"],
            s["interval_half_deg"],
        )
        print("   ", r["map_axes"]["stellar"]["pa_deg"], r["map_axes"]["gas"]["pa_deg"], s["k_kms"], s["width_kms"])


if __name__ == "__main__":
    main()
