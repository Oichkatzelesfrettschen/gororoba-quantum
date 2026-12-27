#!/usr/bin/env python3
"""Null and power of the two order-free carryover screens of the measurement-sequence successor.

Claim: pass rates of the reader screen and of the persistence screen of
docs/design/measurement-sequence-screen-successor.md, at the planted boundary (null) and on a healthy
qubit (power), under independent shots. It covers the two screens alone, never the departure
pipeline. Rules: docs/evidence/q147-read-gap/prediction.md. Seed: value 501 of
docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json.

    python scripts/msq_screen_null.py (--out | --check) docs/evidence/measurement_sequence/screen-null.json
    python scripts/msq_screen_null.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import beta, norm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

SEED = 58729
REPLICATES = 20000
WIDTH = 32
MARGIN = 0.25 * 0.0188
SHOTS = 5600
E10, E01 = 0.005, 0.0073
BASELINE = 0.006
PREDECESSOR = (0.47, 0.31, 0.18)
Z = float(norm.ppf(1 - 0.05 / WIDTH))
HEALTHY_D, HEALTHY_PERSISTENCE, CARRIER = 0.0006, 0.022, 0.1
RESET_FAILURE = 0.02
PERSISTENCE_CIRCUITS = 6


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def upper_bound(successes: np.ndarray, trials: np.ndarray, level: float) -> np.ndarray:
    """One-sided Clopper-Pearson upper bound."""
    return np.where(successes >= trials, 1.0, beta.ppf(1 - level, successes + 1, np.maximum(trials - successes, 1)))


def reader_pass(rng: np.random.Generator, readers: int, amplitude: float, d: float) -> int:
    """Replicates in which A (|D_hat| + z se) stays below the margin."""
    numerator = np.zeros(REPLICATES)
    weight = np.zeros(REPLICATES)
    for m in PREDECESSOR:
        shots = SHOTS * readers // len(PREDECESSOR)
        gain = (m - E01) * (1 - m - E10) / (m * (1 - m))
        n1 = rng.binomial(shots, m, REPLICATES)
        n0 = shots - n1
        k1 = rng.binomial(n1, BASELINE + d * gain)
        k0 = rng.binomial(n0, BASELINE, REPLICATES)
        pooled = (k1 + k0) / shots
        w = gain**2 / (pooled * (1 - pooled) * (1 / n1 + 1 / n0))
        numerator += w * (k1 / n1 - k0 / n0) / gain
        weight += w
    estimate = numerator / weight
    return int((amplitude * (np.abs(estimate) + Z / np.sqrt(weight)) < MARGIN).sum())


def persistence_pass(rng: np.random.Generator, persistence: float) -> int:
    """Replicates in which the persistence upper bound lies below the carrier value."""
    failures = rng.binomial(SHOTS * PERSISTENCE_CIRCUITS, RESET_FAILURE, REPLICATES)
    held = rng.binomial(failures, persistence)
    return int((upper_bound(held, failures, 0.05 / WIDTH) < CARRIER).sum())


def row(name: str, passed: int, null: bool) -> dict[str, Any]:
    out: dict[str, Any] = {"cell": name, "replicates": REPLICATES, "passed": passed}
    if null:
        out["pass_rate_upper_95"] = float(upper_bound(np.array(passed), np.array(REPLICATES), 0.05))
    return out


def evaluate(task: tuple[int, int, float, bool]) -> dict[str, Any]:
    """One cell (stream, readers, amplitude or persistence, null); zero readers marks a persistence cell."""
    stream, readers, value, null = task
    rng = np.random.default_rng([SEED, stream])
    tail = "null" if null else "healthy"
    if not readers:
        return row(f"persistence_{tail}", persistence_pass(rng, value), null)
    d = MARGIN / value if null else HEALTHY_D
    return row(f"reader_{readers}_A{value}_{tail}", reader_pass(rng, readers, value, d), null)


def build_result() -> dict[str, Any]:
    shapes = [(readers, a, null) for readers in (12, 24) for a in (1.59, 2.31) for null in (True, False)]
    shapes += [(0, CARRIER, True), (0, HEALTHY_PERSISTENCE, False)]
    cells = ordered_map(evaluate, [(stream, *shape) for stream, shape in enumerate(shapes)], min_items=1)
    return {
        "schema": "msq-screen-null-v1",
        "seed": "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#501",
        "shots": SHOTS,
        "width": WIDTH,
        "margin": MARGIN,
        "cells": cells,
    }


def self_test() -> None:
    rng = np.random.default_rng([SEED, 99])
    require(reader_pass(rng, 24, 1.59, 0.02) == 0, "a single-reset residue must fail the reader screen")
    require(persistence_pass(rng, 0.5) == 0, "a carrier of persistence 0.5 must fail")
    require(persistence_pass(rng, 0.0) == REPLICATES, "a qubit without persistence must pass")
    bound = float(upper_bound(np.array(0), np.array(100), 0.05))
    require(abs(bound - (1 - 0.05**0.01)) < 1e-12, "zero-success Clopper-Pearson bound")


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
