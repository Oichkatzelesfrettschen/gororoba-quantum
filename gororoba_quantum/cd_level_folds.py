"""Nullity of left multiplication through the Cayley-Dickson zero-divisor criterion.

Over an ordered field the levels up to 3 have no left zero divisors (Lean
`CayleyDickson.Tower.eq_zero_of_mul_eq_zero_of_le_three`), so a nonzero operand of
dimension 1 to 8 has nullity 0. A nonzero sedenion (a, b) has nullity 4 exactly when
both halves are pure, orthogonal and of equal nonzero norm, and nullity 0 otherwise
(Lean `CayleyDickson.Tower.finrank_ker_mulLeft_mk_eq_four_iff` and
`CayleyDickson.Tower.finrank_ker_mulLeft_mk_eq_zero_or_four`, Biss-Dugger-Isaksen
Proposition 12.1). The theorems are gororoba-math
`lean/GororobaMath/CayleyDickson/SedenionCriterion.lean`, sha256
a3a245b1956a6a19eddb318e13c7b525fbf22d6ffcdd713785968f636204282a, at commit
1865b8848fdbecf84a53530855b9d9e3ea20b9f1. The criterion reads 16 coordinates in place
of an exact rank of the 16 x 16 matrix L_x. The theorems need nonnegative squares. Over
the complex numbers the algebras of dimension 2 to 8 split and carry zero divisors; over
a finite field of odd order the algebras of dimension 4 and 8 always split, and the
dimension-2 algebra splits when -1 is a square. These functions take rational operands
only.
"""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from cd_core import ExactScalar, left_mult_matrix_exact

FOLDED_DIMENSIONS = frozenset({1, 2, 4, 8, 16})


def _rational(vector: Sequence[ExactScalar]) -> list[Fraction]:
    dim = len(vector)
    if dim not in FOLDED_DIMENSIONS:
        raise ValueError(f"dimension {dim} lies outside levels 0 to 4")
    for index, value in enumerate(vector):
        if isinstance(value, bool) or not isinstance(value, int | Fraction):
            raise ValueError(f"coordinate {index} must be int or Fraction, got {value!r}")
    return [Fraction(value) for value in vector]


def left_nullity_folded(vector: Sequence[ExactScalar]) -> int:
    """Nullity of L_x by the criterion; the zero operand has nullity equal to its dimension."""
    values = _rational(vector)
    dim = len(values)
    if not any(values):
        return dim
    if dim < 16:
        return 0
    a, b = values[:8], values[8:]
    norm_a = sum(x * x for x in a)
    criterion = (
        a[0] == 0
        and b[0] == 0
        and sum(x * y for x, y in zip(a, b, strict=True)) == 0
        and norm_a == sum(y * y for y in b)
        and norm_a != 0
    )
    return 4 if criterion else 0


def left_nullity_generic(vector: Sequence[ExactScalar]) -> int:
    """Nullity of L_x by exact Gaussian elimination over the rationals; the control of the criterion."""
    values = _rational(vector)
    dim = len(values)
    rows = [list(row) for row in left_mult_matrix_exact(dim, values)]
    rank = 0
    for column in range(dim):
        pivot = next((row for row in range(rank, dim) if rows[row][column] != 0), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        lead = rows[rank]
        for row in rows[rank + 1 :]:
            factor = row[column] / lead[column]
            if factor:
                for k in range(column, dim):
                    row[k] -= factor * lead[k]
        rank += 1
    return dim - rank


def orthogonality_mutant(vector: Sequence[ExactScalar]) -> int:
    """The criterion without its orthogonality condition; a known-bad control for the tests."""
    values = _rational(vector)
    if len(values) != 16:
        raise ValueError("the mutant covers sixteen coordinates only")
    a, b = values[:8], values[8:]
    norm_a = sum(x * x for x in a)
    return 4 if a[0] == 0 and b[0] == 0 and norm_a == sum(y * y for y in b) and norm_a else 0


def mutant_pair(vector: Sequence[ExactScalar]) -> tuple[int, int]:
    """(mutant, generic) nullity of one sedenion, for a pooled comparison."""
    return orthogonality_mutant(vector), left_nullity_generic(vector)


def nullity_pair(vector: Sequence[ExactScalar]) -> tuple[int, int]:
    """(folded, generic) nullity of one operand, for a pooled comparison."""
    return left_nullity_folded(vector), left_nullity_generic(vector)
