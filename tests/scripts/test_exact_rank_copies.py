"""The shared exact-rank helper against the digest-pinned copies that keep their own elimination.

The matrices over Q(i) are the eight retained 24 x 6 matrices [dF | F] of the W8 arc families (rank 6), eight of rank 4
whose last two columns combine the first four, one direct sum of rank 10 and the transposes of all of them. The modular
comparison reduces them at two primes with a square root of -1. One copy takes integers alone; the others also read
the rank 4 matrices with their rows divided by 2, 3, 4, ...
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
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
import pytest  # noqa: E402
import symmetry_algebra_qi as symmetry  # noqa: E402
import w8_component_arc_matrices_qi as arc_matrices  # noqa: E402

import gaussian_wheel as wheel  # noqa: E402
import parallel  # noqa: E402

ROOTS_OF_MINUS_ONE = {32009: 10754, 32029: 9115}
GaussMatrix = list[list[exact_rank.Gauss]]


def _same(found: object, expected: object) -> None:
    if found != expected:
        raise AssertionError((found, expected))


def _times_i(x: exact_rank.Gauss) -> exact_rank.Gauss:
    return (-x[1], x[0])


def _add(x: exact_rank.Gauss, y: exact_rank.Gauss) -> exact_rank.Gauss:
    return (x[0] + y[0], x[1] + y[1])


@cache
def _retained() -> tuple[tuple[GaussMatrix, int], ...]:
    record = json.loads(arc_matrices.RECORD.read_text(encoding="utf-8"))
    full = [arc_matrices.entries_of(matrix) for matrix in record["matrices"]]
    pairs = [(matrix, 6) for matrix in full]
    for matrix in full:
        pairs.append(([[*row[:4], _add(_times_i(row[0]), row[1]), _add(row[2], row[3])] for row in matrix], 4))
    zero = (Fraction(0), Fraction(0))
    upper, lower = full[0], pairs[8][0]
    pairs.append(([[*row, *[zero] * 6] for row in upper] + [[*[zero] * 6, *row] for row in lower], 10))
    return tuple(pairs + [([list(column) for column in zip(*matrix, strict=True)], rank) for matrix, rank in pairs])


def _divided(matrix: GaussMatrix) -> GaussMatrix:
    return [[(re / (k + 2), im / (k + 2)) for re, im in row] for k, row in enumerate(matrix)]


def _compare_ranks(index: int) -> None:
    integral, expected = _retained()[index]
    field = attaching.GaussianRationals()
    _same(birational.gaussian_rank([[(int(re), int(im)) for re, im in row] for row in integral]), expected)
    matrix = _divided(integral) if expected == 4 else integral
    width = len(matrix[0])
    reduced, pivots = attaching.rref(field, matrix, width)
    _same(exact_rank.gaussian_rref(matrix), (reduced[: len(pivots)], pivots))
    _same(exact_rank.gaussian_rank(matrix), expected)
    _same(arc_matrices.gaussian_rank(matrix), expected)
    _same(attaching.rank(field, matrix, width), expected)
    _same(holomorphic._rank(tuple(tuple(row) for row in matrix)), expected)
    _same(symmetry.rank([[symmetry.Gauss(*entry) for entry in row] for row in matrix], width), expected)
    _same(wheel.rank([[wheel.GaussianRational(*entry) for entry in row] for row in matrix]), expected)


def _compare_kernels(index: int) -> None:
    matrix, rank = _retained()[index]
    width = len(matrix[0])
    kernel = exact_rank.gaussian_kernel(matrix, width)
    _same(len(kernel), width - rank)
    _same(kernel, attaching.nullspace(attaching.GaussianRationals(), matrix, width))
    _same(kernel, [list(v) for v in holomorphic._nullspace(tuple(tuple(row) for row in matrix))])
    found = symmetry.null_space([[symmetry.Gauss(*entry) for entry in row] for row in matrix], width)
    _same(
        [[(Fraction(int(x.re.p), int(x.re.q)), Fraction(int(x.im.p), int(x.im.q))) for x in v] for v in found],
        exact_rank.gaussian_rref(kernel)[0],
    )


def _compare_modulo(index: int) -> None:
    matrix, rank = _retained()[index]
    for prime, root in ROOTS_OF_MINUS_ONE.items():
        reduced = [[int(re + root * im) % prime for re, im in row] for row in matrix]
        width = len(reduced[0])
        _same(twisted.rank_mod(np.array(reduced, dtype=np.int64), prime), rank)
        _same(exact_rank.rank_mod(reduced, prime), rank)
        kernel = exact_rank.kernel_mod(reduced, width, prime)
        _same(len(kernel), width - rank)
        if kernel:
            _same(exact_rank.rank_mod(kernel, prime), width - rank)
            _same({sum(a * b for a, b in zip(row, v, strict=True)) % prime for row in reduced for v in kernel}, {0})


@pytest.mark.parametrize("compare", [_compare_ranks, _compare_kernels, _compare_modulo])
def test_the_helper_agrees_with_the_pinned_copies(compare: Callable[[int], None]) -> None:
    parallel.ordered_map(compare, range(len(_retained())), min_items=2)


def test_the_modulus_decides_the_rank() -> None:
    _same(
        [root * root % prime for prime, root in ROOTS_OF_MINUS_ONE.items()], [prime - 1 for prime in ROOTS_OF_MINUS_ONE]
    )
    # det [[1, 2], [3, 32015]] = 32009: singular modulo the first prime alone.
    _same([exact_rank.rank_mod([[1, 2], [3, 32015]], prime) for prime in ROOTS_OF_MINUS_ONE], [1, 2])


def test_a_width_that_the_rows_do_not_have_is_refused() -> None:
    with pytest.raises(ValueError, match="2 entries"):
        exact_rank.kernel_mod([[1, 0, 2]], 2, 7)
    with pytest.raises(ValueError, match="2 entries"):
        exact_rank.gaussian_kernel([[(Fraction(1), Fraction(0))]], 2)
    with pytest.raises(ValueError, match="2 entries"):
        exact_rank.gaussian_rank([[(Fraction(1), Fraction(0))] * 2, [(Fraction(0), Fraction(0))]])


def test_empty_zero_and_proportional_rows() -> None:
    one, i, zero = (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(0), Fraction(0))
    _same(exact_rank.gaussian_rank([]), 0)
    _same(exact_rank.gaussian_rank([[zero, zero]]), 0)
    _same(exact_rank.gaussian_rank([[one, i], [i, (Fraction(-1), Fraction(0))]]), 1)
    _same(exact_rank.gaussian_rank([[one, i], [i, one]]), 2)
    _same(exact_rank.gaussian_kernel([], 1), [[one]])
    _same(exact_rank.kernel_mod([], 2, 7), [[1, 0], [0, 1]])
