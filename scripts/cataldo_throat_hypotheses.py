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
- antimatter: the measured inputs that fix the sign of antimatter's energy and weight;
- omega1_intercept_independent and omega1_intercept_review_reanalysis (in corrections): the omega = 1 scalar
  transmission in 60-digit arithmetic, by Taylor series
  of (1 + x^2)^2 u'' = (1 - s^2 (1 + x^2)^2) u matched to the asymptotic Jost series of the exact tail;
- cosmology (in mmp_dark): a massless dark photon and N_D light Dirac fermions against N_eff (Planck 2018 VI,
  arXiv:1807.06209v4, Eqs. 65 and 67b, Sec. 7.5.2), and the Standard-Model charges against the femtometer mass
  ceiling in MMP's rotating hypercharge model, an upper envelope at Omega l = 1;
- catalog: scales of the quantum negative-energy effects against the throat's need (Casimir plates, the flat
  Ford-Roman inequality, measured squeezing, the superfluid 4He Landau velocity).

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

import mpmath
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

S_ARB_SMALL: tuple[str, ...] = tuple(f"{2**k}e-6" for k in range(6))
S_ARB_CROSS: tuple[float, ...] = (1.0e-3, 1.0e-4)
ARB_DIGITS: int = 60
ARB_MATCH: float = 100.0  # matching at |x| = ARB_MATCH/s, where the Jost series terms fall below 1e-70
ARB_OSC: float = 8.0  # step cap s |h|, so the Taylor terms grow by at most e^8 before they converge
ARB_REFINE: tuple[tuple[int, float, float], ...] = (
    (50, 100.0, 8.0),
    (75, 100.0, 8.0),
    (60, 150.0, 8.0),
    (60, 200.0, 8.0),
    (60, 100.0, 4.0),
)

PLANCK_NEFF_95_UPPER: float = 2.99 + 0.34
PLANCK_DNEFF_ONE_TAILED_95: float = 0.30
PLANCK_Z_STAR: float = 1090.0
NEFF_SM: float = 3.046
G_S_ABOVE_TOP: float = 106.75
REF_RECOMB_T0_K: float = 2.7255
SQUEEZE_DB: float = 15.0
ROTON_GAP_MEV: float = 0.7418
ROTON_K_PER_A: float = 1.918
ROTON_MU_OVER_M4: float = 0.141
M_HE4_U: float = 4.002602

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
    "planck_2018_vi": "arXiv:1807.06209v4, A&A 641, A6, Eqs. 65 and 67b, Sec. 7.5.2 (one-tailed 0.30), Table 2 (z*)",
    "vahlbruch_2016": "Phys. Rev. Lett. 117, 110801 (2016), doi:10.1103/PhysRevLett.117.110801, "
    "deposited as arXiv:2411.07379v2 (2024), abstract",
    "riek_2017": "Nature 541, 376 (2017), arXiv:1611.06773v1, abstract",
    "wilson_2011": "Nature 479, 376 (2011), arXiv:1105.4714v1, abstract",
    "godfrin_2021": "Phys. Rev. B 103, 104516 (2021), arXiv:2012.09067v1, Table IV and the roton fit around Eq. 18",
    "barcelo_visser_1999": "Phys. Lett. B 466, 127 (1999), arXiv:gr-qc/9908029v1, abstract",
    "popov_sushkov_2001": "Phys. Rev. D 63, 044017 (2001), arXiv:gr-qc/0009028v1, abstract",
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


def _jost_right(s_: Any, x: Any, kind: str) -> tuple[Any, Any]:
    """e^(isx) w(x) and its derivative, w = sum c_n x^-n, for V = (1 + x^2)^-2 = sum_j (-1)^j (j + 1) x^(-4-2j).

    Substituting f = e^(isx) w into f'' + (s^2 - V) f = 0 gives w'' + 2is w' - V w = 0, so
    c_m = [m (m - 1) c_(m-1) - sum_p v_p c_(m+1-p)] / (2is m) with c_0 = 1. The series is asymptotic; at
    |x| s = ARB_MATCH its terms fall below the working precision long before they turn upward.
    """
    eps = mpmath.mpf(10) ** (-(mpmath.mp.dps + 5))
    coef = [mpmath.mpc(1)]
    w, dw = mpmath.mpc(1), mpmath.mpc(0)
    xinv = 1 / x
    small, m, last = 0, 0, mpmath.inf
    while small < 4:
        m += 1
        acc = m * (m - 1) * coef[m - 1]
        if kind == "ellis":
            for p in range(4, m + 2, 2):
                j = (p - 4) // 2
                acc -= (-1) ** j * (j + 1) * coef[m + 1 - p]
        cm = acc / (2j * s_ * m)
        coef.append(cm)
        term = cm * xinv**m
        w += term
        dw -= m * cm * xinv ** (m + 1)
        size = abs(term)
        require(m < 4 * ARB_MATCH and not (m > 10 and size > last and size > eps), f"Jost series diverges at m = {m}")
        last = size if size > 0 else last
        small = small + 1 if size < eps and m > 4 else 0
    phase = mpmath.exp(1j * s_ * x)
    return phase * w, phase * (1j * s_ * w + dw)


