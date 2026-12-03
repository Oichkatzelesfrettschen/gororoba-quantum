"""Exact algebraic and numerical reproduction of Cataldo's Casimir-like wormholes (arXiv:2611.20168v1).

Decomposes Mauricio Cataldo, "Casimir-like wormholes" (arXiv:2611.20168v1, submitted to Class. Quantum Grav.,
35 pp., PDF SHA-256 f8c4ed7dd7d9af4dc187f0f2af15088659b551dffebcf34d7f0f0d308fe7b45c) against:
- Remo Garattini, "Casimir Wormholes" (arXiv:1907.03623v1, Eur. Phys. J. C 79, 951 (2019));
- L. H. Ford and T. A. Roman, "Quantum Field Theory Constrains Traversable Wormhole Geometries"
  (arXiv:gr-qc/9510071v1, Phys. Rev. D 53, 5496 (1996));
- M. Visser, S. Kar, and N. Dadhich, "Traversable wormholes with arbitrarily small energy condition violations"
  (arXiv:gr-qc/0301003v2, Phys. Rev. Lett. 90, 201102 (2003));
- M. Visser, "Lorentzian Wormholes: From Einstein to Hawking" (AIP Press, 1995) and E. Poisson and M. Visser,
  "Thin-shell wormholes: Linearization stability" (Phys. Rev. D 52, 7318 (1995), arXiv:gr-qc/9506083).

Arithmetic and controls:
- Exact algebraic identities (flare-out classification, emergent near-origin transverse pressure limit,
  general-omega exterior trace identity, coordinate-volume null-energy integral prefactors, free-fall Lorentz
  factor, boosted energy-density multiplier, and boosted QI ratio 333/256) are checked in fractions.Fraction.
- Physical SI values use CODATA constants from scipy.constants, the IAU 2015 nominal solar mass parameter
  GM_sun / G, and adaptive quadrature from scipy.integrate.quad.
- Deterministic throughout: zero random draws, zero network calls, zero provider submissions.
- The coordinate-volume null-energy integral (Cataldo eqs. 42-43, 64-70) is labeled strictly as the
  coordinate-volume null-energy integral, distinct from proper-volume exotic mass, and its c^4/G dimensional
  factor is solely the inverse Einstein coupling (unconnected to Pais Superforce or maximum-tension claims).
- Every Ford-Roman quantum-inequality comparison carries explicit field, state, observer, sampling function,
  sampling time, and local curvature assumptions.
"""

from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

from scipy import constants as sc
from scipy import integrate, optimize

C: float = float(sc.c)
G: float = float(sc.G)
HBAR: float = float(sc.hbar)
KAPPA: float = 8.0 * math.pi * G / (C**4)
PLANCK_LENGTH_M: float = math.sqrt(HBAR * G / (C**3))
G_EARTH: float = 9.8  # Cataldo Sec. 4.7 uses g_earth ~ 9.8 m/s^2
G_EARTH_STD: float = float(sc.g)  # 9.80665 m/s^2 for sensitivity cross-check
GM_SUN_IAU_2015_M3_S2: float = 1.3271244e20  # IAU 2015 Resolution B3 nominal solar mass parameter
SOLAR_MASS_KG: float = GM_SUN_IAU_2015_M3_S2 / G
AU_M: float = float(sc.au)
DAY_S: float = 86400.0
CASIMIR_UNIT_PREFACTOR_J_M: float = (math.pi**2) * HBAR * C / 720.0
GARATTINI_A_M2: float = -(math.pi**3) * (PLANCK_LENGTH_M**2) / 90.0  # Cataldo eq. (53)
VISSER_BULK_ATOMIC_TENSION_J_M3: float = 1.6e11  # Visser (1995) Sec. 13.2 Eq. (13.62)

