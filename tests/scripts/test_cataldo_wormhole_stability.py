"""Contracts for scripts/cataldo_wormhole_stability.py: reduction checks, both controls, and a mutant."""

from __future__ import annotations

import cataldo_wormhole_stability as cws
import numpy as np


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


def test_bronnikov_stable_and_mutant() -> None:
    stable = cws._bronnikov_item(("1/2", 2, 0.0))
    if stable["growing"]:
        raise AssertionError(f"Bronnikov stable case grew: {stable}")
    mutant = cws._bronnikov_item(("1/2", 2, 6.0))
    if not mutant["growing"]:
        raise AssertionError(f"lowered potential found no mode: {mutant}")


def test_ghost_scalar_equivalence_and_phantom_ill_posedness() -> None:
    scalar = cws._search_item(("1", "slope"))
    if abs(scalar["tau_over_r0"] - cws.GGS_TABLE_I_TAU_OVER_R_GAMMA0) > 1e-3:
        raise AssertionError(f"omega = 1 slope run is not the ghost scalar: {scalar}")
    phantom = cws._search_item(("-3/2", "slope"))
    if not phantom["ill_posed"] or abs(phantom["radial_signal_speed_sq_samples"][2] + 1.5) > 1e-9:
        raise AssertionError(f"phantom branch verdict moved: {phantom}")
