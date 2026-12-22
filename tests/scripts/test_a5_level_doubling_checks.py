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
    pairs = json.loads(RESULT.read_text())["w8_pairs"]
    for prime in checks.PRIMES:
        rows = pairs[str(prime)]
        require(all(row["block_formula"] for row in rows), "block formula")
        require(
            [(row["n_32"], row["n_16"], row["pairs"]) for row in rows] == [(8, [4, 4], 6132), (12, [4, 4], 924)],
            "pairs",
        )
    witness = pairs["witness"]
    require((witness["n_32"], witness["n_16"], witness["block_formula"]) == (12, [4, 4], True), "witness")
    require(not witness["z_outside_im_c_z1"] and not witness["z1_outside_im_c_z"], "both borders inside")


def test_the_retained_values_at_dimension_sixteen() -> None:
    record = json.loads(RESULT.read_text())
    values = record["slice_at_sixteen"]
    require(values["support"] == [2, 4, 10, 12] and values["so_n_1_relations"][1] == 0, "so(2,1)")
    require(len(values["a5_614"]["maps"]) == 4, "four maps")
    require(all(row == [4, 4, True] for row in values["a5_614"]["kernel_spans"]), "kernel spans")
    covariance = values["a5_615"]
    require((covariance["all"], covariance["rotations"], covariance["boosts"]) == (1, 1, 0), "covariance")
    require(covariance["determinant_law_points"] == [289, 289], "determinant")
    require(all(sorted(v) == sorted(values["a5_623"]["32009"]) for v in values["a5_623"].values()), "cones")
    nullities = {name: set(rows) for name, rows in values["a5_623"]["32009"].items()}
    require(nullities["r^2 = t^2"] == {"nullity 4, rank L^2 12"}, "real cone")
    require(nullities["r^2 + t^2 = 0"] == {"nullity 4, rank L^2 8"}, "imaginary cone")
    require(nullities["r^2 = 0, t = 0"] == {"nullity 8, rank L^2 0"}, "isotropic space")
    algebra = values["a5_624"]
    require((algebra["dimension"], algebra["center_dimension"], algebra["commutant_dimension"]) == (32, 2, 8), "M_4(C)")
    require(algebra["closed_under_transpose"] and algebra["center_holds_a_root_of_minus_one"], "center C")
    units = values["a5_625"]
    require((units["units"], units["monomial_rank"]) == (5, 32) and units["monomials_in_algebra"], "Cl(0, 5)")
    require(units["units_anticommute"] and units["units_square_to_minus_one"], "units")
    tower = [(row["level"], row["kernel"], row["pencil"]) for row in record["pencils"]["e_1 + e_10"]]
    require(tower == [(4, 4, 3), (5, 8, 7), (6, 16, 15), (7, 32, 31)], "pencil tower")
    census = [(row["kernel"], row["pencil"], row["elements"]) for row in record["pencils"]["two_term_zero_divisors"]]
    require(census == [(4, 3, 84), (8, 7, 84)], "pencils at the two-term zero divisors")
    low, high = record["star_criterion"]
    require((low["exceptions"], low["exceptions_with_adjoint_action"]) == (56, 56), "exceptions at A_4")
    require(low["exceptions_common_support"] == [0] and high["exceptions"] == 0, "supports")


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
