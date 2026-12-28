"""cd doubling formulas: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import cd_doubling_formulas as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-doubling-formulas/result.json"


def load() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(RECORD.read_text())
    return data


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def test_retained_record_passes_its_verifier() -> None:
    record.verify(load())


def test_self_test_passes() -> None:
    record.self_test()


@pytest.mark.parametrize(
    ("part", "value"),
    [
        ("schema", "x"),
        ("formulas", 255),
        ("multiplicative_norm", {"R": 256, "C": 32, "H": 8}),
        ("over_H", []),
        ("maps", {}),
        ("sequences_at_16", {"checked": 256, "carried": 255}),
        ("constant_sequences", {"32": 4, "64": 3}),
        ("zero_products_at_8", {}),
    ],
)
def test_verifier_rejects_a_changed_part(part: str, value: object) -> None:
    data = load()
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)


@pytest.mark.audit
def test_replay_equals_the_record() -> None:
    require(record.record() == load())


def test_mixed_sequence_at_dimension_32() -> None:
    names = tuple(record.DOUBLINGS)
    require(record.carried((*names, names[2])))


def test_pseudo_formula_has_no_map() -> None:
    for formula in record.PSEUDO.values():
        with pytest.raises(AssertionError, match="no map"):
            record.carrying_map(formula)


def test_verifier_rejects_a_changed_map() -> None:
    data = load()
    data["maps"]["ac - db*, a*d + cb"]["conjugate_a"] = True
    with pytest.raises(AssertionError, match="the maps"):
        record.verify(data)


def test_formulas_over_the_reals_and_the_quaternions() -> None:
    pseudo = record.PSEUDO["ac - b*d, da* + bc"]
    require(record.doubles_well((0, pseudo)))
    require(not record.doubles_well((2, pseudo)))
    require(all(record.doubles_well((2, formula)) for formula in record.DOUBLINGS.values()))
