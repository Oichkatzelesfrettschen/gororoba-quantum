"""Contracts and mutant-killing regressions for scripts/cataldo_wormhole_bounds.py."""

from __future__ import annotations

import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import cataldo_wormhole_bounds as cwb
import pytest


def test_exact_algebraic_identities_and_table1_classification() -> None:
    ident = cwb.exact_algebraic_identities()
    if ident["near_origin_pt_over_rho_w3"] != "-1":
        raise AssertionError(f"near-origin Brown-Maclay limit moved: {ident}")
    if ident["throat_pt_over_rho_w3"] != "-5/2":
        raise AssertionError(f"throat pt/rho for traversable w=3 moved: {ident}")
    if ident["asymptotic_pt_over_rho_w3"] != "-3":
        raise AssertionError(f"asymptotic pt/rho moved: {ident}")
    if ident["traversable_w3_is_traceless"] is not False:
        raise AssertionError("traversable w=3 wormhole must not be marked traceless")
    if ident["general_omega_exterior_trace_exact"] is not True:
        raise AssertionError("general-omega exterior trace check failed")
    if ident["coord_null_energy_integral_1side_coeff_w3"] != "-2/3":
        raise AssertionError(f"one-side coordinate-volume integral coeff moved: {ident}")
    if ident["coord_null_energy_integral_2sides_coeff_w3"] != "-4/3":
        raise AssertionError(f"two-side coordinate-volume integral coeff moved: {ident}")
    if ident["free_fall_throat_gamma_w3"] != "4/3" or ident["free_fall_throat_beta_sq_w3"] != "7/16":
        raise AssertionError(f"free-fall throat kinematics moved: {ident}")
    if ident["free_fall_throat_boosted_rho_over_static_rho_w3"] != "37/9":
        raise AssertionError(f"boosted rho/rho ratio moved: {ident}")
    if ident["boosted_over_static_qi_ratio_exact_w3"] != "333/256":
        raise AssertionError(f"boosted/static QI ratio moved: {ident}")

    # Flare-out exclusions and explicit omega = -1/3 boundary
    for excluded_omega in (Fraction(0, 1), Fraction(-1, 6), Fraction(-1, 3), Fraction(-2, 3), Fraction(-1, 1)):
        row = cwb.classify_eos_exact(excluded_omega)
        if row["traversable"]:
            raise AssertionError(f"excluded omega={excluded_omega} marked traversable: {row}")
    if cwb.classify_eos_exact(Fraction(-1, 3))["matter_class"] != "dark_energy_boundary":
        raise AssertionError("omega = -1/3 must classify explicitly as dark_energy_boundary")
    for allowed_omega in (Fraction(3, 1), Fraction(1, 1), Fraction(1, 2), Fraction(-3, 2)):
        row = cwb.classify_eos_exact(allowed_omega)
        if not row["traversable"]:
            raise AssertionError(f"allowed omega={allowed_omega} rejected: {row}")


def test_einstein_equations_and_mutant_sensitivity(monkeypatch: pytest.MonkeyPatch) -> None:
    res = cwb.check_einstein_residuals_w3(1.0e8)
    if not res["exact_rational_einstein_and_bianchi_zero_residual"]:
        raise AssertionError(f"exact rational Einstein/Bianchi check failed: {res}")
    if res["max_rel_err_g_tt_direct_fd"] >= 1e-6:
        raise AssertionError(f"direct G_tt residual too large: {res}")
    if res["max_rel_err_g_rr_direct_fd"] >= 1e-6:
        raise AssertionError(f"direct G_rr residual too large: {res}")
    if res["max_rel_err_g_th_direct_fd"] >= 1e-5:
        raise AssertionError(f"direct G_th residual too large: {res}")
    if res["max_rel_err_bianchi_eq10"] >= 1e-6:
        raise AssertionError(f"Bianchi identity residual too large: {res}")

    # Mutant control: perturbing shape_b must trip the direct Einstein residual check.
    orig_shape_b = cwb.shape_b
    monkeypatch.setattr(cwb, "shape_b", lambda r, r0, om: orig_shape_b(r, r0, om) + 1.0e6)
    mut_res = cwb.check_einstein_residuals_w3(1.0e8)
    if mut_res["max_rel_err_g_rr_direct_fd"] < 1e-3:
        raise AssertionError(f"perturbed shape_b escaped direct Einstein residual check: {mut_res}")


def test_exp_2phi_domain_guards() -> None:
    with pytest.raises(RuntimeError, match="non-positive redshift base"):
        cwb.exp_2phi(1.0e8, 1.0e8, -0.5)
    with pytest.raises(RuntimeError, match="redshift pole"):
        cwb.exp_2phi(1.0e8, 1.0e8, -1.0)


def test_coordinate_vs_proper_volume_null_energy_integrals() -> None:
    viq = cwb.null_energy_integrals_w3(1.0e8)
    expected_2sides = -(4.0 / 3.0) * (cwb.C**4 / cwb.G) * 1.0e8
    if not math.isclose(viq["coord_2sides_J"], expected_2sides, rel_tol=1e-13):
        raise AssertionError(f"two-side coordinate-volume null-energy integral mismatch: {viq}")
    if viq["coord_2sides_quadrature_rel_err"] >= 1e-12:
        raise AssertionError(f"quadrature failed to reproduce -(4/3)(c^4/G)r0: {viq}")
    if not math.isclose(viq["proper_over_coord_exact_factor"], math.pi / math.sqrt(3.0), rel_tol=1e-13):
        raise AssertionError(f"proper/coord geometric ratio moved: {viq}")
    if viq["general_omega_proper_factor_max_rel_err"] >= 1e-12:
        raise AssertionError(f"general-omega proper/coord factor mismatch: {viq}")
    if viq["label_coord"] != "coordinate_volume_null_energy_integral_not_proper_exotic_mass":
        raise AssertionError("coordinate-volume integral must carry explicit non-proper-mass label")


