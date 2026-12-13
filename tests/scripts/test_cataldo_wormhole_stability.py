"""Contracts for scripts/cataldo_wormhole_stability.py: reduction checks, both controls, and a mutant."""

from __future__ import annotations

from fractions import Fraction

import cataldo_reduction_copy as crc
import cataldo_wormhole_stability as cws
import numpy as np
import pytest

SMALL_GRID = (150, 300)


@pytest.fixture(autouse=True)
def stored_reduction(monkeypatch: pytest.MonkeyPatch) -> None:
    # The generic reduction takes 4.2 s of CPU on a cold worker (measured on the x86-64 compute workstation, CPython
    # 3.14.7); these tests read its stored copy, which tests/scripts/test_cataldo_reduction_copy.py compares with the
    # live reduction. The self-test gate of scripts/cataldo_wormhole_stability.py runs the live reduction.
    monkeypatch.setattr(cws, "generic_reduction", crc.stored_reduction)


def test_reduction_checks_and_ghost_scalar_control() -> None:
    red = cws.generic_reduction()
    if red["d"] is None:
        raise AssertionError("reduction returned no time coefficient")
    exact = cws.ggs_control_exact()
    if "3" not in exact["W"]:
        raise AssertionError(f"W moved: {exact}")
    s2 = cws._control_item((600, 2.0))
    if abs(1.0 / np.sqrt(s2) - cws.GGS_TABLE_I_TAU_OVER_R_GAMMA0) > 1e-3:
        raise AssertionError(f"control growth time moved: {s2}")


@pytest.mark.audit
def test_bronnikov_stable_and_mutant() -> None:
    stable = cws._bronnikov_item(("1/2", 2, 0.0))
    if stable["growing"] or stable["unresolved"]:
        raise AssertionError(f"Bronnikov stable case grew: {stable}")
    mutant = cws._bronnikov_item(("1/2", 2, cws.BRONNIKOV_MUTANT_WELL))
    if not mutant["growing"]:
        raise AssertionError(f"lowered potential found no mode: {mutant}")


@pytest.mark.audit
def test_ghost_scalar_equivalence_and_phantom_ill_posedness() -> None:
    scalar = cws._search_item(("1", "slope"))
    if abs(scalar["tau_over_r0"] - cws.GGS_TABLE_I_TAU_OVER_R_GAMMA0) > 1e-3:
        raise AssertionError(f"omega = 1 slope run is not the ghost scalar: {scalar}")
    phantom = cws._search_item(("-3/2", "slope"))
    if not phantom["ill_posed"] or abs(phantom["radial_signal_speed_sq_samples"][2] + 1.5) > 1e-9:
        raise AssertionError(f"phantom branch verdict moved: {phantom}")


def test_bronnikov_verdicts_small_grid() -> None:
    stable = cws._bronnikov_item(("1/2", 2, 0.0), SMALL_GRID)
    if stable["growing"] or stable["unresolved"]:
        raise AssertionError(f"Bronnikov stable case grew on the small grid: {stable}")
    mutant = cws._bronnikov_item(("1/2", 2, cws.BRONNIKOV_MUTANT_WELL), SMALL_GRID)
    if not mutant["growing"]:
        raise AssertionError(f"lowered potential found no mode on the small grid: {mutant}")


def test_phantom_ill_posed_small_grid() -> None:
    phantom = cws._search_item(("-3/2", "slope"), SMALL_GRID)
    if not phantom["ill_posed"] or abs(phantom["radial_signal_speed_sq_samples"][2] + 1.5) > 1e-9:
        raise AssertionError(f"phantom branch not ill-posed on the small grid: {phantom}")


@pytest.mark.parametrize(
    ("omega", "closure", "tau"),
    [("1", "slope", cws.GGS_TABLE_I_TAU_OVER_R_GAMMA0), ("3", "slope", 0.6712), ("3", "isotropic", 1.0731)],
)
def test_search_growth_times_small_grid(omega: str, closure: str, tau: float) -> None:
    row = cws._search_item((omega, closure), SMALL_GRID)
    if abs(row.get("tau_over_r0", 0.0) - tau) > 1e-3:
        raise AssertionError(f"growth time moved for omega = {omega}, {closure}: {row}")
    speed = row["radial_signal_speed_sq_samples"]
    if max(abs(v - float(Fraction(omega))) for v in speed) > 1e-9:
        raise AssertionError(f"radial signal speed squared is not omega: {speed}")


