"""Bounded checks of the Hermitian invariant-form record script: two exact cases, a corrupted operator, the verdicts."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_twist_hermitian_form as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def check(condition: bool) -> None:
    if not condition:
        raise AssertionError("a check failed")


def test_real_scalar_twist_keeps_a_one_dimensional_hermitian_space() -> None:
    row = record.case_item("I")
    expect((row["unknowns"], row["rank"], row["dimension"], row["identity_invariant"]), (64, 63, 1, True))


def test_imaginary_scalar_twist_has_no_hermitian_form() -> None:
    row = record.case_item("iI")
    expect((row["rank"], row["dimension"], row["identity_invariant"]), (64, 0, False))


def test_a_corrupted_operator_removes_the_kernel() -> None:
    twist = record.CASES["I"][0]
    expect(record.hermitian_dimension(twist, flip=True)[1], 64)
    check(not record.identity_invariant(twist, flip=True))


def passing() -> dict[str, Any]:
    return {
        "cases": [
            {
                "case": name,
                "real_scalar": flag,
                "unknowns": 64,
                "rank": 63 if flag else 64,
                "dimension": 1 if flag else 0,
                "identity_invariant": flag,
            }
            for name, (_, flag) in record.CASES.items()
        ]
    }


def test_verdicts_pass_the_six_cases_and_reject_gaps() -> None:
    check(all(record.verdicts(passing()).values()))
    check(not any(record.verdicts({"cases": []}).values()))
    for drop in record.CASES:
        short = {"cases": [r for r in passing()["cases"] if r["case"] != drop]}
        check(not all(record.verdicts(short).values()))
    repeated = {"cases": [*passing()["cases"], passing()["cases"][0]]}
    check(not all(record.verdicts(repeated).values()))


@pytest.mark.parametrize(
    "index,key,value",
    [
        (0, "dimension", 0),
        (2, "dimension", 1),
        (4, "identity_invariant", True),
        (1, "rank", 62),
        (0, "rank", 64),
        (2, "rank", 63),
    ],
)
def test_verdicts_reject_a_mutated_row(index: int, key: str, value: object) -> None:
    rows = passing()["cases"]
    rows[index][key] = value
    check(not all(record.verdicts({"cases": rows}).values()))
