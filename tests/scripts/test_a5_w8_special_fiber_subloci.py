"""Bounded checks of the W8 special-fiber sub-loci and minimal mutation record script on synthetic inputs."""

from __future__ import annotations

import copy
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_w8_special_fiber_subloci as record  # noqa: E402

SYNTHETIC_SING = """LIB "matrix.lib";
ring r=32009,(s1,s2,s3,s4,s5,s6,s7,s8,s9),(wp(1,1,3,2,2,1,4,4,3)); number i=10754; option(redSB);
ideal J=s4,s7;
list IX; ideal P;
"products",n;
"STAGE rees_start",rtimer;
ring rloc=32009,(s1,s3,s4,s5,s6,s7,s8,s9,s2),(a(1,3,2,2,1,4,4,3,0),dp); option(redSB);
ideal Jr=std(imap(r,J));
intvec ow=1,1,3,2,2,1,4,4,3;
"""

SYNTHETIC_OUT = """STAGE syz_done 31
REL 1,5:1
REL 1,11:-2 1,16:-10501 2,2:16004
EMBED
"""


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


@pytest.fixture(scope="module")
def base_synthetic() -> tuple[dict[str, Any], dict[str, str]]:
    return record.synthetic_result()


def test_validate_accepts_synthetic_fixture(base_synthetic: tuple[dict[str, Any], dict[str, str]]) -> None:
    synthetic, manifest = copy.deepcopy(base_synthetic)
    record.validate(synthetic, manifest=manifest)
    expect(len(synthetic["w8_cells"]), 6)
    expect(len(synthetic["minimal_mutation_h03"]["rows"]), 7)
    expect(synthetic["minimal_mutation_h03"]["probabilities_bounded_on_campaign_c10"], True)
    expect(synthetic["minimal_mutation_h03"]["probabilities_bounded_on_full_grid_c20"], True)


def test_prefix_and_relation_parsers_rewrite_synthetic_inputs() -> None:
    prefix_mod = record.extract_rloc_prefix("N-", 32009, 10754, sing_text=SYNTHETIC_SING)
    prefix_qi = record.extract_rloc_prefix("N+", 0, 0, sing_text=SYNTHETIC_SING)
    expect("ring r=32009,(s1,s2,s3,s4,s5,s6,s7,s8,s9),(wp(1,1,3,2,2,1,4,4,3)); number i=10754;" in prefix_mod, True)
    expect("ring r=(0,i),(s1,s2,s3,s4,s5,s6,s7,s8,s9),wp(1,1,3,2,2,1,4,4,3); minpoly=i^2+1;" in prefix_qi, True)
    expect("list IX; ideal P;" not in prefix_mod, True)
    expect("list IX; ideal P;" not in prefix_qi, True)
    expect("intvec ow=" not in prefix_mod, True)

    k_mod = record.k_ideal_polynomials("N-", 32009, 10754, out_text=SYNTHETIC_OUT, expected_count=2)
    k_qi = record.k_ideal_polynomials("N-", 0, 0, out_text=SYNTHETIC_OUT, expected_count=2)
    expect("(16004)*y(2)*y(2)" in k_mod, True)
    expect("((-1/2))*y(2)*y(2)" in k_qi, True)
    expect("((2*i))*y(1)*y(16)" in k_qi, True)


def test_minimal_mutation_operator_matches_rank_one_factorization_and_mutants() -> None:
    row_1 = record.mutation_h03_item(("mut", Fraction(1)))
    row_m1 = record.mutation_h03_item(("mut", Fraction(-1)))
    row_2 = record.mutation_h03_item(("mut", Fraction(2)))
    row_0 = record.mutation_h03_item(("mut", Fraction(0)))
    row_half = record.mutation_h03_item(("mut", Fraction(1, 2)))
    row_m3 = record.mutation_h03_item(("mut", Fraction(-3)))
    expect(row_1["leg_probability"], "1/2")
    expect(row_m1["leg_probability"], "1/2")
    expect(row_2["leg_probability"], "4/5")
    expect(row_half["leg_probability"], "1/5")
    expect(row_0["leg_probability"], "0")
    expect(row_m3["leg_probability"], "9/10")
    expect(row_2["fixed_c_p0"] == row_0["fixed_c_p0"] == "1/10", True)
    expect(row_2["fixed_c20_p0"] == row_0["fixed_c20_p0"] == "1/20", True)
    expect(row_2["coimage_overlap_p0"] == row_half["coimage_overlap_p0"] == "1/10", True)
    expect((row_1["fixed_c_p0"], row_1["fixed_c_p1"]), ("0", "2/5"))
    expect((row_m1["fixed_c_p0"], row_m1["fixed_c_p1"]), ("2/5", "0"))
    expect((row_2["fixed_c_p0"], row_2["fixed_c_p1"]), ("1/10", "9/10"))
    expect((row_m3["fixed_c20_p0"], row_m3["fixed_c20_p1"]), ("4/5", "1/5"))
    expect(row_m3["recovered_t_from_fixed_c20_pair"], "-3")
    expect(row_m3["recovered_leg_from_fixed_c20_pair"], "9/10")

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
    "fixed_c20_p0_tm3": (_mutate_mut_row(6, "fixed_c20_p0", "8/5"), "M4"),
    "recovered_t": (_mutate_mut_row(5, "recovered_t_from_fixed_pair", "2"), "M4"),
    "missing_collision_flag": (
        lambda d: d["minimal_mutation_h03"].update(single_state_fixed_c_collision_t2_t0=False),
        "M3",
    ),
    "missing_full_grid_bound_flag": (
        lambda d: d["minimal_mutation_h03"].update(probabilities_bounded_on_full_grid_c20=False),
        "M4",
    ),
}


@pytest.mark.parametrize("case_name", sorted(TAMPER_CASES))
def test_validate_rejects_tampered_records(
    case_name: str,
    base_synthetic: tuple[dict[str, Any], dict[str, str]],
) -> None:
    mutate, match = TAMPER_CASES[case_name]
    tampered, manifest = copy.deepcopy(base_synthetic)
    mutate(tampered)
    with pytest.raises(SystemExit, match=match):
        record.validate(tampered, manifest=manifest)
