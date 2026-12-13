"""Measure the two shifted complex block counts on reused Gaussian coordinates."""

import argparse
import json
from fractions import Fraction
from math import prod
from pathlib import Path

import numpy as np
import quadrature
from scipy.linalg import svdvals
from walsh import require

base = quadrature.edge.base
M = 2048
DELTA = Fraction(1, 8)


def matrix(x: np.ndarray) -> np.ndarray:
    r, s = np.split(x, 2)
    z = (r + 1j * s) / np.sqrt(len(x))
    z[0] = 0
    return base.left_matrix(base.table_for(len(z)), z)[1:, 1:]


def self_test() -> None:
    x = np.arange(32, dtype=float) - 11
    x[::16] = 0
    dense = base.left_matrix(base.table_for(32), x) / np.sqrt(32)
    keep = np.arange(32) % 16 != 0
    expected = svdvals(dense[np.ix_(keep, keep)])
    block = matrix(x)
    require(np.allclose(expected, np.repeat(svdvals(block), 2), rtol=1e-12, atol=1e-12), "paired blocks")
    require(not np.allclose(expected, np.repeat(svdvals(block.real), 2)), "real mutant")


def counts(index: int) -> list[int]:
    start = 8 * quadrature.DIMS.index(16384)
    child = np.random.SeedSequence(quadrature.SEED).spawn(start + 8)[start + index]
    x = np.random.default_rng(child).standard_normal(2 * M)
    b = matrix(x)
    require(np.array_equal(b, -b.T), "skew")
    s = svdvals(b)
    thresholds = np.array([2 - float(DELTA), 2, 2 + float(DELTA)])
    require(np.isfinite(s).all() and np.min(abs(s[:, None] - thresholds)) > 1e-9, "resolution")
    return [int((s > t).sum()) for t in thresholds]


def measure() -> dict[str, object]:
    error = prod(range(1, 32, 2)) / (M * DELTA**2) ** 16
    require(error < Fraction(1, 10**6), "Wick bound")
    rows = base.parallel.ordered_map(counts, list(range(8)), min_items=1)
    upper, mid, lower = [Fraction(sum(col), 8 * M) for col in zip(*rows, strict=True)]
    return dict(
        m=M,
        delta=str(DELTA),
        error=str(error),
        counts=rows,
        means=list(map(str, [upper, mid, lower])),
        held=lower < Fraction(6, 1000) < upper and upper - lower < Fraction(2, 100),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    self_test()
    raw = (json.dumps(measure(), sort_keys=True, indent=1) + "\n").encode()
    if args.check:
        require(raw == args.check.read_bytes(), "replay")
    else:
        args.out.write_bytes(raw)
