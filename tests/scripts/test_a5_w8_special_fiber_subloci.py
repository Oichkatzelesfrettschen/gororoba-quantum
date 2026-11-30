"""Bounded checks of the W8 special-fiber sub-loci and minimal mutation record script."""

from __future__ import annotations

import copy
import json
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_w8_special_fiber_subloci as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def record_copy() -> dict[str, Any]:
    path = ROOT / "docs" / "evidence" / "a5-w8-special-fiber-subloci" / "result.json"
    loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


def test_validate_accepts_the_retained_record() -> None:
    loaded = record_copy()
    record.validate(loaded)
    expect(len(loaded["w8_cells"]), 6)
    expect(len(loaded["minimal_mutation_h03"]["rows"]), 7)


def test_w8_cell_scripts_bind_retained_rloc_prefix_and_lifted_relations() -> None:
    script_mod = record.build_w8_cell_script("N-", 32009, 10754)
    script_qi = record.build_w8_cell_script("N+", 0, 0)
    expect("ring r=32009,(s1,s2,s3,s4,s5,s6,s7,s8,s9),(wp(1,1,3,2,2,1,4,4,3)); number i=10754;" in script_mod, True)
    expect("ring r=(0,i),(s1,s2,s3,s4,s5,s6,s7,s8,s9),wp(1,1,3,2,2,1,4,4,3); minpoly=i^2+1;" in script_qi, True)
    expect("list IX; ideal P;" not in script_mod, True)
    expect("list IX; ideal P;" not in script_qi, True)
    expect("2 * (i) * y(7)" in script_mod, True)
    expect("2 * ((-i)) * y(7)" in script_qi, True)
    expect("((-1/2))*y(" in script_qi, True)


def test_minimal_mutation_operator_matches_rank_one_factorization_and_mutants() -> None:
    row_1 = record.mutation_h03_item(("mut", Fraction(1)))
    row_m1 = record.mutation_h03_item(("mut", Fraction(-1)))
    row_2 = record.mutation_h03_item(("mut", Fraction(2)))
    row_0 = record.mutation_h03_item(("mut", Fraction(0)))
    row_half = record.mutation_h03_item(("mut", Fraction(1, 2)))
    expect(row_1["leg_probability"], "1/2")
    expect(row_m1["leg_probability"], "1/2")
    expect(row_2["leg_probability"], "4/5")
    expect(row_half["leg_probability"], "1/5")
    expect(row_0["leg_probability"], "0")
    expect(row_2["fixed_c_p0"] == row_0["fixed_c_p0"] == "1/10", True)
    expect(row_2["coimage_overlap_p0"] == row_half["coimage_overlap_p0"] == "1/10", True)
    expect((row_1["fixed_c_p0"], row_1["fixed_c_p1"]), ("0", "2/5"))
    expect((row_m1["fixed_c_p0"], row_m1["fixed_c_p1"]), ("2/5", "0"))
    expect((row_2["fixed_c_p0"], row_2["fixed_c_p1"]), ("1/10", "9/10"))

    right_mutant = record.mutation_h03_item(("right", Fraction(2)))
    expect(right_mutant["kernel_residual"], "32")
    expect(right_mutant["e3_image_matches"], False)

    twist_mutant = record.mutation_h03_item(("twist", Fraction(1)))
    expect(twist_mutant["leg_probability"], "37/62")


def _mutate_cell(index: int, key: str, value: object) -> Callable[[dict[str, Any]], None]:
    def apply(data: dict[str, Any]) -> None:
        data["w8_cells"][index][key] = value

    return apply


def _mutate_mut_row(index: int, key: str, value: object) -> Callable[[dict[str, Any]], None]:
    def apply(data: dict[str, Any]) -> None:
        data["minimal_mutation_h03"]["rows"][index][key] = value

    return apply


TAMPER_CASES: dict[str, tuple[Callable[[dict[str, Any]], None], str]] = {
    "schema": (lambda d: d.update(schema="gororoba.a5.w8-special-fiber-subloci/0"), "schema"),
    "predictions_commit": (lambda d: d.update(predictions_commit="000000000"), "predictions_commit"),
    "veronese_degree": (_mutate_cell(0, "l1_veronese", [3, 5, 24]), "l1_veronese"),
    "scroll_degree": (_mutate_cell(1, "l2_scroll", [3, 4, 27]), "l2_scroll"),
    "cubic_degree": (_mutate_cell(2, "ic_twisted_cubic", [2, 4, 23]), "ic_twisted_cubic"),
    "conic_degree": (_mutate_cell(3, "iconic_intersection", [2, 3, 22]), "iconic_intersection"),
    "disjointness_broken": (_mutate_cell(4, "dim_ic_cap_l1", 1), "dim_ic_cap_l1"),
    "witness_e7_in_c30": (_mutate_cell(5, "e7_in_c30", True), "e7_in_c30"),
    "leg_prob_t2": (_mutate_mut_row(4, "leg_probability", "1/2"), "M2"),
    "fixed_c_p0_t0": (_mutate_mut_row(0, "fixed_c_p0", "0"), "M3"),
    "recovered_t": (_mutate_mut_row(5, "recovered_t_from_fixed_pair", "2"), "M4"),
    "missing_collision_flag": (
        lambda d: d["minimal_mutation_h03"].update(single_state_fixed_c_collision_t2_t0=False),
        "M3",
    ),
}


@pytest.mark.parametrize("case_name", sorted(TAMPER_CASES))
def test_validate_rejects_tampered_records(case_name: str) -> None:
    mutate, match = TAMPER_CASES[case_name]
    tampered = copy.deepcopy(record_copy())
    mutate(tampered)
    with pytest.raises(SystemExit, match=match):
        record.validate(tampered)
