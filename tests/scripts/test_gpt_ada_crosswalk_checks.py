"""Contracts of the exact checks behind the GPT-Ada preprint crosswalk."""

from __future__ import annotations

import gpt_ada_crosswalk_checks as checks
import pytest


def test_hurwitz_radon_numbers() -> None:
    if [checks.hurwitz_radon(2**k) for k in range(2, 8)] != [4, 8, 9, 10, 12, 16]:
        raise AssertionError("rho(2^k)")


def test_basis_spans_attain_rho_through_a5_and_fall_short_from_a6() -> None:
    rows = checks.hurwitz_radon_table(7)
    spans = {row["level"]: row["max_span"] for row in rows}
    if spans != {2: 4, 3: 8, 4: 9, 5: 10, 6: 11, 7: 12}:
        raise AssertionError(f"basis spans {spans}")
    if {row["level"]: row["anticommuting_pairs"] for row in rows}[4] != 63:
        raise AssertionError("sedenion anticommuting pairs")
    if not all(row["units_are_complex_structures"] for row in rows):
        raise AssertionError("basis unit squares")


def test_table_refuses_an_empty_range() -> None:
    with pytest.raises(AssertionError):
        checks.hurwitz_radon_table(1)


def test_non_anticommuting_pairs_are_the_zero_divisor_pairs() -> None:
    if checks.sedenion_pair_coincidence()["equal_to_zero_divisor_pairs"] is not True:
        raise AssertionError("pair sets differ")


def test_two_term_singularity_matches_anticommutation() -> None:
    counts = {level: checks.two_term_singularity(level) for level in (4, 5)}
    expected = {
        4: {"anticommuting_invertible": 126, "anticommuting_singular": 0, "other_invertible": 0, "other_singular": 84},
        5: {"anticommuting_invertible": 342, "anticommuting_singular": 0, "other_invertible": 0, "other_singular": 588},
    }
    if counts != expected:
        raise AssertionError(f"two-term counts {counts}")


def test_a7_chain_volume_element_halves_the_space() -> None:
    if checks.chain_volume_element() != {"trace": 0, "plus_eigenspace": 64, "minus_eigenspace": 64}:
        raise AssertionError("volume element")


def test_craig_register_exceeds_a6_left_multiplication() -> None:
    result = checks.craig_register(11)
    if result["generators"] != 11 or result["cd_span_a6"] != 11:
        raise AssertionError(f"register {result}")
    with pytest.raises(AssertionError):
        checks.craig_register(12)


def test_dst_window_and_exponents() -> None:
    result = checks.dst_balances()
    if result["window"] != "1/4 < AC/B^2 < 49/192" or result["casimir"] != "-21":
        raise AssertionError(f"balances {result}")


def test_dst_ratio_at_the_printed_minimum_lies_in_the_window() -> None:
    result = checks.dst_ratio_at_printed_minimum()
    if result != {"ratio": "0.25108", "window_fraction": "0.207", "rho_min": "1.0020"}:
        raise AssertionError(f"printed minimum {result}")
    # The ratio grows as g_eff^2 at fixed lengths, so fluxes on either side leave the window.
    for flux in (79700.0, 80700.0):
        with pytest.raises(AssertionError, match="outside the window"):
            checks.dst_ratio_at_printed_minimum(g_eff=flux)


def test_octonion_product_has_a_nonzero_associator() -> None:
    result = checks.stasheff_octonion()
    if result["m2_associative"] is not False or not any(value != "0" for value in result["associator"]):
        raise AssertionError(f"octonion associator {result}")


def test_octonions_carry_no_differential_beside_their_product() -> None:
    result = checks.octonion_differentials()
    if result != {
        "derivations": 14,
        "derivations_are_skew": True,
        "odd_superderivations": 0,
        "quaternion_derivations": 3,
        "quaternion_odd_superderivations": 2,
    }:
        raise AssertionError(f"octonion differentials {result}")


def test_foldmerge_invariant() -> None:
    if checks.foldmerge_two_state()["limit"] != "11/8":
        raise AssertionError("two-state limit")


def test_surreal_sedenion_pairs_are_zero_divisors() -> None:
    result = checks.surreal_sedenion_zero_divisors()
    if result != {"(e_1 + e_10)(e_5 + e_14)": True, "(e_3 + e_10)(e_6 - e_15)": True}:
        raise AssertionError(f"zero-divisor pairs {result}")


def test_overlap_ginsparg_wilson_and_luscher_index() -> None:
    result = checks.overlap_ginsparg_wilson_luscher()
    if result != {
        "massless_corners": 1,
        "lifted_corners": 15,
        "generic_gw_and_axial_hold": True,
        "nonzero_index": -1,
        "jacobian_trace": -2,
    }:
        raise AssertionError(f"overlap check {result}")


def test_klein_spinor_and_r1_sign_imbalance_match_berends_giele() -> None:
    result = checks.klein_spinor_r1_sign_imbalance()
    if result["free_sign_nonzero_counts"] != {"3": [2, 4], "4": [4, 16], "5": [8, 64], "6": [16, 256]}:
        raise AssertionError(f"free sign counts {result}")
    if result["kinematic_r1_matches_bg"] != [-1, 1, -1, 0, -1, 0, 1]:
        raise AssertionError(f"kinematic amplitudes {result}")
    # Negative control: a single mismatched sign pair makes the R_1 product formula vanish.
    if checks._r1_product_formula([1, -1], [1, 1]) != 0:
        raise AssertionError("mismatched R_1 sign pair must vanish")
