"""Contracts for scripts/cataldo_throat_hypotheses.py: closed forms, the potential, the throat integral and the
Standard-Model window of the Maldacena-Milekhin-Popov construction."""

from __future__ import annotations

import math
from fractions import Fraction

import cataldo_throat_hypotheses as cth
import mpmath


def test_maxwell_coefficients_are_the_closed_fractions() -> None:
    # C_l/pi = l [(2l-1)!! (2l+1)!!]^2/(2 (l+1) (l!)^2); a double-factorial or normalization error moves every value.
    got = [cth.c_ell_over_pi(ell) for ell in (1, 2, 3)]
    if got != [Fraction(9, 4), Fraction(675, 4), Fraction(826875, 32)]:
        raise AssertionError(f"C_l/pi = {got}")


def test_potential_matches_the_cataldo_metric() -> None:
    # V = (1/(2r)) d(F^2)/dr from the shape and redshift functions of cataldo_wormhole_bounds; a wrong exponent of the
    # redshift factor or a dropped term of the derivative breaks the agreement at every omega but 2.
    gaps = {w: cth.potential_check(w) for w in (2.0, 3.0, 5.0)}
    if max(gaps.values()) > 1e-6:
        raise AssertionError(f"potential against the metric: {gaps}")


def test_throat_integral_matches_its_hypergeometric_form() -> None:
    # J(omega) = 4 2F1(1, 1 - omega/2; 3/2; -1/omega): J(1) = pi, J(2) = 4, J(3) = 2 + 4 pi/(3 sqrt 3), J(4) = 14/3.
    exact = {1.0: math.pi, 2.0: 4.0, 3.0: cth.J_CLOSED, 4.0: 14.0 / 3.0}
    for w, value in exact.items():
        if abs(cth.j_closed(w) / value - 1.0) > 1e-12:
            raise AssertionError(f"closed form J({w}) = {cth.j_closed(w)}, expected {value}")
    for w in (3.0, 5.0):
        quad, closed = cth.j_item(w)
        if abs(quad / closed - 1.0) > 1e-9:
            raise AssertionError(f"J({w}): quadrature {quad} against closed form {closed}")


def test_sign_flipped_decomposition_reads_no_incident_wave() -> None:
    # A free wave sent right has no incident component in the flipped decomposition; a phase or sign error in the
    # extraction of the incident amplitude leaves one.
    amplitude = cth.two_sided_item(("free", 0.3, 1.0e3, -1.0))["incident_amplitude"]
    if amplitude > 1e-6:
        raise AssertionError(f"flipped decomposition reads incident amplitude {amplitude}")


def test_standard_model_window_uses_the_unit_charge_coupling() -> None:
    # MMP count N_f = 54 with the lowest hypercharge one, so the coupling is g'/6; the conventional g' with N_f = 54
    # gives r_e = 4.73e-26 m and 63.6 kg at g' = 0.36.
    window = cth.mmp_dark()["standard_model_window"]["g_prime_0.36"]
    if window["g_mmp"] != 0.06 or abs(window["r_e_max_m"] / 2.30804e-26 - 1.0) > 1e-5:
        raise AssertionError(f"Standard-Model window {window}")
    if abs(window["mouth_mass_max_kg"] / 31.0799 - 1.0) > 1e-5:
        raise AssertionError(f"mouth mass {window['mouth_mass_max_kg']}")


def test_supernova_emission_stays_below_the_bound() -> None:
    margin = cth.supernova()["femto_emissivity_over_bound"]
    if not 0.0 < margin < 1e-10:
        raise AssertionError(f"femtometer emissivity over the SN 1987A bound: {margin}")


def test_arbitrary_precision_solver_passes_a_free_wave_and_matches_the_integrator() -> None:
    # With no potential the 60-digit Taylor and Jost route transmits everything; at s = 0.1 it agrees with the
    # double-precision two-sided integration, so a wrong recurrence, step or Wronskian split shows here.
    free = cth.arb_transmission(("0.3", "free", cth.ARB_DIGITS, cth.ARB_MATCH, cth.ARB_OSC))
    if abs(free["transmission_minus_1"]) > 1e-40:
        raise AssertionError(f"free wave {free}")
    arb = cth.arb_transmission(("0.1", "ellis", cth.ARB_DIGITS, cth.ARB_MATCH, cth.ARB_OSC))["transmission"]
    dop = cth.two_sided_item(("ellis", 0.1, 1.0e3, 1.0))["transmission"]
    if abs(arb / dop - 1.0) > 1e-8:
        raise AssertionError(f"60-digit {arb} against DOP853 {dop}")


