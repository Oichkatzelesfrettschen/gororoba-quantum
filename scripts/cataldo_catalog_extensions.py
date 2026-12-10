"""Catalog extensions: the static vacuum at the omega = 3 throat, new scale rows and interacting dark radiation.

Companion of scripts/cataldo_throat_hypotheses.py. Prediction record:
docs/evidence/cataldo-throat-hypotheses/prediction.md, addendum 5, committed before this script existed. Sections:

- vacuum_2d: the Polyakov stress tensor of a two-dimensional conformal field on the (t, r) part of the omega = 3
  metric, ds^2 = e^(2 phi)(-dt^2 + dr*^2), in the static vacuum, and its s-wave reading e/(4 pi r^2); the same code on
  Schwarzschild as the known-good control;
- scale_rows: L = (24 pi K)^(1/4) sqrt(l_P r0) for a density K hbar c/L^4 against the omega = 3 need
  c^4/(24 pi G r0^2): the massless Dirac bag slab, a periodic ordinary direction, a compact extra dimension (whose
  reduced stress keeps rho + p = 0), the Unruh-state horizon flux, the throat's own vacuum, and the superradiant band;
- dark_fluid: the dark photon and N_D Dirac fermions read as interacting radiation (Blinov and Marques-Tavares).

Units hbar = c = 1 inside the two-dimensional section, with r0 = 1 or r_h = 1. Deterministic: zero random draws,
zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import mpmath
import numpy as np
import sympy as sp
from scipy import constants as sc
from scipy import special

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_exotic_source_bounds as ceb  # noqa: E402
import cataldo_throat_hypotheses as cth  # noqa: E402

from parallel import ordered_map  # noqa: E402

C: float = ceb.C
G: float = ceb.G
HBAR: float = ceb.HBAR
L_P: float = ceb.L_P
EV_J: float = float(sc.electron_volt)
R0_VALUES: tuple[float, ...] = (ceb.R0_FEMTO, 1.0e8)
FOURD_SCOPE_THRESHOLD: float = 1.0e3

# Blinov and Marques-Tavares, arXiv:2003.08387v2: eq. 2.7 and eq. 4.1 (Planck TT,TE,EE + BAO, 95 percent).
BMT_FIXED_NEFF: float = 0.087
BMT_FREE: float = 0.14
# Planck 2018 VI, arXiv:1807.06209v4, Table 2, TT,TE,EE+lowE+lensing.
PLANCK_H0_KM_S_MPC: float = 67.36
PLANCK_OMEGA_M: float = 0.3153
MPC_M: float = 3.0856775814913673e22
HPS_THROAT_PLANCK: float = 67.0
HPS_INTEGRATED_THROAT_PLANCK: float = 0.02
# Blinov and Marques-Tavares eq. 2.5: equilibrium before T_gamma ~ keV, well before CMB modes enter the horizon.
BMT_ALPHA_FLUID: float = 1.0e-12

SOURCES: dict[str, str] = {
    "johnson_slab_via_elizalde": "arXiv:hep-th/0206114, eq. 38 (massless Dirac field in a slab bag, energy per area)",
    "saharian_compact": "arXiv:1107.2557, eq. 15 (f_nu = K_nu/x^nu) and eq. 52 (Minkowski VEV with a compact length L)",
    "brito_cardoso_pani": "arXiv:1501.06570, eqs. 1.1, 3.47 to 3.49 and 3.50 (superradiant condition, co-rotating "
    "energy, second law, rest-frame damping)",
    "hochberg_popov_sushkov": "arXiv:gr-qc/9701064, eq. 8 (local throat quartic: 67 l_P at f(0) = f''(0) = 1, "
    "r''(0) = 0, xi = 1/6) and the integrated solution near 0.02 l_P (p. 7)",
    "blinov_marques_tavares": "arXiv:2003.08387v2, eqs. 2.4 and 2.5 (stated for non-Abelian dark radiation), 2.7 and "
    "4.1, abstract",
    "planck_2018_vi": "arXiv:1807.06209v4, Table 2 (H0, Omega_m) and z* of cataldo_throat_hypotheses",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"cataldo_catalog_extensions: {message}")


sig = cth.sig


def polyakov(e2phi: Any, speed: Any, r: Any) -> dict[str, Any]:
    """Static Polyakov stress tensor for ds^2 = e^(2 phi)(-dt^2 + dr*^2), dr/dr* = speed(r), in the vacuum of the
    (t, r*) modes: T_uu = T_vv = -(phi'^2 - phi'')/(48 pi), T_uv = phi''/(48 pi), and the static density
    e = e^(-2 phi)(2 phi'' - phi'^2)/(24 pi)."""
    phi = sp.log(e2phi) / 2
    d1 = sp.simplify(speed * sp.diff(phi, r))
    d2 = sp.simplify(speed * sp.diff(d1, r))
    return {
        "phi": phi,
        "d1": d1,
        "d2": d2,
        "T_uu": sp.simplify(-(d1**2 - d2) / (48 * sp.pi)),
        "T_uv": sp.simplify(d2 / (48 * sp.pi)),
        "density": sp.simplify((2 * d2 - d1**2) / (e2phi * 24 * sp.pi)),
    }


def _fd_density(r_point: float) -> Any:
    """e at r_point by central differences of phi(r*) on a numerically integrated tortoise coordinate."""
    with mpmath.workdps(40):

        def rstar(r: Any) -> Any:
            # r = 1 + y^2 gives dr*/dy = 2 sqrt((4 + 3 y^2)/3), whose integral from 0 is closed.
            y = mpmath.sqrt(r - 1)
            return (
                y * mpmath.sqrt(4 + 3 * y * y) + 4 / mpmath.sqrt(3) * mpmath.asinh(mpmath.sqrt(3) * y / 2)
            ) / mpmath.sqrt(3)

        def phi_at(rs: Any) -> Any:
            r = mpmath.findroot(lambda q: rstar(q) - rs, mpmath.mpf(r_point))
            return mpmath.log(3 * r / (3 * r + 1))

        r_s = rstar(mpmath.mpf(r_point))
        h = mpmath.mpf("1e-6")
        p0, pp, pm = phi_at(r_s), phi_at(r_s + h), phi_at(r_s - h)
        d1 = (pp - pm) / (2 * h)
        d2 = (pp - 2 * p0 + pm) / h**2
        return mpmath.exp(-2 * p0) * (2 * d2 - d1**2) / (24 * mpmath.pi)


def _tensor_checks(p: dict[str, Any], e2phi: Any, speed: Any, r: Any) -> tuple[bool, bool, bool]:
    """The static density from the tensor, e^(-2 phi)(T_uu + 2 T_uv + T_vv) with T_vv = T_uu; the trace
    -4 e^(-2 phi) T_uv against the anomaly R/(24 pi), R = -2 e^(-2 phi) phi''; and static conservation in conformal
    gauge, (T_uu - T_uv)' + 2 phi' T_uv = 0 with ' = d/dr* = speed d/dr. A flipped T_uv fails the trace, and a T_uu
    off by a term that vanishes at the throat fails conservation."""
    density = sp.simplify((2 * p["T_uu"] + 2 * p["T_uv"]) / e2phi - p["density"]) == 0
    trace = sp.simplify(-4 * p["T_uv"] / e2phi - (-2 * p["d2"] / e2phi) / (24 * sp.pi)) == 0
    conserved = sp.simplify(speed * sp.diff(p["T_uu"] - p["T_uv"], r) + 2 * p["d1"] * p["T_uv"]) == 0
    return density, trace, conserved


def vacuum_2d() -> dict[str, Any]:
    r = sp.symbols("r", positive=True)
    throat = polyakov((3 * r / (3 * r + 1)) ** 2, sp.sqrt(3 * (r - 1) / (3 * r + 1)), r)
    throat_speed = sp.sqrt(3 * (r - 1) / (3 * r + 1))
    require(all(_tensor_checks(throat, (3 * r / (3 * r + 1)) ** 2, throat_speed, r)), "throat tensor checks")
    e_throat = sp.simplify(sp.limit(throat["density"], r, 1, "+"))
    require(sp.simplify(e_throat - 1 / (72 * sp.pi)) == 0, f"throat density {e_throat}")
    k_val = sp.simplify(e_throat / (4 * sp.pi))
    large_r = sp.limit(throat["density"] * r**3, r, sp.oo)
    require(sp.simplify(large_r + sp.Rational(1, 18) / sp.pi) == 0, f"large-r coefficient {large_r}")
    numerator = sp.numer(sp.together(sp.simplify(throat["density"] * 24 * sp.pi)))
    roots = [rt for rt in sp.Poly(sp.expand(numerator), r).real_roots() if rt > 1]
    fd = {}
    for point in (1.001, 2.0):
        exact = sp.N(throat["density"].subs(r, sp.Float(point, 40)), 30)
        numeric = _fd_density(point)
        rel = abs(numeric / mpmath.mpf(str(exact)) - 1)
        require(rel < 1e-6, f"finite-difference density at r = {point}: {rel}")
        fd[f"{point:g}"] = {"density_exact": sig(float(exact), 9), "relative_gap": sig(float(rel), 2)}
    # Control: Schwarzschild, r_h = 1, kappa = 1/2.
    schw = polyakov(1 - 1 / r, 1 - 1 / r, r)
    require(all(_tensor_checks(schw, 1 - 1 / r, 1 - 1 / r, r)), "Schwarzschild tensor checks")
    kappa = sp.Rational(1, 2)
    t_uu_h = sp.limit(schw["T_uu"], r, 1, "+")
    require(sp.simplify(t_uu_h + kappa**2 / (48 * sp.pi)) == 0, f"Boulware T_uu(r_h) = {t_uu_h}")
    flux_inf = sp.limit(schw["T_uu"], r, sp.oo) + kappa**2 / (48 * sp.pi)
    require(sp.simplify(flux_inf - kappa**2 / (48 * sp.pi)) == 0, "Unruh flux at infinity")
    k_float = float(k_val)
    return {
        "state": "conformal vacuum of the (t, r*) modes; r* covers the line and phi -> 0 at both ends",
        "density_2d_at_throat_hbar_c_over_r0_sq": str(e_throat),
        "s_wave_estimate_k_hbar_c_over_r0_4": str(k_val),
        "s_wave_estimate_k_value": sig(k_float, 6),
        "large_r_density_times_r3": str(large_r),
        "sign_changes_above_throat": [sig(float(rt), 6) for rt in roots],
        "finite_difference_check": fd,
        "fourd_scope_threshold_abs_k": FOURD_SCOPE_THRESHOLD,
        "fourd_scope_triggered": abs(k_float) >= FOURD_SCOPE_THRESHOLD,
        "schwarzschild_control": {
            "boulware_T_uu_at_horizon": str(sp.simplify(t_uu_h)),
            "unruh_flux_at_infinity": str(sp.simplify(flux_inf)),
            # The static T_vv equals T_uu; the Unruh state adds t_u = kappa^2/(48 pi) to T_uu alone, so T_vv keeps its
            # static value at the future horizon.
            "unruh_T_vv_at_horizon": str(sp.simplify(sp.limit(schw["T_uu"], r, 1, "+"))),
        },
    }


def _massless_limit_gap(d_space: int, ml: float, zeta_arg: int | None = None) -> float:
    """Relative gap between eq. 52's energy density (beta = 0, L = 1) at mass m = ml and its massless limit
    -Gamma(nu) zeta(D + 1)/pi^nu, nu = (D + 1)/2; zeta_arg replaces D + 1 in a mutant."""
    nu = (d_space + 1) / 2.0
    arg = ml * np.arange(1, int(60.0 / ml) + 1, dtype=np.float64)
    total = math.fsum((special.kv(nu, arg) / arg**nu).tolist())
    massive = -2.0 * ml ** (d_space + 1) / (2.0 * math.pi) ** nu * total
    massless = -math.gamma(nu) * float(mpmath.zeta(d_space + 1 if zeta_arg is None else zeta_arg)) / math.pi**nu
    return abs(massive / massless - 1.0)


def _gap_item(item: tuple[int, float, int | None]) -> float:
    return _massless_limit_gap(*item)


LIMIT_MASSES: tuple[float, ...] = (5e-2, 5e-3)


def _limit_gaps(zeta_mutant: bool = False) -> dict[int, list[float]]:
    """The gaps at D = 3 and 4 and both masses, each sum an independent item of the process pool."""
    items = [(d, ml, d if zeta_mutant else None) for d in (3, 4) for ml in LIMIT_MASSES]
    flat = ordered_map(_gap_item, items, min_items=2)
    return {d: flat[i * len(LIMIT_MASSES) : (i + 1) * len(LIMIT_MASSES)] for i, d in enumerate((3, 4))}


def _limit_holds(g1: float, g2: float) -> bool:
    return g2 < 2e-5 and g1 / g2 > 30.0


def scale_rows() -> dict[str, Any]:
    z5 = float(mpmath.zeta(5))
    rows = {
        "dirac_bag_slab_mean": math.pi**2 * 7.0 / 2880.0,
        "periodic_ordinary_direction_scalar": math.pi**2 / 90.0,
        "compact_extra_dimension_scalar_reduced": 3.0 * z5 / (4.0 * math.pi**2),
        "unruh_horizon_flux_s_wave": 1.0 / (768.0 * math.pi**2),
        "throat_own_vacuum_s_wave": 1.0 / (288.0 * math.pi**2),
        "em_plates_reference": math.pi**2 / 720.0,
    }
    out: dict[str, Any] = {}
    for name, k in rows.items():
        factor = (24.0 * math.pi * k) ** 0.25
        lengths = {}
        for r0 in R0_VALUES:
            length = (k * HBAR * C / ceb.required_abs_rho(r0)) ** 0.25
            require(abs(length / (factor * math.sqrt(L_P * r0)) - 1.0) < 1e-9, f"{name} at r0 = {r0}")
            lengths[f"{r0:.4e}"] = sig(length, 4)
        out[name] = {"K": sig(k, 9), "factor_over_sqrt_lP_r0": sig(factor, 6), "L_m": lengths}
    gaps = _limit_gaps()
    for d, (g1, g2) in gaps.items():
        require(_limit_holds(g1, g2), f"massless limit of eq. 52 at D = {d}: {g1}, {g2}")
    r_h = out["unruh_horizon_flux_s_wave"]["L_m"][f"{ceb.R0_FEMTO:.4e}"]
    out["periodic_ordinary_direction_scalar"]["stress_mixed_over_rho"] = [1, 1, 1, -3]
    out["periodic_ordinary_direction_scalar"]["stress_convention"] = (
        "mixed T^mu_nu/rho in signature (+,-,-,-), periodic direction last; p_i = -T^i_i, so p_perp = -rho, p_z = 3 rho"
    )
    out["periodic_ordinary_direction_scalar"]["null_violation"] = (
        "along every null direction with a periodic component n_z: rho + sum p_i n_i^2 = 4 rho n_z^2"
    )
    out["compact_extra_dimension_scalar_reduced"]["null_violation"] = (
        "none in four dimensions: eq. 52 gives every non-compact diagonal entry equal to the time entry, so "
        "rho_4 + p_4 = 0 along every four-dimensional null vector"
    )
    out["massless_limit_relative_gaps_at_mL_5e-2_5e-3"] = {str(d): [sig(g, 3) for g in v] for d, v in gaps.items()}
    out["unruh_horizon_flux_s_wave"]["hole_mass_kg_at_femtometer"] = sig(r_h * C**2 / (2.0 * G), 3)
    out["unruh_horizon_flux_s_wave"]["observable"] = (
        "magnitude of the future-horizon Killing-energy flux per area, read in density units against |rho_need|; "
        "a flux, not the density a static observer measures"
    )
    out["throat_own_vacuum_s_wave"]["density_over_need_times_r0_sq_over_lP_sq"] = sig(1.0 / (12.0 * math.pi), 6)
    # In Planck units (l_P = 1, K^-2 = 5760 pi at xi = 1/6), eq. 8 at f(0) = 1, r''(0) = 0 keeps
    # -4 (f''/f)^2 r^4 + K^-2 r^2 = 0, so r0 = sqrt(1440 pi)/f''(0), and the redshift curvature length sqrt(f/f'')
    # equals (1440 pi)^(-1/4) sqrt(r0) on that slice.
    hps_root = math.sqrt(1440.0 * math.pi)
    require(abs(hps_root - HPS_THROAT_PLANCK) < 0.5, f"HPS root {hps_root}")
    out["hochberg_popov_sushkov"] = {
        "local_quartic_root_planck": sig(hps_root, 4),
        "redshift_curvature_length_planck": 1.0,
        "curvature_length_over_sqrt_lP_r0": sig(hps_root**-0.5, 4),
        "integrated_solution_throat_planck": HPS_INTEGRATED_THROAT_PLANCK,
    }
    out["superradiant_band"] = (
        "0 < omega < m Omega; the dissipative body's co-rotating energy change dE' = dE (1 - m Omega/omega) is "
        "positive by the second law, so its inertial energy change dE is negative; in the body's rest frame the "
        "wave's frequency omega - m Omega is negative and absorption turns into amplification (eq. 3.50); no length "
        "scale"
    )
    return out


def dark_fluid() -> dict[str, Any]:
    conv = 8.0 / 7.0 * (11.0 / 4.0) ** (4.0 / 3.0)
    x_dec = (43.0 / (4.0 * cth.G_S_ABOVE_TOP)) ** (1.0 / 3.0)

    def n_fld(n_d: int, x: float) -> float:
        n_boson = 1.0 + 7.0 * n_d / 4.0
        value = conv * n_boson * (x * (4.0 / 11.0) ** (1.0 / 3.0)) ** 4
        require(abs(value / cth.delta_neff(n_d, x) - 1.0) < 1e-12, "fluid and free-streaming counts differ")
        return value

    ceilings = {"fixed_neff": conv * BMT_FIXED_NEFF, "both_free": conv * BMT_FREE}
    # Eq. 4.1 prints each limit to its last digit, so a ceiling carries a half-unit rounding band.
    bands = {"fixed_neff": conv * 0.0005, "both_free": conv * 0.005}
    at_dec = {n: n_fld(n, x_dec) for n in range(1, 8)}
    counts = {k: max(n for n, v in at_dec.items() if v < c - bands[k]) for k, c in ceilings.items()}
    edges = {k: [n for n, v in at_dec.items() if abs(v - c) <= bands[k]] for k, c in ceilings.items()}
    x_ceiling = {k: (c / n_fld(1, 1.0)) ** 0.25 for k, c in ceilings.items()}
    # Scattering rate of order alpha_D^2 T_D against H at z*: alpha_D^2 > hbar H/(k T_D).
    h0 = PLANCK_H0_KM_S_MPC * 1.0e3 / MPC_M
    t0 = cth.REF_RECOMB_T0_K
    rho_gamma = math.pi**2 / 15.0 * (sc.k * t0) ** 4 / (HBAR * C) ** 3
    rho_crit = 3.0 * h0**2 * C**2 / (8.0 * math.pi * G)
    omega_r = rho_gamma * (1.0 + 7.0 / 8.0 * (4.0 / 11.0) ** (4.0 / 3.0) * cth.NEFF_SM) / rho_crit
    zp1 = 1.0 + cth.PLANCK_Z_STAR
    hubble = h0 * math.sqrt(PLANCK_OMEGA_M * zp1**3 + omega_r * zp1**4 + (1.0 - PLANCK_OMEGA_M - omega_r))
    t_dark = sc.k * t0 * zp1 * (4.0 / 11.0) ** (1.0 / 3.0) * x_dec
    alpha_min = math.sqrt(HBAR * hubble / t_dark)
    return {
        "eq_2_7_conversion_8_7_11_4_pow_4_3": sig(conv, 6),
        "ceilings_N_fld": {k: sig(v, 4) for k, v in ceilings.items()},
        "N_fld_decoupled_above_top_by_N_D": {str(n): sig(v, 4) for n, v in at_dec.items()},
        "max_N_D_clear_of_rounding": counts,
        "N_D_within_rounding_of_ceiling": edges,
        "ceiling_rounding_bands": {k: sig(v, 3) for k, v in bands.items()},
        "x_ceiling_N_D_1": {k: sig(v, 4) for k, v in x_ceiling.items()},
        "six_flavors_minus_free_ceiling": sig(at_dec[6] - ceilings["both_free"], 2),
        "hubble_at_z_star_per_s": sig(hubble, 3),
        "alpha_D_rate_equals_hubble_at_z_star": sig(alpha_min, 2),
        "alpha_D_fluid_threshold_eq_2_5": BMT_ALPHA_FLUID,
    }


def build_result() -> dict[str, Any]:
    return {
        "sources": SOURCES,
        "vacuum_2d": vacuum_2d(),
        "scale_rows": scale_rows(),
        "dark_fluid": dark_fluid(),
    }


def validate(result: dict[str, Any]) -> None:
    vac = result["vacuum_2d"]
    require(not vac["fourd_scope_triggered"] and vac["s_wave_estimate_k_value"] < 1e-2, "four-dimensional scope")
    require(len(vac["sign_changes_above_throat"]) == 1, f"sign changes {vac['sign_changes_above_throat']}")
    fluid = result["dark_fluid"]
    require(fluid["max_N_D_clear_of_rounding"] == {"fixed_neff": 3, "both_free": 5}, "flavor counts")
    require(fluid["N_D_within_rounding_of_ceiling"] == {"fixed_neff": [], "both_free": [6]}, "edge flavors")
    require(1e-15 < fluid["alpha_D_rate_equals_hubble_at_z_star"] < 1e-13, "alpha_D crossing at z*")
    require(fluid["alpha_D_rate_equals_hubble_at_z_star"] < fluid["alpha_D_fluid_threshold_eq_2_5"], "alpha_D order")


def run_self_test() -> None:
    r = sp.symbols("r", positive=True)
    # Mutant: flat space has no stress.
    flat = polyakov(sp.Integer(1), sp.Integer(1), r)
    require(flat["density"] == 0 and flat["T_uu"] == 0, "flat-space stress")
    # Mutant: the Phi = 0 throat (e^(2 phi) = 1) has a vanishing static density, unlike omega = 3.
    phi0 = polyakov(sp.Integer(1), sp.sqrt(3 * (r - 1) / (3 * r + 1)), r)
    require(phi0["density"] == 0, "Phi = 0 density")
    # Mutant: a wrong massless limit (zeta(D) in place of zeta(D + 1)) fails the gap check.
    for d, bad in _limit_gaps(zeta_mutant=True).items():
        require(not _limit_holds(*bad), f"zeta mutant at D = {d}: {bad}")
    # Mutants on the throat: a flipped T_uv fails every check; a T_uu shifted by phi' phi''/(48 pi), which vanishes at
    # the throat, with the density rebuilt to match passes density and trace and fails conservation.
    e2 = (3 * r / (3 * r + 1)) ** 2
    speed = sp.sqrt(3 * (r - 1) / (3 * r + 1))
    good = polyakov(e2, speed, r)
    flipped = dict(good, T_uv=-good["T_uv"])
    shifted_uu = good["T_uu"] + good["d1"] * good["d2"] / (48 * sp.pi)
    shifted = dict(good, T_uu=shifted_uu, density=(2 * shifted_uu + 2 * good["T_uv"]) / e2)
    require(_tensor_checks(good, e2, speed, r) == (True, True, True), "throat tensor checks")
    require(not any(_tensor_checks(flipped, e2, speed, r)), "a flipped T_uv passes a check")
    require(_tensor_checks(shifted, e2, speed, r) == (True, True, False), "shifted T_uu mutant")
    result = build_result()
    validate(result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the mutant controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_catalog_extensions self-test: PASS")
        return 0
    result = build_result()
    validate(result)
    data = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_catalog_extensions check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
