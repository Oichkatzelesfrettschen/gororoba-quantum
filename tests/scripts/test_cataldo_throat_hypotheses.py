"""Contracts for scripts/cataldo_throat_hypotheses.py: closed forms, the potential, the throat integral and the
Standard-Model window of the Maldacena-Milekhin-Popov construction."""

from __future__ import annotations

import math
from fractions import Fraction

import cataldo_throat_hypotheses as cth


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
