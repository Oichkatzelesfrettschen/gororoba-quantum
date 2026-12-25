"""Points of the hypersurfaces of zero divisors of A_5: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import a5_zero_divisor_cohomology as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/a5-zero-divisor-cohomology/result.json"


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


def test_projective_counts_reduce_to_the_euler_characteristic() -> None:
    """Modulo q - 1 the projective count is its value at q = 1, since -1 is a square at both primes."""
    for q in (101, 197):
        for name in ("Q", "G", "both"):
            require((record.formulas(q)[name] - 1) // (q - 1) % (q - 1) == 14)


@pytest.mark.parametrize(
    ("part", "value"),
    [
        ("schema", "x"),
        ("points", []),
        ("direct_three_elements", {"Q": 0, "G": 0, "both": 0}),
        ("fibers_five_elements", {}),
    ],
)
def test_verifier_rejects_a_changed_part(part: str, value: object) -> None:
    data = load()
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)


@pytest.mark.parametrize("name", ["Q", "G", "both"])
def test_verifier_rejects_a_changed_count(name: str) -> None:
    data = load()
    data["points"][-1][name] += 1
    with pytest.raises(AssertionError, match="numbers of points"):
        record.verify(data)
