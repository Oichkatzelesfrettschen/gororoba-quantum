"""Contracts of the level doubling record: the retained result, its laws and the inputs that break them."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import a5_level_doubling_checks as checks
import a5_null_slice_boost_algebra as boost
import pytest

RESULT = Path(__file__).resolve().parents[2] / "docs" / "evidence" / "a5-level-doubling" / "result.json"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_one_point_of_each_scan_and_the_slice_agree_with_the_record() -> None:
    """The full comparison is gate core-a5-level-doubling of ci/gates.json."""
    points = tuple(checks.zero_divisors())
    prime = checks.PRIMES[0]
    counts = checks.pair_item((prime, points, points[0]))
    require(
        counts == {(8, 4, 4, True, True, True): 73, (12, 4, 4, False, False, True): 11}, "pairs of e_1 + e_10 and z'"
    )
    forms = checks.smith_item((points, points[0]))
    require(max(top for _rank, top in forms) == 2, "no invariant factor above 2")
    ranks = [rank for rank, _top in forms]
    require(
        (ranks[0], ranks[1:].count(12), ranks[1:].count(10)) == (10, 73, 11), "integer ranks, as in the pair counts"
    )
    retained: dict[str, Any] = json.loads(RESULT.read_text())
    require(json.loads(json.dumps(checks.slice_at_sixteen())) == retained["slice_at_sixteen"], "slice at dimension 16")
    counts_at_nine, exceptions = checks.star_item((16, 1, (2, 3)))
    by_kind = {(2, False, False): 3, (2, True, True): 12, (3, False, False): 12, (3, True, False): 8}
    require(counts_at_nine == by_kind and len(exceptions) == 8, "sub-slices with time axis e_9")


def test_check_rejects_a_changed_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "all_checks", lambda: {"pencils": 7})
    path = tmp_path / "result.json"
    require(checks.main(["--out", str(path)]) == 0 and checks.main(["--check", str(path)]) == 0, "round trip")
    written = path.read_bytes()
    for changed in (written.replace(b"7", b"8"), written.replace(b"\n", b"\r\n")):
        path.write_bytes(changed)
        with pytest.raises(AssertionError, match="differs"):
            checks.main(["--check", str(path)])


def test_the_block_formula_holds_where_the_sum_relation_fails() -> None:
    pairs = json.loads(RESULT.read_text())["w8_pairs"]
    for prime in checks.PRIMES:
        rows = pairs[str(prime)]
        require(all(row["block_formula"] for row in rows), "block formula")
        require(
            [(row["n_32"], row["n_16"], row["pairs"]) for row in rows] == [(8, [4, 4], 6132), (12, [4, 4], 924)],
            "pairs",
        )
    forms = [(row["ranks"], row["largest_invariant_factor"], row["pairs"]) for row in pairs["integer_forms"]]
    require(forms == [([10, 10, 10, 10], 2, 924), ([12, 12, 10, 10], 2, 6132)], "ranks in every odd characteristic")
    witness = pairs["witness"]
    require((witness["n_32"], witness["n_16"], witness["block_formula"]) == (12, [4, 4], True), "witness")
    require(not witness["z_outside_im_c_z1"] and not witness["z1_outside_im_c_z"], "both borders inside")


def test_the_retained_values_at_dimension_sixteen() -> None:
    record = json.loads(RESULT.read_text())
    values = record["slice_at_sixteen"]
    require(values["support"] == [2, 4, 10, 12] and values["so_n_1_relations"][1] == 0, "so(2,1)")
    maps = {int(m): row for m, row in values["a5_614"]["maps"].items()}
    require({m: row["target"] for m, row in maps.items()} == {2: 12, 4: 10, 10: 4, 12: 2}, "targets of the four maps")
    require(all(row["t_x_coefficients_vanish"] and row["x_x_coefficients"] for row in maps.values()), "map identity")
    require(values["a5_614"]["kernel_spans"] == [[4, 4, True]] * 4, "kernel spans")
    covariance = values["a5_615"]
    require((covariance["all"], covariance["rotations"], covariance["boosts"]) == (1, 1, 0), "covariance")
    require(covariance["determinant_law_points"] == [289, 289], "determinant")
    cones = {
        "r^2 = t^2": {"nullity 4, rank L^2 12"},
        "r^2 + t^2 = 0": {"nullity 4, rank L^2 8"},
        "r^2 = 0, t = 0": {"nullity 8, rank L^2 0"},
    }
    for prime in checks.PRIMES:
        read = {name: set(rows) for name, rows in values["a5_623"][str(prime)].items()}
        require(read == cones, f"cones at p = {prime}")
    algebra = values["a5_624"]
    require((algebra["dimension"], algebra["center_dimension"], algebra["commutant_dimension"]) == (32, 2, 8), "M_4(C)")
    require(algebra["closed_under_transpose"] and algebra["center_holds_a_root_of_minus_one"], "center C")
    require(algebra["commutant_trace_form_signature"] == [3, 4], "commutant M_2(C)")
    units = values["a5_625"]
    require((units["units"], units["monomial_rank"]) == (5, 32) and units["monomials_in_algebra"], "Cl(0, 5)")
    require(units["units_anticommute"] and units["units_square_to_minus_one"], "units")
    tower = [(row["level"], row["kernel"], row["pencil"]) for row in record["pencils"]["e_1 + e_10"]]
    require(tower == [(4, 4, 3), (5, 8, 7), (6, 16, 15), (7, 32, 31)], "pencil tower")
    census = [(row["kernel"], row["pencil"], row["elements"]) for row in record["pencils"]["two_term_zero_divisors"]]
    require(census == [(4, 3, 84), (8, 7, 84)], "pencils at the two-term zero divisors")
    low, high = record["star_criterion"]
    totals = [
        (sum(r["slices"] for r in scan["slices"]), sum(r["slices"] for r in scan["slices"] if r["relations"]))
        for scan in (low, high)
    ]
    require(totals == [(399, 140), (280, 196)], "sub-slices scanned and those with the relations")
    require(sum(r["slices"] for r in low["slices"] if r["disjoint_stars"]) == 84, "disjoint stars at A_4")
    require(low["first_exception"] == [9, [2, 4, 6]], "first exception")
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
