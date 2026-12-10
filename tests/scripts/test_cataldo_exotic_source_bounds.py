"""Contracts for scripts/cataldo_exotic_source_bounds.py: the null energy condition check, the throat density, the
species count, helium as a source, and wave transmission through the omega = 1 throat."""

from __future__ import annotations

import math

import cataldo_exotic_source_bounds as ceb


def test_null_energy_check_admits_equality_and_rejects_excess_tension() -> None:
    # rho c^2 + p >= 0: equality is the boundary and passes; a tension above the rest energy fails.
    if not ceb.nec_holds(1.0, -(ceb.C**2)):
        raise AssertionError("rho c^2 + p = 0 rejected")
    if ceb.nec_holds(1.0, -2.0 * ceb.C**2):
        raise AssertionError("tension above the rest energy accepted")


def test_throat_density_is_the_closed_form() -> None:
    # |rho(r0)| = c^4/(24 pi G r0^2) for the omega = 3 throat; required_abs_rho also checks it against the metric's
    # stress tensor, so a wrong power of r0 or a lost factor fails here or inside the call.
    for r0 in (ceb.R0_FEMTO, 1.0e-8, 1.0):
        expected = ceb.C**4 / (24.0 * math.pi * ceb.G * r0**2)
        if abs(ceb.required_abs_rho(r0) / expected - 1.0) > 1e-12:
            raise AssertionError(f"throat density at r0 = {r0}")


def test_species_count_scales_as_area_over_omega() -> None:
    # N = 90 r0^2/(omega pi^3 l_P^2): quadrupling r0 multiplies N by 16, omega = 1 holds three times omega = 3, and
    # the femtometer count matches the retained record (3.70384e39), which pins the prefactor the ratios cancel.
    base = ceb.lambda_count(1.0e-15)
    if abs(base / 3.70384e39 - 1.0) > 1e-5:
        raise AssertionError(f"femtometer species count {base}")
    if abs(ceb.lambda_count(4.0e-15) / base - 16.0) > 1e-9 or abs(ceb.lambda_count(1.0e-15, 1.0) / base - 3.0) > 1e-12:
        raise AssertionError("species count scaling")


def test_helium_tension_is_far_inside_the_null_energy_condition() -> None:
    # Both isotopes sustain tension (p < 0), yet |p| stays below 1e-12 of the rest energy, so neither violates the NEC.
    isotopes = ceb.helium()["isotopes"]
    if set(isotopes) != {"helium_3", "helium_4"}:
        raise AssertionError(f"isotopes {sorted(isotopes)}")
    for name, row in isotopes.items():
        ratio = row["pressure_over_rest_energy"]
        if not -1e-12 < ratio < 0.0:
            raise AssertionError(f"{name}: pressure over rest energy {ratio}")


def test_free_wave_passes_and_flipped_matching_fails() -> None:
    # With no potential the production matching transmits everything; flipping the left chain-rule sign breaks it.
    free = ceb.transmission_item((0.3, 0, "free", ceb.MATCH_RADIUS, -1.0))["transmission"]
    flipped = ceb.transmission_item((0.3, 0, "free", ceb.MATCH_RADIUS, 1.0))["transmission"]
    if abs(free - 1.0) > 1e-9:
        raise AssertionError(f"free-wave transmission {free}")
    if abs(flipped - 1.0) < 1e-3:
        raise AssertionError(f"flipped matching still transmits {flipped}")


def test_low_frequency_transmission_follows_the_matched_laws() -> None:
    # At k r0 = 2e-3 the integrated scalar and Maxwell transmissions sit within 1e-3 of 4 s^2/(4 s^2 + pi^2) and
    # 16 s^6/(16 s^6 + 81 pi^2); a wrong potential term or matching coefficient moves them by order one.
    s_ = 2.0e-3
    scalar = ceb.transmission_item((s_, 0, "scalar", ceb.MATCH_RADIUS, -1.0))["transmission"]
    em = ceb.transmission_item((s_, 1, "em", ceb.MATCH_RADIUS, -1.0))["transmission"]
    if abs(scalar / ceb.scalar_law(s_) - 1.0) > 1e-3 or abs(em / ceb.em_law(s_) - 1.0) > 1e-3:
        raise AssertionError(f"scalar {scalar} against {ceb.scalar_law(s_)}, em {em} against {ceb.em_law(s_)}")
