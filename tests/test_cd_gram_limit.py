"""Compare the projected transfer to every small full-kernel pairing."""

import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "docs/evidence" / d) for d in ("cd-gram-limit", "cd-gram-wick-transfer")]
import characters  # noqa: E402
import fifth_moment as full  # noqa: E402
import moments  # noqa: E402

import parallel  # noqa: E402


def test_all_pairings_through_three() -> None:
    for k in range(1, 4):
        for word in full.matchings(k):
            expected = full.limit(word)
            if moments.limit(word) != expected or moments.limit(moments.canonical(word)) != expected:
                raise AssertionError(word)
            opposite = all(word.index(i) % 2 != word.index(i, word.index(i) + 1) % 2 for i in range(k))
            if not opposite and expected:
                raise AssertionError("same-parity pair survives")


def test_crossing_and_cancellation() -> None:
    word = (0, 1, 2, 3) * 2
    if moments.limit(word, 4) != Fraction(-7, 128) or moments.limit(word) != 0:
        raise AssertionError("finite and terminal crossing")
    if characters.character_value(characters.reduce_pairs((0, 1, 2))) != 1:
        raise AssertionError("adjacent cancellation")
    with pytest.raises(ValueError, match="pairing"):
        moments.limit((0, 1))
    with pytest.raises(ValueError, match="bit count"):
        moments.limit((0, 0), -1)


def octonion_word(word: tuple[int, ...]) -> Fraction:
    return moments.limit(word, 3)


def test_octonion_moment_and_cubic_limit() -> None:
    from itertools import permutations

    finite = sum(parallel.ordered_map(octonion_word, full.matchings(4)), Fraction())
    if finite * Fraction(8**4, 8 * 10 * 12 * 14) != 1:
        raise AssertionError("octonion fourth moment")
    values = [characters.character_value(characters.reduce_pairs(p)) for p in permutations(range(3))]
    if sum(values) != 5:
        raise AssertionError("third moment")


def transition_coefficient(t: int) -> int:
    import strata

    matrix = strata.left({3: 1, 20: 1, 12: t, 27: -t})
    poly = (matrix.transpose() * matrix).charpoly()
    if any(poly[i] for i in range(12)):
        raise AssertionError(t)
    return int(poly[12])


def test_transition_coefficient() -> None:
    points = list(range(-32, 33))
    coefficients = parallel.ordered_map(transition_coefficient, points)
    for t, value in zip(points, coefficients, strict=True):
        if value != 2**32 * (t * t - 1) ** 8 * (t * t + 1) ** 12:
            raise AssertionError(t)
