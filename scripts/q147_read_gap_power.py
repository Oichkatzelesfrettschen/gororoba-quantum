#!/usr/bin/env python3
"""Predicted power of the q147 read-gap case (results/live/Q147_READ_GAP_CASE.md).

Claim: probability that each decision rule of docs/evidence/q147-read-gap/prediction.md returns the
planted answer. Part W is two reads in one circuit, simulated as independent shots. Part B is one
circuit per job, simulated as a two-state Markov chain over consecutive shots and read through the
jackknifed lag estimator. Planted values are planning inputs taken from retained records.
Seed: value 500 of docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json; each cell, arm and time
takes its own child of that seed.

    python scripts/q147_read_gap_power.py --out docs/evidence/q147-read-gap/power.json | --check ... | --self-test
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

SEED = 55034
REPLICATES = 400
BLOCKS = 32
SHOTS_W = 16384
SHOTS_B = 32768
TAUS = (0.0, 32.0, 128.0, 384.0)
GAPS = (32.0, 64.0, 128.0, 256.0)
E10, E01 = 0.005, 0.01
K_GRID = np.concatenate([np.linspace(-0.002, 0.02, 1101), np.geomspace(0.0201, 3.0, 400)])

# name: part, T1, lifetime, level, first-time difference or slope, mean read
CELLS: dict[str, dict[str, Any]] = {
    "w_q147_level1": {"part": "W", "t1": 350.0, "t": 350.0, "level": 1, "d": 0.77, "m": 0.069},
    "w_q147_t175": {"part": "W", "t1": 350.0, "t": 175.0, "level": 2, "d": 0.77, "m": 0.069},
    "w_q147_ringdown": {"part": "W", "t1": 350.0, "t": 2.0, "level": 2, "d": 0.77, "m": 0.069},
    "w_q147_flat": {"part": "W", "t1": 350.0, "t": math.inf, "level": 2, "d": 0.77, "m": 0.069},
    "b_q58_level1": {"part": "B", "t1": 250.0, "t": 250.0, "level": 1, "d": 0.69, "m": 0.075},
    "b_q58_half": {"part": "B", "t1": 250.0, "t": 250.0, "level": 1, "d": 0.345, "m": 0.075},
    "b_q62_level1": {"part": "B", "t1": 250.0, "t": 250.0, "level": 1, "d": 0.54, "m": 0.017},
    "b_q147_055": {"part": "B", "t1": 350.0, "t": 350.0, "level": 1, "d": 0.055, "m": 0.024},
    "b_q147_008": {"part": "B", "t1": 350.0, "t": 350.0, "level": 1, "d": 0.008, "m": 0.024},
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def two_read(
    rng: np.random.Generator, cell: dict[str, Any], tau: float, flipped: bool
) -> tuple[np.ndarray, np.ndarray]:
    """(difference, standard error) of P(m2=1) between first reads 1 and 0."""
    sign = -1.0 if flipped and cell["level"] == 1 else 1.0
    difference = sign * cell["d"] * math.exp(-tau / cell["t"])
    base = 0.047 if sign > 0 else 0.047 - difference
    n1 = rng.binomial(SHOTS_W, cell["m"], REPLICATES)
    n0 = SHOTS_W - n1
    p1 = rng.binomial(n1, base + difference) / n1
    p0 = rng.binomial(n0, base) / n0
    return p1 - p0, np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)


def chain(rng: np.random.Generator, cell: dict[str, Any], gap: float, flipped: bool) -> np.ndarray:
    """(replicates, shots) reads of one qubit on consecutive shots of one circuit."""
    c, m = 1.0 - E01 - E10, cell["m"]
    p = (m - E10) / c
    factor = c * c * p * (1 - p) / (m * (1 - m))
    q32 = cell["d"] / factor
    require(0.0 <= q32 <= 1.0, "planted slope exceeds the readout factor")
    q = q32 * math.exp(-(gap - 32.0) / cell["t"])
    fresh = p * (1 - q) / (1 - p * q)
    # The x after the read moves level 1 and leaves a level the x does not address.
    flip = flipped and cell["level"] == 1
    reads = np.empty((SHOTS_B, REPLICATES), dtype=np.uint8)
    state = rng.random(REPLICATES) < p
    for shot in range(SHOTS_B):
        end = ~state if flip else state
        state = (end & (rng.random(REPLICATES) < q)) | (rng.random(REPLICATES) < fresh)
        reads[shot] = rng.random(REPLICATES) < np.where(state, 1 - E01, E10)
    return reads.T


def slope(reads: np.ndarray, gap: float) -> tuple[float, float]:
    """Lag-1 covariance slope, baseline at offsets of at least 2 ms, and its jackknife error."""
    far = max(2, math.ceil(2000.0 / gap))
    x = reads.astype(np.float64)
    starts = (np.arange(BLOCKS) * x.size) // BLOCKS

    def product(offset: int) -> np.ndarray:
        return np.add.reduceat(x * np.roll(x, -offset), starts)

    numerator = product(1) - sum(product(o) for o in (far, far + 1, -far, -far - 1)) / 4.0
    denominator = np.add.reduceat(x, starts) * (1.0 - x.mean())
    total, weight = numerator.sum(), denominator.sum()
    leave = (total - numerator) / (weight - denominator)
    error = math.sqrt((BLOCKS - 1) / BLOCKS * float(((leave - leave.mean()) ** 2).sum()))
    return float(total / weight), error


def lifetime(times: np.ndarray, value: np.ndarray, error: np.ndarray, t1: float) -> str:
    """The lifetime verdict of prediction.md from A exp(-k t) fitted by weighted least squares."""
    w = 1.0 / error**2
    basis = np.exp(-np.outer(K_GRID, times))
    amplitude = (basis * value * w).sum(1) / (basis**2 * w).sum(1)
    best = int(np.argmin(((value - amplitude[:, None] * basis) ** 2 * w).sum(1)))
    k, a = float(K_GRID[best]), float(amplitude[best])
    jac = np.stack([basis[best], -a * times * basis[best]], axis=1)
    information = jac.T @ (jac * w[:, None])
    # A rate the times cannot see has an unbounded error, which the width rule reads as unresolved.
    if np.linalg.cond(information) > 1e14:
        return "unresolved"
    se = math.sqrt(np.linalg.inv(information)[1, 1])
    low_k, high_k = k - 1.96 * se, k + 1.96 * se
    lower = 1.0 / high_k if high_k > 0 else math.inf
    upper = 1.0 / low_k if low_k > 0 else math.inf
    if upper < 0.6 * t1:
        return "shorter"
    if lower > 1.4 * t1:
        return "no_decay"
    if upper >= 0.6 * t1 and lower <= 1.4 * t1 and upper - lower <= t1:
        return "t1_scale"
    return "unresolved"


def evaluate(task: tuple[int, str]) -> dict[str, Any]:
    index, name = task
    cell = CELLS[name]
    times = np.array(TAUS if cell["part"] == "W" else GAPS)
    value = np.empty((2, len(times), REPLICATES))
    error = np.empty_like(value)
    for arm in range(2):
        for j, t in enumerate(times):
            rng = np.random.default_rng([SEED, index, arm, j])
            if arm == 1 and j:
                # Only the shortest time of the x arm enters a rule.
                value[arm, j], error[arm, j] = np.nan, np.nan
            elif cell["part"] == "W":
                value[arm, j], error[arm, j] = two_read(rng, cell, float(t), arm == 1)
            else:
                reads = chain(rng, cell, float(t), arm == 1)
                pairs = [slope(row, float(t)) for row in reads]
                value[arm, j], error[arm, j] = np.array(pairs).T
    present = value[0, 0] / error[0, 0] > 3
    z = value[1, 0] / error[1, 0]
    sign_ok = present & (z < -3 if cell["level"] == 1 else z > 3)
    verdicts = [
        lifetime(times, value[0, :, r], error[0, :, r], cell["t1"]) if present[r] else "none" for r in range(REPLICATES)
    ]
    truth = "t1_scale" if cell["t"] == cell["t1"] else "shorter" if cell["t"] < cell["t1"] else "no_decay"
    return {
        "cell": name,
        "planted": {k: (None if v == math.inf else v) for k, v in cell.items()},
        "presence": float(present.mean()),
        "sign": float(sign_ok.mean()),
        "expected_lifetime_verdict": truth,
        "lifetime": {v: verdicts.count(v) / REPLICATES for v in sorted(set(verdicts))},
        "correct_lifetime": verdicts.count(truth) / REPLICATES,
    }


def build_result() -> dict[str, Any]:
    cells = ordered_map(evaluate, list(enumerate(CELLS)), min_items=1)
    return {
        "schema": "q147-read-gap-power-v1",
        "seed": "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#500",
        "replicates": REPLICATES,
        "shots": {"W": SHOTS_W, "B": SHOTS_B},
        "times_us": {"W": TAUS, "B": GAPS},
        "readout": {"e10": E10, "e01": E01},
        "cells": cells,
    }


def self_test() -> None:
    times = np.array(GAPS)
    exact = 0.5 * np.exp(-times / 250.0)
    require(lifetime(times, exact, np.full(4, 0.003), 250.0) == "t1_scale", "exact T1 decay")
    require(lifetime(times, np.full(4, 0.5), np.full(4, 0.003), 250.0) == "no_decay", "flat profile")
    require(lifetime(times, 0.5 * np.exp(-times / 60.0), np.full(4, 0.003), 250.0) == "shorter", "fast decay")
    rng = np.random.default_rng([SEED, len(CELLS)])
    reads = (rng.random(SHOTS_B) < 0.05).astype(np.uint8)
    value, error = slope(reads, 32.0)
    require(abs(value) < 4 * error, "independent reads must show no slope")
    require(slope(np.repeat(reads[: SHOTS_B // 2], 2), 32.0)[0] > 0.4, "paired reads must show a slope")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    text = json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        require(args.check.read_text(encoding="utf-8") == text, "record differs")
    else:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
