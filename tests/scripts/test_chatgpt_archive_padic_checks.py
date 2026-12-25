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
    if claims.fewest_blocks(3, 1, 8) != 3 or claims.fewest_blocks(4, 0, 16) != 1:
        raise AssertionError("fewest aligned blocks of [1, 8) and [0, 16)")
    level_one = [int(x % 3 == 0) - int(x % 3 == 1) for x in range(27)]
    level_two = [int(x % 9 == 0) - int(x % 9 == 3) for x in range(27)]
    mixed = [a + b for a, b in zip(level_one, level_two, strict=True)]
    if claims.vladimirov_apply(3, 3, 1, level_one) != [27 * v for v in level_one]:
        raise AssertionError("level 1 at p = 3, N = 3, alpha = 1 has eigenvalue 27")
    if claims.vladimirov_apply(3, 3, 1, level_two) != [99 * v for v in level_two]:
        raise AssertionError("level 2 at p = 3, N = 3, alpha = 1 has eigenvalue 99")
    image = claims.vladimirov_apply(3, 3, 1, mixed)
    if any(image == [eigenvalue * v for v in mixed] for eigenvalue in (0, 27, 99, 315)):
        raise AssertionError("a sum of two levels passes as an eigenvector")


def test_every_check_passes_with_its_values() -> None:
    record = cast("dict[str, Any]", claims.all_checks())
    if record["product_formula"] != {"12": "1/12", "1/7": "7", "-45/28": "28/45", "1": "1"}:
        raise AssertionError(f"product formula {record['product_formula']}")
    if record["sums_of_squares"]["two_adic_root_of_minus_7"] ** 2 % 2**16 != 2**16 - 7:
        raise AssertionError("root of -7 modulo 2^16")
    if record["sums_of_squares"]["two_adic_root_of_minus_7"] != 16565:
        raise AssertionError("the root of -7 modulo 2^16")
    if record["weighted_real_series"]["unit_terms_below_1001"] != {"2": 500, "3": 667, "5": 800}:
        raise AssertionError(f"unit terms {record['weighted_real_series']}")
    norms = record["algebra_norms"]
    if norms["squared_norm_sum"] != ["2", "2", "1"] or norms["maximum_norm_of_product"] != {"2": "1/2", "5": "1/5"}:
        raise AssertionError(f"norms {norms}")
    defects = norms["first_composition_defect_of_the_doubling"]
    if [defects[d] for d in ("2", "4", "8")] != [None, None, None] or list(defects["16"]) != [1, 10, 4, 15]:
        raise AssertionError(f"composition defects {defects}")
    if record["small_identities"]["orders_of_2_modulo_p_to_m"]["7"] != [3, 21, 147, 1029]:
        raise AssertionError("orders of 2 modulo powers of 7")
    if record["constant_rescaling"] != {"squared_skewness": "9/32", "kurtosis": "19/8"}:
        raise AssertionError(f"shape statistics {record['constant_rescaling']}")
    if record["finite_sums"] != {"3,0.5,12": 2.3642, "3,1.0,12": 13.0, "3,1.5,12": 1723.4665, "5,0.25,10": 1.4267}:
        raise AssertionError(f"finite sums {record['finite_sums']}")
    if record["exp_log_series"]["exp_9_minus_10_valuation"] != 4:
        raise AssertionError("exp(9) in Q_3")
    if record["qp_basic_facts"]["digits_of_one_fifth_base_3"] != [2, 0, 1, 2, 1, 0, 1, 2, 1]:
        raise AssertionError("digits of 1/5")
    distances = record["connes_distance"]["squared_distance_times_m_squared"]
    if distances != {"2": "1", "3": "2/3", "4": "1/2", "5": "2/5", "6": "1/3"}:
        raise AssertionError("distance on K_4")
    if record["dyadic_tree"]["lengths_cut_below_digit_sum"] != {
        "3": 2,
        "4": 6,
        "5": 13,
        "6": 31,
        "7": 67,
        "8": 148,
        "9": 315,
        "10": 672,
    }:
        raise AssertionError(f"dyadic tree {record['dyadic_tree']}")
    if record["dyadic_tree"]["largest_cover_excess_over_bound"] != 0:
        raise AssertionError("the cover bound is not attained")
    carry = record["carry_lemma"]
    if (carry["violations"], carry["pairs_within_the_repaired_hypothesis"], carry["zero_images"]) != (620, 3412, 63):
        raise AssertionError(f"carry lemma {carry}")
    if carry["violations_at_2_to_7_bits"] != [0, 4, 28, 140, 620, 2604]:
        raise AssertionError(f"carry violations by width {carry}")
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
    lattice = record["lattice_inverse_squares"]
    if abs(lattice["sierpinski_constant"] - 2.584981760) > 1e-8 or lattice["difference_at_radius_200"] != 2.58411:
        raise AssertionError(f"lattice sum {lattice}")
    k = record["k_matrix_at_2_and_3"]
    if k != {"det": 128, "two_adic_valuation_of_det": 7, "rank_mod_2": 14, "rank_of_k_plus_1_mod_3": 7}:
        raise AssertionError(f"K {k}")
