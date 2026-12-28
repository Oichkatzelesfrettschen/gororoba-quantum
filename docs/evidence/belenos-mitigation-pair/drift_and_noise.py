"""How often the reading of the Belenos mitigation case is wrong under drift and under noise it does not expect.

Usage: "$PYTHON" docs/evidence/belenos-mitigation-pair/drift_and_noise.py [--check]   (writes or compares its JSON)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import belenos_mitigation_pair as case  # noqa: E402

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

RECORD = Path(__file__).with_suffix(".json")
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#8"
# t_out of modes 20 to 23 in the plans of these days.
T_OUT = {
    "2026-12-22": (106.10, 117.42, 129.87, 117.03),
    "2026-12-27": (94.2, 107.7, 115.1, 104.5),
    "2026-12-28": (102.26, 123.32, 109.36, 98.87),
}
BANDS = {1.0: "divides", 0.0: "does not divide"}
# Share of modes 20 to 23 on the retained meshes. A drift moves shares, which add up to one.
SHARES = (0.48, 0.48, 0.025, 0.015)
DRIFTS = (0.0, 0.2, 0.35, 0.5, 0.65, 0.8, 1.0, 1.2)
PLACES = (0.0, 0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 1.0)
NOISES = ((2, 2, 2), (3, 3, 3), (1, 3, 1), (1, 5, 1), (1, 10, 1))
# Correlation of modes 20 and 21 between settings, -0.86 to -1.0 in the retained default jobs: what one loses the other
# gains. The fit takes the modes as independent.
AGAINST = -0.95
DRAWS = 2000
Array = np.ndarray[Any, np.dtype[Any]]


def arm_scatter(shares: Array, known: Array) -> Array:
    """The larger of the retained scatter and that of the arm, by series and mode (case.arm_scatter)."""
    relative = shares.var(axis=2, ddof=1) / shares.mean(axis=2) ** 2
    return np.maximum(known, np.sqrt(relative.mean(axis=1)))


def fitted(first: Array, second: Array, known: Array, logs: Array) -> tuple[Array, Array]:
    """k and its error by series, from shares of shape (series, mesh, setting, mode) (case.fit_pair)."""
    y = np.log(first.mean(axis=2) / second.mean(axis=2))
    variance = arm_scatter(first, known) ** 2 / first.shape[2] + arm_scatter(second, known) ** 2 / second.shape[2]
    w = 1 / variance
    offset = (w[:, None, :] * y).sum(axis=2) / w.sum(axis=1)[:, None]
    lever = logs - ((w * logs).sum(axis=1) / w.sum(axis=1))[:, None]
    size = 2 * (w * lever**2).sum(axis=1)
    k = -(w[:, None, :] * (y - offset[:, :, None]) * lever[:, None, :]).sum(axis=(1, 2)) / size
    return k, 1 / np.sqrt(size)


def rates(item: tuple[int, str, float, float, float, tuple[int, int, int], float]) -> tuple[float, float]:
    """Share of wrong readings and of readings not made, for one true k, drift, place of the [] job, noise of each job
    and shift of each job as a whole, both in units of the retained scatter."""
    seed, day, truth, drift, place, noise, shift = item
    rng = np.random.default_rng(seed)
    known, logs = case.mode_scatter(), np.log(np.array(T_OUT[day]))
    jobs = []
    for power, moment, factor in zip((truth, 0.0, truth), (0.0, place, 1.0), noise, strict=True):
        served = np.array(SHARES) * np.exp(-(power + drift * (0.5 - moment)) * logs)
        level = np.log(served / served.sum())
        z = rng.standard_normal((DRAWS, 2, 3, len(logs)))
        z[..., 1] = AGAINST * z[..., 0] + math.sqrt(1 - AGAINST**2) * z[..., 1]
        whole = shift * known * rng.standard_normal((DRAWS, 1, 1, len(logs)))
        jobs.append(np.exp(level + factor * known * z + whole))
    k, error = fitted(np.concatenate([jobs[0], jobs[2]], axis=2), jobs[1], known, logs)
    moved, _ = fitted(jobs[0], jobs[2], known, logs)
    found = [case.reading(float(a), float(e), float(d)) for a, e, d in zip(k, error, moved, strict=True)]
    missed = found.count("not read") / DRAWS
    return 1 - missed - found.count(BANDS[truth]) / DRAWS, missed


def record() -> dict[str, Any]:
    quiet = (1, 1, 1)
    rows: list[tuple[str, float, float, float, tuple[int, int, int], float]] = [
        (day, k, drift, place, quiet, 0.0) for day in T_OUT for k in BANDS for drift in DRIFTS for place in PLACES
    ]
    rows += [
        (day, k, drift, 0.0, noise, 0.0) for day in T_OUT for k in BANDS for noise in NOISES for drift in (0.0, 0.35)
    ]
    rows += [(day, k, 0.0, 0.5, quiet, 1.0) for day in T_OUT for k in BANDS]
    seeds = np.random.default_rng(qrng_seeds.resolve(SEED)[0]).integers(0, 2**32, len(rows))
    found = parallel.ordered_map(rates, [(int(s), *row) for s, row in zip(seeds, rows, strict=True)])
    out: dict[str, Any] = {"schema": "belenos-mitigation-drift-and-noise-v1", "draws": DRAWS, "days": {}}
    for day in T_OUT:
        mine = [(row, rate) for row, rate in zip(rows, found, strict=True) if row[0] == day]
        usual = [(row, rate) for row, rate in mine if row[4] == quiet and row[5] == 0]
        shifted = [rate for row, rate in mine if row[5] > 0]
        most, where = max((rate[0], row) for row, rate in usual)
        error = case.error_of_k(np.array([1.0] * case.MODES_FITTED[0] + list(T_OUT[day])))
        out["days"][day] = {
            "standard_error": f"{error:.3f}",
            "most_wrong_under_drift": {"share": f"{most:.4f}", "k_drift_place": list(where[1:4])},
            "not_read_at_drift": {
                str(d): f"{np.mean([rate[1] for row, rate in usual if row[2] == d]):.2f}" for d in DRIFTS
            },
            "wrong_and_not_read_by_noise_of_the_jobs": {
                "-".join(map(str, noise)): [
                    f"{max(rate[part] for row, rate in mine if row[4] == noise):.3f}" for part in (0, 1)
                ]
                for noise in NOISES
            },
            "wrong_and_not_read_with_a_shift_of_each_job": [f"{max(r[part] for r in shifted):.3f}" for part in (0, 1)],
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--check", action="store_true")
    text = json.dumps(record(), indent=1) + "\n"
    if parser.parse_args().check:
        if RECORD.read_text(encoding="utf-8") != text:
            raise SystemExit(f"{RECORD.name} differs")
        return 0
    RECORD.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
