"""Kernels of null operands: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import cd_null_operand_kernels as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-null-operand-kernels/result.json"


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def test_retained_record_passes_its_verifier() -> None:
    record.verify(json.loads(RECORD.read_text()))


def test_identity_holds_and_every_flipped_imaginary_sign_breaks_it() -> None:
    signs = record.sign_table(3)
    require(record.identity_failures(signs) == 0)
    for i in range(1, 8):
        for j in range(1, 8):
            mutant = [row[:] for row in signs]
            mutant[i][j] = -mutant[i][j]
            require(record.identity_failures(mutant) > 0)


def test_forced_vectors_span_a_sampled_generic_kernel_at_level_five() -> None:
    item = next(i for i in record.sample_items() if i[0] == 5 and i[2] == "square-zero")
    x = record.null_operand(record.random.Random(item[3]), 32, item[1], "square-zero")
    signs = record.sign_table(5)
    rows = record.left_rows(signs, x)
    star = [x[0], *(-v for v in x[1:])]
    unit = [1 if k == 16 else 0 for k in range(32)]
    turned = [sum(a * b for a, b in zip(r, unit, strict=True)) for r in record.left_rows(signs, star)]
    for vector in (star, turned):
        require(all(sum(a * b for a, b in zip(r, vector, strict=True)) % item[1] == 0 for r in rows))
    require(record.nmod_mat([[v % item[1] for v in r] for r in (star, turned)], item[1]).rank() == 2)
    require(record.nmod_mat([[v % item[1] for v in r] for r in rows], item[1]).rank() == 30)


@pytest.mark.parametrize(
    ("part", "key", "value"), [("dictionary", "idempotent_nullity", 3), ("witnesses", "fixed_dimension", 8)]
)
def test_verifier_rejects_a_changed_entry(part: str, key: str, value: int) -> None:
    data = copy.deepcopy(json.loads(RECORD.read_text()))
    data[part][0][key] = value
    with pytest.raises(AssertionError):
        record.verify(data)


def test_verifier_rejects_a_smaller_sampled_nullity() -> None:
    data = json.loads(RECORD.read_text())
    data["samples"][-1]["nullities"]["0"] = 1
    with pytest.raises(AssertionError, match="smallest nullity"):
        record.verify(data)


@pytest.mark.parametrize(
    ("part", "value"),
    [("schema", "x"), ("draw", ""), ("samples", []), ("identity_failures", {}), ("dictionary", []), ("line", [])],
)
def test_verifier_rejects_a_missing_part(part: str, value: object) -> None:
    data = json.loads(RECORD.read_text())
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)
