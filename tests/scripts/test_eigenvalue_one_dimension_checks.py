"""Contracts of the exact dimensions of the eigenspace of eigenvalue 1."""

from __future__ import annotations

import eigenvalue_one_dimension_checks as checks
import pytest


def test_witnesses_realize_the_reported_dimensions() -> None:
    if sorted(checks.witnesses().values()) != [4, 8, 12, 16, 24, 32]:
        raise AssertionError("dimensions of Eig_1 in A_5")


def test_each_element_keeps_its_dimension() -> None:
    if checks.witnesses()["e1+e2+e9+e24"] != 12 or checks.doubled((1, 2, 12, 25)) != (8, 16):
        raise AssertionError("the dimension belongs to another element")


def test_level_six_reach() -> None:
    if checks.level_six() != {"reached": [8, 16, 24, 32, 48, 64], "not_reached": [4, 12, 20, 28, 36, 40, 44, 56]}:
        raise AssertionError("dimensions reached in A_6")


def test_doubling_formula_fails_off_the_complement() -> None:
    result = checks.failed_composition()
    if result["eig_one_of_double"] == result["predicted"]:
        raise AssertionError("the formula holds outside its hypothesis")


def test_a_changed_polynomial_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(checks.WITNESSES, (1, 2, 3, 17), (((-4, 1), 12), ((8, -8, 1), 10)))
    with pytest.raises(AssertionError, match="characteristic polynomial"):
        checks.witnesses()
