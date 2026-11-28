"""Bounded checks of the normal-form type-rule record script: exact items at rational alpha, one mutant each."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_type_rule_normal_form as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_j_k_commutes_off_the_plane_and_its_mutant_does_not() -> None:
    expect(record.point_item(("i+k", -1))["j_commutes_with_all_31"], True)
    expect(record.point_item(("i+k", 1))["j_commutes_with_all_31"], False)


def test_commutant_and_common_kernel_follow_the_plane() -> None:
    off, on = record.point_item(("i+k", -1)), record.point_item(("1", -1))
    expect((off["dim_a"], off["commutant"]), (2, 2))
    expect((on["dim_a"], on["commutant"]), (4, 4))


def test_zero_first_half_point_has_commutant_four() -> None:
    row = record.point_item((record.ZERO_FIRST_HALF, -1))
    expect((row["kernel"], row["dim_a"], row["commutant"]), (8, 4, 4))


def test_perturbed_frame_leaves_the_kernel() -> None:
    expect(record.upper_bound_item(1)["frame_in_kernel"], False)


def test_case_two_control_has_kernel_twelve() -> None:
    expect(record.point_item(("i", -1))["kernel"], 12)


def test_product_identities_hold() -> None:
    expect(all(record.product_item(0).values()), True)


def test_validate_rejects_a_failing_unit() -> None:
    row = {"generators": 8, "rank_at_point": 8, "ly_f_nonzero": 0, "ly_jf_nonzero": 0, "units_failing": 1}
    with pytest.raises(SystemExit, match="J_k commutes"):
        record.validate({"kernel": {"generic perp -1": row, "plane perp -1": row}})
