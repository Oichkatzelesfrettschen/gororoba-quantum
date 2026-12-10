"""Throat hypotheses (a) to (d) and the Maldacena-Milekhin-Popov wormhole with a dark U(1).

Companion of scripts/cataldo_exotic_source_bounds.py. Prediction record:
docs/evidence/cataldo-throat-hypotheses/prediction.md, committed before this script existed. Sections:

- omega3_scalar: transmission of a minimally coupled massless scalar s-wave through the omega = 3 throat of Cataldo
  eqs. 40 and 41, b(r) = r0 - r0 (r - r0)/(3 r) and e^{2 phi} = (3 r/(3 r + r0))^2, in the regular coordinate y with
  r = r0 (1 + y^2), against the zero-energy matching law T = 4 s^2/J^2, J = integral of r0 dr*/r^2;
- corrections: hypotheses (e) and (f) of the prediction addendum: the linear correction 2 pi (omega - 1)/omega
  of the scalar law at omega = 2, 3 and 5, the closed form J(omega) = 4 2F1(1, 1 - omega/2; 3/2; -1/omega), and a fit
  of the omega = 1 logarithmic series against c = 8/3 and d = 50/9 - (8/3) gamma - (16/3) ln 2;
- general_l: T_l for V = l(l+1)/(1 + x^2) (the Maxwell potential of the omega = 1 throat) against
  T_l = [1 + (C_l/s^(2l+1))^2]^-1 with C_l = pi l [(2l-1)!! (2l+1)!!]^2/(2 (l+1) (l!)^2);
- log_correction: D(s) = (T/(4 s^2/(4 s^2 + pi^2)) - 1)/s^2 for the omega = 1 scalar s-wave;
- supernova: emissivity of N light species that couple only through gravity, in the core of SN 1987A, against the
  bound 1e19 erg/g/s at 3e14 g/cm^3 and 30 MeV (Raffelt, arXiv:hep-ph/0611350v1, eq. 21, preprint p. 11);
- mmp_dark: the MMP wormhole (arXiv:1807.04726v3, Eqs. 2.3, 5.31, 6.50, 6.51, 7.58; Sec. 8) with a dark U(1) of
  coupling g_D and N_D charged flavors at a femtometer throat, and the Standard-Model window. MMP normalize the
  hypercharge so the lowest charge is one, which gives N_f = 54 and a coupling g = g'/6 for the conventional g'
  (footnote 12: g' with N_f = 9 and q a multiple of six is equivalent);
- antimatter: the measured inputs that fix the sign of antimatter's energy and weight.

s = k r0 throughout. Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from scipy import constants as sc
from scipy import integrate, optimize, special

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_exotic_source_bounds as ceb  # noqa: E402
import cataldo_wormhole_bounds as cwb  # noqa: E402

from parallel import ordered_map  # noqa: E402

C: float = ceb.C
G: float = ceb.G
HBAR: float = ceb.HBAR
L_P: float = ceb.L_P
GEV_J: float = ceb.GEV_J
EV_J: float = float(sc.electron_volt)

S_OMEGA3: tuple[float, ...] = (1.0e-3, 1.0e-4, 1.0e-5, 1.0e-6)
S_GENERAL_L: tuple[float, ...] = (1.0e-3, 1.0e-2)
S_LOG: tuple[float, ...] = tuple(1.0e-4 * 2**k for k in range(7))
LOG_MATCH_RADIUS: float = 1.0e5
FIT_MATCH_RADIUS: float = 1.0e6
S_FIT_FRESH: tuple[float, ...] = tuple(1.5e-4 * 2**k for k in range(6))
OMEGAS_J: tuple[float, ...] = (1.0, 2.0, 3.0, 4.0, 5.0)
OMEGAS_SLOPE: tuple[float, ...] = (2.0, 5.0)
D_CLOSED: float = 50.0 / 9.0 - (8.0 / 3.0) * float(np.euler_gamma) - (16.0 / 3.0) * math.log(2.0)
RTOL: float = 1.0e-12
J_CLOSED: float = 2.0 + 4.0 * math.pi / (3.0 * math.sqrt(3.0))

SN_T_GEV: float = 0.030
SN_RHO_G_CM3: float = 3.0e14
SN_BOUND_ERG_G_S: float = 1.0e19
SN_K_GENEROUS: float = 10.0

EW_LENGTH_M: float = HBAR * C / (1.0e3 * GEV_J)
HYPERCHARGE_G_CONVENTIONAL: tuple[float, ...] = (0.36, 0.5)
MMP_CHARGE_UNIT: float = 6.0
SM_FLAVORS: float = 54.0

SOURCES: dict[str, str] = {
    "cataldo_2026": "arXiv:2611.20168v1, eqs. 40 and 41, checked through cataldo_wormhole_bounds.shape_b and exp_2phi",
    "mmp_2018": "arXiv:1807.04726v3, Eqs. 2.3, 5.20, 5.31, 5.49, 6.50-6.54, 7.58; Secs. 6.1, 8 and 9.1, pp. 21-28",
    "raffelt_2006": "arXiv:hep-ph/0611350v1, eq. 21, preprint p. 11",
    "alpha_g_2023": "Nature 621, 716 (2023), doi:10.1038/s41586-023-06527-1, abstract and PDF p. 6",
    "base_2022": "Nature 601, 53 (2022), arXiv:2311.16006, abstract",
    "star_2011": "Nature 473, 353 (2011), arXiv:1103.3312v2, abstract",
    "khamehchi_2017": "Phys. Rev. Lett. 118, 155301, arXiv:1612.04055, abstract and introduction",
    "cline_jeon_moore_2004": "Phys. Rev. D 70, 043543, arXiv:hep-ph/0311312v4, abstract",
    "graham_olum_2007": "Phys. Rev. D 76, 064001, arXiv:0705.3193v2, Condition 1, preprint p. 2",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sig(value: float, digits: int = 6) -> float:
    return float(f"{value:.{digits - 1}e}")


# Geometries. Each gives the coordinate speed h = dr*/dz, the tortoise coordinate r*(z) and the s-wave potential V(z).
# "omegaW" is Cataldo's family at omega = W in the coordinate y with r = r0 (1 + y^2), where
# F^2 = e^{2 phi} (1 - b/r) = (1 - 1/r) (omega r/(omega r + 1))^(omega - 2) and dr*/dy = 2 y/F.


def _omega(geometry: str) -> float:
    return float(geometry[len("omega") :])


def _h(geometry: str, z: float) -> float:
    if geometry.startswith("omega"):
        w = _omega(geometry)
        r = 1.0 + z * z
        return 2.0 * math.sqrt(r) * ((w * r + 1.0) / (w * r)) ** ((w - 2.0) / 2.0)
    return 1.0


def _rstar(geometry: str, z: float) -> float:
    if geometry == "omega3":
        return z * math.sqrt(4.0 + 3.0 * z * z) / math.sqrt(3.0) + (4.0 / 3.0) * math.asinh(math.sqrt(3.0) * z / 2.0)
    if geometry == "omega2":
        return z * math.sqrt(1.0 + z * z) + math.asinh(z)
    if geometry.startswith("omega"):
        value, _ = integrate.quad(lambda t: _h(geometry, t), 0.0, z, epsabs=0.0, epsrel=1e-13, limit=200)
        return float(value)
    return z


def _v(geometry: str, z: float) -> float:
    if geometry.startswith("omega"):
        w = _omega(geometry)
        r = 1.0 + z * z
        g = (w * r / (w * r + 1.0)) ** (w - 2.0)
        df2 = g / r**2 + (1.0 - 1.0 / r) * g * (w - 2.0) / (r * (w * r + 1.0))
        return df2 / (2.0 * r)
    if geometry == "ellis":
        return 1.0 / (1.0 + z * z) ** 2
    return 0.0


def potential_check(omega: float) -> float:
    """Largest relative gap between the coded V and (1/r) d^2 r/dr*^2 from Cataldo eqs. 40 and 41, on a grid."""
    worst = 0.0
    for r in (1.0 + 1e-3, 1.1, 1.5, 2.0, 5.0, 20.0, 300.0):
        eps = 1e-4 * (r - 1.0)  # central difference, step scaled to keep truncation and roundoff below 1e-8

        def f2(x: float) -> float:
            return cwb.exp_2phi(x, 1.0, omega) * (1.0 - cwb.shape_b(x, 1.0, omega) / x)

        df2 = (f2(r + eps) - f2(r - eps)) / (2.0 * eps)
        worst = max(worst, abs(0.5 * df2 / r / _v(f"omega{omega:g}", math.sqrt(r - 1.0)) - 1.0))
    return worst


def two_sided_item(item: tuple[str, float, float, float]) -> dict[str, float]:
    """Transmission at s through a geometry, outgoing wave set at r* = +L, plane waves read at r* = -L."""
    geometry, s_, big, left_sign = item
    if geometry.startswith("omega"):
        z_max = float(optimize.brentq(lambda z: _rstar(geometry, z) - big, 0.0, math.sqrt(big) + 2.0, xtol=1e-15))
    else:
        z_max = big

    def rhs(z: float, y: np.ndarray) -> list[float]:
        h = _h(geometry, z)
        coeff = h * (_v(geometry, z) - s_ * s_)
        return [h * y[2], h * y[3], coeff * y[0], coeff * y[1]]

    u0 = complex(math.cos(s_ * big), math.sin(s_ * big))
    w0 = 1j * s_ * u0
    sol = integrate.solve_ivp(
        rhs, (z_max, -z_max), [u0.real, u0.imag, w0.real, w0.imag], method="DOP853", rtol=RTOL, atol=1e-30
    )
    require(sol.success, f"{geometry} integration failed at s = {s_}: {sol.message}")
    u = complex(sol.y[0, -1], sol.y[1, -1])
    w = complex(sol.y[2, -1], sol.y[3, -1])
    phase = complex(math.cos(s_ * big), math.sin(s_ * big))  # e^{-i s r*} at r* = -L
    a = (u + left_sign * w / (1j * s_)) * phase / 2.0
    return {"s": s_, "incident_amplitude": abs(a), "transmission": 1.0 / abs(a) ** 2 if abs(a) > 0.0 else math.inf}


def double_factorial(n: int) -> int:
    return math.prod(range(n, 0, -2)) if n > 0 else 1


def c_ell_over_pi(ell: int) -> Fraction:
    df = double_factorial(2 * ell - 1) * double_factorial(2 * ell + 1)
    return Fraction(ell * df * df, 2 * (ell + 1) * math.factorial(ell) ** 2)


def j_quadrature(omega: float = 3.0) -> float:
    geometry = f"omega{omega:g}"
    value, err = integrate.quad(
        lambda y: _h(geometry, y) / (1.0 + y * y) ** 2, -np.inf, np.inf, epsabs=1e-14, epsrel=1e-13
    )
    require(err < 1e-10, f"J quadrature error {err} at omega = {omega}")
    return float(value)


def j_closed(omega: float) -> float:
    return 4.0 * float(special.hyp2f1(1.0, 1.0 - omega / 2.0, 1.5, -1.0 / omega))


def j_item(omega: float) -> tuple[float, float]:
    return j_quadrature(omega), j_closed(omega)


def transmissions() -> dict[str, Any]:
    items: list[tuple[Any, ...]] = [("omega3", s_, 1.0e3 / s_, 1.0) for s_ in S_OMEGA3]
    items += [("ellis", 1.0e-3, 1.0e3 / 1.0e-3, 1.0), ("free", 0.3, 1.0e3, 1.0)]
    items += [("ellis", s_, LOG_MATCH_RADIUS, 1.0) for s_ in S_LOG]
    items += [(f"omega{w:g}", s_, 1.0e3 / s_, 1.0) for w in OMEGAS_SLOPE for s_ in S_OMEGA3]
    items += [("ellis", s_, FIT_MATCH_RADIUS, 1.0) for s_ in S_LOG]
    items += [("ellis", s_, FIT_MATCH_RADIUS, 1.0) for s_ in S_FIT_FRESH]
    items += [("omega3", s_, 0.5e3 / s_, 1.0) for s_ in (1.0e-3, 1.0e-6)]
    two = ordered_map(two_sided_item, items, min_items=4)
    general = ordered_map(
        ceb.transmission_item,
        [(s_, ell, "em", ceb.MATCH_RADIUS, -1.0) for ell in (1, 2, 3) for s_ in S_GENERAL_L],
        min_items=4,
    )
    n3 = len(S_OMEGA3)
    omega3_rows, ellis_control, free_control = two[:n3], two[n3], two[n3 + 1]
    nl = len(S_LOG)
    log_rows = two[n3 + 2 : n3 + 2 + nl]
    slope_rows = two[n3 + 2 + nl : n3 + 2 + nl + len(OMEGAS_SLOPE) * n3]
    fit_rows = two[n3 + 2 + nl + len(OMEGAS_SLOPE) * n3 : n3 + 2 + 2 * nl + len(OMEGAS_SLOPE) * n3]
    fresh_rows = two[n3 + 2 + 2 * nl + len(OMEGAS_SLOPE) * n3 : -2]
    half_rows = two[-2:]
    require(len(fresh_rows) == len(S_FIT_FRESH), "fresh-grid bookkeeping")
    half_change = max(
        abs(half_rows[0]["transmission"] / omega3_rows[0]["transmission"] - 1.0),
        abs(half_rows[1]["transmission"] / omega3_rows[3]["transmission"] - 1.0),
    )
    require(abs(free_control["transmission"] - 1.0) < 1e-9, f"free control {free_control['transmission']}")
    ellis_ratio = ellis_control["transmission"] / ceb.scalar_law(1.0e-3)
    require(abs(ellis_ratio - 1.0) < 1e-4, f"Ellis control through the two-sided integrator: {ellis_ratio}")

    j_quad = j_quadrature()
    require(abs(j_quad / J_CLOSED - 1.0) < 1e-9, f"J quadrature {j_quad} against {J_CLOSED}")
    limit = 4.0 / J_CLOSED**2
    omega3 = {
        "J_closed_form": sig(J_CLOSED, 9),
        "J_quadrature": sig(j_quad, 9),
        "potential_metric_max_relative_gap": sig(potential_check(3.0), 3),
        "matched_coefficient_4_over_J2": sig(limit, 7),
        "match_radius_rstar": "1e3/s",
        "t_over_s2": {f"{row['s']:g}": sig(row["transmission"] / row["s"] ** 2, 7) for row in omega3_rows},
        "relative_correction_over_s": {
            f"{row['s']:g}": sig((row["transmission"] / row["s"] ** 2 / limit - 1.0) / row["s"], 6)
            for row in omega3_rows
        },
        "relative_correction_rule_2pi_omega_minus_1_over_omega": sig(4.0 * math.pi / 3.0, 7),
        "ellis_control_ratio_to_law_at_1e-3": sig(ellis_ratio, 7),
        "halved_match_radius_max_relative_change_at_1e-3_and_1e-6": sig(half_change, 2),
    }

    corrections: dict[str, Any] = {"J_by_omega": {}, "slopes": {}}
    for w, (jq, jc) in zip(OMEGAS_J, ordered_map(j_item, list(OMEGAS_J), min_items=2), strict=True):
        corrections["J_by_omega"][f"{w:g}"] = {
            "quadrature": sig(jq, 10),
            "closed_form": sig(jc, 10),
            "gap": sig(abs(jq / jc - 1.0), 2),
        }
    for idx, w in enumerate(OMEGAS_SLOPE):
        jw = j_closed(w)
        rows = slope_rows[idx * n3 : (idx + 1) * n3]
        corrections["slopes"][f"omega_{w:g}"] = {
            "potential_metric_max_relative_gap": sig(potential_check(w), 3),
            "t_over_s2_limit_4_over_J2": sig(4.0 / jw**2, 7),
            "relative_correction_over_s": {
                f"{row['s']:g}": sig((row["transmission"] * jw**2 / (4.0 * row["s"] ** 2) - 1.0) / row["s"], 6)
                for row in rows
            },
            "rule_2pi_omega_minus_1_over_omega": sig(2.0 * math.pi * (w - 1.0) / w, 7),
        }
    fit_s = np.array([row["s"] for row in fit_rows])
    fit_d = np.array([(row["transmission"] / ceb.scalar_law(row["s"]) - 1.0) / row["s"] ** 2 for row in fit_rows])
    design = np.column_stack([np.log(1.0 / fit_s), np.ones_like(fit_s), fit_s])
    coef, *_ = np.linalg.lstsq(design, fit_d, rcond=None)
    corrections["omega1_log_fit"] = {
        "match_radius_r0": FIT_MATCH_RADIUS,
        "model": "D = c ln(1/s) + d + e s",
        "c": sig(float(coef[0]), 7),
        "d": sig(float(coef[1]), 7),
        "e": sig(float(coef[2]), 5),
        "c_closed_8_over_3": sig(8.0 / 3.0, 7),
        "d_closed": sig(D_CLOSED, 7),
        "max_fit_residual": sig(float(np.max(np.abs(design @ coef - fit_d))), 2),
    }
    fresh_s = np.array([row["s"] for row in fresh_rows])
    fresh_r = np.array(
        [(row["transmission"] / ceb.scalar_law(row["s"]) - 1.0) / row["s"] ** 2 for row in fresh_rows]
    ) - (8.0 / 3.0) * np.log(1.0 / fresh_s)
    design2 = np.column_stack([np.ones_like(fresh_s), fresh_s, fresh_s * np.log(1.0 / fresh_s)])
    coef2, *_ = np.linalg.lstsq(design2, fresh_r, rcond=None)
    corrections["omega1_intercept_fixed_c_fresh_grid"] = {
        "s_grid": [sig(float(v), 3) for v in fresh_s],
        "model": "D - (8/3) ln(1/s) = d + e s + f s ln(1/s)",
        "d": sig(float(coef2[0]), 7),
        "e": sig(float(coef2[1]), 5),
        "f": sig(float(coef2[2]), 5),
        "d_closed": sig(D_CLOSED, 7),
        "max_fit_residual": sig(float(np.max(np.abs(design2 @ coef2 - fresh_r))), 2),
    }

    general_rows: dict[str, Any] = {}
    for idx, ell in enumerate((1, 2, 3)):
        c_l = float(c_ell_over_pi(ell)) * math.pi
        entry: dict[str, Any] = {"C_l_over_pi": str(c_ell_over_pi(ell)), "C_l": sig(c_l, 7)}
        for jdx, s_ in enumerate(S_GENERAL_L):
            t = general[idx * len(S_GENERAL_L) + jdx]["transmission"]
            entry[f"T_times_law_inverse_at_{s_:g}"] = sig(t * (1.0 + (c_l / s_ ** (2 * ell + 1)) ** 2), 7)
            entry[f"T_at_{s_:g}"] = sig(t)
        general_rows[f"l{ell}"] = entry
    s_femto = 1.0e-3 * GEV_J * ceb.R0_FEMTO / (HBAR * C)
    general_rows["femto_throat_1_MeV_leading_order"] = {
        "k_r0": sig(s_femto),
        **{
            f"T_l{ell}": sig(1.0 / (1.0 + (float(c_ell_over_pi(ell)) * math.pi / s_femto ** (2 * ell + 1)) ** 2))
            for ell in (1, 2, 3)
        },
    }

    d_vals = [(row["s"], (row["transmission"] / ceb.scalar_law(row["s"]) - 1.0) / row["s"] ** 2) for row in log_rows]
    diffs = [d_vals[i][1] - d_vals[i + 1][1] for i in range(len(d_vals) - 1)]
    log_corr = {
        "match_radius_r0": LOG_MATCH_RADIUS,
        "D_by_s": {f"{s_:g}": sig(dv, 7) for s_, dv in d_vals},
        "D_differences_per_halving_of_s": [sig(dd, 5) for dd in diffs],
        "D_minus_8_3_ln_inv_s": {f"{s_:g}": sig(dv - (8.0 / 3.0) * math.log(1.0 / s_), 5) for s_, dv in d_vals},
        "slope_c_from_differences_over_ln2": [sig(dd / math.log(2.0), 5) for dd in diffs],
    }
    return {"omega3_scalar": omega3, "general_l": general_rows, "log_correction": log_corr, "corrections": corrections}


def supernova() -> dict[str, Any]:
    """Gravitational pair emission of N light species in the SN 1987A core, two bounding estimates."""
    e_p_gev = ceb.planck_energy_j() / GEV_J
    hbar_c_cm_gev = HBAR * C / GEV_J * 100.0
    gev_erg = GEV_J * 1.0e7
    m_n_gev = float(sc.m_n) * C**2 / GEV_J
    n_n_cm3 = SN_RHO_G_CM3 / (float(sc.m_n) * 1.0e3)
    sigma_cm2 = SN_K_GENEROUS * m_n_gev**2 / e_p_gev**4 * hbar_c_cm_gev**2
    per_species_generous = n_n_cm3**2 * sigma_cm2 * (C * 100.0 / 3.0) * SN_T_GEV * gev_erg / SN_RHO_G_CM3
    gev5_to_erg_cm3_s = gev_erg / hbar_c_cm_gev**3 * (GEV_J / HBAR)
    per_species_thermal = SN_T_GEV**9 / e_p_gev**4 * gev5_to_erg_cm3_s / SN_RHO_G_CM3
    n_femto = ceb.lambda_count(ceb.R0_FEMTO)
    n_eft = (e_p_gev / SN_T_GEV) ** 2
    return {
        "inputs": {"T_GeV": SN_T_GEV, "rho_g_cm3": SN_RHO_G_CM3, "bound_erg_g_s": SN_BOUND_ERG_G_S, "K": SN_K_GENEROUS},
        "per_species_generous_erg_g_s": sig(per_species_generous),
        "per_species_thermal_erg_g_s": sig(per_species_thermal),
        "femto_species_count": sig(n_femto),
        "femto_emissivity_generous_erg_g_s": sig(n_femto * per_species_generous),
        "femto_emissivity_over_bound": sig(n_femto * per_species_generous / SN_BOUND_ERG_G_S),
        "count_where_cutoff_equals_T": sig(n_eft),
        "emissivity_at_that_count_generous_erg_g_s": sig(n_eft * per_species_generous),
        "count_that_saturates_bound_generous": sig(SN_BOUND_ERG_G_S / per_species_generous),
    }


def _mmp(r_e: float, g: float, n_f: float) -> dict[str, float]:
    q = r_e * g / (math.sqrt(math.pi) * L_P)
    ell = 16.0 * math.pi**1.5 * q**2 * L_P / (g**3 * n_f)
    d_min = (4.0 * r_e * ell**2) ** (1.0 / 3.0)
    return {
        "q": q,
        "ell_m": ell,
        "pi_ell_m": math.pi * ell,
        "d_min_m": d_min,
        "fermion_mass_ceiling_eV": HBAR * C / d_min / EV_J,
        "mouth_mass_kg": r_e * C**2 / G,
        "binding_energy_GeV": -(g**2) * n_f**2 * HBAR * C / (256.0 * math.pi * r_e) / GEV_J,
        "crossing_time_s": math.pi * ell / C,
        "outside_time_at_d_min_s": d_min / C,
        "d_min_over_pi_ell": d_min / (math.pi * ell),
    }


def mmp_dark() -> dict[str, Any]:
    base = _mmp(ceb.R0_FEMTO, 1.0, 1.0)
    rest_gev = 2.0 * base["mouth_mass_kg"] * C**2 / GEV_J
    # Scaling with g_D and N_D at fixed r_e, checked at g_D N_D = 10 (g_D = 2, N_D = 5).
    alt = _mmp(ceb.R0_FEMTO, 2.0, 5.0)
    require(abs(alt["d_min_m"] / base["d_min_m"] / 10.0 ** (-2.0 / 3.0) - 1.0) < 1e-12, "d_min scaling")
    require(abs(alt["pi_ell_m"] / base["pi_ell_m"] * 10.0 - 1.0) < 1e-12, "pi ell scaling")
    require(abs(alt["binding_energy_GeV"] / base["binding_energy_GeV"] / 100.0 - 1.0) < 1e-12, "binding scaling")
    sm = {}
    for g_conventional in HYPERCHARGE_G_CONVENTIONAL:
        g = g_conventional / MMP_CHARGE_UNIT
        q5 = EW_LENGTH_M**3 * g**7 * SM_FLAVORS**2 / (1024.0 * math.pi**3.5 * L_P**3)
        q = q5**0.2
        r_e = math.sqrt(math.pi) * q * L_P / g
        row = _mmp(r_e, g, SM_FLAVORS)
        require(abs(row["d_min_m"] / EW_LENGTH_M - 1.0) < 1e-9, "SM window solve")
        sm[f"g_prime_{g_conventional:g}"] = {
            "g_mmp": sig(g),
            "q_max_unit_charge": sig(q),
            "q_max_conventional_flux": sig(q * MMP_CHARGE_UNIT),
            "r_e_max_m": sig(r_e),
            "mouth_mass_max_kg": sig(row["mouth_mass_kg"]),
            "pi_ell_at_q_max_m": sig(row["pi_ell_m"]),
            "r_e_over_femtometer": sig(r_e / ceb.R0_FEMTO),
            "femtometer_over_r_e": sig(ceb.R0_FEMTO / r_e, 3),
            "d_min_over_pi_ell": sig(row["d_min_over_pi_ell"]),
        }
    return {
        "electroweak_length_m": sig(EW_LENGTH_M),
        "d_min_definition": "(4 r_e l^2)^(1/3), where Omega l = 1; MMP require Omega l << 1, so d >> d_min",
        "femto_at_gD_ND_1": {k: sig(v) for k, v in base.items()},
        "femto_binding_over_mouth_rest_energy": sig(-base["binding_energy_GeV"] / rest_gev),
        "scaling_in_gD_ND": {
            "q": "g_D",
            "pi_ell_m": "(g_D N_D)^-1",
            "d_min_m": "(g_D N_D)^(-2/3)",
            "fermion_mass_ceiling_eV": "(g_D N_D)^(2/3)",
            "binding_energy_GeV": "(g_D N_D)^2",
        },
        "standard_model_window": sm,
    }


def antimatter() -> dict[str, Any]:
    a_g, stat_sys, sim = 0.75, 0.13, 0.16
    sigma = math.hypot(stat_sys, sim)
    return {
        "alpha_g_a_over_g": a_g,
        "alpha_g_uncertainties_stat_sys_and_simulation": [stat_sys, sim],
        "alpha_g_gaussian_quadrature_sigmas_from_minus_1g_this_record": sig((a_g + 1.0) / sigma, 3),
        "alpha_g_probability_data_consistent_with_minus_1g_simulation_below": 1e-15,
        "base_q_over_m_fractional_uncertainty": 16e-12,
        "star_antihelium4_counts": 18,
        "star_recorded_collisions": 1e9,
    }


def build_result() -> dict[str, Any]:
    result: dict[str, Any] = {"sources": SOURCES}
    result.update(transmissions())
    result["supernova"] = supernova()
    result["mmp_dark"] = mmp_dark()
    result["antimatter"] = antimatter()
    return result


def run_self_test() -> None:
    require(c_ell_over_pi(1) == Fraction(9, 4), "C_1/pi")
    require(c_ell_over_pi(2) == Fraction(675, 4), "C_2/pi")
    require(c_ell_over_pi(3) == Fraction(826875, 32), "C_3/pi")
    for w in (2.0, 3.0, 5.0):
        require(potential_check(w) < 1e-6, f"potential against the metric at omega = {w}")
    require(abs(j_closed(1.0) - math.pi) < 1e-12 and abs(j_closed(2.0) - 4.0) < 1e-12, "J(1) and J(2)")
    # Mutant: the left-side decomposition with its sign flipped reads no incident wave from a free wave.
    flipped = two_sided_item(("free", 0.3, 1.0e3, -1.0))["incident_amplitude"]
    require(flipped < 1e-6, f"sign-flipped decomposition reads an incident amplitude {flipped}")
    # Mutant: the omega = 3 coordinate speed with the Phi = 0 metric changes J.
    j_phi0, _ = integrate.quad(
        lambda y: 2.0 * math.sqrt(3.0) * (1.0 + y * y) / math.sqrt(3.0 * (1.0 + y * y) + 1.0) / (1.0 + y * y) ** 2,
        -np.inf,
        np.inf,
    )
    require(abs(j_phi0 / J_CLOSED - 1.0) > 1e-3, "J is insensitive to the redshift factor")
    result = build_result()
    for ell in (1, 2, 3):
        row = result["general_l"][f"l{ell}"]
        require(abs(row["T_times_law_inverse_at_0.001"] - 1.0) < 1e-3, f"general-l law at l = {ell}")
    diffs = result["log_correction"]["D_differences_per_halving_of_s"]
    require(max(diffs) / min(diffs) < 1.05 and min(diffs) > 1.0, "logarithmic increments")
    require(result["supernova"]["femto_emissivity_over_bound"] < 1e-10, "supernova margin")
    # Regression: the Standard-Model window uses MMP's unit-charge coupling g = g'/6 with N_f = 54.
    sm = result["mmp_dark"]["standard_model_window"]["g_prime_0.36"]
    require(sm["g_mmp"] == 0.06 and abs(sm["r_e_max_m"] / 2.30804e-26 - 1.0) < 1e-5, f"Standard-Model window {sm}")
    require("femto_throat_1_MeV_leading_order" in result["general_l"], "femtometer multipole rows")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the mutant controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_throat_hypotheses self-test: PASS")
        return 0
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_throat_hypotheses check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
