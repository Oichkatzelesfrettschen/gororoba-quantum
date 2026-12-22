"""Isomorphism classes and left-multiplication ranks of the 16-dimensional algebras A_4(F_3; g_1, ..., g_4).

A_n(F; g) is the n-fold doubling (a, b)(c, d) = (ac + g_n conj(d) b, da + b conj(c)) with nonzero parameters.

Isomorphisms. An octonion algebra over F_q contains, orthogonal to any composition subalgebra B of dimension 1, 2 or 4,
a pure v with v^2 = g for every nonzero g, since a nondegenerate form in two or more variables over F_q takes every
nonzero value; B + Bv is then the double of B with parameter g. So A_3(F_q; g_1, g_2, g_3) does not depend on the
parameters, and A_4(F_q; g) depends on g_4 alone. `isomorphism` builds the map for F_3 and checks it on all 256 basis
pairs.

Ranks. The elements of A_4(F_3; g) up to sign are the balanced ternary numbers 1 to (3^16 - 1)/2. For each the rank of
L_x comes from elimination over F_3 on 16 rows of two 16-bit planes, vectorized over a chunk. The histogram is split by
the norm N(x). No random draw enters.

    signature_classes.py --out FILE | --check FILE | --self-test
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import a5_nilpotent_idempotent_counts as counts  # noqa: E402

import parallel  # noqa: E402

P = 3
LEVEL = 4
DIM = 1 << LEVEL
HALF_POINTS = (P**DIM - 1) // 2
CHUNK = 1 << 15
SIGNATURES = tuple(itertools.product((1, -1), repeat=LEVEL))
# The three signatures of the sampled reading, in its order.
SAMPLED = ((-1, -1, -1, -1), (1, 1, 1, 1), (1, -1, 1, -1))
Vector = tuple[int, ...]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def product(table: counts.Table, x: Vector, y: Vector) -> Vector:
    dim = len(table)
    out = [0] * dim
    for i, a in enumerate(x):
        if a:
            for j, b in enumerate(y):
                if b:
                    out[i ^ j] += a * b * table[i][j]
    return tuple(v % P for v in out)


def unit(dim: int, k: int) -> Vector:
    return tuple(int(i == k) for i in range(dim))


def bilinear(weights: np.ndarray, x: Vector, y: Vector) -> int:
    return int(sum(int(w) * a * b for w, a, b in zip(weights, x, y, strict=True))) % P


@cache
def octonion_images(source: Vector, target: Vector) -> tuple[Vector, ...]:
    """Images in A_3(F_3; target) of the basis of A_3(F_3; source), one doubling at a time: the image of (0, e_i) is
    the image of e_i times a pure v orthogonal to the images so far with v^2 = the source parameter."""
    table = counts.parameter_table(3, target)
    weights = counts.norm_weights(table)
    images = [unit(8, 0)]
    for g in source:
        v = next(
            v
            for v in itertools.product(range(P), repeat=8)
            if bilinear(weights, v, v) == -g % P and not any(bilinear(weights, v, u) for u in images)
        )
        images += [product(table, u, v) for u in images]
    return tuple(images)


def isomorphism(source: Vector) -> tuple[Vector, ...]:
    """Images of the basis of A_4(F_3; source) in A_4(F_3; (-1, -1, -1, source[3])), checked on every basis pair."""
    target = (-1, -1, -1, source[3])
    small = octonion_images(source[:3], target[:3])
    images = [u + (0,) * 8 for u in small] + [(0,) * 8 + u for u in small]
    domain, codomain = counts.parameter_table(LEVEL, source), counts.parameter_table(LEVEL, target)
    require(counts.rank_mod([list(u) for u in images], P) == DIM, f"{source}: the map is not bijective")
    for i, j in itertools.product(range(DIM), repeat=2):
        expected = tuple(domain[i][j] * v % P for v in images[i ^ j])
        require(product(codomain, images[i], images[j]) == expected, f"{source}: e_{i} e_{j} is not preserved")
    return tuple(images)


def digits(index: np.ndarray) -> np.ndarray:
    """Balanced ternary digits in {-1, 0, 1}, one row for each of the 16 coordinates."""
    out = np.empty((DIM, index.size), dtype=np.int8)
    rest = index.copy()
    for k in range(DIM):
        digit = (rest + 1) % P - 1
        out[k] = digit
        rest = (rest - digit) // P
    return out


def ranks(x: np.ndarray, table: counts.Table) -> np.ndarray:
    """Rank over F_3 of L_x for each column of x, whose entries are -1, 0 and 1.

    Entry (r, c) of L_x is x_(r ^ c) table[r ^ c][c]; plane `plus` holds
    the entries 1 and plane `minus` the entries -1."""
    size = x.shape[1]
    plus = np.zeros((DIM, size), dtype=np.uint16)
    minus = np.zeros((DIM, size), dtype=np.uint16)
    for r, c in itertools.product(range(DIM), repeat=2):
        entry = x[r ^ c] * table[r ^ c][c]
        plus[r] |= (entry == 1).astype(np.uint16) << c
        minus[r] |= (entry == -1).astype(np.uint16) << c
    free = np.ones((DIM, size), dtype=bool)
    rank = np.zeros(size, dtype=np.int64)
    columns = np.arange(size)
    for c in range(DIM):
        candidate = free & (((plus | minus) >> c) & 1).astype(bool)
        pivot = candidate.argmax(axis=0)
        found = candidate[pivot, columns]
        rank += found
        free[pivot[found], columns[found]] = False
        pivot_plus, pivot_minus = plus[pivot, columns], minus[pivot, columns]
        negative = ((pivot_minus >> c) & 1).astype(bool)
        # The pivot row scaled to a 1 in column c.
        one = np.where(negative, pivot_minus, pivot_plus)
        other = np.where(negative, pivot_plus, pivot_minus)
        for r in range(DIM):
            active = free[r] & found
            subtract = np.where(active & ((plus[r] >> c) & 1).astype(bool), 0xFFFF, 0).astype(np.uint16)
            add = np.where(active & ((minus[r] >> c) & 1).astype(bool), 0xFFFF, 0).astype(np.uint16)
            p2, m2 = (one & add) | (other & subtract), (other & add) | (one & subtract)
            p1, m1 = plus[r].copy(), minus[r].copy()
            zero1, zero2 = ~(p1 | m1), ~(p2 | m2)
            plus[r] = (p1 & zero2) | (p2 & zero1) | (m1 & m2)
            minus[r] = (m1 & zero2) | (m2 & zero1) | (p1 & p2)
    return rank


def chunk_histogram(task: tuple[Vector, int]) -> np.ndarray:
    """Counts by (N(x), rank) over one chunk of elements up to sign."""
    signature, start = task
    table = counts.parameter_table(LEVEL, signature)
    x = digits(np.arange(start, min(start + CHUNK, HALF_POINTS + 1), dtype=np.int64))
    norm = (counts.norm_weights(table)[:, None] * (x.astype(np.int64) ** 2)).sum(axis=0) % P
    return np.bincount(norm * (DIM + 1) + ranks(x, table), minlength=P * (DIM + 1)).reshape(P, DIM + 1)


def commutant_dimensions(a: Vector) -> tuple[int, int, int]:
    """N(a) and the dimensions of the elements of A_3(F_3; (1, 1, 1)) that anticommute and that commute with a."""
    octonions = counts.parameter_table(3, (1, 1, 1))
    pairs = [(product(octonions, a, unit(8, k)), product(octonions, unit(8, k), a)) for k in range(8)]
    anti = [[(u + v) % P for u, v in zip(left, right, strict=True)] for left, right in pairs]
    comm = [[(u - v) % P for u, v in zip(left, right, strict=True)] for left, right in pairs]
    norm = bilinear(counts.norm_weights(octonions), a, a)
    return norm, 8 - counts.rank_mod(anti, P), 8 - counts.rank_mod(comm, P)


def rank_six_elements() -> dict[str, Any]:
    """The elements (a, a) and (a, -a) of A_4(F_3; (1, 1, 1, 1)) with a pure, null and nonzero. For g_4 = e^2 = 1 and a
    pure, (a, ea)(c, d) = 0 holds exactly when u = c + e conj(d) anticommutes with a and w = c - e conj(d) commutes with
    a, so the nullity is the sum of the two dimensions."""
    signature = (1, 1, 1, 1)
    pure = [(0, *v) for v in itertools.product((-1, 0, 1), repeat=7) if any(v)]
    rows = parallel.ordered_map(commutant_dimensions, pure, min_items=2)
    null = [a for a, row in zip(pure, rows, strict=True) if row[0] == 0]
    at_null = {row[1:] for row in rows if row[0] == 0}
    at_other = {row[1:] for row in rows if row[0]}
    require(len(at_null) == len(at_other) == 1, f"dimensions vary: {at_null} at null a, {at_other} at the others")
    anti_dimension, comm_dimension = at_null.pop()
    x = np.array([a + tuple(e * v for v in a) for a in null for e in (1, -1)], dtype=np.int8).T
    found = set(ranks(x, counts.parameter_table(LEVEL, signature)).tolist())
    require(found == {DIM - anti_dimension - comm_dimension}, f"ranks {found} at (a, +-a)")
    return {
        "null_pure_octonions": len(null),
        "elements": 2 * len(null),
        "rank": found.pop(),
        "anticentralizer_dimension": anti_dimension,
        "centralizer_dimension": comm_dimension,
        "dimensions_at_nonzero_norm": list(at_other.pop()),
    }


def histogram(signature: Vector) -> dict[str, dict[str, int]]:
    """{N: {rank: number of nonzero elements}}, both signs counted."""
    tasks = [(signature, start) for start in range(1, HALF_POINTS + 1, CHUNK)]
    total = 2 * np.sum(parallel.ordered_map(chunk_histogram, tasks, min_items=2), axis=0)
    return {str(n): {str(r): int(v) for r, v in enumerate(total[n]) if v} for n in range(P)}


def compute() -> dict[str, Any]:
    images = parallel.ordered_map(isomorphism, SIGNATURES, min_items=2)
    maps = {",".join(map(str, g)): [list(u) for u in image] for g, image in zip(SIGNATURES, images, strict=True)}
    return {
        "isomorphisms_to_g_-1,-1,-1,g4": maps,
        "rank_six_elements": rank_six_elements(),
        "histograms": {",".join(map(str, g)): histogram(g) for g in SAMPLED},
    }


def validate(result: dict[str, Any]) -> None:
    histograms = result["histograms"]
    for name, by_norm in histograms.items():
        totals = {n: sum(row.values()) for n, row in by_norm.items()}
        # A hyperbolic form in 16 variables over F_q has q^15 + q^8 - q^7 zeros and q^15 - q^7 points of each norm.
        zeros = P**15 + P**8 - P**7 - 1
        require(totals == {"0": zeros, "1": P**15 - P**7, "2": P**15 - P**7}, f"{name}: norm counts {totals}")
    first, second, third = (histograms[",".join(map(str, g))] for g in SAMPLED)
    require(first == third, "isomorphic signatures have different histograms")
    require(first != second, "the two values of g_4 share a histogram")
    six = result["rank_six_elements"]
    require(six["rank"] == 6 and six["elements"] == second["0"]["6"], "(a, +-a) misses elements of rank 6")
    require("6" not in first["0"], "rank 6 at g_4 = -1")


def self_test() -> None:
    signature = (-1, -1, -1, -1)
    table = counts.parameter_table(LEVEL, signature)
    require(table == counts.cd_table(LEVEL), "the all -1 signature is not cd_core")
    x = digits(np.arange(1, HALF_POINTS, HALF_POINTS // 400, dtype=np.int64))
    two = np.array(
        [
            [int(k == i) + s * int(k == j) for k in range(DIM)]
            for i in range(1, 16)
            for j in range(i + 1, 16)
            for s in (1, -1)
        ],
        dtype=np.int8,
    ).T
    fast = ranks(two, table)
    # A5-764: nullity 4 at 84 and 0 at 126 of the 210 two-term elements of dimension 16.
    require({int(r): int((fast == r).sum()) for r in set(fast.tolist())} == {12: 84, 16: 126}, "two-term ranks")
    for g in SAMPLED:
        t = counts.parameter_table(LEVEL, g)
        slow = [
            counts.rank_mod([[int(col[r ^ c]) * t[r ^ c][c] for c in range(DIM)] for r in range(DIM)], P) for col in x.T
        ]
        require(ranks(x, t).tolist() == slow, f"{g}: vectorized rank differs from rank_mod")
    broken = [list(row) for row in table]
    broken[1][2] = -broken[1][2]
    require(not np.array_equal(ranks(two, tuple(map(tuple, broken))), fast), "a negated sign leaves every rank")
    images = list(isomorphism((1, 1, 1, 1)))
    codomain = counts.parameter_table(LEVEL, (-1, -1, -1, -1))
    domain = counts.parameter_table(LEVEL, (1, 1, 1, 1))
    kept = all(
        product(codomain, images[i], images[j]) == tuple(domain[i][j] * v % P for v in images[i ^ j])
        for i, j in itertools.product(range(DIM), repeat=2)
    )
    require(not kept, "the map onto the g_4 = 1 algebra also preserves the g_4 = -1 product")
    print("self-test passed")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    result = compute()
    validate(result)
    text = json.dumps(result, sort_keys=True, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        require(args.check.read_text() == text, "the record differs from the recomputation")
    print(json.dumps(result["histograms"], sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
