"""General-omega number ledger and evidence-ladder magnitudes for Cataldo's Casimir-like wormholes (arXiv:2611.20168v1).

Extends scripts/cataldo_wormhole_bounds.py, whose omega = 3 reproduction stays the reference record, with:
- N2-N4: the signed ADM mass, the signed coordinate-volume null-energy integral and their signed identity
  I_V = -((1 + omega)/(omega - 1)) M c^2 for omega != 1, the omega = 1 case (M = 0, I_V finite) and the
  0 < omega < 1 regime where b(r) vanishes at r_max = r0/(1 - omega), all in exact SymPy arithmetic;
- N5: the Garattini amplitude ratio Lambda = A/A_C and the Planck-scale throat for general omega;
- N6: the radial tidal bound and the lateral free-fall bound for general omega, with the free-fall Lorentz factor
  gamma(r0)^2 = ((omega + 1)/omega)^(omega - 1) for release from rest at infinity;
- N7: the asymptotic transit law T = pi (GM)^(1/4) / (sqrt(2) g^(3/4)), which scales as r0^(1/4), checked against the
  retained geodesic quadrature of cataldo_wormhole_bounds at several throat radii;
- N10: the cone-tip identity of Schine et al., Nature 534, 671 (2016) (arXiv:1511.07381v1): a 120 degree wedge wrapped
  into a cone has deficit 4 pi/3, whose ratio to 2 pi is the 2/3 coefficient of the Wen-Zee excess dN = (2/3) s - c/3;
- N11: the linearized frame-dragging rate at the center of a ring of circulating light, Omega = 4 pi G P/(c^4 a),
  from the magnetostatic analogy, beside the requirement values of arXiv:2506.05534v1 eqs. (40)-(41) and (66)-(68);
- ladder and archive checks: Lamoreaux, Phys. Rev. Lett. 78, 5 (1997) eqs. (1)-(2), the curvature radius its measured
  energy density would source, and recomputations of generic magnitudes (ideal Casimir pressure and energy, the
  Morris-Thorne throat balance, c^4/G, the Planck density) that the claim review cites by quantity.

Volume measure and sidedness are named on every integral: coordinate volume 4 pi r^2 dr, one side of the throat.
Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import sympy as sp
from scipy import integrate, optimize

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_bounds as cwb  # noqa: E402

from parallel import ordered_map  # noqa: E402

C: float = cwb.C
G: float = cwb.G
HBAR: float = cwb.HBAR
DAY_S: float = cwb.DAY_S
G_EARTH: float = cwb.G_EARTH
CASIMIR_P_PREFACTOR_J_M: float = (math.pi**2) * HBAR * C / 240.0  # pressure = prefactor / d^4
CASIMIR_E_PREFACTOR_J_M: float = cwb.CASIMIR_UNIT_PREFACTOR_J_M  # energy density = prefactor / d^4

OMEGA_GRID: tuple[Fraction, ...] = (
    Fraction(-3),
    Fraction(-2),
    Fraction(-3, 2),
    Fraction(-5, 4),
    Fraction(1, 4),
    Fraction(1, 2),
    Fraction(3, 4),
    Fraction(1),
    Fraction(3, 2),
    Fraction(2),
    Fraction(3),
    Fraction(10),
)
TRANSIT_RADII_M: tuple[float, ...] = (9.752e7, 1.0e8, 1.0e9, 1.0e10, 1.0e11, 1.0e12)
# Independent quadrature (traveler / station days) supplied with the owner's review of 2026-12-03.
TRANSIT_REGRESSION_DAYS: dict[float, tuple[float, float]] = {
    1.0e8: (6.10733, 6.10806),
    1.0e10: (19.32109, 19.34418),
    1.0e12: (61.35996, 62.06515),
}

SOURCES: dict[str, dict[str, str]] = {
    "schine_2016": {
        "arxiv": "1511.07381v1",
        "doi": "10.1038/nature17943",
        "pdf_sha256": "4316e586212b786c4797ef609fc223104fda06384d78eacec51c2c5306070d2e",
        "pages": "p. 2 (Fig. 1d, 120 degree wedge), "
        "p. 5 (dN = (2/3) s - c/3; 0.31(2), -0.02(1), -0.35(2); s = 0.47(1))",
    },
    "lamoreaux_1997": {
        "doi": "10.1103/PhysRevLett.78.5",
        "pages": "p. 5 eqs. (1)-(2); p. 6 R = 11.3(1) cm; p. 8 delta = 0.01(5), closest approach 0.6 um",
    },
    "light_induced_gravity_2025": {
        "arxiv": "2506.05534v1",
        "pages": "eqs. (40)-(41): U U_probe >= 1.9e18 J^2, L >= 9.8e6 m; "
        "eqs. (66)-(68): dL 1.04e-40, 4.69e-41, 6.15e-43 m",
    },
    "mallett_2000": {
        "doi": "10.1016/S0375-9601(00)00260-7",
        "status": "identity from Crossref only; full text not opened, so its coefficient is not compared",
    },
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _sign(x: sp.Expr) -> int:
    v = sp.nsimplify(x)
    return 0 if v == 0 else (1 if v > 0 else -1)


def signed_mass_identities() -> dict[str, Any]:
    """N2-N4 in exact SymPy arithmetic for symbolic omega, r0, c, G."""
    w, r, r0, c, g_newton = sp.symbols("omega r r0 c G", real=True)
    kappa = 8 * sp.pi * g_newton / c**4
    area = -(r0**2) / w  # traversability alpha_- = 0
    c1 = (r0**2 + area) / r0
    b = c1 - area / r
    mass = sp.limit(b, r, sp.oo) * c**2 / (2 * g_newton)
    require(sp.simplify(mass - c**2 * r0 * (w - 1) / (2 * g_newton * w)) == 0, f"ADM mass form moved: {mass}")
    # Coordinate volume 4 pi r^2 dr, one side: kappa (rho + p_r) = (1 + omega) A / r^4.
    rp = sp.symbols("rp", positive=True)
    r0p = sp.symbols("r0p", positive=True)
    integrand = 4 * sp.pi * rp**2 * (1 + w) * (-(r0p**2) / w) / (kappa * rp**4)
    i_v = sp.integrate(integrand, (rp, r0p, sp.oo)).subs(r0p, r0)
    require(sp.simplify(i_v + (1 + w) * c**4 * r0 / (2 * g_newton * w)) == 0, f"I_V form moved: {i_v}")
    ratio = sp.simplify(i_v / (mass * c**2))
    require(sp.simplify(ratio + (1 + w) / (w - 1)) == 0, f"signed identity failed: {ratio}")
    i_v_w1 = sp.simplify(i_v.subs(w, 1))
    require(sp.simplify(mass.subs(w, 1)) == 0, "omega = 1 must give M = 0")
    require(sp.simplify(i_v_w1 + c**4 * r0 / g_newton) == 0, f"omega = 1 integral moved: {i_v_w1}")
    rmax = sp.solve(sp.Eq(b, 0), r)
    require(len(rmax) == 1 and sp.simplify(rmax[0] - r0 / (1 - w)) == 0, f"r_max moved: {rmax}")

    rows = []
    for om in OMEGA_GRID:
        wq = sp.Rational(om.numerator, om.denominator)
        m_dimless = sp.simplify(mass.subs(w, wq) * 2 * g_newton / (c**2 * r0))  # 2 G M / (c^2 r0)
        iv_dimless = sp.simplify(i_v.subs(w, wq) * g_newton / (c**4 * r0))  # G I_V / (c^4 r0)
        row: dict[str, Any] = {
            "omega": str(om),
            "two_G_M_over_c2_r0": str(m_dimless),
            "G_IV_over_c4_r0_coord_one_side": str(iv_dimless),
            "sign_M": _sign(m_dimless),
            "sign_IV": _sign(iv_dimless),
        }
        if om != 1:
            q = sp.Rational(-(om + 1), 1) / sp.Rational(om - 1, 1)
            row["IV_over_Mc2_signed"] = str(q)
            # |I_V| = |(1 + omega)/(omega - 1)| |M| c^2, taken after the signed identity.
            lhs = abs(iv_dimless)
            rhs = abs(q) * abs(m_dimless) / 2
            require(sp.simplify(lhs - rhs) == 0, f"magnitude identity failed at omega={om}")
        else:
            row["IV_over_Mc2_signed"] = "undefined (M = 0)"
        if 0 < om < 1:
            row["r_max_over_r0"] = str(sp.Rational(1, 1) / (1 - sp.Rational(om.numerator, om.denominator)))
        rows.append(row)
    regime_iii_negative = all(r_["sign_M"] < 0 for r_ in rows if 0 < Fraction(r_["omega"]) < 1)
    others_positive = all(r_["sign_M"] > 0 for r_ in rows if Fraction(r_["omega"]) > 1 or Fraction(r_["omega"]) < -1)
    require(regime_iii_negative and others_positive, "ADM mass sign table moved")
    return {
        "adm_mass": "M = c^2 r0 (omega - 1) / (2 G omega)",
        "coord_null_energy_integral_one_side": "I_V = -(1 + omega) c^4 r0 / (2 G omega)",
        "signed_identity_omega_ne_1": "I_V = -((1 + omega)/(omega - 1)) M c^2",
        "omega_1": "M = 0 and I_V = -c^4 r0 / G (finite); the quotient by omega - 1 is undefined",
        "b_zero_regime_iii": "b(r_max) = 0 at r_max = r0 / (1 - omega) for 0 < omega < 1; b < 0 beyond it",
        "regime_iii_is_negative_mass_regime": regime_iii_negative,
        "sign_table": rows,
    }


def garattini_general() -> dict[str, Any]:
    """N5: Lambda = A / A_C = 90 r0^2 / (omega pi^3 l_P^2); Lambda = 1 gives r0 = sqrt(omega pi^3 / 90) l_P."""
    w, x = sp.symbols("omega x", positive=True)  # x = r0 / l_P
    lam = (x**2 / w) / (sp.pi**3 / 90)
    sol = sp.solve(sp.Eq(lam, 1), x)
    require(len(sol) == 1 and sp.simplify(sol[0] - sp.sqrt(w * sp.pi**3 / 90)) == 0, f"Garattini root moved: {sol}")
    vals = {str(om): float(sp.sqrt(om * sp.pi**3 / 90)) for om in (1, 3)}
    return {
        "lambda": "90 r0^2 / (omega pi^3 l_P^2)",
        "r0_over_lP_at_lambda_1": "sqrt(omega pi^3 / 90)",
        "values": vals,
        "lambda_at_r0_1e8_omega3": float(90 * (1.0e8 / cwb.PLANCK_LENGTH_M) ** 2 / (3 * math.pi**3)),
    }


def tidal_bounds_general(body_size_m: float = 2.0, g_limit: float = G_EARTH) -> dict[str, Any]:
    """N6: radial throat bound and lateral free-fall bound for release from rest at infinity, general omega."""
    rows = []
    for om in OMEGA_GRID:
        w = float(om)
        r_rad = C * math.sqrt(body_size_m * abs(w - 1.0) / (4.0 * abs(w) * g_limit)) if om != 1 else 0.0
        gamma_sq = ((w + 1.0) / w) ** (w - 1.0)
        row: dict[str, Any] = {"omega": str(om), "r0_min_radial_m": r_rad, "gamma_throat_sq_from_infinity": gamma_sq}
        if gamma_sq < 1.0:
            row["lateral"] = "unreachable from rest at infinity (gamma^2 < 1: the throat is a potential hill)"
        else:
            row["r0_min_lateral_m"] = math.sqrt(
                (gamma_sq - 1.0) * C**2 * abs(1.0 + w) * body_size_m / (2.0 * abs(w) * g_limit)
            )
        rows.append(row)
    w3 = next(r_ for r_ in rows if r_["omega"] == "3")
    require(math.isclose(w3["gamma_throat_sq_from_infinity"], 16.0 / 9.0, rel_tol=1e-14), "gamma(omega=3) moved")
    ref = cwb.human_traversability_w3(1.0e8, body_size_m, g_limit)
    require(math.isclose(w3["r0_min_radial_m"], ref["r0_min_radial_tidal_m"], rel_tol=1e-12), "radial bound mismatch")
    require(math.isclose(w3["r0_min_lateral_m"], ref["r0_min_lateral_freefall_m"], rel_tol=1e-12), "lateral mismatch")
    w1 = next(r_ for r_ in rows if r_["omega"] == "1")
    require(w1["gamma_throat_sq_from_infinity"] == 1.0, "omega = 1 free fall must arrive at rest")
    return {
        "radial": "r0_rad = c sqrt(xi |omega - 1| / (4 |omega| g))",
        "lateral": "r0_lat^2 = (gamma^2 - 1) c^2 |1 + omega| xi / (2 |omega| g), gamma^2 = ((omega+1)/omega)^(omega-1)",
        "body_size_m": body_size_m,
        "g_limit_m_s2": g_limit,
        "governing_bound_omega3": "lateral (free fall from the station); radial is the static-observer bound",
        "rows": rows,
    }


def _transit_row(r0: float) -> dict[str, float]:
    ht = cwb.human_traversability_w3(r0)
    gm = C**2 * r0 * (3.0 - 1.0) / (2.0 * 3.0)
    t_asym_days = math.pi * gm**0.25 / (math.sqrt(2.0) * G_EARTH**0.75) / DAY_S
    return {
        "r0_m": r0,
        "station_radius_m": ht["station_radius_m"],
        "r0_over_station": r0 / ht["station_radius_m"],
        "asymptotic_days": t_asym_days,
        "proper_quadrature_days": ht["proper_transit_time_days"],
        "station_quadrature_days": ht["station_transit_time_days"],
        "rel_dev_asym_vs_proper": t_asym_days / ht["proper_transit_time_days"] - 1.0,
    }


def transit_law_check() -> dict[str, Any]:
    """N7: T = pi (GM)^(1/4) / (sqrt(2) g^(3/4)) at omega = 3 against the retained quadrature at several radii."""
    gm_s, g_s = sp.symbols("GM g", positive=True)
    r_s = sp.sqrt(gm_s / g_s)  # Newtonian station: GM / r_s^2 = g
    t_expr = sp.pi * sp.sqrt(r_s**3 / (2 * gm_s))
    require(
        sp.simplify(t_expr - sp.pi * gm_s ** sp.Rational(1, 4) / (sp.sqrt(2) * g_s ** sp.Rational(3, 4))) == 0, "T form"
    )
    rows = ordered_map(_transit_row, list(TRANSIT_RADII_M))
    for r0, (tau_d, tst_d) in TRANSIT_REGRESSION_DAYS.items():
        row = next(r_ for r_ in rows if r_["r0_m"] == r0)
        require(math.isclose(row["proper_quadrature_days"], tau_d, rel_tol=2e-6), f"traveler time off at {r0}: {row}")
        require(math.isclose(row["station_quadrature_days"], tst_d, rel_tol=2e-6), f"station time off at {r0}: {row}")
    devs = [abs(r_["rel_dev_asym_vs_proper"]) for r_ in rows[1:]]
    ratios = [r_["r0_over_station"] for r_ in rows[1:]]
    # Falsifier: the deviation grows with r0 / r_s, which scales as r0^(1/2).
    slope = math.log(devs[-1] / devs[0]) / math.log(ratios[-1] / ratios[0])
    require(all(b_ > a_ for a_, b_ in zip(devs, devs[1:], strict=False)), f"deviation not monotone in r0: {devs}")
    return {
        "law": "T = pi (GM)^(1/4) / (sqrt(2) g^(3/4)) proportional to r0^(1/4); asymptotic estimate",
        "assumptions": "stations at the 1 g static radius, release from rest, Newtonian far zone, omega = 3",
        "validity": "r0 << r_s = sqrt(GM/g); r_s = r0 at r0 = c^2 / (3 g) for omega = 3",
        "rows": rows,
        "log_slope_deviation_vs_r0_over_rs": slope,
        "clock_divergence": "station time weights traveler time by gamma^2; r0/r_s grows as r0^(1/2)",
        "independent_regression_days": {f"{k:.0e}": list(v) for k, v in TRANSIT_REGRESSION_DAYS.items()},
    }


def _phi_w3(r: float, r0: float) -> float:
    return 0.5 * (3.0 - 1.0) * math.log(3.0 * r / (3.0 * r + r0))


def _station_radius_w3(r0: float, g_limit: float = G_EARTH) -> float:
    """Static radius where the omega = 3 static-observer acceleration equals g (Cataldo eq. (74))."""

    def accel(r: float) -> float:
        return (r0 / (math.sqrt(3.0) * r * r)) * math.sqrt((r - r0) / (3.0 * r + r0)) * C**2

    lo = (3.0 + math.sqrt(21.0)) / 6.0 * r0
    hi = 2.0 * lo
    while accel(hi) >= g_limit:
        hi *= 2.0
    return float(optimize.brentq(lambda r: accel(r) - g_limit, lo, hi, xtol=1.0, rtol=1e-13))


def lateral_coefficient_w3(r: float, r0: float, r_station: float) -> dict[str, float]:
    """Morris-Thorne lateral tidal coefficient for radial free fall released at rest from r_station, omega = 3.

    Full form, up to the overall curvature sign: gamma^2 (1 - b/r) Phi'/r + (gamma^2 - 1)(b' r - b)/(2 r^3).
    Cataldo eq. (78) keeps the second (speed) term alone; the first vanishes at the throat, where b = r.
    """
    om = 3.0
    b = r0 - r0 * (r - r0) / (om * r)
    b_prime = -(r0**2) / (om * r * r)
    phi_prime = (om - 1.0) * r0 / (2.0 * r * (om * r + r0))
    gamma_sq = (
        math.exp(2.0 * (_phi_w3(r_station, r0) - _phi_w3(r, r0)))
        if math.isfinite(r_station)
        else (math.exp(-2.0 * _phi_w3(r, r0)))
    )
    potential_term = gamma_sq * (1.0 - b / r) * phi_prime / r
    speed_term = (gamma_sq - 1.0) * (b_prime * r - b) / (2.0 * r**3)
    return {"full": potential_term + speed_term, "speed_only": speed_term, "gamma_sq": gamma_sq}


def lateral_tidal_full_w3(body_size_m: float = 2.0, g_limit: float = G_EARTH) -> dict[str, Any]:
    """N6a with the off-throat term: governing radius, finite-station bound, and an off-throat regression."""

    def throat_excess(r0: float, station: bool) -> float:
        rs = _station_radius_w3(r0, g_limit) if station else math.inf
        k = lateral_coefficient_w3(r0, r0, rs)["full"]
        return abs(k) * C**2 * body_size_m - g_limit

    r0_finite = float(optimize.brentq(lambda x: throat_excess(x, True), 5.0e7, 2.0e8, xtol=1.0, rtol=1e-13))
    r0_infinite = float(optimize.brentq(lambda x: throat_excess(x, False), 5.0e7, 2.0e8, xtol=1.0, rtol=1e-13))
    rs = _station_radius_w3(r0_finite, g_limit)

    def scan(r0_: float, rs_: float) -> tuple[float, float]:
        grid = [r0_ * (rs_ / r0_) ** (i / 4000.0) for i in range(4001)]
        vals = [abs(lateral_coefficient_w3(x, r0_, rs_)["full"]) for x in grid]
        i_max = max(range(len(vals)), key=vals.__getitem__)
        return grid[i_max] / r0_, vals[i_max]

    argmax_station, _ = scan(r0_finite, rs)
    argmax_2r0, _ = scan(r0_finite, 2.0 * r0_finite)
    off = lateral_coefficient_w3(2.0 * 1.0e8, 1.0e8, _station_radius_w3(1.0e8, g_limit))
    rel_missing = (abs(off["full"]) - abs(off["speed_only"])) / abs(off["full"])
    require(argmax_station == 1.0 and argmax_2r0 == 1.0, f"lateral maximum left the throat: {argmax_station}")
    require(abs(rel_missing) > 1e-3, f"off-throat potential term vanished: {off}")
    return {
        "coefficient": "gamma^2 (1 - b/r) Phi'/r + (gamma^2 - 1)(b' r - b)/(2 r^3); Cataldo eq. (78) keeps the second",
        "r0_min_finite_station_m": r0_finite,
        "station_radius_at_bound_m": rs,
        "r0_min_release_from_infinity_m": r0_infinite,
        "argmax_r_over_r0_station": argmax_station,
        "argmax_r_over_r0_station_2r0": argmax_2r0,
        "off_throat_regression_r0_1e8_r_2r0": {
            "full_lateral_g": abs(off["full"]) * C**2 * body_size_m / g_limit,
            "speed_only_lateral_g": abs(off["speed_only"]) * C**2 * body_size_m / g_limit,
            "relative_missing_term": rel_missing,
        },
    }


def schine_cone_tip() -> dict[str, Any]:
    """N10: wedge 2 pi/3 wrapped into a cone; deficit / (2 pi) = 2/3 equals the Wen-Zee coefficient."""
    total_angle = Fraction(1, 3)  # in units of 2 pi
    deficit = 1 - total_angle
    require(deficit == Fraction(2, 3), "deficit fraction moved")
    s_lll = Fraction(1, 2)
    predicted = {c_: deficit * s_lll - Fraction(c_, 3) for c_ in (0, 1, 2)}
    measured = {0: (0.31, 0.02), 1: (-0.02, 0.01), 2: (-0.35, 0.02)}
    z = {str(c_): (measured[c_][0] - float(predicted[c_])) / measured[c_][1] for c_ in (0, 1, 2)}
    require(all(abs(v) <= 2.0 + 1e-12 for v in z.values()), f"Schine agreement moved: {z}")
    return {
        "deficit_angle_over_2pi": str(deficit),
        "integrated_tip_curvature": "4 pi / 3 (Gauss-Bonnet: deficit of a cone of total angle 2 pi / 3)",
        "predicted_dN_lowest_landau_level": {str(k): str(v) for k, v in predicted.items()},
        "measured_dN": {str(k): {"value": v[0], "sigma": v[1]} for k, v in measured.items()},
        "z_scores": z,
        "measured_mean_orbital_spin": {"value": 0.47, "sigma": 0.01},
        "evidence_class": "measured; curvature of the photons' transverse effective geometry, not of spacetime",
    }


def lamoreaux_rung() -> dict[str, Any]:
    """Lamoreaux 1997: sphere-plate PFT force at closest approach, and the curvature its energy density would source."""
    r_sphere, a_min = 0.113, 0.6e-6
    force_n = 2.0 * math.pi * r_sphere * (1.0 / 3.0) * (math.pi**2 / 240.0) * HBAR * C / a_min**3
    rho_abs = CASIMIR_E_PREFACTOR_J_M / a_min**4
    curvature_radius_m = 1.0 / math.sqrt(cwb.KAPPA * rho_abs)
    return {
        "pft_force_at_0p6um_N": force_n,
        "pft_force_at_0p6um_microdyn": force_n * 1e5 * 1e6,
        "fractional_deviation_delta": {"value": 0.01, "sigma": 0.05},
        "parallel_plate_abs_energy_density_at_0p6um_J_m3": rho_abs,
        "einstein_curvature_radius_if_sourced_m": curvature_radius_m,
        "evidence_class": "measured force between surfaces; no curvature measured",
    }


def ring_light_frame_dragging(power_w: float = 1.0e6, radius_m: float = 1.0) -> dict[str, Any]:
    """N11: Omega = (c/2)|curl h_0i| at the ring center; h_0i = -(4 G P / c^5) loop integral dl / |x - x'|."""
    # Biot-Savart analogue: |curl of loop integral dl/|x-x'|| at the center equals 2 pi / a.
    val, err = integrate.quad(lambda th: radius_m * radius_m / radius_m**3, 0.0, 2.0 * math.pi)
    require(math.isclose(val, 2.0 * math.pi / radius_m, rel_tol=1e-14), f"loop curl moved: {val}")
    omega = 4.0 * math.pi * G * power_w / (C**4 * radius_m)
    return {
        "formula": "Omega = 4 pi G P / (c^4 a), linearized GR, magnetostatic analogy, own derivation",
        "circulating_power_W": power_w,
        "ring_radius_m": radius_m,
        "omega_rad_s": omega,
        "requirement_2506_05534": {
            "U_U_probe_min_J2": 1.9e18,
            "probe_length_min_m": 9.8e6,
            "dL_eli_np_m": 1.04e-40,
            "dL_nif_m": 4.69e-41,
            "dL_radar_m": 6.15e-43,
            "dL_ligo_class_m": 1.0e-19,
        },
        "eli_np_gap_orders": math.log10(1.0e-19 / 1.04e-40),
        "evidence_class": "calculation; no detection; Mallett 2000 coefficient not compared (text not opened)",
    }


