"""Bounded checks of the scalar-mutation record script: one exact item each, with its mutant."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_scalar_mutation as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_mutation_keeps_the_real_kernel_and_t_zero_moves_it() -> None:
    x = record.vector({1: 1, 10: 1})
    expect(record.same_kernel(record.left(x, Fraction(1)), record.left(x, Fraction(-3))), True)
    expect(record.same_kernel(record.left(x, Fraction(1)), record.left(x, Fraction(0))), False)


def test_compression_scales_on_the_kernel_and_not_with_e0() -> None:
    expect(record.compression_item(("e1+e10", Fraction(2), False))["scaled"], True)
    expect(record.compression_item(("e1+e10", Fraction(2), True))["scaled"], False)


def test_conjugation_reverses_the_parameter() -> None:
    expect(record.conjugation_item((Fraction(2), -1)), 0)
    expect(record.conjugation_item((Fraction(2), 1)) > 0, True)


def test_gram_trace_of_a_unit_is_two_plus_thirty_t_squared() -> None:
    expect(record.gram_item((5, Fraction(2)))["trace"], "122")


def test_non_pure_complex_zero_divisor_loses_its_kernel() -> None:
    expect(record.complex_item(("1+ie1", Fraction(1)))["complex_nullity"], 16)
    expect(record.complex_item(("1+ie1", Fraction(1, 2)))["complex_nullity"], 1)


def record_copy() -> dict[str, object]:
    path = ROOT / "docs" / "evidence" / "a5-scalar-mutation" / "result.json"
    return json.loads(path.read_text())


def test_validate_rejects_a_moved_kernel() -> None:
    result = record_copy()
    result["kernels"]["e1+e10"]["left_same"]["1/2"] = False  # type: ignore[index]
    with pytest.raises(SystemExit, match="ker L"):
        record.validate(result)


def test_validate_rejects_a_missing_row() -> None:
    result = record_copy()
    del result["kernels"]["e1+e10"]  # type: ignore[attr-defined]
    with pytest.raises(SystemExit, match="kernels: exactly the expected rows"):
        record.validate(result)


def test_validate_rejects_a_stored_prediction_that_differs() -> None:
    result = record_copy()
    result["prediction_held"]["M6"] = True  # type: ignore[index]
    with pytest.raises(SystemExit, match="outcomes of M1 to M20"):
        record.validate(result)


def test_positive_q_keeps_a_kernel_and_an_indefinite_q_moves_it() -> None:
    x = record.vector({1: 1, 10: 1})
    expect(record.same_kernel(record.left(x, Fraction(1)), record.q_left(x, record.Q_MOVING)), True)
    expect(record.same_kernel(record.left(x, Fraction(1)), record.q_left(x, {10: Fraction(-1)})), False)


def test_pure_left_multiplication_is_congruent_to_its_mutation() -> None:
    expect(record.congruence_item(("VB e3+e20", Fraction(-3))), True)


def test_zero_tensors_satisfy_the_known_forms() -> None:
    rows = record.zero_tensor_rows({1: 1, 18: 1})
    expect(len(rows), 12)
    expect(all(record.annihilated(row) for row in rows), True)


def test_isotope_unit_is_two_sided() -> None:
    expect(record.isotope_item()["unit"], "-e3")


def test_finite_field_point_separates_the_mutations() -> None:
    expect(record.finite_field_item((32029, Fraction(-3), Fraction(-3))), 15)
    expect(record.finite_field_item((32029, Fraction(1), Fraction(2))), 1)
