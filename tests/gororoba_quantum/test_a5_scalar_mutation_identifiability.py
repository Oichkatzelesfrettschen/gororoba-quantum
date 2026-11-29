"""Bounded checks of the scalar-mutation identifiability record script: one exact item each, with its mutant."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_scalar_mutation_identifiability as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_non_pure_witness_counts_the_ordinary_blocks_at_q_equal_t() -> None:
    expect(record.witness_item(("mut", Fraction(2), Fraction(2)))["complex_nullity"], 15)
    expect(record.witness_item(("mut", Fraction(1), Fraction(1)))["complex_nullity"], 16)
    expect(record.witness_item(("flip", Fraction(1), Fraction(1)))["complex_nullity"] != 16, True)


def test_witness_gram_trace_is_32_plus_unit_trace_over_q_squared() -> None:
    expect(record.witness_item(("mut", Fraction(1, 2), Fraction(3)))["gram_trace"], str(32 + Fraction(19, 2) / 9))


def test_kernel_vector_sign_follows_the_cd_core_convention() -> None:
    expect(record.kernel_vector_residual("mut", Fraction(2), 1), 0)
    expect(record.kernel_vector_residual("mut", Fraction(2), -1) > 0, True)


def test_basis_associator_is_t_squared_minus_one() -> None:
    expect(record.associator("mut", Fraction(2))[2], Fraction(3))
    expect(record.associator("twist", Fraction(1))[2], Fraction(-18, 25))


def test_vanishing_forms_are_independent() -> None:
    forms = record.vanishing_forms()
    expect(record.form_rank(forms), 156)
    expect(record.form_rank([*forms[:-1], forms[1]]), 155)


def test_unsigned_product_coordinates_keep_rank_and_fail_to_vanish() -> None:
    tensors = record.zero_tensors()
    expect(len(tensors), 40)
    expect(record.form_violations(record.vanishing_forms(), tensors), 0)
    expect(record.form_violations(record.unsigned_forms(), tensors) > 0, True)


def record_copy() -> dict[str, object]:
    path = ROOT / "docs" / "evidence" / "a5-scalar-mutation-identifiability" / "result.json"
    return json.loads(path.read_text())


def test_validate_rejects_a_moved_twist_trace() -> None:
    result = record_copy()
    result["claim9_twist_gram_traces"]["e2"] = "32"  # type: ignore[index]
    with pytest.raises(SystemExit, match="I9"):
        record.validate(result)


def test_validate_rejects_an_empty_kernel_vector_section() -> None:
    result = record_copy()
    result["claim6_kernel_vector_residual"] = {}
    with pytest.raises(SystemExit, match="I6"):
        record.validate(result)


def test_validate_accepts_the_retained_record() -> None:
    record.validate(record_copy())
