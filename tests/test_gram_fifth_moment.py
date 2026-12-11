"""Small controls for the limiting Gram transfer."""

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/evidence/cd-gram-wick-transfer"))
import fifth_moment as fifth  # noqa: E402


def test_kernel_order_and_row_partition() -> None:
    seen = set()
    for kernel, groups in fifth.graph(8):
        fifth.wick.require(sum(rows.bit_count() for _, rows in groups) == 8, "Gram transfer control failed")
        mask = 0
        for child, rows in groups:
            fifth.wick.require(child == kernel or child in seen, "Gram transfer control failed")
            mask |= rows
        fifth.wick.require(mask == 255, "Gram transfer control failed")
        seen.add(kernel)
    fifth.wick.require(len(seen) == 16, "Gram transfer control failed")


def test_pairing_and_unpaired_mutant() -> None:
    fifth.wick.require(fifth.limit((0, 0)) == 1, "Gram transfer control failed")
    with pytest.raises(ValueError, match="invalid pairing"):
        fifth.limit((0, 1))


def test_cap_uses_the_fourth_moment() -> None:
    fifth.wick.require(
        fifth.hankel_cap(Fraction(2216, 155)) == Fraction(5520797, 120125), "Gram transfer control failed"
    )
    fifth.wick.require(fifth.hankel_cap(Fraction(14)) != Fraction(5520797, 120125), "Gram transfer control failed")


def test_doublings_and_small_words() -> None:
    fifth.check_signs()
    fifth.wick.require(fifth.limit((0, 1, 0, 1)) == 0, "crossing")
    fifth.wick.require([fifth.moment(k) for k in (1, 2, 3)] == [1, 2, 5], "known moments")
    for word in fifth.wick.gram.pairings(3):
        fifth.wick.require(fifth.limit(word) == fifth.limit(fifth.representative(word)), "orbit")
