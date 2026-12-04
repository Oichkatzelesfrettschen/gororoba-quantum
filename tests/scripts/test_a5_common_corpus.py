"""Bounded checks of the common-corpus record script: one exact item each, with its mutant."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_common_corpus as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_sign_rows_count_the_negative_entries() -> None:
    expect(record.minus_count(record.sign_rows(record.A5)), 496)
    expect(record.minus_count(record.sign_rows(record.A5, record.flipped_sign)) in (495, 497), True)


def test_kernel_of_the_two_term_zero_divisor_and_its_sign_mutant() -> None:
    plain = record.operand_item(("e1+e10", "plain"))
    expect((plain["left_nullity"], plain["right_nullity"], plain["nonzero_kernel_products"]), (8, 8, 0))
    expect(record.operand_item(("e1+e10", "flip"))["left_nullity"], 9)


def test_twins_share_the_kernel_and_differ_in_gram_trace() -> None:
    half = record.twin_item(("e1+e10", "1/2"))
    double = record.twin_item(("e1+e10", "2"))
    expect((half["same_left_kernel"], double["same_left_kernel"]), (True, True))
    expect((half["gram_trace"], double["gram_trace"]), ("19", "244"))


def test_indefinite_twist_moves_the_kernel_and_keeps_the_trace() -> None:
    expect(record.twin_item(("e1+e10", "indefinite")), {"gram_trace": "64", "same_left_kernel": False})


def test_kernel_basis_is_primitive_and_reduced() -> None:
    expect(record.primitive([record.Fraction(1, 2), record.Fraction(-3, 4)]), [2, -3])
    rows = [[record.Fraction(1), record.Fraction(2)], [record.Fraction(2), record.Fraction(4)]]
    expect(record.kernel(rows), [[-2, 1]])
