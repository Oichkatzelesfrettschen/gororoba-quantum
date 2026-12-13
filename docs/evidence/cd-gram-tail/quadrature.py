"""Estimate the strict tail by real skew Lanczos quadrature on independent probes."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import eigh_tridiagonal
from walsh import Left, require

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cd-gram-majorization"))
import edge  # noqa: E402

# ANU draw-2026-11-30T214535Z, index 29.
SEED = 8137
DIMS = (8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576)


def rule(off: np.ndarray, scalar: float) -> tuple[float, float, float]:
    values, vectors = eigh_tridiagonal(np.zeros(len(off) + 1), off)
    weights = vectors[0] ** 2
    gram = values**2 + scalar**2
    require(abs(weights.sum() - 1) < 1e-10 and np.isfinite(gram).all(), "quadrature")
    return float(weights[gram > 4].sum()), float(gram.max()), float(np.min(abs(gram - 4)))


def run(operand: np.ndarray, probe: np.ndarray, steps: int) -> np.ndarray:
    pure = operand.copy()
    pure[0] = 0
    left = Left(pure)
    old = np.zeros_like(probe)
    beta = 0.0
    off = np.empty(steps - 1)
    for k in range(steps - 1):
        v = left.apply(probe) + beta * old
        beta = float(np.linalg.norm(v))
        require(np.isfinite(beta) and beta > 1e-14, "Lanczos breakdown")
        old, probe = probe, v / beta
        off[k] = beta
    return off


def sample(task: tuple[int, int]) -> dict[str, float]:
    dim, index = task
    child = np.random.SeedSequence(SEED).spawn(8 * len(DIMS))[8 * DIMS.index(dim) + index]
    rng = np.random.default_rng(child)
    if dim == 8192:
        old = np.random.default_rng(np.random.SeedSequence(edge.SEED).spawn(8)[index])
        operand = edge.base.unit(old, dim)
    else:
        operand = edge.base.unit(rng, dim)
    probe = edge.base.unit(rng, dim)
    off = run(operand, probe, 512)
    tail, maximum, distance = rule(off, operand[0])
    half = rule(off[:255], operand[0])[0]
    return dict(tail=tail, half=half, largest_ritz=maximum, nearest_ritz=distance)


def summarize(dim: int, rows: list[dict[str, float]]) -> dict[str, object]:
    require(len(rows) == 8, "sample count")
    a = np.array([r["tail"] for r in rows])
    require(np.isfinite(a).all() and np.all((0 <= a) & (a <= 1)), "tail")
    mean = float(a.mean())
    drift = float(np.mean([r["half"] for r in rows]) - mean)
    if dim == 8192:
        counts = [
            row["count"]
            for row in json.loads((HERE.parent / "cd-gram-majorization" / "edge.json").read_text())["samples"]
        ]
        require(counts == [56, 48, 72, 56, 68, 56, 40, 48], "baseline")
        held = abs(mean - sum(counts) / (8 * dim)) < 0.002
    else:
        held = 0.004 <= mean <= 0.009 and abs(drift) < 0.001
    return dict(
        dimension=dim, mean=mean, se=float(a.std(ddof=1) / np.sqrt(len(a))), drift=drift, held=held, samples=rows
    )


def dense_check(d: int) -> None:
    index = np.arange(d)
    x = ((index * index + 3 * index + 5) % 23 - 11).astype(float)
    y = ((index**3 + 7 * index + 3) % 29 - 14).astype(float)
    x[1] += 3
    table = edge.base.table_for(d)
    dense = edge.base.left_matrix(table, x)
    require(np.array_equal(Left(x).apply(y), dense @ y), "integer product")
    if d <= 32:
        eye = np.eye(d)
        for i, e in enumerate(eye):
            left = Left(e)
            for j, f in enumerate(eye):
                require(np.array_equal(left.apply(f), edge.base.cd_sign(d, i, j) * eye[i ^ j]), "basis")
    if d >= 8:
        bad = Left(x)
        bad.phase = np.ones(d, dtype=complex)
        require(not np.array_equal(bad.apply(y), dense @ y), "phase mutant")


def self_test() -> None:
    edge.base.parallel.ordered_map(dense_check, [2, 4, 8, 16, 32, 64, 128, 256, 512], min_items=1)
    for b, expected in ((1, -1), (3, 1)):
        power = 1 + b.bit_count() + (256 ^ b).bit_count()
        require(edge.base.cd_sign(512, 256, b) == expected * 1j**power, "exceptional label")
    x = np.arange(64, dtype=float) ** 2 - 51
    x /= np.linalg.norm(x)
    v = np.cos(np.arange(64))
    v /= np.linalg.norm(v)
    a = edge.base.left_matrix(edge.base.table_for(64), x)
    off = run(x, v, 8)
    t = np.diag(off, 1) + np.diag(off, -1)
    g = a.T @ a
    q = t @ t + x[0] ** 2 * np.eye(8)
    w = v.copy()
    z = np.eye(8)[0]
    for _ in range(7):
        w = g @ w
        z = q @ z
        require(abs(v @ w - z[0]) < 1e-9, "probe moment")
    require(rule(np.array([2.0]), 0)[0] == 0 and rule(np.array([2.1]), 0)[0] > 0.999, "strict cutoff")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dimension", type=int, choices=DIMS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    self_test()
    if not args.self_test:
        require(args.dimension in DIMS, "dimension")
        result = summarize(
            args.dimension, edge.base.parallel.ordered_map(sample, [(args.dimension, i) for i in range(8)], min_items=1)
        )
        raw = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        if args.check:
            require(args.check.read_bytes() == raw, "replay")
        else:
            args.out.write_bytes(raw)
        print(result["mean"], result["drift"], result["held"])
