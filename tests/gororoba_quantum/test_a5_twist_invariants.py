"""Bounded checks of the twist-invariant record script: one exact item each, with its mutant."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_twist_invariants as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_phi_block_form_at_level_3_and_its_mutant() -> None:
    good, bad = record.phi_structure((3, False)), record.phi_structure((3, True))
    expect((good["cross_entries"], good["diagonal_block_is_j_minus_i"]), (0, True))
    expect((good["off_diagonal_block_identity_mod_2"], good["det_j_minus_i"], good["rank"]), (True, 6, 28))
    expect((bad["off_diagonal_block_identity_mod_2"], bad["rank"] < 28), (False, True))


def test_j_is_zero_at_a_scalar_and_positive_on_a_definite_twist() -> None:
    expect(record.invariant(8, record.twist("scalar:2", 8))["J"], "0")
    expect(record.invariant(8, record.twist("two_value_half", 8))["J"], "8")
    expect(record.invariant(8, record.twist("two_value_half", 8))["J_S"], "0")


def test_s_is_half_the_commutator_norm() -> None:
    s, _, half = record.unit_invariants(8, 2, record.twist("tridiagonal", 8))
    expect((s == half, s == 2 * half), (True, False))


@pytest.mark.parametrize(
    ("section", "index", "key", "value"),
    [
        ("r_phi", 4, "rank", 495),
        ("j4_twists", 3, "J", "0"),
        ("j3_scalar", 0, "J", "1"),
        ("r_phi_mutant", 3, "rank", 302),
        ("j6_commuting_block", 0, "e1", False),
    ],
)
def test_validate_rejects_a_tampered_record(section: str, index: int, key: str, value: object) -> None:
    result = json.loads((ROOT / "docs" / "evidence" / "a5-twist-invariants" / "result.json").read_text())
    record.validate(result)
    result[section][index][key] = value
    with pytest.raises(SystemExit):
        record.validate(result)
