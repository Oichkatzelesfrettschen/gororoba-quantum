"""The shared exact-rank helper against the digest-pinned copies that keep their own elimination.

The matrices are the eight retained [dF | F] matrices of the W8 arc families over Q(i), their five-column submatrices
of rank 5, and their reductions modulo 32009 at a square root of -1.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/evidence"
for directory in (
    ROOT / "scripts",
    ROOT / "gororoba_quantum",
    EVIDENCE / "a5-char0-transfer",
    EVIDENCE / "a5-kernel-attachments",
    EVIDENCE / "a5-w8-twisted-product",
):
    sys.path.insert(0, str(directory))

import a5_w8_twisted_product as twisted  # noqa: E402
import attaching_maps_resolved as attaching  # noqa: E402
import e8_birational_degree as birational  # noqa: E402
import exact_rank  # noqa: E402
import holomorphic_kernel_lemma as holomorphic  # noqa: E402
import numpy as np  # noqa: E402
import symmetry_algebra_qi as symmetry  # noqa: E402
import w8_component_arc_matrices_qi as arc_matrices  # noqa: E402

import gaussian_wheel as wheel  # noqa: E402

PRIME, ROOT_OF_MINUS_ONE = 32009, 10754
GaussMatrix = list[list[exact_rank.Gauss]]


def _same(found: object, expected: object) -> None:
    if found != expected:
        raise AssertionError((found, expected))


@cache
def _retained() -> tuple[tuple[GaussMatrix, int], ...]:
    record = json.loads(arc_matrices.RECORD.read_text(encoding="utf-8"))
    full = [arc_matrices.entries_of(matrix) for matrix in record["matrices"]]
    return tuple([(matrix, 6) for matrix in full] + [([row[:5] for row in matrix], 5) for matrix in full])


def test_ranks_over_the_gaussian_rationals_agree_with_every_pinned_copy() -> None:
    field = attaching.GaussianRationals()
    for matrix, expected in _retained():
        width = len(matrix[0])
        _same(exact_rank.gaussian_rank(matrix), expected)
        _same(arc_matrices.gaussian_rank(matrix), expected)
        _same(attaching.rank(field, matrix, width), expected)
        _same(holomorphic._rank(tuple(tuple(row) for row in matrix)), expected)
        _same(symmetry.rank([[symmetry.Gauss(*entry) for entry in row] for row in matrix], width), expected)
        _same(wheel.rank([[wheel.GaussianRational(*entry) for entry in row] for row in matrix]), expected)
        _same(birational.gaussian_rank([[(int(re), int(im)) for re, im in row] for row in matrix]), expected)


def test_kernels_over_the_gaussian_rationals_agree_with_the_pinned_copies() -> None:
    field = attaching.GaussianRationals()
    for matrix, rank in _retained():
        transposed = [list(column) for column in zip(*matrix, strict=True)]
        width = len(transposed[0])
        kernel = exact_rank.gaussian_kernel(transposed, width)
        _same(len(kernel), width - rank)
        _same(kernel, attaching.nullspace(field, transposed, width))
        _same(kernel, [list(v) for v in holomorphic._nullspace(tuple(tuple(row) for row in transposed))])
        found = symmetry.null_space([[symmetry.Gauss(*entry) for entry in row] for row in transposed], width)
        _same(
            [[(Fraction(int(x.re.p), int(x.re.q)), Fraction(int(x.im.p), int(x.im.q))) for x in v] for v in found],
            exact_rank.gaussian_rref(kernel)[0],
        )


def test_ranks_modulo_a_prime_agree_with_the_pinned_copy() -> None:
    for matrix, rank in _retained():
        reduced = [[int(re + ROOT_OF_MINUS_ONE * im) % PRIME for re, im in row] for row in matrix]
        _same(exact_rank.rank_mod(reduced, PRIME), twisted.rank_mod(np.array(reduced, dtype=np.int64), PRIME))
        kernel = exact_rank.kernel_mod(reduced, len(reduced[0]), PRIME)
        _same(len(kernel), len(reduced[0]) - exact_rank.rank_mod(reduced, PRIME))
        _same({sum(a * b for a, b in zip(row, v, strict=True)) % PRIME for row in reduced for v in kernel} <= {0}, True)
        _same(exact_rank.rank_mod(reduced, PRIME) <= rank, True)


def test_empty_zero_and_proportional_rows() -> None:
    one, i, zero = (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(0), Fraction(0))
    _same(exact_rank.gaussian_rank([]), 0)
    _same(exact_rank.gaussian_rank([[zero, zero]]), 0)
    _same(exact_rank.gaussian_rank([[one, i], [i, (Fraction(-1), Fraction(0))]]), 1)
    _same(exact_rank.gaussian_rank([[one, i], [i, one]]), 2)
    _same(exact_rank.gaussian_kernel([], 1), [[one]])
    _same(exact_rank.kernel_mod([], 2, 7), [[1, 0], [0, 1]])