def test_neff_weights_reproduce_planck_eq_65() -> None:
    # 4/7 per bosonic and 1/2 per fermionic degree of freedom: a dark photon alone gives 8/7 x^4, one boson decoupled
    # above top freeze-out gives the paper's 0.027, and under Planck's one-tailed room 0.30 two thermal dark Dirac
    # flavors fit and three do not; the ceilings lock the room itself, since 0.284 also admits two flavors.
    if abs(cth.delta_neff(0.0, 1.0) - 8.0 / 7.0) > 1e-15 or abs(cth.delta_neff(1.0, 1.0) - 22.0 / 7.0) > 1e-15:
        raise AssertionError("Delta N_eff weights")
    cosmo = cth.cosmology()
    if abs(cosmo["one_boson_check_against_0.027"] - 0.027) > 5e-4 or cosmo["max_N_D_decoupled_above_top"] != 2:
        raise AssertionError(f"cosmology {cosmo}")
    if abs(cosmo["x_max_by_N_D"]["1"] / 0.5558 - 1.0) > 2e-4 or abs(cosmo["x_max_by_N_D"]["10"] / 0.3451 - 1.0) > 2e-4:
        raise AssertionError(f"one-tailed ceilings {cosmo['x_max_by_N_D']}")


def test_catalog_scales() -> None:
    # Plates matching the need sit at the geometric mean of the Garattini radius and r0, so at r0 = r_G they coincide;
    # the Landau velocity lies below Delta/(hbar k_R); a squeezed mode stays above -1/2 quantum.
    cat = cth.catalog()
    r_g = cat["garattini_radius_m"]
    at_rg = cat["casimir_plate_spacing_matching_need"][f"{r_g:.4e}"]["spacing_m"]
    if abs(at_rg / r_g - 1.0) > 1e-5:
        raise AssertionError(f"spacing at the Garattini radius {at_rg}")
    if not cat["he4_roton_landau_velocity_m_s"] < cat["he4_roton_gap_over_hbar_kR_m_s"]:
        raise AssertionError("Landau velocity")
    if not -0.5 < cat["squeezed_15dB"]["min_local_energy_density_quanta_per_mode_volume"] < -0.48:
        raise AssertionError("squeezed minimum")


def test_electron_is_far_above_the_femtometer_mass_ceiling() -> None:
    envelope = cth.mmp_dark()["hypercharge_envelope_at_femtometer"]
    if min(row["electron_over_ceiling"] for row in envelope.values()) < 1e11:
        raise AssertionError(f"hypercharge envelope {envelope}")


def test_jost_tail_matches_taylor_steps_where_the_correction_is_large() -> None:
    # At s = 1 the asymptotic Jost series reaches 60 digits only for s x near 100 (at s x = 20 it diverges first, and
    # the solver's guard raises); at x = 100 its correction c_3 x^-3 is still 1.7e-7. Taylor steps from the Jost
    # solution at x = 120 must land on the Jost solution at x = 100, and the bare plane wave must miss it.
    with mpmath.workdps(cth.ARB_DIGITS):
        s_ = mpmath.mpf(1)
        u, du = cth._jost_right(s_, mpmath.mpf(120), "ellis")
        x = mpmath.mpf(120)
        while x > 100:
            h = -min(mpmath.sqrt(1 + x * x) / 2, mpmath.mpf(cth.ARB_OSC), x - 100)
            u, du = cth._taylor_step(x, h, u, du, s_ * s_, "ellis")
            x += h
        f, df = cth._jost_right(s_, mpmath.mpf(100), "ellis")
        if abs(u - f) + abs(du - df) > mpmath.mpf(10) ** -40:
            raise AssertionError(f"Taylor against Jost: {abs(u - f)}")
        if abs(mpmath.exp(100j) - f) < 1e-8:
            raise AssertionError("the plane wave already matches the Jost solution at x = 100")
