"""Exact ranks and null spaces over F_p, Q and Q(i) through FLINT.

rank_mod reduces an integer matrix modulo a word-size prime and eliminates in
FLINT's nmod_mat; the rank modulo a prime bounds the rational rank from below.
rational_kernel reads a null-space basis from FLINT's fmpq_mat reduced row
echelon form. That form is unique, so the basis (one vector per free column:
1 on the free column and minus the free column's entry of each pivot row on
that row's pivot column) depends on the matrix alone, and equals the basis the
Fraction elimination of moreno_stiefel_nullity.rational_kernel returns.
d_locus_nullity.nullity checks each kernel vector it certifies against the
integer matrix in Python arithmetic, so its upper bound on the rank rests on
no FLINT result.

kernel_mod is the null space modulo a prime. gaussian_rref, gaussian_rank and
gaussian_kernel work over Q(i) on entries (re, im), by the realification
x + i y -> [[x, y], [-y, x]] on interleaved columns. The row span over Q of the
realified rows is closed under i, so the rational echelon form has even rank,
its pivots come in pairs (2 c, 2 c + 1), and every other row reads the unique
echelon form over Q(i).

--self-test compares both functions with moreno_stiefel_nullity's Fraction and
modular elimination on seeded integer matrices of every rank, wide, tall and
square, plus the left-multiplication matrices of sedenion and 32-ion zero
divisors, and requires equal ranks and equal Fraction bases. It checks each
kernel over Q(i) and F_p by multiplication on seeded matrices of known rank.

Usage:
    "$PYTHON" scripts/exact_rank.py --self-test
"""

from __future__ import annotations

import argparse
import random
import sys
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path

import flint

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

SELF_TEST_SEED = 20261017
RANDOM_MATRICES = 240
GAUSSIAN_MATRICES = 60
ENTRY_RANGE = 6

Matrix = list[list[int]]
Gauss = tuple[Fraction, Fraction]  # re, im


def rank_mod(matrix: Matrix, prime: int) -> int:
    """Rank of matrix modulo prime, a prime below 2^64, by nmod_mat elimination."""
    return flint.nmod_mat([[value % prime for value in row] for row in matrix], prime).rank()


def rational_kernel(matrix: Matrix) -> list[list[Fraction]]:
    """The null-space basis of the reduced row echelon form, one vector per free column."""
    reduced, rank = flint.fmpq_mat(matrix).rref()
    columns = reduced.ncols()
    pivots = [next(column for column in range(columns) if reduced[row, column] != 0) for row in range(rank)]
    basis = []
    for free in (column for column in range(columns) if column not in pivots):
        vector = [Fraction(0)] * columns
        vector[free] = Fraction(1)
        for row, pivot in enumerate(pivots):
            entry = reduced[row, free]
            vector[pivot] = -Fraction(int(entry.p), int(entry.q))
        basis.append(vector)
    return basis


def kernel_mod(matrix: Matrix, columns: int, prime: int) -> Matrix:
    """The null-space basis modulo prime of the reduced echelon form, one vector per free column."""
    if not matrix:
        return [[int(row == column) for column in range(columns)] for row in range(columns)]
    _require_width(matrix, columns)
    reduced, rank = flint.nmod_mat([[value % prime for value in row] for row in matrix], prime).rref()
    pivots = [next(column for column in range(columns) if int(reduced[row, column])) for row in range(rank)]
    basis = []
    for free in (column for column in range(columns) if column not in pivots):
        vector = [0] * columns
        vector[free] = 1
        for row, pivot in enumerate(pivots):
            vector[pivot] = -int(reduced[row, free]) % prime
        basis.append(vector)
    return basis


