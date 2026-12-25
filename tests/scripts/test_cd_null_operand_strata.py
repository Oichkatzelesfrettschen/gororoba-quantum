"""Nullity strata of null operands: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

import cd_null_operand_strata as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-null-operand-strata/result.json"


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


def test_rule_holds_over_the_field_of_five_elements() -> None:
    """A prime outside the record, every family, with the next value of the draw."""
    rng = random.Random(record.resolve(f"{record.DRAW}#41")[0])
    for family in record.FAMILIES:
        for _ in range(12):
            x = record.operand(rng, family, 5, 2)
            if x is not None:
                pair = 16 - record.rank(record.matrix(x), 5), record.rank(record.generators(x), 5)
                require(record.RULE[record.case(x, 5)] == pair)


def test_real_pure_operand_has_half_the_alternator() -> None:
    """i + e_1: the eigenspace of L_w^T L_w for N(w) = 1 has dimension 16."""
    require(record.exact_pair({0: (0, 1), 1: (1, 0)}) == {"nullity": 8, "generators": 2})


@pytest.mark.parametrize(
    ("part", "value"),
    [
        ("schema", "x"),
        ("draw", ""),
        ("pfaffian_constants", [-4, 4]),
        ("bivector_rank", 20),
        ("seed_failures", 1),
        ("samples", []),
        ("exact", {}),
        ("counterexample", {"half_multiplicity": 8, "nullity": 8}),
    ],
)
def test_verifier_rejects_a_changed_part(part: str, value: object) -> None:
    data = load()
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)


@pytest.mark.parametrize(("key", "value"), [("nullity", 8), ("generators", 1), ("draws", 89), ("case", "unknown")])
def test_verifier_rejects_a_changed_count(key: str, value: object) -> None:
    data = load()
    data["samples"][0]["counts"][0][key] = value
    with pytest.raises(AssertionError):
        record.verify(data)


def test_pfaffian_of_the_form_at_two_units() -> None:
    form = record.associator_form()
    value = {(u, v): form.get((1, 2, u, v), 0) for u in range(1, 8) for v in range(1, 8)}
    nonzero = {pair: number for pair, number in value.items() if number}
    if nonzero != {(4, 7): -2, (7, 4): 2, (5, 6): 2, (6, 5): -2}:
        raise AssertionError(nonzero)
    pfaffian = value[4, 5] * value[6, 7] - value[4, 6] * value[5, 7] + value[4, 7] * value[5, 6]
    if pfaffian != -4:
        raise AssertionError(pfaffian)


def test_verifier_rejects_a_split_count() -> None:
    data = load()
    entry = data["samples"][0]["counts"][0]
    entry["draws"] -= 1
    data["samples"][0]["counts"].append({**entry, "draws": 1})
    with pytest.raises(AssertionError, match="one entry a case"):
        record.verify(data)


def test_verifier_bounds_the_failures_by_the_draws() -> None:
    data = load()
    data["samples"][0]["unrestricted_failures"] = record.DRAWS + 1
    with pytest.raises(AssertionError, match="failures in"):
        record.verify(data)


def test_verifier_demands_a_failure_of_the_unrestricted_rule() -> None:
    data = load()
    for row in data["samples"]:
        row["unrestricted_failures"] = 0
    with pytest.raises(AssertionError, match="pure operands"):
        record.verify(data)