def test_background_matches_cataldo_density() -> None:
    for omega in ("3", "1"):
        if cws.background_check(Fraction(omega))["max_rel_residual"] >= 1e-30:
            raise AssertionError(f"background mismatch at omega = {omega}")


def test_weakened_ghost_potential_moves_growth_time() -> None:
    fs = [lambda v: np.ones_like(v), lambda v: np.zeros_like(v), lambda v: 1.0 / (1.0 + v**2) ** 2]
    top = float(np.max(cws._spectrum(fs, lambda v: np.ones_like(v), 300, 2.0).real))
    if abs(1.0 / np.sqrt(top) - cws.GGS_TABLE_I_TAU_OVER_R_GAMMA0) <= 0.1:
        raise AssertionError(f"weakened-W mutant passed: {top}")


def test_radial_stiffness_removes_and_tangential_response_keeps_omega_3_mode() -> None:
    stiff = cws._search_item(("3", "stiff:4"), SMALL_GRID)
    if "growing_s2" in stiff or stiff["max_re_s2"] > cws.GROWTH_FLOOR or stiff["verdict"].startswith("growing"):
        raise AssertionError(f"radial stiffness 4/r^5 kept the real omega = 3 mode: {stiff}")
    soft = cws._search_item(("3", "beta:100"), SMALL_GRID)
    if soft.get("growing_s2", 0.0) <= 9 / 16:
        raise AssertionError(f"tangential response beta_t = 100 removed the omega = 3 mode: {soft}")


def test_unconverged_positive_growth_reads_unresolved_small_grid() -> None:
    row = cws._search_item(("3", "beta:-100"), SMALL_GRID)
    if row["max_re_s2"] <= 1.0 or row["verdict"].startswith("none found"):
        raise AssertionError(f"positive Re(s^2) read as no growing mode: {row}")


def test_bronnikov_unconverged_growth_reads_unresolved(monkeypatch: pytest.MonkeyPatch) -> None:
    stable = cws._bronnikov_item(("1/2", 2, 0.0), SMALL_GRID)
    if stable["unresolved"]:
        raise AssertionError(f"Bronnikov stable case read unresolved: {stable}")
    monkeypatch.setattr(cws, "_converged", lambda a, b, tol=2e-3: [])
    row = cws._bronnikov_item(("1/2", 2, cws.BRONNIKOV_MUTANT_WELL), SMALL_GRID)
    if row["growing"] or not row["unresolved"]:
        raise AssertionError(f"unconverged Bronnikov growth read as stable: {row}")


def test_matched_complex_candidate_reads_unresolved_small_grid() -> None:
    row = cws._search_item(("3", "stiff:10"), SMALL_GRID)
    if not row["verdict"].startswith("unresolved: complex s^2 candidate"):
        raise AssertionError(f"stiffness 10/r^5 complex pair read as a clean verdict: {row}")
    if abs(row["complex_candidate_re_s"] - 0.0685) > 2e-3:
        raise AssertionError(f"stiffness 10/r^5 candidate moved: {row}")


def test_chebyshev_collocation_keeps_real_mode_and_lacks_complex_candidate() -> None:
    iso = cws.chebyshev_cross_check(("3", "isotropic", 201, 2.0))["spectrum"]
    if abs(float(np.max(iso.real)) - 0.868448) > 1e-5:
        raise AssertionError(f"collocation lost the isotropic real mode: {np.max(iso.real)}")
    stiff = cws.chebyshev_cross_check(("3", "stiff:10", 301, 4.0))["spectrum"]
    near = stiff[int(np.argmin(np.abs(stiff - (-1.657724 + 0.176668j))))]
    if abs(near - (-1.657724 + 0.176668j)) < 0.1 or abs(near.imag) > 1e-6:
        raise AssertionError(f"collocation carries the finite-difference complex candidate: {near}")