def _taylor_step(x0: Any, h: Any, u: Any, du: Any, s2: Any, kind: str) -> tuple[Any, Any]:
    """Advance P u'' = Q u by h from x0 with the Taylor series of u, P = (1 + x^2)^2 and Q = 1 - s^2 P (ellis) or
    P = 1 and Q = -s^2 (free). With t = x - x0 the coefficients obey
    sum_k P_k (N - k + 2)(N - k + 1) a_(N-k+2) = sum_k Q_k a_(N-k)."""
    if kind == "ellis":
        a, b = 1 + x0 * x0, 2 * x0
        p = [a * a, 2 * a * b, b * b + 2 * a, 2 * b, mpmath.mpf(1)]
        q = [-s2 * pk for pk in p]
        q[0] += 1
    else:
        p = [mpmath.mpf(1), 0, 0, 0, 0]
        q = [-s2, 0, 0, 0, 0]
    eps = mpmath.mpf(10) ** (-(mpmath.mp.dps + 3))
    scale = abs(u) + abs(du) + 1
    coef = [u, du]
    val, der = u + du * h, du
    hpow = h  # h^(n-1) for the term a_n
    small, n = 0, 1
    while small < 4:
        big_n = n - 1
        acc = sum(q[k] * coef[big_n - k] for k in range(5) if big_n - k >= 0)
        acc -= sum(
            p[k] * (big_n - k + 2) * (big_n - k + 1) * coef[big_n - k + 2] for k in range(1, 5) if big_n - k + 2 >= 0
        )
        n += 1
        a_n = acc / (p[0] * n * (n - 1))
        coef.append(a_n)
        der += n * a_n * hpow
        hpow *= h
        term = a_n * hpow
        val += term
        small = small + 1 if abs(term) < eps * scale and abs(n * a_n * hpow / h) < eps * scale else 0
        require(n < 4000, f"Taylor series does not converge at x0 = {x0}")
    return val, der


def arb_transmission(item: tuple[str, str, int, float, float]) -> dict[str, Any]:
    """T at s for kind ellis (V = (1 + x^2)^-2) or free, integrated from x = +X to -X with X = match/s, at the
    given digits and step cap s |h| <= osc (production: ARB_DIGITS, ARB_MATCH, ARB_OSC).

    The right boundary is the outgoing Jost solution; on the left the solution is split into
    inc(x) = conj(f(-x)) ~ e^(isx) and ref(x) = f(-x) ~ e^(-isx) by Wronskians, and T = 1/|A_inc|^2.
    Each step stays within half the distance to the singular points x = +-i and within s |h| <= osc.
    """
    s_text, kind, digits, match, osc = item
    with mpmath.workdps(digits):
        s_ = mpmath.mpf(s_text)
        s2 = s_ * s_
        big = mpmath.mpf(match) / s_
        u, du = _jost_right(s_, big, kind)
        x, steps = big, 0
        while x > -big:
            radius = mpmath.sqrt(1 + x * x) / 2 if kind == "ellis" else mpmath.inf
            h = -min(radius, mpmath.mpf(osc) / s_, x + big)
            u, du = _taylor_step(x, h, u, du, s2, kind)
            x += h
            steps += 1
        f, df = _jost_right(s_, -x, kind)
        inc, dinc = mpmath.conj(f), -mpmath.conj(df)
        ref, dref = f, -df
        amp = (u * dref - du * ref) / (inc * dref - dinc * ref)
        trans = 1 / abs(amp) ** 2
        law = 4 * s2 / (4 * s2 + mpmath.pi**2)
        d_val = (trans / law - 1) / s2
        r_val = d_val - mpmath.mpf(8) / 3 * mpmath.log(1 / s_)
        return {
            "s": float(s_),
            "kind": kind,
            "transmission": float(trans),
            "transmission_minus_1": float(trans - 1),
            "D": float(d_val),
            "R": float(r_val),
            "R_minus_d_closed": float(
                r_val - (mpmath.mpf(50) / 9 - mpmath.mpf(8) / 3 * mpmath.euler - mpmath.mpf(16) / 3 * mpmath.log(2))
            ),
            "steps": steps,
        }


