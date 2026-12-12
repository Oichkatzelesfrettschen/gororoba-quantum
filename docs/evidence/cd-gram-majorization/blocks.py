"""Exploratory comparison of all resolved quartets above four on the first edge input."""

import argparse
import json
from pathlib import Path

import edge
import numpy as np


def quartet_score(pair: np.ndarray) -> float:
    return edge.score(edge.plane(pair))


def compare() -> list[float]:
    seed = np.random.SeedSequence(edge.SEED).spawn(8)[0]
    a = edge.base.unit(np.random.default_rng(seed), edge.DIM)
    values, vectors = edge.eigh(edge.gram(a), subset_by_value=(4 - edge.TOL, np.inf))
    edge.base.require(len(values) >= 4 and len(values) % 2 == 0 and values[0] > 4 + edge.TOL, "edge")
    edge.base.require(
        np.all(np.diff(values)[::2] <= edge.TOL) and np.all(np.diff(values)[1::2] >= edge.TOL), "quartets"
    )
    return edge.base.parallel.ordered_map(quartet_score, np.hsplit(vectors, len(values) // 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    edge.self_test()
    if not args.self_test:
        scores = compare()
        raw = (json.dumps(scores, indent=1, allow_nan=False) + "\n").encode()
        if args.check:
            edge.base.require(args.check.read_bytes() == raw, "block replay")
        else:
            args.out.write_bytes(raw)