def test_garattini_planck_limit_and_cataldo_macroscopic_traversability() -> None:
    gar = cwb.garattini_planck_limit()
    if not math.isclose(gar["r0_omega3_over_planck_length"], 1.016633, rel_tol=1e-5):
        raise AssertionError(f"Garattini w=3 throat moved: {gar}")
    if not math.isclose(gar["r0_omega1_over_planck_length"], 0.586953, rel_tol=1e-5):
        raise AssertionError(f"Garattini w=1 throat moved: {gar}")

    ht = cwb.human_traversability_w3(1.0e8, 2.0, cwb.G_EARTH)
    if not math.isclose(ht["proper_transit_time_days"], 6.107, rel_tol=1e-3):
        raise AssertionError(f"6.107-day proper transit time not reproduced: {ht}")
    if not math.isclose(ht["station_transit_time_days"], 6.108, rel_tol=1e-3):
        raise AssertionError(f"6.108-day station transit time not reproduced: {ht}")
    if not math.isclose(ht["free_fall_throat_v_over_c_inf"], math.sqrt(7.0) / 4.0, rel_tol=1e-12):
        raise AssertionError(f"0.6614c throat velocity not reproduced: {ht}")
    if not (
        math.isclose(ht["radial_tidal_at_throat_g"], 0.3057, rel_tol=2e-3)
        and math.isclose(ht["lateral_tidal_at_throat_g"], 0.9511, rel_tol=2e-3)
    ):
        raise AssertionError(f"tidal accelerations at 1e8 m moved: {ht}")
    if not math.isclose(ht["amplitude_ratio_over_physical_casimir_garattini"], 3.704e85, rel_tol=2e-3):
        raise AssertionError(f"Casimir amplification gap moved: {ht}")


def test_conditional_ford_roman_qi_and_visser_anec() -> None:
    qi = cwb.conditional_ford_roman_qi_w3(1.0e8, 0.01)
    assumptions = qi["assumptions"]
    for key in ("authority", "field", "state", "sampling_function", "sampling_fraction_f", "local_curvature_condition"):
        if key not in assumptions:
            raise AssertionError(f"missing conditional QI assumption field: {key}")
    if "gr-qc/9510071" not in str(assumptions["authority"]):
        raise AssertionError(f"wrong Ford-Roman authority: {assumptions}")
    if not qi["static_throat_observer"]["violates_conditional_qi"]:
        raise AssertionError("macroscopic r0=1e8 m must violate conditional static Ford-Roman QI")
    if not math.isclose(qi["radial_freefall_throat_observer"]["abs_rho_over_abs_qi_bound"], 7.408e76, rel_tol=5e-3):
        raise AssertionError(f"boosted QI violation ratio moved: {qi}")
    if not math.isclose(
        qi["radial_freefall_throat_observer"]["boosted_over_static_qi_ratio"], 333.0 / 256.0, rel_tol=1e-12
    ):
        raise AssertionError(f"boosted/static QI ratio moved: {qi}")

    vis = cwb.visser_realizability_and_anec_w3(1.0e8)
    if not math.isclose(vis["equivalent_casimir_plate_separation_m"], 4.0535e-14, rel_tol=2e-3):
        raise AssertionError(f"Visser a_eq moved: {vis}")
    if not math.isclose(vis["throat_radial_tension_J_m3"], 4.815e26, rel_tol=2e-3):
        raise AssertionError(f"Visser throat tension moved: {vis}")
    if not math.isclose(vis["throat_tension_over_atomic_limit"], 3.01e15, rel_tol=5e-3):
        raise AssertionError(f"Visser tension/atomic ratio moved: {vis}")
    if not math.isclose(
        vis["visser_1d_anec_coeff_over_c4_div_2piGr0"], 4.0 * math.pi / (9.0 * math.sqrt(3.0)), rel_tol=1e-13
    ):
        raise AssertionError(f"Visser 1D ANEC coeff moved: {vis}")
    if vis["visser_1d_anec_si_quadrature_rel_err"] >= 1e-12:
        raise AssertionError(f"Visser 1D ANEC quadrature mismatch: {vis}")
    ts = vis["poisson_visser_thin_shell_comparison"]
    if ts["binding_for_cataldo_smooth_solution"] is not False or ts["cataldo_throat_over_gm_adm_exact"] != "3":
        raise AssertionError(f"Poisson-Visser thin-shell comparison metadata broken: {ts}")
    if ts["thin_shell_v_double_prime_at_3m_times_m_sq_exact"] != "-2/9":
        raise AssertionError(f"Poisson-Visser V''(3M) moved: {ts}")


def test_cli_out_check_and_self_test(tmp_path: Path) -> None:
    out_file = tmp_path / "cataldo.json"
    script_path = Path(cwb.__file__).resolve()
    subprocess.run([sys.executable, str(script_path), "--out", str(out_file)], check=True, capture_output=True)
    subprocess.run([sys.executable, str(script_path), "--check", str(out_file)], check=True, capture_output=True)
    cwb.run_self_test()
