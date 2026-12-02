"""Bounded checks of the twist-moment record script: one exact item each, with its mutant."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_twist_moments as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_phi_has_full_rank_at_dimension_8_and_its_mutant_does_not() -> None:
    expect(record.phi_rank(8), 28)
    expect(record.phi_rank(8, mutant=True) < 28, True)


def test_unit_moments_at_bt() -> None:
    u, v = record.unit_operator(1, "bt"), record.unit_operator(2, "bt")
    ut, vt = record.transpose(u), record.transpose(v)
    expect(record.trace(record.compose(ut, u)), {0: Fraction(2), 2: Fraction(30)})
    expect(record.trace(record.compose(u, v)), {})
    expect(record.trace(record.compose(ut, u, vt, v)), {0: Fraction(1), 2: Fraction(2), 4: Fraction(29)})


def test_twist_unit_gram_traces() -> None:
    u = record.unit_operator(2, "q1")
    expect(record.trace(record.compose(record.transpose(u), u)), {0: Fraction(776, 25)})


def test_separation_detects_a_common_real_root() -> None:
    expect(record.separation([{0: Fraction(1)}, {0: Fraction(1), 2: Fraction(1)}])["separates"], True)
    expect(record.separation([{1: Fraction(1)}, {1: Fraction(-1), 2: Fraction(1)}])["separates"], False)


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("t2_rank", "rank"), 495),
        (("t5_moments", "M4", "q1", "separates"), False),
        (("t1_gram_form", "q1", "equals_prediction"), False),
    ],
)
def test_validate_rejects_a_tampered_record(path: tuple[str, ...], value: object) -> None:
    result = json.loads((ROOT / "docs" / "evidence" / "a5-twist-moments" / "result.json").read_text())
    record.validate(result)
    node = result
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    with pytest.raises(SystemExit):
        record.validate(result)
