"""Contracts of the level doubling record: the retained result, its laws and the inputs that break them."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import a5_level_doubling_checks as checks
import a5_null_slice_boost_algebra as boost

RESULT = Path(__file__).resolve().parents[2] / "docs" / "evidence" / "a5-level-doubling" / "result.json"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_the_retained_result_is_the_recomputed_one() -> None:
    retained: dict[str, Any] = json.loads(RESULT.read_text())
    require(json.loads(json.dumps(checks.all_checks())) == retained, "retained result")


def test_the_block_formula_holds_where_the_sum_relation_fails() -> None:
    rows = json.loads(RESULT.read_text())["w8_pairs"][str(checks.PRIMES[0])]
    require(all(row["block_formula"] for row in rows), "block formula")
    broken = [row for row in rows if row["n_32"] != sum(row["n_16"])]
    require([(row["n_32"], row["n_16"], row["pairs"]) for row in broken] == [(12, [4, 4], 924)], "sum relation")


def test_the_pencil_doubles_and_a_nonzero_divisor_has_no_kernel() -> None:
    dimensions = [checks.pencil_item((level, ((1, 1), (10, 1))))[2] for level in (4, 5, 6)]
    require(all(after == 2 * before + 1 for before, after in zip(dimensions, dimensions[1:], strict=False)), "doubling")
    lefts = checks.tables(16)
    require(int(checks.fmpz_mat((lefts[1] + lefts[2]).tolist()).rank()) == 16, "e_1 + e_2 is no zero divisor")


def test_relations_without_disjoint_stars() -> None:
    lefts = boost.left_tables(16)
    exception = boost.defects(lefts, 9, (2, 4, 6))
    require(boost.triple_failures(exception, (2, 4, 6))[1] == 0, "relations at time e_9, space {2, 4, 6}")
    require(not boost.disjoint_stars(exception, (2, 4, 6)), "stars")
    require(checks.adjoint_action(exception, (2, 4, 6)), "adjoint action")
    vector = boost.defects(boost.left_tables(32), 26, (1, 3, 4))
    require(boost.disjoint_stars(vector, (1, 3, 4)), "stars of the A_5 slice")
    require(not checks.adjoint_action(vector, (1, 3, 4)), "the vector module is not the adjoint one")
