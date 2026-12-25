"""cd null operand levels: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import cd_null_operand_levels as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-null-operand-strata/levels.json"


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
        ("bivector_determinant", 2**27),
        ("levels", []),
        ("census_three_elements", []),
    ],
)
def test_verifier_rejects_a_changed_part(part: str, value: object) -> None:
    data = load()
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)


def test_theorem_at_level_four_over_five_elements() -> None:
    """A prime outside the record, every null pair of units."""
    signs = record.np.array(record.sign_table(4), dtype=record.np.int64)
    for entries in record.sparse_elements(4)["two units"]:
        y = [0] * 16
        for unit, re, im in entries:
            y[unit] = (re + 2 * im) % 5
        require(record.compare(signs, y, 5, 2)[0] == 0)


def test_verifier_rejects_a_changed_jump() -> None:
    data = load()
    entry = next(e for e in data["levels"][2]["null"] if e["form_rank"])
    entry["real_part"] -= 1
    with pytest.raises(AssertionError, match="the jump"):
        record.verify(data)


def test_verifier_rejects_a_lost_operand() -> None:
    data = load()
    data["census_three_elements"][0]["operands"] -= 1
    with pytest.raises(AssertionError, match="number of null operands"):
        record.verify(data)


def test_verifier_rejects_a_shifted_operand_and_a_changed_rank() -> None:
    data = load()
    data["census_three_elements"][0]["operands"] -= 1
    data["census_three_elements"][1]["operands"] += 1
    with pytest.raises(AssertionError, match="operands by case"):
        record.verify(data)
    data = load()
    data["census_three_elements"][2]["generators"] = 3
    with pytest.raises(AssertionError, match="the table"):
        record.verify(data)


@pytest.mark.audit
def test_level_four_replays_modulo_17() -> None:
    require(record.level_row((4, 17)) == load()["levels"][0])