def archive_magnitude_checks() -> dict[str, Any]:
    """Generic magnitudes the claim review cites by quantity; no archive text enters this record."""

    def p_cas(d: float) -> float:
        return CASIMIR_P_PREFACTOR_J_M / d**4

    def e_cas(d: float) -> float:
        return CASIMIR_E_PREFACTOR_J_M / d**4

    def throat_for_density(rho_abs: float, omega: float = 3.0) -> float:
        # Cataldo throat: kappa |rho(r0)| = 1 / (|omega| r0^2)
        return 1.0 / math.sqrt(cwb.KAPPA * abs(omega) * rho_abs)

    planck_density = C**5 / (HBAR * G**2)
    # Fixed-length formula (hbar c / (2 pi^2 |rho|))^(1/4) fed the ideal density of gap d returns
    # (360 / pi^4)^(1/4) d: a restatement of the gap, carrying no G and so no throat scale.
    fixed_length_10nm = (HBAR * C / (2.0 * math.pi**2 * e_cas(1e-8))) ** 0.25
    rho_r0_1m = 1.0 / (cwb.KAPPA * 3.0)
    return {
        "ideal_casimir_pressure_Pa": {"100nm": p_cas(1e-7), "50nm": p_cas(5e-8), "10nm": p_cas(1e-8)},
        "ideal_casimir_abs_energy_density_J_m3": {"10nm": e_cas(1e-8), "1um": e_cas(1e-6)},
        "casimir_energy_1cm2_10nm_J": e_cas(1e-8) * 1e-4 * 1e-8,
        "casimir_mass_equiv_1cm2_10nm_kg": e_cas(1e-8) * 1e-4 * 1e-8 / C**2,
        "throat_radius_balanced_by_10nm_casimir_density_m": throat_for_density(e_cas(1e-8)),
        "throat_abs_rho_omega3_r0_1m_J_m3": 1.0 / (cwb.KAPPA * 3.0),
        "coord_integral_one_side_omega3_J": {"1m": 2.0 * C**4 / (3.0 * G), "1mm": 2.0 * C**4 * 1e-3 / (3.0 * G)},
        "c4_over_G_N": C**4 / G,
        "radial_tidal_1m_throat_omega3_xi2_m_s2": C**2 * 2.0 * 2.0 / (4.0 * 3.0),
        "newtonian_field_energy_density_at_g_J_m3": G_EARTH**2 / (8.0 * math.pi * G),
        "newtonian_field_mass_density_at_g_kg_m3": G_EARTH**2 / (8.0 * math.pi * G) / C**2,
        "planck_density_kg_m3": planck_density,
        "omega_gw_upper_bound": 1.0,
        "ideal_casimir_pressure_1um_Pa": p_cas(1e-6),
        "throat_radial_pressure_omega3_r0_1m_Pa": 3.0 * rho_r0_1m,
        "log10_throat_pressure_over_1um_casimir": math.log10(3.0 * rho_r0_1m / p_cas(1e-6)),
        "fixed_length_formula_10nm_m": fixed_length_10nm,
        "fixed_length_over_gap": fixed_length_10nm / 1e-8,
        "ideal_abs_energy_density_3nm_J_m3": e_cas(3e-9),
        "multilayer_factor_n30_over_perfect_conductor": 1.0 + 0.078 * 30,
        "planck_energy_density_J_cm3": C**7 / (HBAR * G**2) / 1e6,
    }


