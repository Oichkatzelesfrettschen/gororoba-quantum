"""The cofactor polynomial at levels 4 to 8: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import cd_zero_divisor_links as record
import numpy as np
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-zero-divisor-links/result.json"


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


@pytest.mark.audit
def test_level_five_recomputes() -> None:
    expected = {key: value for key, value in load()["levels"][1].items() if key != "factors"}
    require(record.level(5) == expected)


def test_quartic_and_quadric_at_level_five() -> None:
    """At level 5 F_5 = Q G vanishes at a zero of Q."""
    null = np.zeros((1, 15), dtype=np.int64)
    null[0, 0], null[0, 1] = 1, record.ROOT_I
    require(int(record.cofactor(5, null)[0]) == 0)


@pytest.mark.parametrize(
    ("index", "key", "value"),
    [
        (0, "skew", False),
        (1, "plane", False),
        (2, "norm_divides", True),
        (4, "factors", [[31, 2, True]]),
        (3, "degree", 31),
    ],
)
def test_verifier_rejects_a_changed_entry(index: int, key: str, value: object) -> None:
    data = load()
    data["levels"][index][key] = value
    with pytest.raises(AssertionError):
        record.verify(data)


def test_factors_of_a_product_are_found() -> None:
    require(record.plane_factors([5]) == [record.EXPECTED_FACTORS[5]])
