"""The exact checks behind the p-adic section of the archive note each pass and return their stated values."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, cast

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import chatgpt_archive_padic_checks as claims


def test_valuation_and_absolute_value() -> None:
    from fractions import Fraction

    if claims.vp(Fraction(18, 5), 3) != 2 or claims.abs_p(Fraction(1, 3), 3) != 3 or claims.abs_p(0, 3) != 0:
        raise AssertionError("valuation or absolute value")
    if claims.vp_factorial(9, 3) != 4:
        raise AssertionError("Legendre's formula at 9!")


def test_controls_reject_wrong_statements() -> None:
    try:
        claims.hensel_sqrt(2, 1, 3, 4)
    except AssertionError:
        pass
    else:
        raise AssertionError("2 is no square modulo 3, and the lift accepted it")
    if claims.composition_defect(16) is None or claims.composition_defect(8) is not None:
        raise AssertionError("composition holds through dimension 8 and fails at 16")
    if claims.cover(0, 8, 1, 8) != 3 or min(claims.cut(0, 8, 1, 8)) != 1:
        raise AssertionError("cover and cut of [1, 8) at depth 3")


def test_every_check_passes_with_its_values() -> None:
    record = cast("dict[str, Any]", claims.all_checks())
    if record["product_formula"]["12"] != "1/12":
        raise AssertionError(f"product formula {record['product_formula']}")
    if record["sums_of_squares"]["two_adic_root_of_minus_7"] ** 2 % 2**16 != 2**16 - 7:
        raise AssertionError("root of -7 modulo 2^16")
    if record["exp_log_series"]["exp_9_minus_10_valuation"] != 4:
        raise AssertionError("exp(9) in Q_3")
    if record["qp_basic_facts"]["digits_of_one_fifth_base_3"][:4] != [2, 0, 1, 2]:
        raise AssertionError("digits of 1/5")
    if record["connes_distance"]["squared_distance_times_m_squared"]["4"] != "1/2":
        raise AssertionError("distance on K_4")
    if record["dyadic_tree"]["lengths_cut_below_digit_sum"] != {"3": 2, "4": 6, "5": 13, "6": 31}:
        raise AssertionError(f"dyadic tree {record['dyadic_tree']}")
    if record["carry_lemma"]["violations"] != 620:
        raise AssertionError(f"carry lemma {record['carry_lemma']}")
    if record["unit_square_roots"]["solutions"]["2"] != [1, 2, 4, 4]:
        raise AssertionError("x^2 = 1 modulo powers of 2")
    if record["unit_square_roots"]["first_difference"] != {"2": 4, "3": 2, "5": 1}:
        raise AssertionError("first n at which the stated zeta coefficient fails")
    if record["vladimirov_on_ball"] != {
        "2,4,1": [16, 40, 88, 184],
        "3,3,1": [27, 99, 315],
        "3,3,2": [27, 261, 2367],
        "5,2,1": [25, 145],
    }:
        raise AssertionError(f"Vladimirov eigenvalues {record['vladimirov_on_ball']}")
    if abs(record["lattice_inverse_squares"]["sierpinski_constant"] - 2.584981760) > 1e-8:
        raise AssertionError("Sierpinski's constant")
    k = record["k_matrix_at_2_and_3"]
    if k != {"det": 128, "two_adic_valuation_of_det": 7, "rank_mod_2": 14, "rank_of_k_plus_1_mod_3": 7}:
        raise AssertionError(f"K {k}")
