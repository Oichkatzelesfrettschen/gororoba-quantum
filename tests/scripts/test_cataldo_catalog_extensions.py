"""Contracts for scripts/cataldo_catalog_extensions.py: the Polyakov stress on the throat and on Schwarzschild, the
massless limit of the compact-dimension density and the interacting-radiation counts."""

from __future__ import annotations

import cataldo_catalog_extensions as cce
import sympy as sp


def test_schwarzschild_boulware_flux_is_minus_kappa_squared_over_48_pi() -> None:
    # r_h = 1, kappa = 1/2: the static T_uu at the horizon is -1/(192 pi); a sign or factor error in the Polyakov
    # formula moves it.
    r = sp.symbols("r", positive=True)
    t_uu = sp.limit(cce.polyakov(1 - 1 / r, 1 - 1 / r, r)["T_uu"], r, 1, "+")
    if sp.simplify(t_uu + 1 / (192 * sp.pi)) != 0:
        raise AssertionError(f"Boulware T_uu(r_h) = {t_uu}")


def test_throat_density_is_positive_and_turns_negative_once() -> None:
    vac = cce.vacuum_2d()
    if vac["density_2d_at_throat_hbar_c_over_r0_sq"] != "1/(72*pi)" or len(vac["sign_changes_above_throat"]) != 1:
        raise AssertionError(f"throat vacuum {vac}")


def test_compact_density_approaches_its_massless_limit_as_mass_squared() -> None:
    # Eq. 52 of arXiv:1107.2557 at D = 3 tends to -pi^2/(90 L^4); the gap falls by about 100 per decade of m L.
    g1, g2 = (cce._massless_limit_gap(3, ml) for ml in (5e-2, 5e-3))
    if not (g2 < 2e-5 and 50.0 < g1 / g2 < 200.0):
        raise AssertionError(f"gaps {g1}, {g2}")


def test_zeta_mutant_fails_the_massless_limit() -> None:
    # zeta(D) in place of zeta(D + 1) leaves an order-one gap at every mass.
    for d in (3, 4):
        bad = [cce._massless_limit_gap(d, ml, zeta_arg=d) for ml in (5e-2, 5e-3)]
        if cce._limit_holds(*bad):
            raise AssertionError(f"zeta mutant at D = {d}: {bad}")


def test_trace_anomaly_guards_the_sign_of_t_uv() -> None:
    r = sp.symbols("r", positive=True)
    e2 = (3 * r / (3 * r + 1)) ** 2
    good = cce.polyakov(e2, sp.sqrt(3 * (r - 1) / (3 * r + 1)), r)
    if cce._tensor_checks(good, e2) != (True, True):
        raise AssertionError("throat density or trace")
    if any(cce._tensor_checks(dict(good, T_uv=-good["T_uv"]), e2)):
        raise AssertionError("a flipped T_uv passes a tensor check")


def test_fluid_counts_and_edge() -> None:
    fluid = cce.dark_fluid()
    if fluid["max_N_D_clear_of_rounding"] != {"fixed_neff": 3, "both_free": 5}:
        raise AssertionError(f"counts {fluid['max_N_D_clear_of_rounding']}")
    if fluid["N_D_within_rounding_of_ceiling"]["both_free"] != [6]:
        raise AssertionError(f"edge {fluid['N_D_within_rounding_of_ceiling']}")