def transmissions() -> dict[str, Any]:
    items: list[tuple[Any, ...]] = [("omega3", s_, 1.0e3 / s_, 1.0) for s_ in S_OMEGA3]
    items += [("ellis", 1.0e-3, 1.0e3 / 1.0e-3, 1.0), ("free", 0.3, 1.0e3, 1.0)]
    items += [("ellis", s_, LOG_MATCH_RADIUS, 1.0) for s_ in S_LOG]
    items += [(f"omega{w:g}", s_, 1.0e3 / s_, 1.0) for w in OMEGAS_SLOPE for s_ in S_OMEGA3]
    items += [("ellis", s_, FIT_MATCH_RADIUS, 1.0) for s_ in S_LOG]
    items += [("ellis", s_, FIT_MATCH_RADIUS, 1.0) for s_ in S_FIT_FRESH]
    items += [("omega3", s_, 0.5e3 / s_, 1.0) for s_ in (1.0e-3, 1.0e-6)]
    items += [("ellis", 1.0e-3, LOG_MATCH_RADIUS, 1.0)]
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
    fresh_rows = two[n3 + 2 + 2 * nl + len(OMEGAS_SLOPE) * n3 : -3]
    half_rows = two[-3:-1]
    cross_dop_1e3 = two[-1]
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
    base_cfg = (ARB_DIGITS, ARB_MATCH, ARB_OSC)
    arb_items = [(t, "ellis", *base_cfg) for t in S_ARB_SMALL] + [(f"{v:g}", "ellis", *base_cfg) for v in S_ARB_CROSS]
    arb_items += [("0.3", "free", *base_cfg)] + [(S_ARB_SMALL[0], "ellis", *cfg) for cfg in ARB_REFINE]
    arb = ordered_map(arb_transmission, arb_items, min_items=2)
    n_main = len(S_ARB_SMALL) + len(S_ARB_CROSS) + 1
    small_rows = arb[: len(S_ARB_SMALL)]
    cross_rows = {f"{row['s']:g}": row for row in arb[len(S_ARB_SMALL) : n_main - 1]}
    free_row = arb[n_main - 1]
    refine_rows = arb[n_main:]
    require(abs(free_row["transmission_minus_1"]) < 1e-40, f"free wave in 60 digits: {free_row}")
    dop = {"0.001": cross_dop_1e3["transmission"], "0.0001": log_rows[0]["transmission"]}
    require(abs(log_rows[0]["s"] - 1.0e-4) < 1e-18, "log grid starts at 1e-4")
    arb_s = np.array([row["s"] for row in small_rows])
    arb_r = np.array([row["R"] for row in small_rows])
    design3 = np.column_stack([np.ones_like(arb_s), arb_s, arb_s * np.log(1.0 / arb_s)])
    coef3, *_ = np.linalg.lstsq(design3, arb_r, rcond=None)
    corrections["omega1_intercept_independent"] = {
        "method": "60-digit Taylor series with steps inside half the distance to x = +-i, Jost series at |x| = 100/s",
        "R_definition": "D - (8/3) ln(1/s)",
        "R_by_s": {f"{row['s']:g}": sig(row["R"], 9) for row in small_rows},
        "taylor_steps_by_s": {f"{row['s']:g}": row["steps"] for row in small_rows},
        "fit_model": "R = d + e s + f s ln(1/s)",
        "d": sig(float(coef3[0]), 9),
        "e": sig(float(coef3[1]), 5),
        "f": sig(float(coef3[2]), 5),
        "d_closed": sig(D_CLOSED, 9),
        "d_minus_d_closed": sig(float(coef3[0]) - D_CLOSED, 3),
        "max_fit_residual": sig(float(np.max(np.abs(design3 @ coef3 - arb_r))), 2),
        "cross_check_relative_gap_to_dop853": {
            k: sig(abs(cross_rows[k]["transmission"] / dop[k] - 1.0), 2) for k in ("0.001", "0.0001")
        },
        "free_wave_transmission_minus_1": sig(free_row["transmission_minus_1"], 2),
    }
    # Review re-analysis (prediction addendum 4): the model the reviewers derive has no s ln(1/s) term and a
    # leading s^2 ln^2(1/s) correction; the refinement rows vary one numerical parameter each at s = 1e-6.
    arb_dr = np.array([row["R_minus_d_closed"] for row in small_rows])
    lg = np.log(1.0 / arb_s)
    design4 = np.column_stack([np.ones_like(arb_s), arb_s, arb_s**2 * lg**2, arb_s**2 * lg])
    coef4, *_ = np.linalg.lstsq(design4, arb_dr, rcond=None)
    base_r = small_rows[0]["R"]
    corrections["omega1_intercept_review_reanalysis"] = {
        "fit_model": "R - d_closed = (d - d_closed) + e s + g s^2 ln^2(1/s) + h s^2 ln(1/s)",
        "d_minus_d_closed": sig(float(coef4[0]), 3),
        "e": sig(float(coef4[1]), 7),
        "e_minus_8_3": sig(float(coef4[1]) - 8.0 / 3.0, 3),
        "g": sig(float(coef4[2]), 5),
        "h": sig(float(coef4[3]), 5),
        "max_fit_residual": sig(float(np.max(np.abs(design4 @ coef4 - arb_dr))), 2),
        "refinement_at_s_1e-6": {
            f"digits_{cfg[0]}_match_{cfg[1]:g}_osc_{cfg[2]:g}": sig(row["R"] - base_r, 2)
            for cfg, row in zip(ARB_REFINE, refine_rows, strict=True)
        },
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
    envelope = {}
    m_e_ev = float(sc.physical_constants["electron mass energy equivalent in MeV"][0]) * 1.0e6
    for g_conventional in HYPERCHARGE_G_CONVENTIONAL:
        row = _mmp(ceb.R0_FEMTO, g_conventional / MMP_CHARGE_UNIT, SM_FLAVORS)
        envelope[f"g_prime_{g_conventional:g}"] = {
            "fermion_mass_ceiling_eV": sig(row["fermion_mass_ceiling_eV"]),
            "electron_over_ceiling": sig(m_e_ev / row["fermion_mass_ceiling_eV"], 3),
        }
    return {
        "electroweak_length_m": sig(EW_LENGTH_M),
        "hypercharge_envelope_at_femtometer": envelope,
        "cosmology": cosmology(),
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


def delta_neff(n_dirac: float, ratio: float) -> float:
    """Planck Eq. 65 weights, 4/7 per bosonic and 1/2 per fermionic degree of freedom, at T_D/T_nu = ratio:
    a massless dark photon (2) and n_dirac Dirac fermions (4 each)."""
    return (4.0 / 7.0 * 2.0 + 0.5 * 4.0 * n_dirac) * ratio**4


def cosmology() -> dict[str, Any]:
    """Planck's one-tailed limit Delta N_eff < 0.30 for Delta N_eff > 0 (Sec. 7.5.2) sets the room; the Eq. 67b
    interval edge minus 3.046 is kept beside it. Both read the sector as free-streaming radiation at recombination,
    which a dark photon coupled to light dark fermions need not be."""
    dn_67b = PLANCK_NEFF_95_UPPER - NEFF_SM
    dn_max = PLANCK_DNEFF_ONE_TAILED_95
    x_dec = (43.0 / (4.0 * G_S_ABOVE_TOP)) ** (1.0 / 3.0)
    one_boson = 4.0 / 7.0 * x_dec**4
    require(abs(one_boson - 0.027) < 5e-4, f"Eq. 65 example: one boson gives {one_boson}, the paper 0.027")
    at_dec = {n: delta_neff(n, x_dec) for n in (1, 2, 3, 4)}
    t0_ev = float(sc.k) * REF_RECOMB_T0_K / EV_J
    t_dark_rec_ev = t0_ev * (1.0 + PLANCK_Z_STAR) * (4.0 / 11.0) ** (1.0 / 3.0) * x_dec
    return {
        "delta_neff_max_95_one_tailed": sig(dn_max, 4),
        "eq_67b_edge_minus_3.046": sig(dn_67b, 4),
        "max_N_D_decoupled_above_top_under_eq_67b_edge": max(n for n, v in at_dec.items() if v < dn_67b),
        "x_max_by_N_D": {str(n): sig((dn_max / delta_neff(n, 1.0)) ** 0.25, 4) for n in (1, 2, 3, 10)},
        "g_s_floor_for_two_flavors": {
            "one_tailed": sig(43.0 / 4.0 / ((dn_max / delta_neff(2, 1.0)) ** 0.75), 4),
            "eq_67b_edge": sig(43.0 / 4.0 / ((dn_67b / delta_neff(2, 1.0)) ** 0.75), 4),
        },
        "x_max_by_N_D_under_eq_67b_edge": {
            str(n): sig((dn_67b / delta_neff(n, 1.0)) ** 0.25, 4) for n in (1, 2, 3, 10)
        },
        "x_decoupled_above_top": sig(x_dec, 5),
        "one_boson_check_against_0.027": sig(one_boson, 4),
        "delta_neff_decoupled_above_top_by_N_D": {str(n): sig(v, 4) for n, v in at_dec.items()},
        "max_N_D_decoupled_above_top": max(n for n, v in at_dec.items() if v < dn_max),
        "dark_temperature_at_recombination_eV": sig(t_dark_rec_ev, 3),
        "femto_mass_ceiling_over_dark_temperature_at_recombination_gD_ND_1": sig(
            _mmp(ceb.R0_FEMTO, 1.0, 1.0)["fermion_mass_ceiling_eV"] / t_dark_rec_ev, 3
        ),
    }


def catalog() -> dict[str, Any]:
    """Scales of the quantum negative-energy effects against the omega = 3 throat need c^4/(24 pi G r0^2)."""
    r_g = math.sqrt(math.pi**3 / 30.0) * L_P
    bohr = float(sc.physical_constants["Bohr radius"][0])
    plates = {}
    for r0 in (r_g, ceb.R0_FEMTO, 1.0, 1.0e8):
        spacing = math.sqrt(r_g * r0)
        casimir = math.pi**2 * HBAR * C / (720.0 * spacing**4)
        require(abs(casimir / ceb.required_abs_rho(r0) - 1.0) < 1e-9, f"plate density at r0 = {r0}")
        plates[f"{r0:.4e}"] = {"spacing_m": sig(spacing), "spacing_over_bohr_radius": sig(spacing / bohr, 4)}
    qi = {}
    for r0 in (ceb.R0_FEMTO, 1.0, 1.0e8):
        tau = (3.0 * HBAR / (32.0 * math.pi**2 * C**3 * ceb.required_abs_rho(r0))) ** 0.25
        qi[f"{r0:.4e}"] = {"c_tau_max_m": sig(C * tau), "over_sqrt_lp_r0": sig(C * tau / math.sqrt(L_P * r0), 6)}
    var = 10.0 ** (-SQUEEZE_DB / 10.0)
    r_sq = -0.5 * math.log(var)
    minimum = math.sinh(r_sq) ** 2 - math.sinh(r_sq) * math.cosh(r_sq)
    require(abs(minimum + (1.0 - var) / 2.0) < 1e-12, "squeezed minimum")
    m4 = M_HE4_U * float(sc.atomic_mass)
    gap = ROTON_GAP_MEV * 1.0e-3 * EV_J
    k_r = ROTON_K_PER_A * 1.0e10
    a_coef = HBAR**2 / (2.0 * ROTON_MU_OVER_M4 * m4)
    k_star = math.sqrt(k_r**2 + gap / a_coef)
    v_landau = (gap + a_coef * (k_star - k_r) ** 2) / (HBAR * k_star)
    return {
        "garattini_radius_m": sig(r_g),
        "casimir_plate_spacing_matching_need": plates,
        "flat_ford_roman_length": qi,
        "squeezed_15dB": {
            "squeeze_parameter_r": sig(r_sq, 6),
            "min_local_energy_density_quanta_per_mode_volume": sig(minimum, 6),
            "mean_quanta_per_mode": sig(math.sinh(r_sq) ** 2, 6),
            "limit_as_r_grows": -0.5,
        },
        "he4_roton_landau_velocity_m_s": sig(v_landau, 5),
        "he4_roton_gap_over_hbar_kR_m_s": sig(gap / (HBAR * k_r), 5),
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
    result["catalog"] = catalog()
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
    # Regression: the independent 60-digit intercept and its free-wave control.
    ind = result["corrections"]["omega1_intercept_independent"]
    require(abs(ind["d_minus_d_closed"]) < 1e-5, f"independent intercept {ind['d']}")
    require(abs(ind["free_wave_transmission_minus_1"]) < 1e-40, "60-digit free wave")
    require(result["mmp_dark"]["cosmology"]["max_N_D_decoupled_above_top"] == 2, "N_eff flavor count")
    require(max(ind["cross_check_relative_gap_to_dop853"].values()) < 1e-9, "60-digit against DOP853")
    rev = result["corrections"]["omega1_intercept_review_reanalysis"]
    require(max(abs(v) for v in rev["refinement_at_s_1e-6"].values()) < 1e-8, f"solver refinement {rev}")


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