def gaussian_rref(matrix: Sequence[Sequence[Gauss]]) -> tuple[list[list[Gauss]], list[int]]:
    """The nonzero rows of the reduced echelon form over Q(i), and its pivot columns."""
    if matrix:
        _require_width(matrix, len(matrix[0]))
    rows = [row for row in matrix if any(re or im for re, im in row)]
    if not rows:
        return [], []
    columns = len(rows[0])
    table = []
    for entries in rows:
        parts = [(_rational(re), _rational(im)) for re, im in entries]
        table.append([part for re, im in parts for part in (re, im)])
        table.append([part for re, im in parts for part in (-im, re)])
    reduced, rank = flint.fmpq_mat(table).rref()
    if rank % 2:
        raise ValueError("the realified matrix has odd rank")
    basis, pivots = [], []
    for row in range(0, rank, 2):
        pivot, partner = (next(c for c in range(2 * columns) if reduced[r, c] != 0) for r in (row, row + 1))
        if pivot % 2 or partner != pivot + 1:
            raise ValueError("the realified pivots do not pair")
        basis.append([(_fraction(reduced[row, 2 * c]), _fraction(reduced[row, 2 * c + 1])) for c in range(columns)])
        pivots.append(pivot // 2)
    return basis, pivots


def gaussian_rank(matrix: Sequence[Sequence[Gauss]]) -> int:
    """Rank over Q(i) of a matrix of pairs (re, im) of integers or Fractions."""
    return len(gaussian_rref(matrix)[1])


def gaussian_kernel(matrix: Sequence[Sequence[Gauss]], columns: int) -> list[list[Gauss]]:
    """The null-space basis over Q(i) of the reduced echelon form, one vector per free column."""
    _require_width(matrix, columns)
    reduced, pivots = gaussian_rref(matrix)
    basis = []
    for free in (column for column in range(columns) if column not in pivots):
        vector = [(Fraction(0), Fraction(0))] * columns
        vector[free] = (Fraction(1), Fraction(0))
        for row, pivot in zip(reduced, pivots, strict=True):
            vector[pivot] = (-row[free][0], -row[free][1])
        basis.append(vector)
    return basis


def _require_width(matrix: Sequence[Sequence[object]], columns: int) -> None:
    if any(len(row) != columns for row in matrix):
        raise ValueError(f"a row does not have {columns} entries")


def _rational(value: Fraction | int) -> flint.fmpq:
    return flint.fmpq(value.numerator, value.denominator)


def _fraction(value: flint.fmpq) -> Fraction:
    return Fraction(int(value.p), int(value.q))


def _random_matrix(rng: random.Random) -> Matrix:
    """A rows x columns integer product of rank at most inner, so every rank up to min(rows, columns) occurs."""
    rows, columns = rng.randint(1, 12), rng.randint(1, 12)
    inner = rng.randint(0, min(rows, columns))
    left = [[rng.randint(-ENTRY_RANGE, ENTRY_RANGE) for _ in range(inner)] for _ in range(rows)]
    right = [[rng.randint(-ENTRY_RANGE, ENTRY_RANGE) for _ in range(columns)] for _ in range(inner)]
    return [[sum(left[r][k] * right[k][c] for k in range(inner)) for c in range(columns)] for r in range(rows)]


def _zero_divisor_matrices() -> list[Matrix]:
    """D L_v for Cayley-frame zero divisors of A_4 and their brackets in A_5, nullity 4, 8 and 12."""
    from d_locus_nullity import bracket, frame_spaces, integer_rows, left_rational, zero_divisor

    matrices = []
    for seed in range(3):
        a = zero_divisor(10_000 + seed)
        span, annihilator = frame_spaces(a)
        matrices.append(integer_rows(left_rational(16, a)))
        for b in (span[2], annihilator[0], zero_divisor(20_000 + seed)):
            matrices.append(integer_rows(left_rational(32, bracket(a, b))))
    return matrices


def _compare(matrix: Matrix) -> tuple[int, int]:
    from moreno_stiefel_nullity import PRIME, SECOND_PRIME
    from moreno_stiefel_nullity import rank_mod as fraction_rank_mod
    from moreno_stiefel_nullity import rational_kernel as fraction_kernel

    for prime in (PRIME, SECOND_PRIME):
        rank = rank_mod(matrix, prime)
        if rank != fraction_rank_mod(matrix, prime):
            raise SystemExit(f"exact_rank: rank modulo {prime} differs on {matrix}")
    basis = rational_kernel(matrix)
    if basis != fraction_kernel(matrix) or not all(type(value) is Fraction for vector in basis for value in vector):
        raise SystemExit(f"exact_rank: rational kernel differs on {matrix}")
    return rank, len(basis)


def _gaussian_product(left: Sequence[Sequence[Gauss]], right: Sequence[Sequence[Gauss]]) -> list[list[Gauss]]:
    return [
        [
            (
                sum((a[0] * b[0] - a[1] * b[1] for a, b in zip(row, column, strict=True)), Fraction(0)),
                sum((a[0] * b[1] + a[1] * b[0] for a, b in zip(row, column, strict=True)), Fraction(0)),
            )
            for column in zip(*right, strict=True)
        ]
        for row in left
    ]


def _gaussian_factor(rng: random.Random, height: int, width: int) -> list[list[Gauss]]:
    """A height x width matrix, height at most width, that starts with the identity, so its rank is height."""
    return [
        [
            (Fraction(int(row == column)), Fraction(0))
            if column < height
            else (Fraction(rng.randint(-ENTRY_RANGE, ENTRY_RANGE)), Fraction(rng.randint(-ENTRY_RANGE, ENTRY_RANGE)))
            for column in range(width)
        ]
        for row in range(height)
    ]


def _check_gaussian(factors: tuple[list[list[Gauss]], list[list[Gauss]]]) -> int:
    """The transpose of the first factor times the second: a matrix whose rank is their common height."""
    inner, columns = len(factors[1]), len(factors[1][0])
    matrix = _gaussian_product(list(zip(*factors[0], strict=True)), factors[1])
    kernel = gaussian_kernel(matrix, columns)
    if gaussian_rank(matrix) != inner or len(kernel) != columns - inner:
        raise SystemExit(f"exact_rank: a Gaussian matrix of rank {inner} reads {gaussian_rank(matrix)}")
    zero = (Fraction(0), Fraction(0))
    if kernel and any(x != zero for row in _gaussian_product(matrix, list(zip(*kernel, strict=True))) for x in row):
        raise SystemExit("exact_rank: a Gaussian kernel vector is no kernel vector")
    integers = [[int(re) for re, _ in row] for row in matrix]
    basis = kernel_mod(integers, columns, 32009)
    if len(basis) != columns - rank_mod(integers, 32009) or any(
        sum(a * b for a, b in zip(row, vector, strict=True)) % 32009 for row in integers for vector in basis
    ):
        raise SystemExit("exact_rank: a kernel modulo 32009 fails")
    return inner


def self_test() -> str:
    import parallel

    rng = random.Random(SELF_TEST_SEED)
    matrices = [_random_matrix(rng) for _ in range(RANDOM_MATRICES)]
    matrices += [[[0] * 5 for _ in range(3)], [[1, 2], [2, 4]], *_zero_divisor_matrices()]
    results = parallel.ordered_map(_compare, matrices, min_items=2)
    ranks = sorted({rank for rank, _ in results})
    nullities = sorted({nullity for _, nullity in results})
    factors = []
    for index in range(GAUSSIAN_MATRICES):
        inner = 1 + index % 8
        rows, columns = inner + rng.randint(0, 3), inner + rng.randint(0, 3)
        order = rng.sample(range(columns), columns)
        right = [[row[column] for column in order] for row in _gaussian_factor(rng, inner, columns)]
        factors.append((_gaussian_factor(rng, inner, rows), right))
    gaussian = sorted(set(parallel.ordered_map(_check_gaussian, factors, min_items=2)))
    return (
        f"exact_rank: {len(matrices)} matrices agree; ranks {ranks}, nullities {nullities}; "
        f"{len(factors)} Gaussian matrices of ranks {gaussian}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true", required=True)
    parser.parse_args()
    print(self_test())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
