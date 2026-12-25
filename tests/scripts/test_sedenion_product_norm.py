"""sedenion product norm: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import sedenion_product_norm as record

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/sedenion-product-norm/result.json"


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
        ("divisors", 167),
        ("with_partner", 167),
        ("chain_squared_norms", [1, 2, 4]),
        ("laplacian", []),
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


def test_partner_product_lies_in_the_set() -> None:
    elements = record.divisors()
    known = set(elements)
    require(len(record.partners(elements)) == 168)
    for p, q in record.partners(elements).items():
        require(tuple(v // 2 for v in record.multiply(p, q)) in known)


def test_verifier_rejects_a_changed_count_of_failures() -> None:
    data = load()
    data["laplacian"][4]["failures"] = 1
    with pytest.raises(AssertionError, match="factorization"):
        record.verify(data)
