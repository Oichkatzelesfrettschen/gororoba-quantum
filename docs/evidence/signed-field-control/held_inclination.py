#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Fit the 40 MaNGA disks with the inclination of the axis ratio held, or drawn toward it.

  held_inclination.py --out FILE     needs MANGA_MAPS_ROOT, the held MaNGA directory

The free fits are those of real_record.json. Arms: `held` fixes the inclination at acos(b/a); `thick` fixes it at the
value of a disk of intrinsic axis ratio 0.2; `drawn` adds one Gaussian term of 10 degrees about acos(b/a), with each
velocity error widened by the noise area of the beam, since the pixels are not independent. `tilted` holds the
inclination of the first 40 synthetic disks 10 degrees off the truth. `robust` and `robust-held` add 10 km/s to each
error in quadrature and count a pixel past 2 errors by its size, not its square; `floor-held` and `loss-held` take
one of the two alone. No random number is drawn here.
Predictions: PREDICTION-held-inclination.md.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import signed_field as sf

import parallel

HERE = Path(__file__).resolve().parent
ARMS = ("held", "thick", "drawn", "robust", "robust-held", "floor-held", "loss-held")
FLOORED, DAMPED = ("robust", "robust-held", "floor-held"), ("robust", "robust-held", "loss-held")
FLOOR_KMS, KNEE = 10.0, 2.0
# Share of a parameter's range that counts as the bound. The solver's own flag takes its xtol, 1e-6 times the bound's
# size or 1, and its fits stop short of a wall by up to 1e-5 of the range.
AT_WALL = 1e-5
WALLS = (1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3)
INTRINSIC_RATIO = 0.2
WIDTH_DEG = 10.0
TILT_DEG = 10.0
N_TILTED = 40
NAMES = ("vsys", "pa", "inc", "vmax", "rturn")
LOWER, UPPER = (-1000.0, -math.inf, 5.0, 0.0, 0.5), (1000.0, math.inf, 85.0, 1000.0, 50.0)


def thick_inclination(ratio: float) -> float:
    """Inclination in degrees of an oblate disk of axis ratio INTRINSIC_RATIO seen with the axis ratio `ratio`."""
    return math.degrees(math.acos(math.sqrt((ratio**2 - INTRINSIC_RATIO**2) / (1.0 - INTRINSIC_RATIO**2))))


def noise_area(east: np.ndarray, north: np.ndarray) -> float:
    """Factor on each error for noise that is smooth over the beam: the root of its area in pixels."""
    pixel = float(np.median(np.hypot(np.diff(east, axis=1), np.diff(north, axis=1))))
    return math.sqrt(4.0 * math.pi) * sf.REAL_BEAM_FWHM * sf.FWHM_TO_SIGMA / pixel


def bounds_met(fit: dict[str, Any], held: bool, wall: float = AT_WALL) -> list[str]:
    values = (fit["vsys"], 0.0, fit["inc_deg"], fit["vmax"], fit["rturn"])
    return [
        name
        for name, value, low, high in zip(NAMES, values, LOWER, UPPER, strict=True)
        if name != "pa" and not (held and name == "inc") and min(value - low, high - value) < wall * (high - low)
    ]


def fit_galaxy(item: tuple[str, dict[str, Any]]) -> dict[str, Any]:
    arm, entry = item
    maps = sf.read_maps(sf.MAPS_ROOT / entry["file"])
    degrees = thick_inclination(entry["ba"]) if arm == "thick" else entry["inc_deg"]
    width = math.radians(WIDTH_DEG) if arm == "drawn" else 0.0
    widen = noise_area(maps["east"], maps["north"]) if arm == "drawn" else 1.0
    out: dict[str, Any] = {"plateifu": entry["plateifu"], "inc_given_deg": degrees}
    for label in ("stellar", "gas"):
        errors = maps[label + "_sigma"] * widen
        fit = sf.fit_disk(
            maps[label + "_v"],
            maps[label + "_mask"],
            sf.REAL_BEAM_FWHM,
            maps["east"],
            maps["north"],
            sigma=np.hypot(errors, FLOOR_KMS) if arm in FLOORED else errors,
            inclination=None if arm == "robust" else (math.radians(degrees), width),
            robust=KNEE if arm in DAMPED else None,
        )
        out[label] = {**fit, "bounds": bounds_met(fit, held=arm not in ("drawn", "robust"))}
    out["pa_diff_deg"] = abs(sf.wrap_deg(out["stellar"]["pa_deg"] - out["gas"]["pa_deg"]))
    return out


def fit_tilted(item: tuple[int, int]) -> dict[str, Any]:
    index, value = item
    east, north = sf.sky_offsets(sf.make_wcs())
    disk = sf.make_truth(index, value)
    given = disk.inc_rad + math.radians(TILT_DEG)
    data = sf.observed_map(disk, east, north)
    fit = sf.fit_disk(data, disk.mask, disk.beam_fwhm, east, north, inclination=(given, 0.0))
    return {"index": index, "pa_error_deg": abs(sf.wrap_deg(fit["pa_deg"] - math.degrees(disk.pa_rad)))}


