"""Measure the 8192 Gram edge in binary64 on eight retained QRNG child streams."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import eigh

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import cd_left_gram_spectrum as base  # noqa: E402

# ANU draw-2026-11-30T214535Z.json, index 28.
SEED = 62507
DIM = 8192
TOL = 1e-8


def conjugate(x: np.ndarray) -> np.ndarray:
    y = -x
    y[0] = x[0]
    return y


def gram(a: np.ndarray) -> np.ndarray:
    h = len(a) // 2
    a = a.copy()
    scalar = a[0] ** 2 + a[h] ** 2
    a[[0, h]] = 0
    table = base.table_for(h)
    left = base.left_matrix(table, a[:h])
    col = np.arange(h)[:, None]
    row = np.arange(h)[None, :]
    right = a[h:][col ^ row] * table[row, col ^ row]
    product = left + 1j * right
    result = product.conj().T @ product
    result.flat[:: h + 1] += scalar
    return result


def plane(z: np.ndarray) -> np.ndarray:
    return np.block([[z.real, -z.imag], [conjugate(z.imag), conjugate(z.real)]])


def score(frame: np.ndarray) -> float:
    x, y = np.split(frame, 2)
    u, v = np.split(y, 2)
    iy = np.vstack((-conjugate(v), conjugate(u)))

    def overlap(s: int) -> float:
        projection = (x + s * iy).copy()
        projection[[0, len(u)]] = 0
        return float(np.linalg.eigvalsh(projection.T @ projection)[-1]) / 2

    return max(overlap(1), overlap(-1))


def reference_score(z: np.ndarray) -> float:
    return score(plane(np.linalg.qr(z)[0]))


def reference_scores(rng: np.random.Generator, h: int, count: int) -> np.ndarray:
    shape = (h, 2)
    inputs = [rng.standard_normal(shape) + 1j * rng.standard_normal(shape) for _ in range(count)]
    return np.array(base.parallel.ordered_map(reference_score, inputs))


def sample(seed: np.random.SeedSequence) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    a = base.unit(rng, DIM)
    g = gram(a)
    vals, vectors = eigh(g, subset_by_value=(4 - TOL, np.inf))
    base.require(len(vals) >= 3 and len(vals) % 2 == 0 and vals[0] > 4 + TOL, "edge ambiguous")
    top = vectors[:, -2:]
    residual = float(np.linalg.norm(g @ top - top * vals[-2:]))
    spread = float(vals[-1] - vals[-2])
    gap = float(vals[-2] - vals[-3])
    base.require(residual <= TOL and spread <= TOL and gap >= TOL, "top plane unresolved")
    observed = score(plane(top))

    null = reference_scores(rng, DIM // 2, 199)
    return dict(
        count=2 * len(vals),
        minimum=float(vals[0]),
        maximum=float(vals[-1]),
        spread=spread,
        gap=gap,
        residual=residual,
        score=observed,
        null_mean=float(null.mean()),
        exceedances=int(np.count_nonzero(null >= observed)),
    )


def validate(rows: list[dict[str, float]]) -> None:
    base.require([r["count"] for r in rows] == [56, 48, 72, 56, 68, 56, 40, 48], "edge counts")
    base.require(
        all(0.99983 < r["score"] <= 1 and r["exceedances"] == 0 and 0.512 < r["null_mean"] < 0.514 for r in rows),
        "localization",
    )
    base.require(
        all(r["minimum"] > 4 + TOL and r["gap"] >= TOL and max(r["residual"], r["spread"]) <= TOL for r in rows),
        "resolution",
    )


def summarize(rows: list[dict[str, float]]) -> dict[str, object]:
    base.require(len(rows) == 8, "sample size")
    fractions = np.array([r["count"] for r in rows]) / DIM
    mean = float(fractions.mean())
    localized = sum(r["exceedances"] <= 9 for r in rows)
    return dict(
        samples=rows,
        mean=mean,
        se=float(fractions.std(ddof=1) / np.sqrt(8)),
        localized=localized,
        fraction_held=0.004 <= mean <= 0.008,
        localization_held=localized >= 4,
    )


def self_test() -> None:
    control: list[dict[str, float]] = [dict(count=48, exceedances=9) for _ in range(8)]
    positive = summarize(control)
    base.require(positive["fraction_held"] and positive["localization_held"], "positive prediction control")
    negative = summarize([dict(count=20, exceedances=10) for _ in range(8)])
    base.require(not negative["fraction_held"] and not negative["localization_held"], "negative prediction control")
    h = DIM // 2
    indices = np.arange(h)
    partners = (indices * 2053 + 137) % h
    expected = np.array([base.cd_sign(h, int(i), int(j)) for i, j in zip(indices, partners, strict=True)])
    base.require(np.array_equal(base.sign_array(h, indices, partners), expected), "4096 sign sample")
    a = np.arange(32, dtype=float) ** 2 - 17
    a /= np.linalg.norm(a)
    direct = base.left_matrix(base.table_for(32), a)
    g = gram(a)
    eyes = plane(np.eye(16, dtype=complex))
    real = eyes @ np.block([[g.real, -g.imag], [g.imag, g.real]]) @ eyes.T
    base.require(np.linalg.norm(real - direct.T @ direct) < 1e-12, "realification")
    unsplit = base.left_matrix(base.table_for(16), a[:16]) + 1j * conjugate(
        base.left_matrix(base.table_for(16), conjugate(a[16:])) @ conjugate(np.eye(16))
    )
    base.require(np.linalg.norm(unsplit.conj().T @ unsplit - g) > 1e-4, "scalar mutant")
    base.require(np.linalg.norm(real - direct @ direct) > 1, "transpose mutant")
    x = np.eye(16)[:, 1:5]
    y = base.left_matrix(base.table_for(16), np.eye(16)[8]) @ x
    mixed = (x + np.eye(16)[:, 9:13]) / np.sqrt(2)
    jm = base.left_matrix(base.table_for(16), np.eye(16)[8]) @ mixed
    for sign in (-1, 1):
        base.require(abs(score(np.vstack((mixed, sign * jm)) / np.sqrt(2)) - 1) < 1e-12, "mixed graph")
        operand = np.concatenate((x[:, 0], sign * y[:, 0]))
        product = base.left_matrix(base.table_for(32), operand)
        # Each column has two entries in {1, -1}. An equal or opposite pair gives an exact kernel vector.
        columns = {tuple(col) for col in product.T}
        base.require(len(columns) < 32 or any(tuple(-col) in columns for col in product.T), "zero divisor")
    base.require(abs(score(np.vstack((x, y)) / np.sqrt(2)) - 1) < 1e-12, "contained plane")
    base.require(score(np.eye(32)[:, [0, 8, 16, 24]]) == 0, "orthogonal plane")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    self_test()
    if args.self_test:
        return
    rows = base.parallel.ordered_map(sample, np.random.SeedSequence(SEED).spawn(8), min_items=1)
    data = summarize(rows)
    raw = (json.dumps(data, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        validate(rows)
        base.require(args.check.read_bytes() == raw, "edge replay")
    else:
        args.out.write_bytes(raw)


if __name__ == "__main__":
    main()
