"""Bounded checks of the invariant-form record script: one exact item each, with its mutant."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_twist_invariant_form as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_symmetric_form_exists_only_at_a_scalar_twist() -> None:
    expect(record.form_item((3, "scalar:2", False))["dim_symmetric"], 1)
    expect(record.form_item((3, "two_value_half", False))["dim_symmetric"], 0)
    expect(record.form_item((3, "shear", False))["dim_symmetric"], 0)


def test_kernel_mutant_enlarges_the_form_space() -> None:
    expect(record.form_item((3, "scalar:1", True))["dim_symmetric"], 2)


def test_general_forms_see_the_associative_members() -> None:
    expect(record.form_item((2, "scalar:1", False))["dim_general"], 4)
    expect(record.form_item((2, "scalar:-1", False))["dim_general"], 4)
    expect(record.form_item((2, "scalar:2", False))["dim_general"], 1)


def test_reciprocal_twist_of_the_quaternions_carries_a_skew_form() -> None:
    expect(record.form_item((2, "reciprocal:2", False))["dim_symmetric"], 0)
    expect(record.form_item((2, "reciprocal:2", False))["dim_general"], 1)
    expect(record.form_item((2, "reciprocal_rotated", False))["dim_general"], 1)
    expect(record.form_item((2, "three_value", False))["dim_general"], 0)
    expect(record.form_item((3, "reciprocal:2", False))["dim_general"], 0)


def test_variance_ratio_collides_at_one_half_and_nine() -> None:
    expect(record.ratio(Fraction(1, 2)), Fraction(15, 289))
    expect(record.ratio(Fraction(9)), Fraction(15, 289))
    expect(record.partner(Fraction(9)), Fraction(1, 2))
    expect(record.operator_ratio(8, Fraction(3)) == record.ratio(Fraction(9)), False)


def test_pure_cross_kernel_grows_at_a_zero_divisor() -> None:
    expect(record.kernel_item((4, (1,), 1))["pure_cross_nullity"], 1)
    expect(record.kernel_item((4, (1, 10), 5))["pure_cross_nullity"], 5)


@pytest.mark.parametrize(
    ("section", "index", "key", "value"),
    [
        ("f1_scalar", 0, "dim_symmetric", 0),
        ("f2_twists", 3, "dim_symmetric", 1),
        ("f4_mutant", 0, "dim_symmetric", 1),
        ("f5_kernels", 4, "pure_cross_nullity", 1),
        ("g_opposite", 0, "dim_general", 1),
        ("g_reciprocal", 0, "dim_general", 0),
    ],
)
def test_validate_rejects_a_tampered_record(section: str, index: int, key: str, value: object) -> None:
    result = json.loads((ROOT / "docs" / "evidence" / "a5-twist-invariant-form" / "result.json").read_text())
    record.validate(result)
    result[section][index][key] = value
    with pytest.raises(SystemExit):
        record.validate(result)