def strangers(rows: list[dict[str, Any]]) -> float:
    """Share within 30 degrees when the stars of each galaxy meet the gas of every other one."""
    stars = np.array([row["stellar"]["pa_deg"] for row in rows])
    gas = np.array([row["gas"]["pa_deg"] for row in rows])
    apart = np.abs((stars[:, None] - gas[None, :] + 180.0) % 360.0 - 180.0)
    return float(np.mean(apart[~np.eye(len(rows), dtype=bool)] < 30.0))


def summarize(rows: list[dict[str, Any]], bounded: set[str]) -> dict[str, Any]:
    def agree(chosen: list[dict[str, Any]]) -> int:
        return sum(row["pa_diff_deg"] < 30.0 for row in chosen)

    first = [row for row in rows if row["plateifu"] in bounded]
    rest = [row for row in rows if row["plateifu"] not in bounded]
    return {
        "galaxies": len(rows),
        "agree_within_30": agree(rows),
        "of_the_free_fits_at_a_bound": [agree(first), len(first)],
        "of_the_others": [agree(rest), len(rest)],
        "median_pa_diff_deg": float(np.median([row["pa_diff_deg"] for row in rows])),
        "galaxies_the_solver_flags_at_a_bound": sum(
            row["stellar"]["at_bound"] or row["gas"]["at_bound"] for row in rows
        ),
        "galaxies_at_a_bound": sum(bool(row["stellar"]["bounds"] or row["gas"]["bounds"]) for row in rows),
        "galaxies_with_an_unconverged_fit": sum(
            not (row["stellar"]["converged"] and row["gas"]["converged"]) for row in rows
        ),
        "strangers_within_30": strangers(rows),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--replay", action="store_true", help="read the fits back from --out and count again")
    args = parser.parse_args()
    out = args.out
    listing = json.loads((HERE / "real_galaxies.json").read_text(encoding="utf-8"))["galaxies"]
    free = json.loads((HERE / "real_record.json").read_text(encoding="utf-8"))["galaxies"]
    if [row["plateifu"] for row in free] != [entry["plateifu"] for entry in listing]:
        raise ValueError("real_record.json and real_galaxies.json list different galaxies")
    bounded = {row["plateifu"] for row in free if row["stellar"]["at_bound"] or row["gas"]["at_bound"]}
    for row in free:
        for label in ("stellar", "gas"):
            row[label]["bounds"] = bounds_met(row[label], held=False)
    if args.replay:
        kept = json.loads(out.read_text(encoding="utf-8"))
        arms, tilted = {arm: kept["arms"][arm] for arm in ARMS}, kept["tilted"]
    else:
        items = [(arm, entry) for arm in ARMS for entry in listing]
        fits = parallel.ordered_map(fit_galaxy, items, min_items=2)
        arms = {arm: fits[k * len(listing) : (k + 1) * len(listing)] for k, arm in enumerate(ARMS)}
        tilted = parallel.ordered_map(fit_tilted, list(enumerate(sf.draw_values(N_TILTED))), min_items=2)
    summary: dict[str, Any] = {"free": summarize(free, bounded)}
    for arm, rows in arms.items():
        summary[arm] = summarize(rows, bounded)
        ratio = [
            row[label]["cost"] / old[label]["cost"]
            for row, old in zip(rows, free, strict=True)
            for label in ("stellar", "gas")
        ]
        if arm in ("held", "thick"):  # the other costs count other errors or terms
            summary[arm]["median_cost_over_free"] = float(np.median(ratio))
            summary[arm]["fits_better_than_free"] = sum(r < 1.0 - 1e-6 for r in ratio)
    agreeing = {arm: {r["plateifu"] for r in rows if r["pa_diff_deg"] < 30.0} for arm, rows in arms.items()}
    agreeing["free"] = {r["plateifu"] for r in free if r["pa_diff_deg"] < 30.0}
    summary["held_to_robust_held"] = {
        "kept": len(agreeing["held"] & agreeing["robust-held"]),
        "gained": sorted(agreeing["robust-held"] - agreeing["held"]),
        "lost": sorted(agreeing["held"] - agreeing["robust-held"]),
    }
    summary["held_galaxies_at_a_bound_by_wall"] = {
        f"{wall:g}": sum(
            bool(bounds_met(r["stellar"], True, wall) or bounds_met(r["gas"], True, wall)) for r in arms["held"]
        )
        for wall in WALLS
    }
    near = {r["plateifu"] for r in free if r["stellar"]["bounds"] or r["gas"]["bounds"]}
    summary["held_agree_of_the_free_within_the_wall"] = [len(agreeing["held"] & near), len(near)]
    summary["agree_under_no_fit"] = sorted({r["plateifu"] for r in free} - set().union(*agreeing.values()))
    errors = [row["pa_error_deg"] for row in tilted]
    summary["tilted"] = {"disks": len(errors), "median_pa_error_deg": float(np.median(errors)), "largest": max(errors)}
    record = {"summary": summary, "arms": arms, "tilted": tilted}
    out.write_text(json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
