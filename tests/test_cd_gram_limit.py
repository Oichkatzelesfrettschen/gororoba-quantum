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
