"""Contracts of the norm defect of the sedenion product and of the two-term frame."""

from __future__ import annotations

import pytest
import sedenion_norm_defect_checks as checks


def test_record_holds() -> None:
    record = checks.record()
    if record["gram_span"] != 22 or record["frame_constant"] != 6:
        raise AssertionError("span of L_a^T L_a or frame constant")


def test_a_changed_defect_entry_is_rejected() -> None:
    matrix = checks.defect_matrix()
    matrix[0][0] += 1
    with pytest.raises(AssertionError, match="norm identity"):
        checks.defect_form(matrix)


def test_a_missing_operand_breaks_the_frame() -> None:
    with pytest.raises(AssertionError, match="frame sum"):
        checks.frame_constant(checks.zero_divisors()[1:])


def test_an_invertible_element_has_no_annihilator_code() -> None:
    with pytest.raises(AssertionError, match="Pauli terms"):
        checks.annihilator_codes([{1: 1, 2: 1}])


def test_a_changed_cross_product_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    rows = checks.cross_matrix()
    rows[0] = [-x if c else x for c, x in enumerate(rows[0])]
    rows[2][0] = -rows[2][0]
    monkeypatch.setattr(checks, "cross_matrix", lambda: rows)
    with pytest.raises(AssertionError, match="square of the cross product"):
        checks.defect_form(checks.defect_matrix())
