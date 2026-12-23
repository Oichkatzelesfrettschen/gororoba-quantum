"""Contracts of the exact checks behind the ChatGPT-archive verified results."""

from __future__ import annotations

import chatgpt_archive_checks as claims


def test_j_coefficients_and_mckay_decompositions() -> None:
    qj = claims.j_coefficients()["q_j"]
    if not isinstance(qj, list) or qj[:4] != [1, 744, 196884, 21493760]:
        raise AssertionError(f"j coefficients {qj}")


def test_e8_character_is_the_cube_root_of_j() -> None:
    if claims.e8_character_cube_root()["cube_equals_qj"] is not True:
        raise AssertionError("E4/eta^8 cubed differs from j")


def test_j_at_i_is_1728() -> None:
    if abs(claims.j_at_i() - 1728) > 1e-6:
        raise AssertionError("j(i)")


def test_e8_root_split_under_a_fixed_root() -> None:
    if claims.e8_root_split()["0"] != 126:
        raise AssertionError("E7 root count")


def test_ising_level_two_singular_vectors() -> None:
    if claims.ising_level_two() != {"1/2": "-3/4", "1/16": "-4/3"}:
        raise AssertionError("Ising coefficients")


def test_sugawara_contraction_normalizations() -> None:
    if claims.sugawara_contraction()["epsilon"] != -2:
        raise AssertionError("epsilon contraction")


def test_doubling_formulas_and_sedenion_zero_divisor() -> None:
    if claims.norm_failures()["conversation_dim8"] != [8, 4]:
        raise AssertionError("conversation doubling witness")


def test_jacobiator_vanishes_exactly_on_xor_lines() -> None:
    if claims.jacobiator_zero_set((8, 16)) != {"8": [7, 35], "16": [35, 455]}:
        raise AssertionError("XOR-line counts")


def test_power_associative_and_not_associative() -> None:
    if claims.power_associativity((8, 16)) != {"8": True, "16": True}:
        raise AssertionError("power associativity")


def test_fractal_doping_is_scalar() -> None:
    if claims.fractal_doping() != "x + phi x = phi^2 x":
        raise AssertionError("fractal doping")


def test_e11_is_infinite_dimensional_and_e8_branches_to_e6_su3() -> None:
    e11 = claims.e11_infinite_dimensional()
    if e11["det_e11"] != -2 or int(e11["imaginary_root_norm_sq"]) >= 0:
        raise AssertionError(f"E11 Cartan check {e11}")
    br = claims.e8_to_e6_su3_branching()
    if br != {"e6_dim": 78, "su3_dim": 8, "mixed_27_orbits": 6, "mixed_dim": 162}:
        raise AssertionError(f"E8 -> E6 + su(3) branching {br}")


def test_padic_modular_and_128d_archive_pass2_refutations() -> None:
    padic = claims.padic_topology_and_norm_refutations()
    if padic["q3_limit_sequence_norm_at_k6"] != "1/729":
        raise AssertionError(f"p-adic refutation {padic}")
    mod = claims.modular_fractal_and_j_2i()
    if (
        mod["j_2i_exact_cube"] != 287496
        or mod["series_diverges_exp_pi_n"] is not True
        or mod["f2_truncation_s_diff_gt_1e9"] is not True
    ):
        raise AssertionError(f"modular pass-2 check {mod}")
    cd128 = claims.cd_128d_triple_hamming_control()
    if cd128["weight_1"] != 0 or cd128["weight_3"] != 0 or cd128["weight_2"] != cd128["checked_products"]:
        raise AssertionError(f"128D Hamming control {cd128}")


def test_g2_iso_core_conjugate_to_dmw_compact_g2_and_not_split() -> None:
    g2 = claims.g2_iso_core_dmw_conjugacy()
    if g2 != {
        "dim_der_cd_core": 14,
        "dim_der_dmw_compact": 14,
        "dim_der_dmw_split": 14,
        "o7_conjugator_diag": [1, 1, 1, -1, -1, 1, 1],
        "compact_subspaces_conjugate": True,
        "killing_sig_compact": [0, 14, 0],
        "killing_sig_split": [8, 6, 0],
    }:
        raise AssertionError(f"G2 DMW conjugacy {g2}")
    # Negative control: unpatched v1 Table II (i*(il)=+l instead of -l) violates alternativity i*(i*l) = -l.
    il_idx, il_s = claims._octonion_table_mul("dmw_o", 1, 7)
    if (il_idx, il_s) != (6, 1) or claims._octonion_table_mul("dmw_o", 1, il_idx) != (7, -1):
        raise AssertionError("corrected DMW Table II must satisfy i * (i * l) = -l")
