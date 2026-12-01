"""Bounded checks of the four-term block mutation record: one block each, with its mutant."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import a5_four_term_block_mutation as record  # noqa: E402

import pathion_four_term_block as pft  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_input_zero_table_keeps_column_zero_at_negative_t() -> None:
    block = pft.FourBlock("B12", pft.OPERANDS["B12"], 0)
    table = record.table_at(block, Fraction(-1))
    expect(np.array_equal(table, record.predicted_table(block, Fraction(-1))), True)
    expect(np.array_equal(table, -pft.sign_table(block)), False)
    expect(np.array_equal(table[:, 0], pft.sign_table(block)[:, 0]), True)


def test_block_item_of_a_retained_block() -> None:
    row = record.block_item(("C8", 5, "-1"))
    expect((row["kind"], row["moved_arms"], row["table_equals_prediction"]), ("generic", [], True))


@pytest.mark.parametrize(
    ("index", "key", "value"),
    [(0, "moved_arms", ["C"]), (0, "table_equals_prediction", False), (0, "gram_spectrum", [0, 4, 4, 4])],
)
def test_validate_rejects_a_tampered_record(index: int, key: str, value: object) -> None:
    result = json.loads((ROOT / "docs" / "evidence" / "a5-four-term-block-mutation" / "result.json").read_text())
    record.validate(result)
    result["blocks"][index][key] = value
    with pytest.raises(SystemExit):
        record.validate(result)
