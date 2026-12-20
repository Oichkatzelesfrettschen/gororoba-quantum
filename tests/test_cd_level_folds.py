"""The folded zero-divisor criterion against exact ranks of left multiplication."""

from __future__ import annotations

import random
from fractions import Fraction

import pytest

import cd_level_folds as folds
from parallel import ordered_map


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def support_two() -> list[tuple[int, ...]]:
    corpus = []
    for i in range(16):
        for j in range(i + 1, 16):
            for sign in (1, -1):
                vector = [0] * 16
                vector[i], vector[j] = 1, sign
                corpus.append(tuple(vector))
    return corpus


def seeded(seed: int, count: int, dim: int) -> list[tuple[int, ...]]:
    rng = random.Random(seed)
    corpus = []
    for _ in range(count):
        vector = [0] * dim
        for _ in range(rng.randint(1, 4)):
            vector[rng.randrange(dim)] = rng.randint(-2, 2)
        corpus.append(tuple(vector))
    return corpus


CONSTRUCTED = [
    (0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0),
    (0, 1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0),
    (0, 1, 2, 2, 0, 0, 0, 0, 0, 2, -1, 0, 2, 0, 0, 0),
]


def test_folded_nullity_equals_the_exact_rank_at_sixteen() -> None:
    corpus = support_two() + seeded(16, 600, 16) + CONSTRUCTED
    pairs = ordered_map(folds.nullity_pair, corpus)
    require(all(folded == generic for folded, generic in pairs))
    require(sum(folds.left_nullity_folded(vector) == 4 for vector in support_two()) == 84)
    require(all(folds.left_nullity_folded(vector) == 4 for vector in CONSTRUCTED))


@pytest.mark.parametrize("dim", [1, 2, 4, 8])
def test_folded_nullity_equals_the_exact_rank_below_sixteen(dim: int) -> None:
    pairs = ordered_map(folds.nullity_pair, seeded(dim, 200, dim))
    require(all(folded == generic for folded, generic in pairs))


def test_rational_operands_scale_without_changing_the_nullity() -> None:
    for vector in [*CONSTRUCTED, *support_two()[:40]]:
        scaled = [Fraction(value, 3) for value in vector]
        require(folds.left_nullity_folded(scaled) == folds.left_nullity_folded(vector))


def test_dropping_orthogonality_disagrees_with_the_rank() -> None:
    def mutant(vector: tuple[int, ...]) -> int:
        a, b = vector[:8], vector[8:]
        norm_a = sum(x * x for x in a)
        return 4 if a[0] == 0 and b[0] == 0 and norm_a == sum(y * y for y in b) and norm_a else 0

    require(any(mutant(vector) != folds.left_nullity_generic(vector) for vector in support_two()))


def test_other_dimensions_are_refused() -> None:
    with pytest.raises(ValueError, match="outside levels"):
        folds.left_nullity_folded([0] * 32)
