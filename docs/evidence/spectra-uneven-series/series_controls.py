"""Plant signals in ten segments of the SORCE irradiance and compare the overlap with TSIS-1.

    series_controls.py SORCE TSIS --out FILE

PREDICTIONS.md beside this file states the thresholds.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "gororoba_quantum")]
from gororoba_quantum.spectra import series, timing  # noqa: E402

import parallel  # noqa: E402

OVERLAP = 2458129.0
SEGMENTS = 10
DRAWS = 500
SEGMENT_SEED = 11938
REFITS = 20
LEVEL = 99.0
EXPECTED = 60.0
PERIOD = 9.7
SHIFT = 10.0


def grid(days: np.ndarray) -> np.ndarray:
    return np.arange(1 / 100, 1 / 5, 1 / (3 * np.ptp(days)))


def top(scan: timing.Scan, residual: np.ndarray) -> tuple[float, float]:
    statistic = scan(residual[:, None])[0][:, 0]
    k = int(np.nanargmax(statistic))
    return float(statistic[k]), float(scan.grid[k])


def segment(item: tuple[int, series.Series]) -> dict[str, Any]:
    index, data = item
    rng = np.random.default_rng([SEGMENT_SEED, index])
    fitted, noise = series.with_noise(data)
    marginal = timing.Marginal(fitted)
    frequencies, element = grid(data.days), 1 / float(np.ptp(data.days))
    scan = timing.Scan(marginal, frequencies)
    draws = marginal.noise(rng, 2 * DRAWS)
    peaks = np.nanmax(scan(draws)[0], axis=0)
    limit = float(np.percentile(peaks[:DRAWS], LEVEL))
    statistic, at = top(scan, fitted.residual)

    white = timing.Marginal(series.with_noise(data, white_only=True)[0])
    flat = timing.Scan(white, frequencies)
    flat_limit = np.percentile(np.nanmax(flat(white.noise(rng, DRAWS))[0], axis=0), LEVEL)

    refits = []
    for draw in marginal.noise(rng, REFITS).T:
        again, _ = series.with_noise(series.Series(data.days, draw))
        refits.append(top(timing.Scan(timing.Marginal(again), frequencies), again.residual)[0])

    shift, error = marginal.parameters()
    moved = fitted.residual + fitted.design @ (SHIFT * error)
    back, _ = marginal.parameters(moved)

    wave = timing.quadratures(data.days, 1 / PERIOD)
    planted = float(np.sqrt(EXPECTED / (np.trace(marginal.inner(wave, wave)) / 2)))
    phases = rng.uniform(0, 2 * np.pi, 2)
    signal = planted * wave @ [np.cos(phases[0]), np.sin(phases[0])]
    late, _ = series.with_noise(replace(data, values=data.values + signal))
    with_signal = timing.Marginal(late)
    found, where = top(timing.Scan(with_signal, frequencies), late.residual)
    amplitude = float(timing.Scan(with_signal, np.array([1 / PERIOD]))(late.residual[:, None])[1][0, 0])
    slow = planted * timing.quadratures(data.days, element / 4) @ [np.cos(phases[1]), np.sin(phases[1])]
    return {
        "days": [float(data.days[0]), float(data.days[-1])],
        "measurements": len(data.days),
        "noise": dict(zip(("log_white", "log_power", "log_corner", "slope"), map(float, noise), strict=True)),
        "threshold": limit,
        "false_alarm": float((peaks[DRAWS:] > limit).mean()),
        "false_alarms_refitted": int((np.array(refits) > limit).sum()),
        "false_alarm_white_model": float((np.nanmax(flat(draws)[0], axis=0) > flat_limit).mean()),
        "published": {"statistic": statistic, "period_d": 1 / at},
        "own_model": {
            "bias_in_errors": [float(b) for b in (back - shift) / error - SHIFT],
            "statistic": top(scan, moved)[0],
        },
        "other_model": {
            "planted": planted,
            "statistic": found,
            "period_d": 1 / where,
            "amplitude_ratio": amplitude / planted,
            "recovered": bool(found > limit and abs(where - 1 / PERIOD) <= element),
        },
        "lost_signal_statistic": top(scan, fitted.residual + slow)[0],
    }


def agreement(first: series.Series, second: series.Series) -> dict[str, Any]:
    """Both instruments on the days, from midnight to midnight, that both measured."""
    _, i, j = np.intersect1d(np.round(first.days), np.round(second.days), return_indices=True)
    pair = [series.Series(s.days[k], s.values[k]) for s, k in ((first, i), (second, j))]
    out: dict[str, Any] = {"days": len(i)}
    rest = []
    for name, s in zip(("sorce", "tsis"), pair, strict=True):
        design = series.trend(s.days)
        rest.append(s.values - design @ np.linalg.lstsq(design, s.values, rcond=None)[0])
        fitted, _ = series.with_noise(s)
        statistic, at = top(timing.Scan(timing.Marginal(fitted), grid(s.days)), fitted.residual)
        out[name] = {"scatter": float(rest[-1].std()), "statistic": statistic, "period_d": 1 / at}
    out["scatter_of_difference"] = float((rest[0] - rest[1]).std())
    out["resolution_elements_apart"] = abs(1 / out["sorce"]["period_d"] - 1 / out["tsis"]["period_d"]) * float(
        np.ptp(pair[0].days)
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sorce", type=Path)
    parser.add_argument("tsis", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    sorce, tsis = series.load_sorce(a.sorce), series.load_tsis(a.tsis)
    early = sorce.between(sorce.days[0], OVERLAP)
    edges = np.linspace(early.days[0], OVERLAP, SEGMENTS + 1)
    items = [(k, early.between(edges[k], edges[k + 1])) for k in range(SEGMENTS)]
    record = {
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (a.sorce, a.tsis)},
        "agreement": agreement(sorce.between(OVERLAP, np.inf), tsis),
        "segments": parallel.ordered_map(segment, items, min_items=2),
    }
    a.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
