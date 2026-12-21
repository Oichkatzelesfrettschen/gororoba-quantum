"""Nullity of left multiplication through the Cayley-Dickson zero-divisor criterion.

Over an ordered field the levels up to 3 have no left zero divisors (Lean
`CayleyDickson.Tower.eq_zero_of_mul_eq_zero_of_le_three`), so a nonzero operand of
dimension 1 to 8 has nullity 0. A nonzero sedenion (a, b) has nullity 4 exactly when
both halves are pure, orthogonal and of equal nonzero norm, and nullity 0 otherwise
(Lean `CayleyDickson.Tower.finrank_ker_mulLeft_mk_eq_four_iff` and
`CayleyDickson.Tower.finrank_ker_mulLeft_mk_eq_zero_or_four`, Biss-Dugger-Isaksen
Proposition 12.1), in gororoba-math `lean/GororobaMath/CayleyDickson/SedenionCriterion.lean`.
The criterion reads 16 coordinates in place of an exact rank of the 16 x 16 matrix L_x.
The theorems need nonnegative squares. Over the complex numbers the algebras of dimension
2 to 8 split and carry zero divisors; over a finite field of odd order the algebras of
dimension 4 and 8 always split, and the dimension-2 algebra splits when -1 is a square.
The rational functions take rational operands only.

Over the prime field F_p, p odd, the levels 0 to 3 fold to three cases: the zero operand
has nullity equal to its dimension, a nonzero operand of norm sum(x_i^2) = 0 has nullity
half its dimension (Lean `CayleyDickson.Tower.two_mul_finrank_ker_mulLeft_of_dot_self_eq_zero`
in gororoba-math `lean/GororobaMath/CayleyDickson/SplitNullCone.lean`), and an operand of
nonzero norm has nullity 0, since `normInv x * (x * y) = y` (Lean
`CayleyDickson.Tower.normInv_mul_mul_of_le_three` in
`lean/GororobaMath/CayleyDickson/AlternativeIdentities.lean`). The mod-p functions take
integer operands, read as residues, and a modulus given as an int or as an `OddPrime`,
which runs the primality test once for a batch over one field.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from cd_core import ExactScalar, left_mult_matrix_exact

FOLDED_DIMENSIONS = frozenset({1, 2, 4, 8, 16})
SPLIT_DIMENSIONS = frozenset({1, 2, 4, 8})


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


# The twelve prime bases up to 37 decide primality below 3.1e23 (Sorenson and Webster,
# Math. Comp. 86 (2017), doi 10.1090/mcom/3134); the moduli stop at 2**64, as in cd_kernel.
_WITNESSES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def _is_prime(n: int) -> bool:
    for q in _WITNESSES:
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _WITNESSES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _odd_prime(modulus: int) -> int:
    if (
        isinstance(modulus, bool)
        or not isinstance(modulus, int)
        or not 3 <= modulus < 1 << 64
        or not _is_prime(modulus)
    ):
        raise ValueError(f"modulus {modulus!r} must be an odd prime below 2**64")
    return modulus


@dataclass(frozen=True)
class OddPrime:
    """An odd prime below 2**64, tested once at construction; the mod-p functions skip the test for it."""

    value: int

    def __post_init__(self) -> None:
        _odd_prime(self.value)


def _residues(vector: Sequence[int], modulus: int | OddPrime) -> tuple[list[int], int]:
    prime = modulus.value if isinstance(modulus, OddPrime) else _odd_prime(modulus)
    dim = len(vector)
    if dim not in SPLIT_DIMENSIONS:
        raise ValueError(f"dimension {dim} lies outside levels 0 to 3")
    for index, value in enumerate(vector):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"coordinate {index} must be int, got {value!r}")
    return [value % prime for value in vector], prime


def left_nullity_folded_mod_p(vector: Sequence[int], modulus: int | OddPrime) -> int:
    """Nullity of L_x over F_p at levels 0 to 3: the dimension at 0, half of it on the null cone, else 0."""
    values, prime = _residues(vector, modulus)
    dim = len(values)
    if not any(values):
        return dim
    if sum(x * x for x in values) % prime:
        return 0
    return dim // 2


def left_nullity_generic_mod_p(vector: Sequence[int], modulus: int | OddPrime) -> int:
    """Nullity of L_x by Gaussian elimination over F_p; the control of the mod-p fold."""
    values, prime = _residues(vector, modulus)
    dim = len(values)
    matrix = left_mult_matrix_exact(dim, values)
    if any(entry.denominator != 1 for row in matrix for entry in row):
        raise ValueError("left multiplication of integer residues gave a non-integral entry")
    rows = [[entry.numerator % prime for entry in row] for row in matrix]
    rank = 0
    for column in range(dim):
        pivot = next((row for row in range(rank, dim) if rows[row][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        lead = rows[rank]
        inverse = pow(lead[column], -1, prime)
        for row in rows[rank + 1 :]:
            factor = row[column] * inverse % prime
            if factor:
                for k in range(column, dim):
                    row[k] = (row[k] - factor * lead[k]) % prime
        rank += 1
    return dim - rank


def null_cone_mutant_mod_p(vector: Sequence[int], modulus: int | OddPrime) -> int:
    """The mod-p fold with the null cone read as invertible; a known-bad control for the tests."""
    values, _ = _residues(vector, modulus)
    return len(values) if not any(values) else 0


def nullity_pair_mod_p(item: tuple[Sequence[int], int | OddPrime]) -> tuple[int, int]:
    """(folded, generic) nullity of one operand over F_p, for a pooled comparison."""
    vector, modulus = item
    return left_nullity_folded_mod_p(vector, modulus), left_nullity_generic_mod_p(vector, modulus)


def mutant_pair_mod_p(item: tuple[Sequence[int], int | OddPrime]) -> tuple[int, int]:
    """(mutant, generic) nullity of one operand over F_p, for a pooled comparison."""
    vector, modulus = item
    return null_cone_mutant_mod_p(vector, modulus), left_nullity_generic_mod_p(vector, modulus)
