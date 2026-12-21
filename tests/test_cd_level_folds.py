"""The folded zero-divisor criterion against exact ranks of left multiplication."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any

import pytest

import cd_level_folds as folds
from parallel import ordered_map


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def support_two(dim: int, values: tuple[int, ...] = (1,)) -> list[tuple[int, ...]]:
    """Every operand x_i e_i + x_j e_j with x_i in values and x_j in +-values."""
    corpus = []
    for i, j in combinations(range(dim), 2):
        for left, right in product(values, (*values, *(-v for v in values))):
            vector = [0] * dim
            vector[i], vector[j] = left, right
            corpus.append(tuple(vector))
    return corpus


def pure_pairs() -> list[tuple[int, ...]]:
    """Sedenions with two unit coordinates in each pure half, the last one signed."""
    corpus = []
    for (i, j), (k, m), sign in product(combinations(range(1, 8), 2), combinations(range(9, 16), 2), (1, -1)):
        vector = [0] * 16
        vector[i] = vector[j] = vector[k] = 1
        vector[m] = sign
        corpus.append(tuple(vector))
    return corpus


CONSTRUCTED = [
    (0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0),
    (0, 1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0),
    (0, 1, 2, 2, 0, 0, 0, 0, 0, 2, -1, 0, 2, 0, 0, 0),
]


def test_folded_nullity_equals_the_exact_rank_at_sixteen() -> None:
    two = support_two(16)
    corpus = [*two, *pure_pairs(), *CONSTRUCTED, (0,) * 16]
    pairs = ordered_map(folds.nullity_pair, corpus)
    require(all(folded == generic for folded, generic in pairs))
    require(sum(folded == 4 for folded, _ in pairs[: len(two)]) == 84)
    require(all(folded == 4 for folded, _ in pairs[-1 - len(CONSTRUCTED) : -1]))
    require(any(folded == 0 for folded, _ in pairs[len(two) :]))
    require(pairs[-1] == (16, 16))


@pytest.mark.parametrize("dim", [1, 2, 4, 8])
def test_folded_nullity_equals_the_exact_rank_below_sixteen(dim: int) -> None:
    corpus = [(0,) * dim, (1,) * dim, *support_two(dim, (1, 2))] if dim > 1 else [(0,), (1,), (-2,)]
    pairs = ordered_map(folds.nullity_pair, corpus)
    require(all(folded == generic for folded, generic in pairs))


def test_rational_operands_scale_without_changing_the_nullity() -> None:
    for vector in [*CONSTRUCTED, *support_two(16)[:40]]:
        scaled = [Fraction(value, 3) for value in vector]
        require(folds.left_nullity_folded(scaled) == folds.left_nullity_folded(vector))


def test_dropping_orthogonality_disagrees_with_the_rank() -> None:
    pairs = ordered_map(folds.mutant_pair, pure_pairs())
    require(any(mutant != generic for mutant, generic in pairs))


def test_other_dimensions_and_inexact_scalars_are_refused() -> None:
    with pytest.raises(ValueError, match="outside levels"):
        folds.left_nullity_folded([0] * 32)
    with pytest.raises(ValueError, match="int or Fraction"):
        folds.left_nullity_folded([True] + [0] * 15)
    inexact: list[Any] = [0.5, *[0] * 15]
    with pytest.raises(ValueError, match="int or Fraction"):
        folds.left_nullity_folded(inexact)
    with pytest.raises(ValueError, match="sixteen"):
        folds.orthogonality_mutant([0] * 8)


SPLIT_FIELDS = [(3, 1, 1), (5, 1, 1), (3, 4, 33), (3, 8, 2241), (5, 2, 9), (5, 4, 145), (7, 2, 1)]


@pytest.mark.parametrize(("modulus", "dim", "null_count"), SPLIT_FIELDS)
def test_mod_p_fold_equals_the_exact_rank_on_every_vector(modulus: int, dim: int, null_count: int) -> None:
    corpus = [(vector, modulus) for vector in product(range(modulus), repeat=dim)]
    pairs = ordered_map(folds.nullity_pair_mod_p, corpus)
    require(all(folded == generic for folded, generic in pairs))
    null = sum(sum(x * x for x in vector) % modulus == 0 for vector, _ in corpus)
    require(null == null_count)
    for (vector, _), (folded, _) in zip(corpus[1:], pairs[1:], strict=True):
        require(folded == (dim // 2 if sum(x * x for x in vector) % modulus == 0 else 0))
    require(pairs[0] == (dim, dim))


def test_mod_p_mutant_disagrees_with_the_rank_on_the_null_cone() -> None:
    corpus = [(vector, 3) for vector in product(range(3), repeat=4)]
    pairs = ordered_map(folds.mutant_pair_mod_p, corpus)
    require(any(mutant != generic for mutant, generic in pairs))


def test_mod_p_refuses_other_moduli_dimensions_and_scalars() -> None:
    bad_moduli: list[Any] = [2, 9, 1, 0, -3, True, 3.0, 561, 3215031751, (1 << 32) + 1, (1 << 64) + 13]
    for modulus in bad_moduli:
        with pytest.raises(ValueError, match="odd prime"):
            folds.left_nullity_folded_mod_p([1, 0], modulus)
    for prime in (3, 37, 41, (1 << 31) - 1, (1 << 61) - 1, (1 << 64) - 59):
        require(folds.left_nullity_folded_mod_p([1, 0], prime) == 0)
    with pytest.raises(ValueError, match="levels 0 to 3"):
        folds.left_nullity_folded_mod_p([0] * 16, 3)
    with pytest.raises(ValueError, match="must be int"):
        folds.left_nullity_folded_mod_p([True, 0], 3)
    for scalar in (Fraction(1, 2), 0.5):
        inexact: list[Any] = [scalar, 0]
        with pytest.raises(ValueError, match="must be int"):
            folds.left_nullity_folded_mod_p(inexact, 3)


@pytest.mark.parametrize(("modulus", "dim"), [(modulus, dim) for modulus, dim, _ in SPLIT_FIELDS])
def test_checked_modulus_agrees_with_the_int_modulus(modulus: int, dim: int) -> None:
    vectors = list(product(range(modulus), repeat=dim))
    checked = ordered_map(folds.nullity_pair_mod_p, [(vector, folds.OddPrime(modulus)) for vector in vectors])
    unchecked = ordered_map(folds.nullity_pair_mod_p, [(vector, modulus) for vector in vectors])
    require(checked == unchecked)


def test_checked_modulus_skips_the_primality_test(monkeypatch: pytest.MonkeyPatch) -> None:
    prime = (1 << 61) - 1
    checked = folds.OddPrime(prime)

    def refuse(_: int) -> bool:
        raise AssertionError("primality test ran on a checked modulus")

    monkeypatch.setattr(folds, "_is_prime", refuse)
    require(folds.left_nullity_folded_mod_p([1, 0], checked) == 0)
    require(folds.left_nullity_generic_mod_p([1, 0], checked) == 0)
    require(folds.null_cone_mutant_mod_p([1, 0], checked) == 0)
    with pytest.raises(AssertionError, match="checked modulus"):
        folds.left_nullity_folded_mod_p([1, 0], prime)


def test_checked_modulus_refuses_what_the_int_modulus_refuses() -> None:
    bad_moduli: list[Any] = [2, 9, 1, 0, -3, True, 3.0, 561, 3215031751, (1 << 32) + 1, (1 << 64) + 13]
    for modulus in bad_moduli:
        with pytest.raises(ValueError, match="odd prime"):
            folds.OddPrime(modulus)
    require(folds.OddPrime((1 << 64) - 59).value == (1 << 64) - 59)