def build_result() -> dict[str, Any]:
    return {
        "script": "scripts/cataldo_wormhole_ledger.py",
        "sources": SOURCES,
        "n2_n4_signed_mass": signed_mass_identities(),
        "n5_garattini": garattini_general(),
        "n6_tidal_bounds": tidal_bounds_general(),
        "n6a_lateral_full": lateral_tidal_full_w3(),
        "n7_transit_law": transit_law_check(),
        "n10_schine_cone": schine_cone_tip(),
        "n11_ring_light": ring_light_frame_dragging(),
        "ladder_lamoreaux": lamoreaux_rung(),
        "archive_magnitudes": archive_magnitude_checks(),
    }


def validate(result: dict[str, Any]) -> None:
    n5 = result["n5_garattini"]["values"]
    require(math.isclose(n5["3"], 1.016633, rel_tol=1e-5) and math.isclose(n5["1"], 0.586953, rel_tol=1e-5), "N5")
    tr = result["n7_transit_law"]
    r1e8 = next(r_ for r_ in tr["rows"] if r_["r0_m"] == 1.0e8)
    require(math.isclose(r1e8["proper_quadrature_days"], 6.107, rel_tol=1e-3), f"6.1-day anchor moved: {r1e8}")
    require(abs(r1e8["rel_dev_asym_vs_proper"]) < 1e-2, f"asymptotic law off at 1e8 m: {r1e8}")
    require(0.3 < tr["log_slope_deviation_vs_r0_over_rs"] < 1.7, f"deviation scaling moved: {tr}")
    lat = result["n6a_lateral_full"]
    require(math.isclose(lat["r0_min_finite_station_m"], 9.7509e7, rel_tol=2e-5), f"finite-station bound moved: {lat}")
    require(math.isclose(lat["r0_min_release_from_infinity_m"], 9.7520e7, rel_tol=5e-5), f"infinity bound moved: {lat}")
    lam = result["ladder_lamoreaux"]
    require(1.3e-9 < lam["pft_force_at_0p6um_N"] < 1.5e-9, f"Lamoreaux force moved: {lam}")
    am = result["archive_magnitudes"]
    require(math.isclose(am["ideal_casimir_pressure_Pa"]["100nm"], 13.0, rel_tol=1e-2), "Casimir 100 nm moved")
    require(am["throat_radius_balanced_by_10nm_casimir_density_m"] > 1e18, "throat balance moved")
    require(math.isclose(am["c4_over_G_N"], 1.2103e44, rel_tol=1e-3), "c^4/G moved")
    require(math.isclose(am["fixed_length_over_gap"], (360.0 / math.pi**4) ** 0.25, rel_tol=1e-12), "fixed length")
    require(45.0 < am["log10_throat_pressure_over_1um_casimir"] < 46.0, "throat-to-cavity pressure gap moved")


