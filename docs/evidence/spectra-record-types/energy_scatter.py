#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The stated line-energy error against the scatter of the energies, at two exposures.

  energy_scatter.py --out FILE | --check FILE

E1 divides the median stated error by the standard deviation of the energies. Errors that differ from draw to draw
have a root mean square above their median, and the variance of the energies follows the mean square, so that ratio
lies below one for right errors. This record measures both ratios on fresh draws, and again at `LONG` times the
exposure, where the errors differ less. It also states the error from the profile of the statistic (a rise of one).
Predictions: predictions-energy-and-file.md. Seeds: values 0 and 1 of the draw named at `SEEDS`.
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
import record_types as rt
from scipy.optimize import brentq, least_squares

from parallel import ordered_map
from spectra import counts

DRAW = "docs/evidence/anu_qrng/draw-2026-12-29T035508Z.json"
SEEDS = (57585, 21714)
TRIALS = {"base": 4000, "long": 2000}
LONG = 4.0
RANGE = (0.90, 1.10)
STRETCH = 8.0  # stated errors searched for the rise of one


def planted(seed: int, trials: int, factor: float) -> list[tuple[np.ndarray, np.ndarray]]:
    """The draws of record_types.planted_counts with every expectation times `factor`, as a longer exposure gives."""
    flat = counts.CountSpectrum(np.zeros(60, dtype=int), rt.EDGES[:-1], rt.EDGES[1:], rt.EXPOSURE, None, None)
    source = counts.model_counts(flat, np.array([rt.ENERGY, rt.FLUX, rt.CONTINUUM, 0.0]), rt.SIGMA, 6.5)
    bump = counts.model_counts(flat, np.array([rt.ENERGY, rt.BACKGROUND_BUMP / rt.EXPOSURE, 0.0, 0.0]), rt.SIGMA, 6.5)
    behind = rt.BACKGROUND_FLAT + bump
    rng = np.random.default_rng([seed, 1])
    on = rng.poisson(factor * (source + behind), (trials, 60))
    off = rng.poisson(factor * behind / rt.SCALE, (trials, 60))
    return list(zip(on, off, strict=True))


def profile_error(record: counts.CountSpectrum, line: counts.CountLine) -> float:
    """Half the width of the energy interval in which the statistic, least over the other three, rises by one."""
    scale = record.background_scale
    if record.background is None or scale is None:
        raise ValueError("the profile here reads the W statistic")
    background = record.background

    def residuals(rest: np.ndarray, energy: float) -> np.ndarray:
        expected = counts.model_counts(record, np.array([energy, *rest]), rt.SIGMA, line.reference)
        model = np.maximum(expected, counts.TINY)
        total = model + scale * counts.profiled_background(record.counts, background, model, scale)
        value = np.maximum(counts.wstat(record.counts, background, model, scale), 0.0)
        return np.asarray(np.sign(record.counts - total) * np.sqrt(value))

    start = np.array([line.flux, line.continuum0, line.continuum1])
    size = np.array([line.flux_error, abs(line.continuum0) + 1e-4, abs(line.continuum0) + 1e-4])

    def rise(step: float) -> float:
        fit = least_squares(residuals, start, args=(line.energy + step * line.energy_error,), x_scale=size)
        return float(2.0 * fit.cost - line.statistic - 1.0)

    sides = []
    for sign in (-1.0, 1.0):
        reach = 1.0
        while rise(sign * reach) < 0:
            reach *= 1.3
            if reach > STRETCH:
                return float("nan")
        sides.append(brentq(lambda step, sign=sign: rise(sign * step), 0.0, reach, xtol=1e-3))
    return float(0.5 * sum(sides) * line.energy_error)


def measure(pair: tuple[np.ndarray, np.ndarray], exposure: float) -> tuple[float, float, float]:
    """Energy, stated error and profile error of one draw, NaN where the fit refuses."""
    record = counts.CountSpectrum(pair[0], rt.EDGES[:-1], rt.EDGES[1:], exposure, pair[1], rt.SCALE)
    line = counts.measure_line(record, guess=rt.ENERGY, sigma=rt.SIGMA)
    if line.refusal:
        return float("nan"), float("nan"), float("nan")
    return line.energy, line.energy_error, profile_error(record, line)


def ratios(energy: np.ndarray, error: np.ndarray) -> dict[str, float]:
    """Both ratios of the stated error to the standard deviation of the energies, and the coverage of the truth."""
    keep = np.isfinite(energy) & np.isfinite(error)
    energy, error = energy[keep], error[keep]
    spread = float(np.std(energy, ddof=1))
    return {
        "used": int(keep.sum()),
        "spread": spread,
        "median_over_spread": float(np.median(error)) / spread,
        "rms_over_spread": float(np.sqrt(np.mean(error**2))) / spread,
        "median_over_rms": float(np.median(error) / np.sqrt(np.mean(error**2))),
        "coverage": float(np.mean(np.abs(energy - rt.ENERGY) <= error)),
        "pull_width": float(np.std((energy - rt.ENERGY) / error, ddof=1)),
    }


def quarters(energy: np.ndarray, error: np.ndarray) -> list[float]:
    """The root-mean-square ratio in each quarter of the draws, from the smallest stated errors to the largest."""
    keep = np.isfinite(energy) & np.isfinite(error)
    energy, error = energy[keep], error[keep]
    parts = np.array_split(np.argsort(error, kind="stable"), 4)
    return [ratios(energy[part], error[part])["rms_over_spread"] for part in parts]


def arm(seed: int, trials: int, factor: float) -> dict[str, Any]:
    work = partial(measure, exposure=rt.EXPOSURE * factor)
    energy, stated, profile = np.array(ordered_map(work, planted(seed, trials, factor), min_items=2)).T
    return {
        "trials": trials,
        "refused": int(np.isnan(energy).sum()),
        "stated": ratios(energy, stated),
        "profile": ratios(energy, profile),
        "quarters_of_stated_error": quarters(energy, stated),
        "planted": {str(f): ratios(energy, f * stated)["rms_over_spread"] for f in rt.FACTORS},
    }


def record_of() -> dict[str, Any]:
    return {
        "draw": DRAW,
        "seeds": list(SEEDS),
        "base": arm(SEEDS[0], TRIALS["base"], 1.0),
        "long": arm(SEEDS[1], TRIALS["long"], LONG),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
    if not all(SEEDS):
        raise SystemExit("the seeds are drawn after the predictions are pushed")
    result = record_of()
    if args.out:
        args.out.write_text(json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        return 0
    if not rt.same(json.loads(args.check.read_text(encoding="utf-8")), result):
        print("the record differs from a fresh run", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
