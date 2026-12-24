"""Counts of the k-potents: the retained record, published quaternion values and the verifier."""

from __future__ import annotations

import json
from pathlib import Path

import cd_potent_counts as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-potent-counts/result.json"


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def test_retained_record_passes_its_verifier() -> None:
    record.verify(json.loads(RECORD.read_text()))


@pytest.mark.parametrize(("p", "count"), [(3, 8), (5, 20), (7, 282), (11, 110), (13, 912)])
def test_quaternions_of_least_exponent_four_match_flaut_and_baias(p: int, count: int) -> None:
    require(record.formula(4, p, 4) - record.formula(4, p, 2) == count)


@pytest.mark.parametrize("p", [3, 5, 7, 11, 13])
def test_quaternions_of_least_exponent_three_match_flaut_and_baias(p: int) -> None:
    require(record.formula(4, p, 3) - record.formula(4, p, 2) == 2 * p * p + 2 * p + 1)


def test_verifier_rejects_a_changed_count() -> None:
    data = json.loads(RECORD.read_text())
    data["rows"][5]["count"] += 1
    with pytest.raises(AssertionError, match="count off the formula"):
        record.verify(data)


@pytest.mark.parametrize(("key", "value"), [("formula", 999999), ("dimension", 8)])
def test_verifier_rejects_a_changed_control(key: str, value: int) -> None:
    data = json.loads(RECORD.read_text())
    data["flipped_table"][0][key] = value
    with pytest.raises(AssertionError):
        record.verify(data)
