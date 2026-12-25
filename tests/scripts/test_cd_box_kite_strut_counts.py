"""Box-kites by strut constant: the retained record, the recursion and its verifier."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import cd_box_kite_strut_counts as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-box-kite-strut-counts/result.json"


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


def test_edges_follow_the_four_signs_one_level_down() -> None:
    """i and j are joined exactly when s(i, j) s(i^, j^) s(i, j^) s(i^, j) = -1 in the algebra of half the dimension."""
    upper, lower = record.sign_table(6), record.sign_table(5)
    for strut in (3, 16, 21):
        for i in range(1, 32):
            for j in range(1, 32):
                p, q = i ^ strut, j ^ strut
                if 0 in (p, q) or j in (i, p):
                    continue
                four = lower[i][j] * lower[p][q] * lower[i][q] * lower[p][j]
                require(record.joined(upper, strut, i, j) == (four == -1))


def product_of_four(signs: list[list[int]], strut: int, i: int, j: int) -> int:
    return signs[i][j] * signs[i ^ strut][j ^ strut] * signs[i][j ^ strut] * signs[i ^ strut][j]


def test_an_octahedron_has_one_value_and_a_new_top_digit_negates_it() -> None:
    signs, half = record.sign_table(5), 16
    for strut in range(1, 32):
        for i in range(1, 32):
            for j in range(1, 32):
                if strut in (i, j) or i in (j, j ^ strut):
                    continue
                value = product_of_four(signs, strut, i, j)
                require(value == product_of_four(signs, strut, i, i ^ j) == product_of_four(signs, strut, j, i))
                lower = strut - half
                if lower > 0 and max(i, j) < half and lower not in (i, j, i ^ j):
                    require(value == -product_of_four(signs, lower, i, j))


def test_number_of_octahedra_is_the_number_of_planes() -> None:
    for level in (4, 5, 6):
        for strut in range(1, 1 << (level - 1)):
            require(len(record.octahedra(level, strut)) == record.total(level))


@pytest.mark.parametrize(("part", "value"), [("schema", "x"), ("levels", []), ("mutant_differences", 15)])
def test_verifier_rejects_a_changed_part(part: str, value: object) -> None:
    data = load()
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)


@pytest.mark.parametrize(("key", "value"), [("octahedra", [34]), ("partial", 1), ("intervals", [])])
def test_verifier_rejects_a_changed_level(key: str, value: object) -> None:
    data = load()
    data["levels"][2][key] = value
    with pytest.raises(AssertionError):
        record.verify(data)
