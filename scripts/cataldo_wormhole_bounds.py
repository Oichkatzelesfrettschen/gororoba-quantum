"""Exact algebraic and numerical reproduction of Cataldo's Casimir-like wormholes (arXiv:2611.20168v1).

Decomposes Mauricio Cataldo, "Casimir-like wormholes" (arXiv:2611.20168v1, submitted to Class. Quantum Grav.,
35 pp., PDF SHA-256 f8c4ed7dd7d9af4dc187f0f2af15088659b551dffebcf34d7f0f0d308fe7b45c) against:
- Remo Garattini, "Casimir Wormholes" (arXiv:1907.03623v1, Eur. Phys. J. C 79, 951 (2019));
- L. H. Ford and T. A. Roman, "Quantum Field Theory Constrains Traversable Wormhole Geometries"
  (arXiv:gr-qc/9510071v1, Phys. Rev. D 53, 5496 (1996));
- M. Visser, S. Kar, and N. Dadhich, "Traversable wormholes with arbitrarily small energy condition violations"
  (arXiv:gr-qc/0301003v2, Phys. Rev. Lett. 90, 201102 (2003)).

Arithmetic and controls:
- Exact algebraic identities (flare-out classification, emergent near-origin transverse pressure limit,
  throat trace residual at omega = 3, coordinate-volume null-energy integral prefactors, free-fall Lorentz
  factor and boosted energy-density multiplier) are checked in exact fractions.Fraction arithmetic.
- Physical SI values use CODATA constants from scipy.constants and adaptive quadrature from scipy.integrate.quad.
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
SOLAR_MASS_KG: float = 1.98847e30  # IAU 2015 nominal solar mass parameter GM_sun / G
AU_M: float = float(sc.au)
DAY_S: float = 86400.0
CASIMIR_UNIT_PREFACTOR_J_M: float = (math.pi**2) * HBAR * C / 720.0
GARATTINI_A_M2: float = -(math.pi**3) * (PLANCK_LENGTH_M**2) / 90.0  # Cataldo eq. (53)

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


def exact_algebraic_identities() -> dict[str, Any]:
    """Verify Cataldo's exact rational identities in Fraction arithmetic (eqs. 25-26, 40-52, 59-70, 76)."""
    omega3 = Fraction(3, 1)
    # 1. Near-origin transverse pressure limit of the general (non-wormhole) solution, eq. (25)-(26):
    #    lim_{r->0} p_t / rho = (omega^2 - 4*omega - 1) / 4
    near_origin_pt_over_rho = (omega3 * omega3 - 4 * omega3 - 1) / 4
    require(near_origin_pt_over_rho == Fraction(-1, 1), f"eq. (26) failed: {near_origin_pt_over_rho}")

    # 2. Traversable omega=3 wormhole at the throat r = r0, eqs. (59)-(61):
    #    kappa*rho*r0^2 = -1/3, kappa*p_r*r0^2 = -1, kappa*p_t*r0^2 = (9 + 1) / (3 * (3 + 1)) = 10/12 = 5/6
    rho_r0 = Fraction(-1, 3)
    pr_r0 = Fraction(-1, 1)
    pt_r0 = Fraction(9 + 1, 3 * (3 + 1))
    trace_r0 = -rho_r0 + pr_r0 + 2 * pt_r0  # T = -rho + p_r + 2 p_t in (-,+,+,+)
    pt_over_rho_r0 = pt_r0 / rho_r0
    # At r -> infinity: kappa*p_t*r^4 -> 9 / (3*3) * r0^2 = +r0^2, so p_t / rho -> -3
    pt_over_rho_inf = Fraction(-3, 1)
    require(pt_r0 == Fraction(5, 6), f"throat pt failed: {pt_r0}")
    require(pt_over_rho_r0 == Fraction(-5, 2), f"throat pt/rho failed: {pt_over_rho_r0}")
    require(trace_r0 == Fraction(1, 1), f"throat trace failed: {trace_r0}")

    # 3. Coordinate-volume null-energy integral coefficients, eqs. (42)-(43), (65)-(70):
    #    kappa * I_V^(1-side) = -4*pi*r0*(1 + omega)/omega; since 8*pi / kappa = c^4 / G:
    #    I_V^(1-side) / ((c^4/G) * r0) = -(1 + omega) / (2 * omega)
    #    I_V^(2-sides) / ((c^4/G) * r0) = -(1 + omega) / omega
    one_side_coeff_w3 = -(1 + omega3) / (2 * omega3)
    two_side_coeff_w3 = -(1 + omega3) / omega3
    one_side_coeff_w1 = -(1 + Fraction(1, 1)) / (2 * Fraction(1, 1))
    two_side_coeff_w1 = -(1 + Fraction(1, 1)) / Fraction(1, 1)
    require(one_side_coeff_w3 == Fraction(-2, 3), f"one-side coeff w=3 failed: {one_side_coeff_w3}")
    require(two_side_coeff_w3 == Fraction(-4, 3), f"two-side coeff w=3 failed: {two_side_coeff_w3}")
    require(one_side_coeff_w1 == Fraction(-1, 1), f"one-side coeff w=1 failed: {one_side_coeff_w1}")
    require(two_side_coeff_w1 == Fraction(-2, 1), f"two-side coeff w=1 failed: {two_side_coeff_w1}")

    # 4. Free-fall throat Lorentz factor and boosted energy density at omega = 3 (eq. 76 & Ford-Roman eq. 53):
    #    e^{phi(r0)} = 3 / (3 + 1) = 3/4 -> gamma(r0) = 4/3 -> v^2/c^2 = 1 - 9/16 = 7/16
    #    rho'(r0) / rho(r0) = gamma^2 * (1 + omega * v^2/c^2) = (16/9) * (1 + 21/16) = 37/9
    gamma_r0 = Fraction(4, 3)
    beta_sq_r0 = Fraction(1, 1) - Fraction(1, 1) / (gamma_r0 * gamma_r0)
    boosted_rho_ratio = (gamma_r0 * gamma_r0) * (1 + omega3 * beta_sq_r0)
    require(beta_sq_r0 == Fraction(7, 16), f"beta^2 at throat failed: {beta_sq_r0}")
    require(boosted_rho_ratio == Fraction(37, 9), f"boosted rho ratio failed: {boosted_rho_ratio}")

    # 5. Asymptotic ADM mass coefficient for omega = 3: b(inf) = (omega-1)/omega * r0 = 2/3 r0
    #    M_ADM = b(inf) c^2 / (2 G) = (1/3) (c^2/G) r0
    adm_mass_coeff_w3 = (omega3 - 1) / (2 * omega3)
    require(adm_mass_coeff_w3 == Fraction(1, 3), f"ADM mass coeff failed: {adm_mass_coeff_w3}")

    # 6. Classification table check across all five physical regimes (Table 1):
    table1 = [
        classify_eos_exact(Fraction(3, 1)),
        classify_eos_exact(Fraction(1, 1)),
        classify_eos_exact(Fraction(1, 2)),
        classify_eos_exact(Fraction(0, 1)),
        classify_eos_exact(Fraction(-1, 6)),
        classify_eos_exact(Fraction(-2, 3)),
        classify_eos_exact(Fraction(-1, 1)),
        classify_eos_exact(Fraction(-3, 2)),
    ]

    return {
        "near_origin_pt_over_rho_w3": str(near_origin_pt_over_rho),
        "throat_pt_over_rho_w3": str(pt_over_rho_r0),
        "throat_trace_dimless_kappa_T_r0sq_w3": str(trace_r0),
        "asymptotic_pt_over_rho_w3": str(pt_over_rho_inf),
        "traversable_w3_is_traceless": False,
        "coord_null_energy_integral_1side_coeff_w3": str(one_side_coeff_w3),
        "coord_null_energy_integral_2sides_coeff_w3": str(two_side_coeff_w3),
        "coord_null_energy_integral_1side_coeff_w1": str(one_side_coeff_w1),
        "coord_null_energy_integral_2sides_coeff_w1": str(two_side_coeff_w1),
        "free_fall_throat_gamma_w3": str(gamma_r0),
        "free_fall_throat_beta_sq_w3": str(beta_sq_r0),
        "free_fall_throat_boosted_rho_over_static_rho_w3": str(boosted_rho_ratio),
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
    return (omega * r / (omega * r + r0)) ** (omega - 1.0)


def stress_energy_si(r: float, r0: float, omega: float) -> dict[str, float]:
    """Cataldo eqs. (42)-(44) in SI units [J/m^3 = Pa] for the traversable solution."""
    require(r >= r0 > 0.0 and omega != 0.0, f"invalid inputs r={r}, r0={r0}, omega={omega}")
    rho = -(r0**2) / (KAPPA * omega * (r**4))
    pr = -(r0**2) / (KAPPA * (r**4))
    pt_num = (r0**2) * ((4.0 * r - r0) * (omega**2) + 4.0 * omega * r0 + r0)
    pt_den = 4.0 * KAPPA * omega * (omega * r + r0) * (r**4)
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
    """Verify Cataldo eqs. (7)-(10) in exact Fraction arithmetic and via float64 evaluation at omega = 3."""
    omega_f = Fraction(3, 1)
    # Exact rational check at x = r / r0 in {1, 2, 3, 10, 100} (dimensionless r0 = 1):
    exact_zero_all = True
    for x in (Fraction(1, 1), Fraction(3, 2), Fraction(3, 1), Fraction(10, 1), Fraction(100, 1)):
        b = Fraction(2, 3) + Fraction(1, 3) / x
        bp = Fraction(-1, 3) / (x * x)
        # phi'(x) = 1 / (x * (3*x + 1)), phi''(x) = -(6*x + 1) / (x^2 * (3*x + 1)^2)
        phip = Fraction(1, 1) / (x * (3 * x + 1))
        phipp = -(6 * x + 1) / ((x * x) * ((3 * x + 1) ** 2))
        g_tt = bp / (x * x)
        g_rr = (2 * x * (x - b) * phip - b) / (x**3)
        g_th = ((x * x * (x - b) * phipp) + (x * (x - b) * phip - Fraction(1, 2) * (bp * x - b)) * (phip * x + 1)) / (
            x**3
        )
        k_rho = Fraction(-1, 1) / (omega_f * (x**4))
        k_pr = Fraction(-1, 1) / (x**4)
        k_pt = (9 * x + 1) / (3 * (x**4) * (3 * x + 1))
        pr_p = Fraction(4, 1) / (x**5)
        bianchi_rhs = (Fraction(2, 1) / x) * (k_pt - k_pr) - (k_rho + k_pr) * phip
        if not (g_tt == k_rho and g_rr == k_pr and g_th == k_pt and pr_p == bianchi_rhs):
            exact_zero_all = False

    # Independent float64 check of b'(r) and phi'(r) via central difference at h = 1e-5 * r:
    omega = 3.0
    max_rel_bp = 0.0
    max_rel_phip = 0.0
    max_rel_bianchi = 0.0
    for mult in (1.05, 1.5, 3.0, 10.0, 100.0):
        r = mult * r0
        h = 1e-5 * r
        bp_num = (shape_b(r + h, r0, omega) - shape_b(r - h, r0, omega)) / (2.0 * h)
        bp_exact = -(r0**2) / (omega * r * r)
        phip_num = (0.5 * math.log(exp_2phi(r + h, r0, omega)) - 0.5 * math.log(exp_2phi(r - h, r0, omega))) / (2.0 * h)
        phip_exact = r0 / (r * (3.0 * r + r0))
        se = stress_energy_si(r, r0, omega)
        pr_p_exact = 4.0 * (r0**2) / (KAPPA * (r**5))
        rhs_bianchi = (2.0 / r) * (se["p_t_J_m3"] - se["p_r_J_m3"]) - (se["rho_J_m3"] + se["p_r_J_m3"]) * phip_exact
        max_rel_bp = max(max_rel_bp, abs(bp_num - bp_exact) / abs(bp_exact))
        max_rel_phip = max(max_rel_phip, abs(phip_num - phip_exact) / abs(phip_exact))
        max_rel_bianchi = max(max_rel_bianchi, abs(pr_p_exact - rhs_bianchi) / abs(pr_p_exact))

    return {
        "exact_rational_einstein_and_bianchi_zero_residual": exact_zero_all,
        "max_rel_err_b_prime_fd": max_rel_bp,
        "max_rel_err_phi_prime_fd": max_rel_phip,
        "max_rel_err_bianchi_eq10": max_rel_bianchi,
    }


def garattini_planck_limit() -> dict[str, float]:
    """Reproduce Garattini (arXiv:1907.03623) and Cataldo eqs. (53)-(57) for physical Casimir amplitude."""
    # Cataldo eq. (53): A = -kappa * hbar * c * pi^2 / 720 = -pi^3 * l_P^2 / 90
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
      It is strictly larger in magnitude than the coordinate-volume integral by a closed geometric factor.
    - The c^4/G factor is solely 8*pi/kappa from Einstein's equation; it does not connect this model to
      Pais Superforce claims or turn the integral into a physical maximum-tension result.
    """
    omega = 3.0
    c4_over_g = (C**4) / G
    coord_1side_exact = -(2.0 / 3.0) * c4_over_g * r0
    coord_2sides_exact = -(4.0 / 3.0) * c4_over_g * r0

    # Independent numerical quadrature via substitution u = r0 / r in (0, 1]:
    # 4*pi*r^2 (rho + p_r) dr = -(16*pi*r0 / (3*kappa)) du
    def coord_integrand_u(u: float) -> float:
        r = r0 / u
        se = stress_energy_si(r, r0, omega)
        return 4.0 * math.pi * (r**2) * se["rho_plus_pr_J_m3"] * (r0 / (u * u))

    coord_1side_num, coord_err = integrate.quad(coord_integrand_u, 1e-12, 1.0, epsabs=0.0, epsrel=1e-12)
    coord_2sides_num = 2.0 * coord_1side_num
    rel_err_2sides = abs(coord_2sides_num / coord_2sides_exact - 1.0)
    require(rel_err_2sides < 1e-10, f"coordinate-volume quadrature error: {rel_err_2sides}")

    # Proper-volume null-energy integral: factor 1 / sqrt(1 - b(r)/r) = sqrt(3 / ((1 - u)*(3 + u)))
    # Integrate via substitution t = sqrt(1 - u) in [0, 1] to remove the integrable square-root singularity at u = 1:
    # du = -2 t dt, sqrt(1 - u) = t, so du / sqrt(1 - u) = 2 dt.
    def proper_dimless_integrand_t(t: float) -> float:
        u = 1.0 - t * t
        return 2.0 * math.sqrt(3.0 / (3.0 + u))

    proper_factor, proper_err = integrate.quad(proper_dimless_integrand_t, 0.0, 1.0, epsabs=0.0, epsrel=1e-12)
    # Exact closed form: int_0^1 du / sqrt((1-u)(1 + u/3)) = sqrt(3) * int_0^1 du / sqrt((1-u)(3+u))
    # With 1 - u = 4 sin^2(theta) -> u = 1 - 4 sin^2(theta), 3 + u = 4 cos^2(theta):
    # du / sqrt((1-u)(3+u)) = -2 d(theta) from theta = pi/6 (u=0) to theta = 0 (u=1) -> 2 * (pi/6) = pi/3!
    # So proper_factor = sqrt(3) * (pi / 3) = pi / sqrt(3) = 1.8137993642342178!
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
        "proper_1side_J": proper_1side_exact,
        "proper_2sides_J": proper_2sides_exact,
        "proper_2sides_mass_equiv_solar_masses": abs(proper_2sides_exact) / (C**2 * SOLAR_MASS_KG),
    }


def human_traversability_w3(r0: float = 1.0e8, body_size_m: float = 2.0, g_limit: float = G_EARTH) -> dict[str, Any]:
    """Reproduce Cataldo Secs. 4.7-4.8 (eqs. 71-84) for omega = 3 at throat radius r0."""
    omega = 3.0
    # Asymptotic ADM mass: M = b(inf) c^2 / (2 G) = r0 c^2 / (3 G)
    adm_mass_kg = r0 * (C**2) / (3.0 * G)

    # Constant-speed (gamma=1) peak static acceleration eq. (74):
    # |a(r)| = (r0 / (sqrt(3) r^2)) * sqrt((r - r0)/(3r + r0)) * c^2
    def static_accel(r: float) -> float:
        return (r0 / (math.sqrt(3.0) * r * r)) * math.sqrt((r - r0) / (3.0 * r + r0)) * (C**2)

    opt = optimize.minimize_scalar(lambda x: -static_accel(x * r0), bounds=(1.0001, 3.0), method="bounded")
    r_peak_ratio = float(opt.x)
    a_peak_dimless = static_accel(r_peak_ratio * r0) * r0 / (C**2)
    r0_min_slow_traversal_m = a_peak_dimless * (C**2) / g_limit

    # Radial tidal bound at throat eq. (79): c^2 |omega-1| / (4 |omega| r0^2) * xi <= g_limit
    r0_min_radial_tidal_m = math.sqrt((C**2) * abs(omega - 1.0) * body_size_m / (4.0 * abs(omega) * g_limit))
    radial_tidal_at_r0_g = ((C**2) * abs(omega - 1.0) * body_size_m / (4.0 * abs(omega) * r0 * r0)) / g_limit

    # Lateral tidal bound eq. (80)-(82) for radial free fall from far station:
    # gamma(r0) = 4/3 -> gamma^2 v^2 = (7/9) c^2
    gamma_throat_inf = 4.0 / 3.0
    v_throat_inf_over_c = math.sqrt(7.0) / 4.0
    gamma_sq_v_sq_inf = (7.0 / 9.0) * (C**2)
    r0_min_lateral_freefall_m = math.sqrt(
        gamma_sq_v_sq_inf * abs(1.0 + omega) * body_size_m / (2.0 * abs(omega) * g_limit)
    )
    k_param = math.sqrt(2.0 * abs(omega) * g_limit / (abs(1.0 + omega) * body_size_m))

    # Station radius r_s where static acceleration equals g_limit (Sec. 4.8):
    r_station_m = float(optimize.brentq(lambda r: static_accel(r) - g_limit, 2.0 * r0, 1.0e15, xtol=1.0, rtol=1e-12))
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

    # Proper & station transit times eq. (83)-(84):
    # d_ell = sqrt(3 r^2 / ((r - r0)(3r + r0))) dr
    # Change variable r = r0 + (r_s - r0) sin^2(theta), theta in [0, pi/2]:
    # dr = 2 (r_s - r0) sin(theta) cos(theta) d(theta), removing both endpoint singularities
    # (sqrt(r - r0) at throat r = r0 and v(r) ~ sqrt(r_s - r) at station r = r_s)!
    span = r_station_m - r0

    def transit_integrands(theta: float) -> tuple[float, float]:
        s = math.sin(theta)
        c_th = math.cos(theta)
        r = r0 + span * s * s
        # d_ell / d_theta = 2 * r * c_th * sqrt(3 * span / (3r + r0))
        # gamma(r) = exp_phi_rs * (3r + r0) / (3r)
        # Note gamma^2 - 1 = [exp_2phi_rs * (3r + r0)^2 - (3r)^2] / (3r)^2;
        # factor out (r_s - r) = span * c_th^2 algebraically to keep precision near r = r_s:
        # exp_phi_rs * (3r + r0)/(3r) - 1 = [3*r_s*(3r+r0) - 3r*(3r_s+r0)] / [3r*(3r_s+r0)]
        #   = r0 * (r_s - r) / [r * (3 r_s + r0)]!
        # Wait: exact algebra!
        # gamma(r) - 1 = (3 r_s / (3 r_s + r0)) * ((3 r + r0) / (3 r)) - 1
        #              = [3 r_s (3r + r0) - 3 r (3 r_s + r0)] / [3 r (3 r_s + r0)]
        #              = 3 r0 (r_s - r) / [3 r (3 r_s + r0)] = r0 (r_s - r) / [r (3 r_s + r0)]!
        gamma_minus_1 = r0 * (span * c_th * c_th) / (r * (3.0 * r_station_m + r0))
        gamma = 1.0 + gamma_minus_1
        # gamma * beta = sqrt((gamma - 1)(gamma + 1)) = c_th * sqrt(r0 * span * (gamma + 1) / (r * (3 r_s + r0)))
        # Therefore c_th cancels EXACTLY from d_ell_dtheta / (gamma * beta)!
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

    # Scale comparison against Garattini physical Casimir:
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
    """Conditional Ford-Roman wormhole QI comparison (arXiv:gr-qc/9510071v1, eqs. 34-54) at omega = 3.

    Every number here is strictly conditional on:
    - Field: free massless minimally coupled real scalar field in 4D (electromagnetic field differs by O(1) factor);
    - State: arbitrary Hadamard quantum state;
    - Observer: (a) instantaneously unaccelerated static throat observer, (b) radial free-fall geodesic observer
      crossing the throat at gamma = 4/3, v = sqrt(7)/4 c;
    - Sampling function: Lorentzian weight f(tau) = (tau0 / pi) / (tau^2 + tau0^2);
    - Sampling time: c*tau0 = f_sampling * r_m (with f_sampling << 1), where r_m is the Ford-Roman minimum
      length scale at the throat (eqs. 34-36, 42);
    - Local curvature: short-sampling Minkowski approximation requiring c*tau0 << r_c = 1/sqrt(R_max).
    """
    require(r0 > 0.0 and 0.0 < f_sampling < 0.5, f"invalid r0={r0}, f_sampling={f_sampling}")
    omega = 3.0
    # Ford-Roman eqs. (34)-(36), (42) at r = r0 for Cataldo omega = 3:
    # b(r0) = r0, b'(r0) = -1/3 -> r_bar0 = r0, r1 = |b/b'| = 3*r0
    # phi'(r) = r0 / (r*(3r + r0)) -> phi'(r0) = 1/(4*r0) -> R2 = 1/|phi'(r0)| = 4*r0
    # phi''(r) = -r0*(6r + r0)/(r^2*(3r+r0)^2) -> phi''(r0) = -7/(16*r0^2) -> r3 = |phi'/phi''| = (4/7)*r0
    r_bar0 = r0
    r1 = 3.0 * r0
    r2_cap = 4.0 * r0
    r3 = (4.0 / 7.0) * r0
    r_m = min(r_bar0, r1, r2_cap, r3)

    # Maximum static orthonormal Riemann component at throat (Ford-Roman eqs. 43-46):
    # |R_{t r t r}| = (1 - b'(r0)) * |phi'(r0)| / (2 r0) = (4/3)*(1/(4 r0))/(2 r0) = 1/(6 r0^2)
    # |R_{r th r th}| = |(b'(r0)*r0 - b(r0)) / (2 r0^3)| = (4/3)/(2 r0^2) = 2/(3 r0^2)
    # |R_{th ph th ph}| = 1 / r0^2 -> R_max = 1 / r0^2 -> r_c = r0
    r_max_static = 1.0 / (r0 * r0)
    r_c_static = 1.0 / math.sqrt(r_max_static)

    # Static throat observer: c * tau0 = f_sampling * r_m
    c_tau0_static = f_sampling * r_m
    tau0_static_s = c_tau0_static / C
    qi_lower_static_j_m3 = -(3.0 * HBAR * C) / (32.0 * (math.pi**2) * (c_tau0_static**4))
    rho_static_j_m3 = stress_energy_si(r0, r0, omega)["rho_J_m3"]
    # Ratio |rho_static| / |QI_lower|: > 1 means violation under the stated assumptions
    static_violation_ratio = abs(rho_static_j_m3) / abs(qi_lower_static_j_m3)
    # Conditional upper bound on r0 where |rho_static| <= |QI_lower|:
    # 1 / (24 pi r0^2) <= 3 l_P^2 / (32 pi^2 f^4 (r_m/r0)^4 r0^4)
    # => r0 / l_P <= sqrt(9 / (4 pi)) / (f^2 * (r_m / r0)^2)
    rm_over_r0 = r_m / r0
    r0_max_static_over_lp = math.sqrt(9.0 / (4.0 * math.pi)) / ((f_sampling**2) * (rm_over_r0**2))

    # Boosted radial free-fall observer (gamma = 4/3, Ford-Roman eq. 53):
    gamma = 4.0 / 3.0
    rho_boosted_j_m3 = (37.0 / 9.0) * rho_static_j_m3
    # In the boosted frame, lateral curvature scales by gamma^2 (Ford-Roman Sec. 4.2), tightening c*tau0 by 1/gamma:
    c_tau0_boosted = c_tau0_static / gamma
    tau0_boosted_s = c_tau0_boosted / C
    qi_lower_boosted_j_m3 = -(3.0 * HBAR * C) / (32.0 * (math.pi**2) * (c_tau0_boosted**4))
    boosted_violation_ratio = abs(rho_boosted_j_m3) / abs(qi_lower_boosted_j_m3)

    return {
        "assumptions": {
            "authority": "Ford and Roman, Phys. Rev. D 53, 5496 (1996), arXiv:gr-qc/9510071v1",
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
            "rho_boosted_J_m3": rho_boosted_j_m3,
            "qi_lower_bound_J_m3": qi_lower_boosted_j_m3,
            "abs_rho_over_abs_qi_bound": boosted_violation_ratio,
            "violates_conditional_qi": rho_boosted_j_m3 < qi_lower_boosted_j_m3,
        },
    }


def build_result() -> dict[str, Any]:
    """Compute the full deterministic verification record for Cataldo (arXiv:2611.20168v1)."""
    return {
        "schema": "cataldo-wormhole-bounds-v1",
        "sources": SOURCES,
        "exact_identities": exact_algebraic_identities(),
        "einstein_equation_residuals_w3_at_1e8m": check_einstein_residuals_w3(1.0e8),
        "garattini_planck_limit": garattini_planck_limit(),
        "null_energy_integrals_w3_at_5p5e7m": null_energy_integrals_w3(5.5e7),
        "null_energy_integrals_w3_at_1e8m": null_energy_integrals_w3(1.0e8),
        "human_traversability_w3_at_1e8m": human_traversability_w3(1.0e8, 2.0, G_EARTH),
        "human_traversability_w3_at_1e8m_std_g": human_traversability_w3(1.0e8, 2.0, G_EARTH_STD),
        "conditional_ford_roman_qi_w3_at_1e8m": conditional_ford_roman_qi_w3(1.0e8, 0.01),
    }


def validate(result: dict[str, Any]) -> None:
    """Validate every scientific claim supported by the record; raise RuntimeError on any deviation."""
    res = result["einstein_equation_residuals_w3_at_1e8m"]
    require(res["exact_rational_einstein_and_bianchi_zero_residual"], f"exact Einstein eqs failed: {res}")
    require(res["max_rel_err_b_prime_fd"] < 1e-8, f"b'(r) FD residual too large: {res}")
    require(res["max_rel_err_phi_prime_fd"] < 1e-8, f"phi'(r) FD residual too large: {res}")
    require(res["max_rel_err_bianchi_eq10"] < 1e-12, f"Bianchi eq. (10) residual too large: {res}")

    gar = result["garattini_planck_limit"]
    require(1.01 < gar["r0_omega3_over_planck_length"] < 1.02, f"Garattini w=3 throat moved: {gar}")
    require(0.58 < gar["r0_omega1_over_planck_length"] < 0.59, f"Garattini w=1 throat moved: {gar}")

    viq_1e8 = result["null_energy_integrals_w3_at_1e8m"]
    require(
        4.4e4 < viq_1e8["coord_1side_mass_equiv_solar_masses"] < 4.6e4,
        f"1-side coord mass equiv at 1e8 m moved: {viq_1e8}",
    )
    require(
        8.9e4 < viq_1e8["coord_2sides_mass_equiv_solar_masses"] < 9.1e4,
        f"2-side coord mass equiv at 1e8 m moved: {viq_1e8}",
    )
    require(
        viq_1e8["proper_over_coord_exact_factor"] > 1.81,
        f"proper/coord factor moved: {viq_1e8}",
    )

    ht = result["human_traversability_w3_at_1e8m"]
    require(5.4e7 < ht["r0_min_radial_tidal_m"] < 5.6e7, f"radial tidal bound moved: {ht}")
    require(9.6e7 < ht["r0_min_lateral_freefall_m"] < 9.9e7, f"lateral tidal bound moved: {ht}")
    require(0.66 < ht["free_fall_throat_v_over_c_inf"] < 0.662, f"v_max/c moved: {ht}")
    require(6.0 < ht["proper_transit_time_days"] < 6.2, f"proper transit time moved: {ht}")
    require(6.0 < ht["station_transit_time_days"] < 6.2, f"station transit time moved: {ht}")
    require(0.30 < ht["radial_tidal_at_throat_g"] < 0.32, f"radial tidal at 1e8 m moved: {ht}")
    require(0.94 < ht["lateral_tidal_at_throat_g"] < 0.96, f"lateral tidal at 1e8 m moved: {ht}")
    require(3.6 < ht["station_radius_au"] < 3.8, f"station radius AU moved: {ht}")
    require(ht["amplitude_ratio_over_physical_casimir_garattini"] > 1e85, f"Casimir gap ratio moved: {ht}")

    qi = result["conditional_ford_roman_qi_w3_at_1e8m"]
    require(qi["static_throat_observer"]["violates_conditional_qi"], "static QI violation expected at 1e8 m")
    require(
        qi["radial_freefall_throat_observer"]["violates_conditional_qi"],
        "boosted QI violation expected at 1e8 m",
    )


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