def test_stiffness_threshold_bracket_small_grid() -> None:
    below = cws._search_item(("3", "stiff:3.2"), SMALL_GRID)
    tops = [g["converged_growing_s2"][0][0] for g in below["grids"].values() if g["converged_growing_s2"]]
    if len(tops) != 2 or not all(0.0 < t < 0.05 for t in tops) or below["verdict"].startswith("none found"):
        raise AssertionError(f"stiffness 3.2/r^5 lost the omega = 3 mode: {below}")
    above = cws._search_item(("3", "stiff:3.3"), SMALL_GRID)
    if not above["verdict"].startswith("none found"):
        raise AssertionError(f"stiffness 3.3/r^5 kept the omega = 3 mode: {above}")


def test_shooting_recovers_isotropic_control() -> None:
    near = cws.shooting_root(("isotropic", complex(0.8684, 0.0), "robin", 30.0, 1e-6))
    if abs(near["s2"][0] - 0.868448) > 1e-5 or near["s2"][1] != 0.0:
        raise AssertionError(f"shooting lost the isotropic real mode: {near}")


@pytest.mark.audit
def test_shooting_throat_start_bias() -> None:
    near = cws.shooting_root(("isotropic", complex(0.8684, 0.0), "robin", 30.0, 1e-6))
    # The truncated even series seeds the odd y^3 solution with amplitude of order y0.
    coarse = cws.shooting_root(("isotropic", complex(0.8684, 0.0), "robin", 30.0, 1e-3))
    if abs(coarse["s2"][0] - near["s2"][0]) < 1e-4:
        raise AssertionError(f"throat start bias vanished at y0 = 1e-3: {coarse}")


@pytest.mark.audit
def test_shooting_decides_stiffness_10_pair() -> None:
    root = cws.shooting_root(("stiff:10", complex(-1.6577, 0.1767), "robin", 100.0, 1e-6))
    s2 = complex(*root["s2"])
    if abs(s2 - (-1.657715 + 0.176672j)) > 2e-5 or abs(root["re_s"] - 0.068512) > 2e-5:
        raise AssertionError(f"stiffness 10/r^5 shooting root moved: {root}")


@pytest.mark.audit
def test_shooting_mode_is_continuous_and_angular_reduction_holds() -> None:
    s2 = complex(-1.6577150, 0.1766724)
    good = cws.mode_constraints("stiff:10", s2)
    if good["angular_equation_max_relative_residual"] > 1e-8:
        raise AssertionError(f"reduction violates G^theta_theta: {good}")
    if good["match_value_jump"] > 1e-9 or good["match_derivative_jump"] > 1e-6:
        raise AssertionError(f"assembled mode jumps at the match: {good}")
    if good["array_derivative_consistency"] > 1e-3 or good["array_ode_residual"] > 1e-3:
        raise AssertionError(f"assembled mode arrays violate the reduced equation: {good}")
    bad = cws.mode_constraints("stiff:10", s2, 0.01 + 0j)
    if bad["angular_equation_max_relative_residual"] < 1e-4:
        raise AssertionError(f"constraint mutant passed: {bad}")
    # Off the eigenvalue the angular reduction still holds, and only the match jump separates the cases.
    off = cws.mode_constraints("stiff:10", s2 + 0.01, at_root=False)
    if off["angular_equation_max_relative_residual"] > 1e-8 or off["array_ode_residual"] < 1e-2:
        raise AssertionError(f"match jump does not separate an eigenvalue from a nearby s^2: {off}")


@pytest.mark.audit
def test_shooting_counts_one_eigenvalue_in_upper_disk() -> None:
    one = cws.shooting_winding(("stiff:10", complex(-2.0, 1.2), 1.15, 3000, 300.0))
    none = cws.shooting_winding(("isotropic", complex(-2.0, 1.2), 1.15, 3000, 30.0))
    if one["winding"] != 1 or none["winding"] != 0:
        raise AssertionError(f"winding count moved: {one} {none}")