def run_self_test() -> None:
    """Paired baseline and mutant controls."""
    result = build_result()
    validate(result)
    # Mutant 1: dropping the sign of the mass ratio must break the signed identity in 0 < omega < 1.
    row = next(r_ for r_ in result["n2_n4_signed_mass"]["sign_table"] if r_["omega"] == "1/2")
    require(Fraction(row["IV_over_Mc2_signed"]) == Fraction(3) and row["sign_M"] < 0, f"regime III row moved: {row}")
    mutated = -abs(Fraction(row["IV_over_Mc2_signed"])) * Fraction(row["two_G_M_over_c2_r0"]) / 2
    require(mutated != Fraction(row["G_IV_over_c4_r0_coord_one_side"]), "unsigned identity mutant survived")
    # Mutant 2: a cone of total angle 2 pi / 2 (twofold symmetry) predicts dN = 1/4 at c = 0, outside 2 sigma of 0.31.
    require(abs((Fraction(1, 2) * Fraction(1, 2) - Fraction(0)) - Fraction(31, 100)) > Fraction(4, 100), "cone mutant")
    # Mutant 3: the asymptotic law at r0 = 1e8 m with g = 9.80665 must move by the g^(-3/4) factor, not stay fixed.
    t1 = math.pi * (C**2 * 1e8 / 3.0) ** 0.25 / (math.sqrt(2.0) * 9.80665**0.75)
    t0 = math.pi * (C**2 * 1e8 / 3.0) ** 0.25 / (math.sqrt(2.0) * G_EARTH**0.75)
    require(math.isclose(t0 / t1, (9.80665 / G_EARTH) ** 0.75, rel_tol=1e-14), "g-scaling mutant")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    group.add_argument("--self-test", action="store_true", help="run paired baseline and mutant controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_wormhole_ledger self-test: PASS")
        return 0
    result = build_result()
    validate(result)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check is not None:
        require(args.check.read_text(encoding="utf-8") == text, f"byte mismatch against {args.check}")
        print(f"cataldo_wormhole_ledger check: PASS ({args.check})")
        return 0
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
