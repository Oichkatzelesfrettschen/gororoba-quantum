"""Contracts for the exact reproduction of Cataldo's Casimir-like wormholes (arXiv:2611.20168v1)."""

from __future__ import annotations

import math
from fractions import Fraction

import cataldo_wormhole_bounds as cwb


def test_exact_algebraic_identities_and_table1_classification() -> None:
    ident = cwb.exact_algebraic_identities()
    if ident["near_origin_pt_over_rho_w3"] != "-1":
        raise AssertionError(f"near-origin Brown-Maclay limit moved: {ident}")
    if ident["throat_pt_over_rho_w3"] != "-5/2":
        raise AssertionError(f"throat pt/rho for traversable w=3 moved: {ident}")
    if ident["traversable_w3_is_traceless"] is not False:
        raise AssertionError("traversable w=3 wormhole must not be marked traceless")
    if ident["coord_null_energy_integral_1side_coeff_w3"] != "-2/3":
        raise AssertionError(f"one-side coordinate-volume integral coeff moved: {ident}")
    if ident["coord_null_energy_integral_2sides_coeff_w3"] != "-4/3":
        raise AssertionError(f"two-side coordinate-volume integral coeff moved: {ident}")
    if ident["free_fall_throat_gamma_w3"] != "4/3" or ident["free_fall_throat_beta_sq_w3"] != "7/16":
        raise AssertionError(f"free-fall throat kinematics moved: {ident}")

    # Flare-out exclusions
    for excluded_omega in (Fraction(0, 1), Fraction(-1, 6), Fraction(-2, 3), Fraction(-1, 1)):
        row = cwb.classify_eos_exact(excluded_omega)
        if row["traversable"]:
            raise AssertionError(f"excluded omega={excluded_omega} marked traversable: {row}")
    for allowed_omega in (Fraction(3, 1), Fraction(1, 1), Fraction(1, 2), Fraction(-3, 2)):
        row = cwb.classify_eos_exact(allowed_omega)
        if not row["traversable"]:
            raise AssertionError(f"allowed omega={allowed_omega} rejected: {row}")


def test_einstein_equations_and_bianchi_hold_numerically() -> None:
    res = cwb.check_einstein_residuals_w3(1.0e8)
    if not res["exact_rational_einstein_and_bianchi_zero_residual"]:
        raise AssertionError(f"exact rational Einstein/Bianchi check failed: {res}")
    if res["max_rel_err_b_prime_fd"] >= 1e-8:
        raise AssertionError(f"b'(r) FD residual too large: {res}")
    if res["max_rel_err_phi_prime_fd"] >= 1e-8:
        raise AssertionError(f"phi'(r) FD residual too large: {res}")
    if res["max_rel_err_bianchi_eq10"] >= 1e-12:
        raise AssertionError(f"Bianchi identity residual too large: {res}")


def test_coordinate_vs_proper_volume_null_energy_integrals() -> None:
    viq = cwb.null_energy_integrals_w3(1.0e8)
    expected_2sides = -(4.0 / 3.0) * (cwb.C**4 / cwb.G) * 1.0e8
    if not math.isclose(viq["coord_2sides_J"], expected_2sides, rel_tol=1e-13):
        raise AssertionError(f"two-side coordinate-volume null-energy integral mismatch: {viq}")
    if viq["coord_2sides_quadrature_rel_err"] >= 1e-10:
        raise AssertionError(f"quadrature failed to reproduce -(4/3)(c^4/G)r0: {viq}")
    if not math.isclose(viq["proper_over_coord_exact_factor"], math.pi / math.sqrt(3.0), rel_tol=1e-13):
        raise AssertionError(f"proper/coord geometric ratio moved: {viq}")
    if viq["label_coord"] != "coordinate_volume_null_energy_integral_not_proper_exotic_mass":
        raise AssertionError("coordinate-volume integral must carry explicit non-proper-mass label")


def test_garattini_planck_limit_and_cataldo_macroscopic_traversability() -> None:
    gar = cwb.garattini_planck_limit()
    if not math.isclose(gar["r0_omega3_over_planck_length"], math.sqrt(math.pi**3 / 30.0), rel_tol=1e-13):
        raise AssertionError(f"Garattini w=3 throat moved: {gar}")

    ht = cwb.human_traversability_w3(1.0e8, 2.0, cwb.G_EARTH)
    if not (6.0 < ht["proper_transit_time_days"] < 6.2):
        raise AssertionError(f"6.1-day transit time not reproduced: {ht}")
    if not (0.66 < ht["free_fall_throat_v_over_c_inf"] < 0.662):
        raise AssertionError(f"0.66c throat velocity not reproduced: {ht}")
    if not (0.30 < ht["radial_tidal_at_throat_g"] < 0.32 and 0.94 < ht["lateral_tidal_at_throat_g"] < 0.96):
        raise AssertionError(f"tidal accelerations at 1e8 m moved: {ht}")
    if not (ht["amplitude_ratio_over_physical_casimir_garattini"] > 1e85):
        raise AssertionError(f"Casimir amplification gap moved: {ht}")


def test_conditional_ford_roman_qi_and_self_test_controls() -> None:
    qi = cwb.conditional_ford_roman_qi_w3(1.0e8, 0.01)
    assumptions = qi["assumptions"]
    for key in ("authority", "field", "state", "sampling_function", "sampling_fraction_f", "local_curvature_condition"):
        if key not in assumptions:
            raise AssertionError(f"missing conditional QI assumption field: {key}")
    if "gr-qc/9510071" not in str(assumptions["authority"]):
        raise AssertionError(f"wrong Ford-Roman authority: {assumptions}")
    if not qi["static_throat_observer"]["violates_conditional_qi"]:
        raise AssertionError("macroscopic r0=1e8 m must violate conditional static Ford-Roman QI")

    cwb.run_self_test()