SOURCES: dict[str, dict[str, str]] = {
    "cataldo_2026": {
        "arxiv": "2611.20168v1",
        "url": "https://arxiv.org/abs/2611.20168v1",
        "pdf_sha256": "f8c4ed7dd7d9af4dc187f0f2af15088659b551dffebcf34d7f0f0d308fe7b45c",
        "license": "arXiv-nonexclusive-distrib-1.0",
    },
    "garattini_2019": {
        "arxiv": "1907.03623v1",
        "url": "https://arxiv.org/abs/1907.03623v1",
        "pdf_sha256": "1c58a34b61d78b535a320973b209ce5fbe328a6585754a5383fe49731d7c5f90",
        "license": "arXiv-nonexclusive-distrib-1.0",
    },
    "ford_roman_1996": {
        "arxiv": "gr-qc/9510071v1",
        "url": "https://arxiv.org/abs/gr-qc/9510071v1",
        "pdf_sha256": "55783db46ea07fe87e0b1ade1826596f332c2de6aed40d36b3dc8a689da6a3e8",
        "license": "arXiv-assumed-1991-2003",
    },
    "visser_kar_dadhich_2003": {
        "arxiv": "gr-qc/0301003v2",
        "url": "https://arxiv.org/abs/gr-qc/0301003v2",
        "pdf_sha256": "0f351cbc271ddaf20dfbbb0c5b4adff423b45f50866eac8677e328a68633e296",
        "license": "arXiv-assumed-1991-2003",
    },
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def classify_eos_exact(omega: Fraction) -> dict[str, Any]:
    """Classify an equation-of-state parameter omega in exact Fraction arithmetic (Cataldo Table 1, eqs. 46-52)."""
    if omega == 0:
        return {
            "omega": str(omega),
            "matter_class": "dust_horizon_branch",
            "flare_out_satisfied": False,
            "nec_radial_violated": False,
            "traversable": False,
            "b_prime_r0": None,
            "embedding_regime": "excluded_horizon",
        }
    b_prime_r0 = Fraction(-1, 1) / omega
    flare_out = b_prime_r0 < 1
    # Cataldo eq. (50): kappa * (rho(r0) + p_r(r0)) * r0^2 = -(1 + omega) / omega
    nec_radial_coeff = -(1 + omega) / omega
    nec_violated = nec_radial_coeff < 0
    if omega > 0:
        matter_class = "casimir_type"
    elif omega < -1:
        matter_class = "phantom"
    elif omega == -1:
        matter_class = "cosmological_constant"
    elif omega == Fraction(-1, 3):
        matter_class = "dark_energy_boundary"
    elif omega > Fraction(-1, 3):
        matter_class = "quintessence"
    else:
        matter_class = "dark_energy"

    if omega >= 1:
        embedding_regime = "I_unbounded"
    elif omega < -1:
        embedding_regime = "II_unbounded"
    elif 0 < omega < 1:
        embedding_regime = "III_finite_rmax"
    else:
        embedding_regime = "excluded_flare_out"

    return {
        "omega": str(omega),
        "matter_class": matter_class,
        "b_prime_r0": str(b_prime_r0),
        "nec_radial_dimless_coeff": str(nec_radial_coeff),
        "flare_out_satisfied": flare_out,
        "nec_radial_violated": nec_violated,
        "traversable": flare_out and nec_violated,
        "embedding_regime": embedding_regime,
    }


def _kappa_stress_exact(omega: Fraction, x: Fraction) -> tuple[Fraction, Fraction, Fraction]:
    """Exact dimensionless (kappa*rho*r0^2, kappa*p_r*r0^2, kappa*p_t*r0^2) at x = r / r0 (eqs. 42-44)."""
    require(omega != 0 and x > 0 and omega * x + 1 != 0, f"invalid omega={omega}, x={x}")
    x4 = x**4
    k_rho = Fraction(-1, 1) / (omega * x4)
    k_pr = Fraction(-1, 1) / x4
    k_pt = ((4 * x - 1) * omega * omega + 4 * omega + 1) / (4 * omega * (omega * x + 1) * x4)
    return k_rho, k_pr, k_pt


def exact_algebraic_identities() -> dict[str, Any]:
    """Verify Cataldo's exact rational identities in Fraction arithmetic (eqs. 25-26, 40-52, 59-70, 76)."""
    omega3 = Fraction(3, 1)
    # 1. Near-origin transverse pressure limit of the general (non-wormhole) solution, eq. (25)-(26):
    #    lim_{r->0} p_t / rho = (omega^2 - 4*omega - 1) / 4
    near_origin_pt_over_rho = (omega3 * omega3 - 4 * omega3 - 1) / 4
    require(near_origin_pt_over_rho == Fraction(-1, 1), f"eq. (26) failed: {near_origin_pt_over_rho}")

    # 2. Traversable omega=3 wormhole at the throat x = 1 and general-omega trace identity across x = r / r0:
    rho_r0, pr_r0, pt_r0 = _kappa_stress_exact(omega3, Fraction(1, 1))
    trace_r0 = -rho_r0 + pr_r0 + 2 * pt_r0
    pt_over_rho_r0 = pt_r0 / rho_r0
    # Asymptotic limit as x -> inf: kappa*p_t*x^4 -> 4*omega^2 / (4*omega^2) = 1, while kappa*rho*x^4 = -1/omega:
    pt_over_rho_inf = Fraction(1, 1) / (Fraction(-1, 1) / omega3)
    require(pt_r0 == Fraction(5, 6), f"throat pt failed: {pt_r0}")
    require(pt_over_rho_r0 == Fraction(-5, 2), f"throat pt/rho failed: {pt_over_rho_r0}")
    require(trace_r0 == Fraction(1, 1), f"throat trace failed: {trace_r0}")
    require(pt_over_rho_inf == Fraction(-3, 1), f"asymptotic pt/rho failed: {pt_over_rho_inf}")

    # Verify closed-form general-omega exterior trace across Casimir-type and phantom branches:
    # kappa * T(omega, x) * r0^2 = (omega + 1) * (2*omega*x + (3 - omega)) / (2*omega * x^4 * (omega*x + 1))
    general_trace_exact = True
    for om in (Fraction(3, 1), Fraction(1, 1), Fraction(1, 2), Fraction(-3, 2), Fraction(-4, 1)):
        for x in (Fraction(1, 1), Fraction(3, 2), Fraction(2, 1), Fraction(10, 1)):
            if om * x + 1 == 0:
                continue
            kr, kpr, kpt = _kappa_stress_exact(om, x)
            tr = -kr + kpr + 2 * kpt
            closed = (om + 1) * (2 * om * x + (3 - om)) / (2 * om * (x**4) * (om * x + 1))
            if tr != closed:
                general_trace_exact = False
            if om > 0 and tr <= 0:
                general_trace_exact = False
    require(general_trace_exact, "general-omega exterior trace closed form failed")

    # 3. Coordinate-volume null-energy integral coefficients, eqs. (42)-(43), (65)-(70):
    one_side_coeff_w3 = -(1 + omega3) / (2 * omega3)
    two_side_coeff_w3 = -(1 + omega3) / omega3
    one_side_coeff_w1 = -(1 + Fraction(1, 1)) / (2 * Fraction(1, 1))
    two_side_coeff_w1 = -(1 + Fraction(1, 1)) / Fraction(1, 1)
    require(one_side_coeff_w3 == Fraction(-2, 3), f"one-side coeff w=3 failed: {one_side_coeff_w3}")
    require(two_side_coeff_w3 == Fraction(-4, 3), f"two-side coeff w=3 failed: {two_side_coeff_w3}")
    require(one_side_coeff_w1 == Fraction(-1, 1), f"one-side coeff w=1 failed: {one_side_coeff_w1}")
    require(two_side_coeff_w1 == Fraction(-2, 1), f"two-side coeff w=1 failed: {two_side_coeff_w1}")

    # 4. Free-fall throat Lorentz factor and boosted energy density at omega = 3 (eq. 76 & Ford-Roman eq. 53):
    #    e^{phi(r0)} = omega / (omega + 1) = 3/4 -> gamma(r0) = 4/3 -> v^2/c^2 = 7/16 -> rho'/rho = 37/9
    exp_phi_r0 = omega3 / (omega3 + 1)
    gamma_r0 = Fraction(1, 1) / exp_phi_r0
    beta_sq_r0 = Fraction(1, 1) - Fraction(1, 1) / (gamma_r0 * gamma_r0)
    boosted_rho_ratio = (gamma_r0 * gamma_r0) * (1 + omega3 * beta_sq_r0)
    boosted_qi_ratio_over_static = boosted_rho_ratio / (gamma_r0**4)
    require(gamma_r0 == Fraction(4, 3), f"gamma at throat failed: {gamma_r0}")
    require(beta_sq_r0 == Fraction(7, 16), f"beta^2 at throat failed: {beta_sq_r0}")
    require(boosted_rho_ratio == Fraction(37, 9), f"boosted rho ratio failed: {boosted_rho_ratio}")
    require(boosted_qi_ratio_over_static == Fraction(333, 256), "boosted QI multiplier failed")

    # 5. Asymptotic ADM mass coefficient for omega = 3: b(inf) = (omega-1)/omega * r0 = 2/3 r0
    #    M_ADM = b(inf) c^2 / (2 G) = (1/3) (c^2/G) r0 -> r0 / (G M_ADM / c^2) = 3
    adm_mass_coeff_w3 = (omega3 - 1) / (2 * omega3)
    require(adm_mass_coeff_w3 == Fraction(1, 3), f"ADM mass coeff failed: {adm_mass_coeff_w3}")

    # 6. Classification table check across all regimes (Table 1):
    table1 = [
        classify_eos_exact(Fraction(3, 1)),
        classify_eos_exact(Fraction(1, 1)),
        classify_eos_exact(Fraction(1, 2)),
        classify_eos_exact(Fraction(0, 1)),
        classify_eos_exact(Fraction(-1, 6)),
        classify_eos_exact(Fraction(-1, 3)),
        classify_eos_exact(Fraction(-2, 3)),
        classify_eos_exact(Fraction(-1, 1)),
        classify_eos_exact(Fraction(-3, 2)),
    ]

    return {
        "near_origin_pt_over_rho_w3": str(near_origin_pt_over_rho),
        "throat_pt_over_rho_w3": str(pt_over_rho_r0),
        "throat_trace_dimless_kappa_T_r0sq_w3": str(trace_r0),
        "asymptotic_pt_over_rho_w3": str(pt_over_rho_inf),
        "traversable_w3_is_traceless": trace_r0 == 0,
        "general_omega_exterior_trace_exact": general_trace_exact,
        "coord_null_energy_integral_1side_coeff_w3": str(one_side_coeff_w3),
        "coord_null_energy_integral_2sides_coeff_w3": str(two_side_coeff_w3),
        "coord_null_energy_integral_1side_coeff_w1": str(one_side_coeff_w1),
        "coord_null_energy_integral_2sides_coeff_w1": str(two_side_coeff_w1),
        "free_fall_throat_gamma_w3": str(gamma_r0),
        "free_fall_throat_beta_sq_w3": str(beta_sq_r0),
        "free_fall_throat_boosted_rho_over_static_rho_w3": str(boosted_rho_ratio),
        "boosted_over_static_qi_ratio_exact_w3": str(boosted_qi_ratio_over_static),
        "adm_mass_over_c2_r0_over_G_w3": str(adm_mass_coeff_w3),
        "table1_classification": table1,
    }


def shape_b(r: float, r0: float, omega: float) -> float:
    """Cataldo eq. (40): b(r) = r0 - r0*(r - r0)/(omega*r)."""
    require(r >= r0 > 0.0 and omega != 0.0, f"invalid inputs r={r}, r0={r0}, omega={omega}")
    return r0 - r0 * (r - r0) / (omega * r)


def exp_2phi(r: float, r0: float, omega: float) -> float:
    """Cataldo eq. (41) with e^{2 c2} = 1: e^{2 phi(r)} = (omega*r / (omega*r + r0))^(omega - 1)."""
    require(r >= r0 > 0.0 and omega != 0.0, f"invalid inputs r={r}, r0={r0}, omega={omega}")
    denom = omega * r + r0
    require(denom != 0.0, f"redshift pole at omega*r + r0 = 0 (r={r}, r0={r0}, omega={omega})")
    base = (omega * r) / denom
    require(base > 0.0, f"non-positive redshift base {base} (r={r}, r0={r0}, omega={omega})")
    return base ** (omega - 1.0)


def stress_energy_si(r: float, r0: float, omega: float) -> dict[str, float]:
    """Cataldo eqs. (42)-(44) in SI units [J/m^3 = Pa] for the traversable solution."""
    require(r >= r0 > 0.0 and omega != 0.0, f"invalid inputs r={r}, r0={r0}, omega={omega}")
    denom_lin = omega * r + r0
    require(denom_lin != 0.0, f"stress-tensor pole at omega*r + r0 = 0 (r={r}, r0={r0}, omega={omega})")
    rho = -(r0**2) / (KAPPA * omega * (r**4))
    pr = -(r0**2) / (KAPPA * (r**4))
    pt_num = (r0**2) * ((4.0 * r - r0) * (omega**2) + 4.0 * omega * r0 + r0)
    pt_den = 4.0 * KAPPA * omega * denom_lin * (r**4)
    pt = pt_num / pt_den
    trace = -rho + pr + 2.0 * pt
    return {
        "rho_J_m3": rho,
        "p_r_J_m3": pr,
        "p_t_J_m3": pt,
        "trace_J_m3": trace,
        "rho_plus_pr_J_m3": rho + pr,
        "rho_plus_pt_J_m3": rho + pt,
        "sec_J_m3": rho + pr + 2.0 * pt,
    }


def check_einstein_residuals_w3(r0: float) -> dict[str, Any]:
    """Verify Cataldo eqs. (7)-(10) in exact Fraction arithmetic and directly via shape_b/exp_2phi/stress_energy_si."""
    # 1. Exact rational verification of Morris-Thorne Einstein eqs. (7)-(10) across omega in {3, 1, -3/2}:
    exact_zero_all = True
    for omega_f in (Fraction(3, 1), Fraction(1, 1), Fraction(-3, 2)):
        for x in (Fraction(1, 1), Fraction(3, 2), Fraction(3, 1), Fraction(10, 1), Fraction(100, 1)):
            if omega_f * x + 1 == 0:
                continue
            b = Fraction(1, 1) - (x - 1) / (omega_f * x)
            bp = Fraction(-1, 1) / (omega_f * x * x)
            # phi(x) = ((omega - 1)/2) * ln(omega*x / (omega*x + 1))
            phip = (omega_f - 1) / (2 * x * (omega_f * x + 1))
            phipp = -(omega_f - 1) * (2 * omega_f * x + 1) / (2 * (x * x) * ((omega_f * x + 1) ** 2))
            g_tt = bp / (x * x)
            g_rr = (2 * x * (x - b) * phip - b) / (x**3)
            g_th = (
                (x * x * (x - b) * phipp) + (x * (x - b) * phip - Fraction(1, 2) * (bp * x - b)) * (phip * x + 1)
            ) / (x**3)
            k_rho, k_pr, k_pt = _kappa_stress_exact(omega_f, x)
            pr_p = Fraction(4, 1) / (x**5)
            bianchi_rhs = (Fraction(2, 1) / x) * (k_pt - k_pr) - (k_rho + k_pr) * phip
            if not (g_tt == k_rho and g_rr == k_pr and g_th == k_pt and pr_p == bianchi_rhs):
                exact_zero_all = False

    # 2. Direct numerical check evaluating Einstein eqs. (7)-(10) directly from shape_b, exp_2phi, stress_energy_si
    #    using 4th-order central finite differences across omega in {3, 1, -3/2}:
    max_rel_bp = 0.0
    max_rel_phip = 0.0
    max_rel_g_tt = 0.0
    max_rel_g_rr = 0.0
    max_rel_g_th = 0.0
    max_rel_bianchi = 0.0
    for omega in (3.0, 1.0, -1.5):
        for mult in (1.05, 1.5, 3.0, 10.0, 100.0):
            r = mult * r0
            h = 1e-3 * r
            b_val = shape_b(r, r0, omega)
            bp_num = (
                -shape_b(r + 2.0 * h, r0, omega)
                + 8.0 * shape_b(r + h, r0, omega)
                - 8.0 * shape_b(r - h, r0, omega)
                + shape_b(r - 2.0 * h, r0, omega)
            ) / (12.0 * h)
            bp_exact = -(r0**2) / (omega * r * r)
            phi_p2 = 0.5 * math.log(exp_2phi(r + 2.0 * h, r0, omega))
            phi_p1 = 0.5 * math.log(exp_2phi(r + h, r0, omega))
            phi_0 = 0.5 * math.log(exp_2phi(r, r0, omega))
            phi_m1 = 0.5 * math.log(exp_2phi(r - h, r0, omega))
            phi_m2 = 0.5 * math.log(exp_2phi(r - 2.0 * h, r0, omega))
            phip_num = (-phi_p2 + 8.0 * phi_p1 - 8.0 * phi_m1 + phi_m2) / (12.0 * h)
            phipp_num = (-phi_p2 + 16.0 * phi_p1 - 30.0 * phi_0 + 16.0 * phi_m1 - phi_m2) / (12.0 * h * h)
            phip_exact = (omega - 1.0) * r0 / (2.0 * r * (omega * r + r0))

            se = stress_energy_si(r, r0, omega)
            g_tt_num = bp_num / (r * r)
            g_rr_num = (2.0 * r * (r - b_val) * phip_num - b_val) / (r**3)
            g_th_num = (
                (r * r * (r - b_val) * phipp_num)
                + (r * (r - b_val) * phip_num - 0.5 * (bp_num * r - b_val)) * (phip_num * r + 1.0)
            ) / (r**3)
            pr_p_num = (
                -stress_energy_si(r + 2.0 * h, r0, omega)["p_r_J_m3"]
                + 8.0 * stress_energy_si(r + h, r0, omega)["p_r_J_m3"]
                - 8.0 * stress_energy_si(r - h, r0, omega)["p_r_J_m3"]
                + stress_energy_si(r - 2.0 * h, r0, omega)["p_r_J_m3"]
            ) / (12.0 * h)
            rhs_bianchi = (2.0 / r) * (se["p_t_J_m3"] - se["p_r_J_m3"]) - (se["rho_J_m3"] + se["p_r_J_m3"]) * phip_num

            max_rel_bp = max(max_rel_bp, abs(bp_num - bp_exact) / abs(bp_exact))
            if phip_exact != 0.0:
                max_rel_phip = max(max_rel_phip, abs(phip_num - phip_exact) / abs(phip_exact))
            max_rel_g_tt = max(max_rel_g_tt, abs(g_tt_num - KAPPA * se["rho_J_m3"]) / abs(KAPPA * se["rho_J_m3"]))
            max_rel_g_rr = max(max_rel_g_rr, abs(g_rr_num - KAPPA * se["p_r_J_m3"]) / abs(KAPPA * se["p_r_J_m3"]))
            max_rel_g_th = max(max_rel_g_th, abs(g_th_num - KAPPA * se["p_t_J_m3"]) / abs(KAPPA * se["p_t_J_m3"]))
            max_rel_bianchi = max(max_rel_bianchi, abs(pr_p_num - rhs_bianchi) / abs(rhs_bianchi))

    return {
        "exact_rational_einstein_and_bianchi_zero_residual": exact_zero_all,
        "max_rel_err_b_prime_fd": max_rel_bp,
        "max_rel_err_phi_prime_fd": max_rel_phip,
        "max_rel_err_g_tt_direct_fd": max_rel_g_tt,
        "max_rel_err_g_rr_direct_fd": max_rel_g_rr,
        "max_rel_err_g_th_direct_fd": max_rel_g_th,
        "max_rel_err_bianchi_eq10": max_rel_bianchi,
    }


def garattini_planck_limit() -> dict[str, float]:
    """Reproduce Garattini (arXiv:1907.03623) and Cataldo eqs. (53)-(57) for physical Casimir amplitude."""
    a_from_kappa = -KAPPA * CASIMIR_UNIT_PREFACTOR_J_M
    rel_err_a = abs(a_from_kappa / GARATTINI_A_M2 - 1.0)
    require(rel_err_a < 1e-13, f"Garattini amplitude mismatch: {rel_err_a}")
    r0_w3 = math.sqrt((math.pi**3) / 30.0) * PLANCK_LENGTH_M
    r0_w1 = math.sqrt((math.pi**3) / 90.0) * PLANCK_LENGTH_M
    return {
        "planck_length_m": PLANCK_LENGTH_M,
        "garattini_A_m2": GARATTINI_A_M2,
        "A_identity_rel_err": rel_err_a,
        "r0_omega3_m": r0_w3,
        "r0_omega3_over_planck_length": r0_w3 / PLANCK_LENGTH_M,
        "r0_omega1_m": r0_w1,
        "r0_omega1_over_planck_length": r0_w1 / PLANCK_LENGTH_M,
    }


def null_energy_integrals_w3(r0: float) -> dict[str, Any]:
    """Compute coordinate-volume and proper-volume null-energy integrals at omega = 3 (Cataldo eqs. 42-43, 64-70).

    Note:
    - Coordinate-volume null-energy integral uses measure 4*pi*r^2 dr.
      Over one exterior end [r0, inf): I_coord_1side = -(2/3) (c^4/G) r0 (Cataldo eq. 70).
      Over both exterior ends (2 * [r0, inf)): I_coord_2sides = -(4/3) (c^4/G) r0.
    - Proper-volume null-energy integral uses measure 4*pi*r^2 / sqrt(1 - b(r)/r) dr.
      For any omega > 0, proper/coord = 2 * sqrt(omega) * arcsin(1 / sqrt(omega + 1)); at omega = 3 this
      equals pi / sqrt(3).
    - The c^4/G factor is solely 8*pi/kappa from Einstein's equation; it does not connect this model to
      Pais Superforce claims or turn the integral into a physical maximum-tension result.
    """
    omega = 3.0
    c4_over_g = (C**4) / G
    coord_1side_exact = -(2.0 / 3.0) * c4_over_g * r0
    coord_2sides_exact = -(4.0 / 3.0) * c4_over_g * r0

    # Independent open Gauss-Kronrod quadrature over (0, 1) via u = r0 / r:
    def coord_integrand_u(u: float) -> float:
        r = r0 / u
        se = stress_energy_si(r, r0, omega)
        return 4.0 * math.pi * (r**2) * se["rho_plus_pr_J_m3"] * (r0 / (u * u))

    coord_1side_num, coord_err = integrate.quad(coord_integrand_u, 0.0, 1.0, epsabs=0.0, epsrel=1e-12)
    coord_2sides_num = 2.0 * coord_1side_num
    rel_err_2sides = abs(coord_2sides_num / coord_2sides_exact - 1.0)
    require(rel_err_2sides < 1e-12, f"coordinate-volume quadrature error: {rel_err_2sides}")

    # Proper-volume geometric factor for general omega > 0:
    # 1 - b(r)/r = (1 - u)(1 + u/omega), u = 1 - t^2 -> du / sqrt(1 - u) = 2 dt.
    general_proper_factor_max_rel_err = 0.0
    for om_check in (1.0, 2.0, 3.0, 5.0):
        val_num, _ = integrate.quad(
            lambda t, om=om_check: 2.0 * math.sqrt(om / (om + (1.0 - t * t))),
            0.0,
            1.0,
            epsabs=0.0,
            epsrel=1e-12,
        )
        val_closed = 2.0 * math.sqrt(om_check) * math.asin(1.0 / math.sqrt(om_check + 1.0))
        general_proper_factor_max_rel_err = max(general_proper_factor_max_rel_err, abs(val_num / val_closed - 1.0))
    require(
        general_proper_factor_max_rel_err < 1e-12,
        f"general proper factor error: {general_proper_factor_max_rel_err}",
    )

    proper_factor, proper_err = integrate.quad(
        lambda t: 2.0 * math.sqrt(3.0 / (3.0 + (1.0 - t * t))), 0.0, 1.0, epsabs=0.0, epsrel=1e-12
    )
    proper_factor_closed = math.pi / math.sqrt(3.0)
    proper_factor_rel_err = abs(proper_factor / proper_factor_closed - 1.0)
    require(proper_factor_rel_err < 1e-12, f"proper-volume geometric factor error: {proper_factor_rel_err}")

    proper_1side_exact = coord_1side_exact * proper_factor_closed
    proper_2sides_exact = coord_2sides_exact * proper_factor_closed

    return {
        "r0_m": r0,
        "label_coord": "coordinate_volume_null_energy_integral_not_proper_exotic_mass",
        "c4_over_G_note": "inverse_einstein_coupling_only_unconnected_to_pais_or_max_tension",
        "coord_1side_J": coord_1side_exact,
        "coord_1side_mass_equiv_kg": abs(coord_1side_exact) / (C**2),
        "coord_1side_mass_equiv_solar_masses": abs(coord_1side_exact) / (C**2 * SOLAR_MASS_KG),
        "coord_2sides_J": coord_2sides_exact,
        "coord_2sides_mass_equiv_kg": abs(coord_2sides_exact) / (C**2),
        "coord_2sides_mass_equiv_solar_masses": abs(coord_2sides_exact) / (C**2 * SOLAR_MASS_KG),
        "coord_2sides_quadrature_rel_err": rel_err_2sides,
        "coord_quadrature_abs_err_J": abs(2.0 * coord_err),
        "proper_over_coord_exact_factor": proper_factor_closed,
        "proper_over_coord_quadrature_rel_err": proper_factor_rel_err,
        "proper_quadrature_abs_err": proper_err,
        "general_omega_proper_factor_max_rel_err": general_proper_factor_max_rel_err,
        "proper_1side_J": proper_1side_exact,
        "proper_2sides_J": proper_2sides_exact,
        "proper_2sides_mass_equiv_solar_masses": abs(proper_2sides_exact) / (C**2 * SOLAR_MASS_KG),
    }


def human_traversability_w3(r0: float = 1.0e8, body_size_m: float = 2.0, g_limit: float = G_EARTH) -> dict[str, Any]:
    """Reproduce Cataldo Secs. 4.7-4.8 (eqs. 71-84) for omega = 3 at throat radius r0."""
    omega = 3.0
    adm_mass_kg = r0 * (C**2) / (3.0 * G)

    # Constant-speed (gamma=1) static acceleration eq. (74):
    # |a(r)| = (r0 / (sqrt(3) r^2)) * sqrt((r - r0)/(3r + r0)) * c^2
    # Exact algebraic maximum solves 6 x^2 - 6 x - 2 = 0 -> x* = (3 + sqrt(21)) / 6.
    def static_accel(r: float) -> float:
        return (r0 / (math.sqrt(3.0) * r * r)) * math.sqrt((r - r0) / (3.0 * r + r0)) * (C**2)

    r_peak_ratio_exact = (3.0 + math.sqrt(21.0)) / 6.0
    opt = optimize.minimize_scalar(lambda x: -static_accel(x * r0), bounds=(1.0001, 3.0), method="bounded")
    require(bool(opt.success), f"minimize_scalar did not converge: {opt}")
    require(abs(float(opt.x) - r_peak_ratio_exact) < 1e-6, f"peak ratio mismatch: {opt.x} vs {r_peak_ratio_exact}")
    r_peak_ratio = r_peak_ratio_exact
    a_peak_dimless = static_accel(r_peak_ratio * r0) * r0 / (C**2)
    r0_min_slow_traversal_m = a_peak_dimless * (C**2) / g_limit

    # Radial tidal bound at throat eq. (79): c^2 |omega-1| / (4 |omega| r0^2) * xi <= g_limit
    r0_min_radial_tidal_m = math.sqrt((C**2) * abs(omega - 1.0) * body_size_m / (4.0 * abs(omega) * g_limit))
    radial_tidal_at_r0_g = ((C**2) * abs(omega - 1.0) * body_size_m / (4.0 * abs(omega) * r0 * r0)) / g_limit

    # Lateral tidal bound eq. (80)-(82) for radial free fall from far station:
    gamma_throat_inf = 4.0 / 3.0
    v_throat_inf_over_c = math.sqrt(7.0) / 4.0
    gamma_sq_v_sq_inf = (7.0 / 9.0) * (C**2)
    r0_min_lateral_freefall_m = math.sqrt(
        gamma_sq_v_sq_inf * abs(1.0 + omega) * body_size_m / (2.0 * abs(omega) * g_limit)
    )
    k_param = math.sqrt(2.0 * abs(omega) * g_limit / (abs(1.0 + omega) * body_size_m))

    # Station radius r_s where static acceleration equals g_limit (Sec. 4.8), bracketed dynamically:
    r_lo = r_peak_ratio * r0
    require(static_accel(r_lo) > g_limit, f"peak static acceleration below g_limit at r0={r0}")
    r_hi = max(2.0 * r0, 2.0 * r_lo)
    while static_accel(r_hi) >= g_limit:
        r_hi *= 2.0
    r_station_m = float(optimize.brentq(lambda r: static_accel(r) - g_limit, r_lo, r_hi, xtol=1.0, rtol=1e-12))
    exp_phi_rs = math.sqrt(exp_2phi(r_station_m, r0, omega))
    gamma_throat_station = exp_phi_rs * (4.0 / 3.0)
    beta_throat_station = math.sqrt(1.0 - 1.0 / (gamma_throat_station**2))
    lateral_tidal_at_r0_g = (
        (gamma_throat_station**2)
        * ((beta_throat_station * C) ** 2)
        * abs(1.0 + omega)
        * body_size_m
        / (2.0 * abs(omega) * r0 * r0)
    ) / g_limit

    # Proper & station transit times eq. (83)-(84) via r = r0 + (r_s - r0) sin^2(theta), theta in [0, pi/2].
    # This removes both endpoint singularities (sqrt(r - r0) at throat and v(r) ~ sqrt(r_s - r) at station).
    span = r_station_m - r0

    def transit_integrands(theta: float) -> tuple[float, float]:
        s = math.sin(theta)
        c_th = math.cos(theta)
        r = r0 + span * s * s
        # Exact factorization: gamma(r) - 1 = (3*r_s/(3*r_s + r0))*((3*r + r0)/(3*r)) - 1
        # = r0 * (r_s - r) / (r * (3*r_s + r0)), canceling cos(theta) identically against d_ell/d_theta.
        gamma_minus_1 = r0 * (span * c_th * c_th) / (r * (3.0 * r_station_m + r0))
        gamma = 1.0 + gamma_minus_1
        gb_over_cth = math.sqrt(r0 * span * (gamma + 1.0) / (r * (3.0 * r_station_m + r0)))
        d_tau_dtheta = (2.0 * r * math.sqrt(3.0 * span / (3.0 * r + r0))) / (C * gb_over_cth)
        d_tst_dtheta = (gamma * gamma) * d_tau_dtheta
        return d_tau_dtheta, d_tst_dtheta

    tau_half_s, tau_err = integrate.quad(
        lambda th: transit_integrands(th)[0], 0.0, 0.5 * math.pi, epsabs=0.0, epsrel=1e-12
    )
    tst_half_s, tst_err = integrate.quad(
        lambda th: transit_integrands(th)[1], 0.0, 0.5 * math.pi, epsabs=0.0, epsrel=1e-12
    )
    delta_tau_days = 2.0 * tau_half_s / DAY_S
    delta_tst_days = 2.0 * tst_half_s / DAY_S
    newtonian_days = 2.0 * (0.5 * math.pi) * math.sqrt((r_station_m**3) / (2.0 * G * adm_mass_kg)) / DAY_S

    gar = garattini_planck_limit()
    amplification_over_physical_casimir = (r0 / gar["r0_omega3_m"]) ** 2
    rho_throat_abs_j_m3 = abs(stress_energy_si(r0, r0, omega)["rho_J_m3"])
    lab_casimir_1um_j_m3 = CASIMIR_UNIT_PREFACTOR_J_M / ((1.0e-6) ** 4)

    return {
        "r0_m": r0,
        "body_size_m": body_size_m,
        "g_limit_m_s2": g_limit,
        "adm_mass_kg": adm_mass_kg,
        "adm_mass_solar_masses": adm_mass_kg / SOLAR_MASS_KG,
        "static_peak_r_over_r0": r_peak_ratio,
        "static_peak_accel_dimless": a_peak_dimless,
        "r0_min_slow_traversal_m": r0_min_slow_traversal_m,
        "r0_min_radial_tidal_m": r0_min_radial_tidal_m,
        "r0_min_lateral_freefall_m": r0_min_lateral_freefall_m,
        "lateral_K_s_inv": k_param,
        "station_radius_m": r_station_m,
        "station_radius_au": r_station_m / AU_M,
        "free_fall_throat_gamma_inf": gamma_throat_inf,
        "free_fall_throat_v_over_c_inf": v_throat_inf_over_c,
        "free_fall_throat_gamma_from_station": gamma_throat_station,
        "free_fall_throat_v_over_c_from_station": beta_throat_station,
        "radial_tidal_at_throat_g": radial_tidal_at_r0_g,
        "lateral_tidal_at_throat_g": lateral_tidal_at_r0_g,
        "proper_transit_time_days": delta_tau_days,
        "station_transit_time_days": delta_tst_days,
        "newtonian_freefall_estimate_days": newtonian_days,
        "quadrature_err_tau_days": 2.0 * tau_err / DAY_S,
        "quadrature_err_tst_days": 2.0 * tst_err / DAY_S,
        "throat_abs_rho_J_m3": rho_throat_abs_j_m3,
        "throat_abs_rho_mass_equiv_kg_m3": rho_throat_abs_j_m3 / (C**2),
        "lab_casimir_1um_abs_rho_J_m3": lab_casimir_1um_j_m3,
        "throat_over_lab_casimir_1um_ratio": rho_throat_abs_j_m3 / lab_casimir_1um_j_m3,
        "amplitude_ratio_over_physical_casimir_garattini": amplification_over_physical_casimir,
    }


def conditional_ford_roman_qi_w3(r0: float = 1.0e8, f_sampling: float = 0.01) -> dict[str, Any]:
    """Conditional Ford-Roman wormhole QI comparison (arXiv:gr-qc/9510071v1, eqs. 34-46, 53, 56-58, 93-95).

    Every number here is strictly conditional on:
    - Field: free massless minimally coupled real scalar field in 4D (electromagnetic field differs by O(1) factor);
    - State: arbitrary Hadamard quantum state;
    - Observer: (a) static throat geodesic observer (proper radial acceleration d phi / d ell = 0 at r = r0),
      (b) radial free-fall geodesic observer crossing the throat at gamma = 4/3, v = sqrt(7)/4 c;
    - Sampling function: Lorentzian weight f(tau) = (tau0 / pi) / (tau^2 + tau0^2);
    - Sampling time: c*tau0 = f_sampling * r_m (with f_sampling << 1), where r_m is the Ford-Roman minimum
      length scale at the throat (eqs. 34-36, 42);
    - Local curvature: short-sampling Minkowski approximation requiring c*tau0 << r_c = 1/sqrt(R_max).
    """
    require(r0 > 0.0 and 0.0 < f_sampling < 0.5, f"invalid r0={r0}, f_sampling={f_sampling}")
    omega = 3.0
    r_bar0 = r0
    r1 = 3.0 * r0
    r2_cap = 4.0 * r0
    r3 = (4.0 / 7.0) * r0
    r_m = min(r_bar0, r1, r2_cap, r3)

    # Maximum static orthonormal Riemann component at throat (Ford-Roman eqs. 43-46):
    # |R_{t r t r}| = 1/(6 r0^2), |R_{r th r th}| = 2/(3 r0^2), |R_{th ph th ph}| = 1 / r0^2 -> r_c = r0
    r_max_static = 1.0 / (r0 * r0)
    r_c_static = 1.0 / math.sqrt(r_max_static)

    c_tau0_static = f_sampling * r_m
    tau0_static_s = c_tau0_static / C
    qi_lower_static_j_m3 = -(3.0 * HBAR * C) / (32.0 * (math.pi**2) * (c_tau0_static**4))
    rho_static_j_m3 = stress_energy_si(r0, r0, omega)["rho_J_m3"]
    static_violation_ratio = abs(rho_static_j_m3) / abs(qi_lower_static_j_m3)
    rm_over_r0 = r_m / r0
    r0_max_static_over_lp = math.sqrt(9.0 / (4.0 * math.pi)) / ((f_sampling**2) * (rm_over_r0**2))

    # Boosted radial free-fall observer (gamma = 4/3, Ford-Roman eq. 53):
    # Boosted curvature radius is r'_c = sqrt(27/32) * r0 = 0.9186 * r0; tightening c*tau0 by 1/gamma = 3/4
    # is strictly conservative relative to r'_c / r_c = sqrt(27/32).
    gamma = 4.0 / 3.0
    r_c_boosted = math.sqrt(27.0 / 32.0) * r0
    rho_boosted_j_m3 = (37.0 / 9.0) * rho_static_j_m3
    c_tau0_boosted = c_tau0_static / gamma
    tau0_boosted_s = c_tau0_boosted / C
    qi_lower_boosted_j_m3 = -(3.0 * HBAR * C) / (32.0 * (math.pi**2) * (c_tau0_boosted**4))
    boosted_violation_ratio = abs(rho_boosted_j_m3) / abs(qi_lower_boosted_j_m3)

    return {
        "assumptions": {
            "authority": (
                "Ford and Roman, Phys. Rev. D 53, 5496 (1996), arXiv:gr-qc/9510071v1, eqs. 34-46, 53, 56-58, 93-95"
            ),
            "field": "free massless minimally coupled real scalar field in 4D",
            "state": "arbitrary Hadamard quantum state",
            "sampling_function": "Lorentzian (tau0 / pi) / (tau^2 + tau0^2)",
            "sampling_fraction_f": f_sampling,
            "local_curvature_condition": "c * tau0 = f * r_m << r_c (short-sampling Minkowski approximation)",
            "scope_caveat": (
                "Bound is conditional on the listed free-field, Hadamard-state, observer, sampling-time, and "
                "local-curvature assumptions; interacting, non-minimal, or non-QFT classical sources are outside "
                "this bound's proof domain."
            ),
        },
        "r0_m": r0,
        "length_scales_m": {
            "r_bar0": r_bar0,
            "r1": r1,
            "R2": r2_cap,
            "r3": r3,
            "r_m": r_m,
            "r_c_static": r_c_static,
            "r_c_boosted": r_c_boosted,
        },
        "static_throat_observer": {
            "tau0_s": tau0_static_s,
            "c_tau0_over_rc": c_tau0_static / r_c_static,
            "rho_J_m3": rho_static_j_m3,
            "qi_lower_bound_J_m3": qi_lower_static_j_m3,
            "abs_rho_over_abs_qi_bound": static_violation_ratio,
            "violates_conditional_qi": rho_static_j_m3 < qi_lower_static_j_m3,
            "conditional_r0_upper_bound_over_planck_length": r0_max_static_over_lp,
        },
        "radial_freefall_throat_observer": {
            "gamma": gamma,
            "tau0_s": tau0_boosted_s,
            "c_tau0_over_rc_boosted": c_tau0_boosted / r_c_boosted,
            "rho_boosted_J_m3": rho_boosted_j_m3,
            "qi_lower_bound_J_m3": qi_lower_boosted_j_m3,
            "abs_rho_over_abs_qi_bound": boosted_violation_ratio,
            "boosted_over_static_qi_ratio": boosted_violation_ratio / static_violation_ratio,
            "violates_conditional_qi": rho_boosted_j_m3 < qi_lower_boosted_j_m3,
        },
    }


def visser_realizability_and_anec_w3(r0: float = 1.0e8) -> dict[str, Any]:
    """Compute Visser (1995) plate-separation, bulk-tension, 1D radial ANEC, and Poisson-Visser thin-shell checks.

    Authorities:
    - M. Visser, Lorentzian Wormholes: From Einstein to Hawking (AIP Press, 1995), Secs. 12.3.2, 12.4.2, 13.2.
    - E. Poisson and M. Visser, Thin-shell wormholes: Linearization stability, Phys. Rev. D 52, 7318 (1995),
      arXiv:gr-qc/9506083 (comparison model only; not a stability proof for Cataldo's smooth matter solution).
    """
    require(r0 > 0.0, f"invalid r0={r0}")
    omega = 3.0
    se_r0 = stress_energy_si(r0, r0, omega)

    # 1. Equivalent parallel-plate Casimir separation matching |rho(r0)| = pi^2 hbar c / (720 a_eq^4):
    a_eq_m = (CASIMIR_UNIT_PREFACTOR_J_M / abs(se_r0["rho_J_m3"])) ** 0.25
    a_eq_closed = ((math.pi**3) / 30.0) ** 0.25 * math.sqrt(PLANCK_LENGTH_M * r0)
    require(abs(a_eq_m / a_eq_closed - 1.0) < 1e-12, "a_eq closed-form mismatch")

    # 2. Throat radial tension tau(r0) = -p_r(r0) = c^4 / (8 pi G r0^2) vs bulk atomic matter limit (1.6e11 J/m^3):
    throat_tension_j_m3 = -se_r0["p_r_J_m3"]
    tension_over_atomic_limit = throat_tension_j_m3 / VISSER_BULK_ATOMIC_TENSION_J_M3

    # 3. Visser 1D radial null-geodesic ANEC integral (Sec. 12.4.2 Eq. 12.66):
    #    For a radial null geodesic with affine parameter lambda (E = 1):
    #    T_{mu nu} k^mu k^nu d(lambda) = e^{-phi(r)} (rho + p_r) d_ell = e^{-phi(r)} (rho + p_r) dr / sqrt(1 - b(r)/r).
    #    With u = r0 / r = 1 - t^2, du / sqrt(1 - u) = 2 dt, e^{-phi} = (3 + u) / 3:
    #    I_Gamma = -(8 / (3 * sqrt(3) * kappa * r0)) * int_0^1 u^2 * sqrt((3 + u) / (1 - u)) du.
    #    Exact integral int_0^1 u^2 * sqrt((3 + u) / (1 - u)) du = 2*pi/3 -> I_Gamma = -2 c^4 / (9 sqrt(3) G r0).
    def anec_integrand_t(t: float) -> float:
        u = 1.0 - t * t
        if u <= 0.0:
            return 0.0
        r = r0 / u
        se = stress_energy_si(r, r0, omega)
        exp_neg_phi = 1.0 / math.sqrt(exp_2phi(r, r0, omega))
        # 2 (two sides) * e^{-phi} * (rho + p_r) * (r0 / u^2) * sqrt(3 / (3 + u)) * 2 dt
        return 4.0 * exp_neg_phi * se["rho_plus_pr_J_m3"] * (r0 / (u * u)) * math.sqrt(3.0 / (3.0 + u))

    anec_si_num, anec_si_err = integrate.quad(anec_integrand_t, 0.0, 1.0, epsabs=0.0, epsrel=1e-12)
    anec_si_closed = -2.0 * (C**4) / (9.0 * math.sqrt(3.0) * G * r0)
    anec_rel_err = abs(anec_si_num / anec_si_closed - 1.0)
    require(anec_rel_err < 1e-12, f"Visser 1D ANEC quadrature mismatch: {anec_rel_err}")
    # Dimensionless coefficient C_Gamma in I_Gamma = -C_Gamma * c^4 / (2 pi G r0) = -C_Gamma / (2 pi G r0) [c=1]:
    anec_dimless_over_2pi_gr0 = 4.0 * math.pi / (9.0 * math.sqrt(3.0))

    # 4. Poisson-Visser (1995, PRD 52, 7318, arXiv:gr-qc/9506083) Schwarzschild thin-shell comparison:
    #    Shell parameter beta_0^2 = dp/dsigma (2+1D surface EoS, distinct from bulk omega = 3).
    #    Linearized stability on 2 M < a_0 < 3 M requires beta_0^2 > 3/2 + sqrt(3); at a_0 = 3 M,
    #    the beta_0^2 coefficient vanishes and V''(3 M) * M^2 = -2 / 9 < 0 unconditionally.
    beta0_sq_crit = 1.5 + math.sqrt(3.0)
    r0_over_gm_adm = Fraction(3, 1)  # since M_ADM = r0 c^2 / (3 G)
    v_double_prime_3m_times_m_sq = Fraction(-2, 9)

    return {
        "r0_m": r0,
        "equivalent_casimir_plate_separation_m": a_eq_m,
        "throat_radial_tension_J_m3": throat_tension_j_m3,
        "bulk_atomic_tension_limit_J_m3": VISSER_BULK_ATOMIC_TENSION_J_M3,
        "throat_tension_over_atomic_limit": tension_over_atomic_limit,
        "visser_1d_anec_si_J_m2": anec_si_closed,
        "visser_1d_anec_si_quadrature_rel_err": anec_rel_err,
        "visser_1d_anec_si_quadrature_abs_err_J_m2": anec_si_err,
        "visser_1d_anec_coeff_over_c4_div_2piGr0": anec_dimless_over_2pi_gr0,
        "poisson_visser_thin_shell_comparison": {
            "authority": "Poisson and Visser, Phys. Rev. D 52, 7318 (1995), arXiv:gr-qc/9506083",
            "binding_for_cataldo_smooth_solution": False,
            "shell_beta0_sq_stability_threshold": beta0_sq_crit,
            "cataldo_throat_over_gm_adm_exact": str(r0_over_gm_adm),
            "thin_shell_v_double_prime_at_3m_times_m_sq_exact": str(v_double_prime_3m_times_m_sq),
        },
    }


def build_result() -> dict[str, Any]:
    """Compute the full deterministic verification record for Cataldo (arXiv:2611.20168v1)."""
    return {
        "schema": "cataldo-wormhole-bounds-v2",
        "sources": SOURCES,
        "exact_identities": exact_algebraic_identities(),
        "einstein_equation_residuals_w3_at_1e8m": check_einstein_residuals_w3(1.0e8),
        "garattini_planck_limit": garattini_planck_limit(),
        "null_energy_integrals_w3_at_5p5e7m": null_energy_integrals_w3(5.5e7),
        "null_energy_integrals_w3_at_1e8m": null_energy_integrals_w3(1.0e8),
        "human_traversability_w3_at_1e8m": human_traversability_w3(1.0e8, 2.0, G_EARTH),
        "human_traversability_w3_at_1e8m_std_g": human_traversability_w3(1.0e8, 2.0, G_EARTH_STD),
        "conditional_ford_roman_qi_w3_at_1e8m": conditional_ford_roman_qi_w3(1.0e8, 0.01),
        "visser_realizability_and_anec_w3_at_1e8m": visser_realizability_and_anec_w3(1.0e8),
    }


def validate(result: dict[str, Any]) -> None:
    """Validate every scientific claim supported by the record; raise RuntimeError on any deviation."""
    res = result["einstein_equation_residuals_w3_at_1e8m"]
    require(res["exact_rational_einstein_and_bianchi_zero_residual"], f"exact Einstein eqs failed: {res}")
    require(res["max_rel_err_b_prime_fd"] < 1e-6, f"b'(r) FD residual too large: {res}")
    require(res["max_rel_err_phi_prime_fd"] < 1e-6, f"phi'(r) FD residual too large: {res}")
    require(res["max_rel_err_g_tt_direct_fd"] < 1e-6, f"direct G_tt residual too large: {res}")
    require(res["max_rel_err_g_rr_direct_fd"] < 1e-6, f"direct G_rr residual too large: {res}")
    require(res["max_rel_err_g_th_direct_fd"] < 1e-5, f"direct G_th residual too large: {res}")
    require(res["max_rel_err_bianchi_eq10"] < 1e-6, f"Bianchi eq. (10) residual too large: {res}")

    gar = result["garattini_planck_limit"]
    require(math.isclose(gar["r0_omega3_over_planck_length"], 1.016633, rel_tol=1e-5), f"Garattini w=3 moved: {gar}")
    require(math.isclose(gar["r0_omega1_over_planck_length"], 0.586953, rel_tol=1e-5), f"Garattini w=1 moved: {gar}")

    viq_5p5 = result["null_energy_integrals_w3_at_5p5e7m"]
    require(
        math.isclose(viq_5p5["coord_1side_mass_equiv_solar_masses"], 24831.5, rel_tol=1e-3),
        f"1-side coord mass equiv at 5.5e7 m moved: {viq_5p5}",
    )
    viq_1e8 = result["null_energy_integrals_w3_at_1e8m"]
    require(
        math.isclose(viq_1e8["coord_1side_mass_equiv_solar_masses"], 45148.2, rel_tol=1e-3),
        f"1-side coord mass equiv at 1e8 m moved: {viq_1e8}",
    )
    require(
        math.isclose(viq_1e8["coord_2sides_mass_equiv_solar_masses"], 90296.4, rel_tol=1e-3),
        f"2-side coord mass equiv at 1e8 m moved: {viq_1e8}",
    )
    require(
        math.isclose(viq_1e8["proper_2sides_mass_equiv_solar_masses"], 163779.5, rel_tol=1e-3),
        f"2-side proper mass equiv at 1e8 m moved: {viq_1e8}",
    )
    require(
        math.isclose(viq_1e8["proper_over_coord_exact_factor"], math.pi / math.sqrt(3.0), rel_tol=1e-13),
        f"proper/coord factor moved: {viq_1e8}",
    )

    ht = result["human_traversability_w3_at_1e8m"]
    require(math.isclose(ht["adm_mass_solar_masses"], 22574.1, rel_tol=1e-3), f"ADM mass moved: {ht}")
    require(math.isclose(ht["static_peak_r_over_r0"], (3.0 + math.sqrt(21.0)) / 6.0, rel_tol=1e-12), "r_peak moved")
    require(math.isclose(ht["static_peak_accel_dimless"], 0.0848206, rel_tol=1e-4), f"a_peak moved: {ht}")
    require(math.isclose(ht["r0_min_slow_traversal_m"], 7.778e14, rel_tol=2e-3), f"slow traversal bound moved: {ht}")
    require(math.isclose(ht["r0_min_radial_tidal_m"], 5.529e7, rel_tol=2e-3), f"radial tidal bound moved: {ht}")
    require(math.isclose(ht["r0_min_lateral_freefall_m"], 9.752e7, rel_tol=2e-3), f"lateral tidal bound moved: {ht}")
    require(math.isclose(ht["station_radius_au"], 3.696, rel_tol=2e-3), f"station radius AU moved: {ht}")
    require(math.isclose(ht["free_fall_throat_v_over_c_inf"], math.sqrt(7.0) / 4.0, rel_tol=1e-12), "v_max moved")
    require(math.isclose(ht["proper_transit_time_days"], 6.107, rel_tol=1e-3), f"proper transit time moved: {ht}")
    require(math.isclose(ht["station_transit_time_days"], 6.108, rel_tol=1e-3), f"station transit time moved: {ht}")
    require(math.isclose(ht["radial_tidal_at_throat_g"], 0.3057, rel_tol=2e-3), f"radial tidal at 1e8 m moved: {ht}")
    require(math.isclose(ht["lateral_tidal_at_throat_g"], 0.9511, rel_tol=2e-3), f"lateral tidal at 1e8 m moved: {ht}")
    require(
        math.isclose(ht["amplitude_ratio_over_physical_casimir_garattini"], 3.704e85, rel_tol=2e-3),
        f"Casimir gap ratio moved: {ht}",
    )

    qi = result["conditional_ford_roman_qi_w3_at_1e8m"]
    require(qi["static_throat_observer"]["violates_conditional_qi"], "static QI violation expected at 1e8 m")
    require(
        qi["radial_freefall_throat_observer"]["violates_conditional_qi"],
        "boosted QI violation expected at 1e8 m",
    )
    require(
        math.isclose(qi["static_throat_observer"]["abs_rho_over_abs_qi_bound"], 5.695e76, rel_tol=5e-3),
        f"static QI ratio moved: {qi}",
    )
    require(
        math.isclose(qi["radial_freefall_throat_observer"]["abs_rho_over_abs_qi_bound"], 7.408e76, rel_tol=5e-3),
        f"boosted QI ratio moved: {qi}",
    )
    require(
        math.isclose(
            qi["radial_freefall_throat_observer"]["boosted_over_static_qi_ratio"],
            333.0 / 256.0,
            rel_tol=1e-12,
        ),
        f"boosted/static QI ratio moved: {qi}",
    )

    vis = result["visser_realizability_and_anec_w3_at_1e8m"]
    require(math.isclose(vis["equivalent_casimir_plate_separation_m"], 4.0535e-14, rel_tol=2e-3), f"a_eq moved: {vis}")
    require(math.isclose(vis["throat_radial_tension_J_m3"], 4.815e26, rel_tol=2e-3), f"tau(r0) moved: {vis}")
    require(math.isclose(vis["throat_tension_over_atomic_limit"], 3.01e15, rel_tol=5e-3), f"tension ratio moved: {vis}")
    require(
        math.isclose(
            vis["visser_1d_anec_coeff_over_c4_div_2piGr0"],
            4.0 * math.pi / (9.0 * math.sqrt(3.0)),
            rel_tol=1e-13,
        ),
        f"Visser 1D ANEC coeff moved: {vis}",
    )
    require(vis["visser_1d_anec_si_quadrature_rel_err"] < 1e-12, f"Visser 1D ANEC quadrature err: {vis}")


def run_self_test() -> None:
    """Run paired baseline and mutant controls."""
    result = build_result()
    validate(result)

    # Mutant 1: quintessence (omega = -1/2) must fail flare-out and traversability.
    mut_q = classify_eos_exact(Fraction(-1, 2))
    require(not mut_q["flare_out_satisfied"] and not mut_q["traversable"], f"mutant quintessence passed: {mut_q}")

    # Mutant 2: cosmological constant (omega = -1) must fail strict flare-out.
    mut_cc = classify_eos_exact(Fraction(-1, 1))
    require(not mut_cc["flare_out_satisfied"] and not mut_cc["traversable"], f"mutant cc passed: {mut_cc}")

    # Mutant 3: throat smaller than lateral free-fall tidal bound (r0 = 5.5e7 m) must exceed 1 g laterally.
    mut_ht = human_traversability_w3(5.5e7, 2.0, G_EARTH)
    require(mut_ht["lateral_tidal_at_throat_g"] > 3.0, f"mutant small throat did not exceed 1g: {mut_ht}")

    # Mutant 4: Planck-scale throat (r0 = Garattini r0) satisfies conditional static QI at f = 0.01.
    r0_planck = garattini_planck_limit()["r0_omega3_m"]
    mut_qi = conditional_ford_roman_qi_w3(r0_planck, 0.01)
    require(
        not mut_qi["static_throat_observer"]["violates_conditional_qi"],
        f"Garattini Planck throat unexpectedly violated static QI at f=0.01: {mut_qi}",
    )

    # Mutant 5: exp_2phi must reject non-positive base (e.g. omega = -1/2 at r = r0 -> base = -1).
    try:
        exp_2phi(1.0e8, 1.0e8, -0.5)
    except RuntimeError:
        pass
    else:
        raise RuntimeError("exp_2phi accepted non-positive base")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    group.add_argument("--self-test", action="store_true", help="run paired baseline and mutant controls")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        print("cataldo_wormhole_bounds self-test: PASS")
        return 0

    result = build_result()
    validate(result)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"

    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check is not None:
        existing = args.check.read_text(encoding="utf-8")
        require(existing == text, f"byte mismatch against {args.check}")
        print(f"cataldo_wormhole_bounds check: PASS ({args.check})")
        return 0

    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
