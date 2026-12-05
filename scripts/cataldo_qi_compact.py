"""Compact-window free-fall quantum-inequality estimate at the Cataldo omega = 3 throat, and the static zero-mode gate.

Free fall (Fewster and Smith, arXiv:gr-qc/0702056, through Kontou and Olum, arXiv:1410.0665): the absolute inequality
needs a smooth, real, compactly supported g, with sampling weight g^2 along a timelike geodesic. The window is the bump
g(t) = exp(-1/(1 - (t/T)^2)) for |t| < T, with T fixed by matching its flat bound per unit weight,
(1/16 pi^2) int g''^2 / int g^2, to the Lorentzian flat bound 3/(32 pi^2 tau0^4) of the retained free-fall comparison
(c tau0 = 3/700 r0, scripts/cataldo_wormhole_ledger.py). The record keeps:
- the g^2-weighted mean of the boosted density along the radial geodesic released from rest at infinity, against its
  throat value; the Lorentzian average of the ledger (-5.05e-3) is its infinite-tail diagnostic;
- the Kontou-Olum first-order Ricci term (1/12) I2 / I1 of their eq. (121), with I2 of eq. (122b) evaluated on the
  Fermi-frame Ricci components along the geodesic (their sign convention (-,-,-) of Misner, Thorne and Wheeler, so
  R_ab is minus the (-,+,+,+) tensor), beside the R_max envelope (5/6) R_max J2 of eq. (128);
- the integrals J2 to J7 of eq. (126) for the bump, the derivative terms of eq. (128) under a stated scale estimate of
  R''_max and R'''_max, and the Gaussian calibration of the same code against eq. (130);
- the normal-neighborhood scale: the conjugate-point distance pi / sqrt(K_max) from the largest Riemann component in
  the boosted frame at the throat, against the sampling extent 2T.
Kontou and Olum work to first order in the curvature and state that the neglected terms are second order in the
curvature and its derivatives without bounding them, so the curved-space value is a first-order estimate, not a bound.

Static observer (Pfenning and Ford, arXiv:gr-qc/9710055, eq. 19, needs the renormalized static-vacuum density): before
any frequency and multipole sum, the static radial solver must reproduce the exact zero-frequency l = 0 throat
logarithmic slope of the solution that vanishes at one end. With N = e^phi = 3r/(3r+1) and dl = r dr /
sqrt((r - 1)(r + 1/3)) (r0 = 1), d/dl (N r^2 d psi/dl) = 0 gives, in the optical coordinate dx = dl / N, the slope
-1 / int_1^inf (3r + 1) / (3 r^2 sqrt((r - 1)(r + 1/3))) dr = -1 / (1 + 2 pi / (3 sqrt 3)) = -0.45265263075 / r0.
The zero mode alone does not supply the vacuum density.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import functools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import mpmath as mp
import numpy as np
import sympy as sp
from scipy import integrate, optimize

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_ledger as cwl  # noqa: E402

from parallel import ordered_map  # noqa: E402


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


TAU_FF = Fraction(3, 700)  # c tau0 / r0 of the ledger's free-fall Lorentzian: f = 1/100, r_m = 4/7, 1/gamma = 3/4
KO_GAUSSIAN_EQ130 = (3.76, 2.63, 3.42, 197.9, 6.99)
ZERO_MODE_SLOPE = -0.45265263075
QUAD = {"epsabs": 0.0, "epsrel": 1e-10, "limit": 400}

# Bump G(x) = exp(-1/(1 - x^2)) on |x| < 1 and its derivatives, from SymPy.
_X = sp.Symbol("x", real=True)
_G = sp.exp(-1 / (1 - _X**2))
_BUMP = [sp.lambdify(_X, sp.diff(_G, _X, k), "math") for k in range(3)]


def _gauss(k: int) -> Any:
    return sp.lambdify(_X, sp.diff(sp.exp(-(_X**2)), _X, k), "math")


def _q(f: Any, lo: float, hi: float) -> float:
    return float(integrate.quad(f, lo, hi, **QUAD)[0])


U_EDGE = 5.0  # exp(-cosh(5)^2) underflows: the bump and its derivatives vanish there in double precision


def _qx(f: Any, lo: float, hi: float, bump: bool) -> float:
    """int_lo^hi f(x) dx; on the bump's support x = tanh(u), which turns the essential zero at |x| = 1 smooth."""
    if not bump:
        return _q(f, lo, hi)

    def edge(x: float) -> float:
        return U_EDGE if x >= 1.0 else -U_EDGE if x <= -1.0 else math.atanh(x)

    return _q(lambda u: f(math.tanh(u)) / math.cosh(u) ** 2, edge(lo), edge(hi))


def window_integrals(kind: str, log_unit: float = 1.0) -> dict[str, float]:
    """Kontou-Olum integrals of eq. (126) and I1 in units of the width (T for the bump, t0 for the Gaussian).

    J3 carries ln |t' - t| and so depends on the unit of time: the logarithm takes the width times log_unit, so
    log_unit = T measures it in r0 / c for the bump, and log_unit = 1 measures it in t0 as eq. (130) does.
    """
    bump = kind == "bump"
    g, g1, g2 = _BUMP if bump else [_gauss(k) for k in range(3)]
    lo, hi = (-1.0, 1.0) if bump else (-12.0, 12.0)

    def qx(f: Any, a: float = lo, b: float = hi) -> float:
        return _qx(f, a, b, bump)

    i1 = qx(lambda x: g2(x) ** 2)
    j2 = qx(lambda x: g(x) * abs(g2(x)) + g1(x) ** 2)
    j4 = qx(lambda x: g(x) ** 2)
    jp = qx(lambda x: g1(x) ** 2)
    m2 = qx(lambda x: x * x * g(x) ** 2) / j4
    j5 = qx(g) ** 2

    def dbl(kernel: Any) -> float:
        return float(integrate.dblquad(kernel, lo, hi, lo, hi, epsabs=0.0, epsrel=1e-9)[0])

    def j3_inner(t: float) -> float:
        # Split at the logarithmic singularity t' = t and at the kinks of |ln| where log_unit |t' - t| = 1.
        # |g'| has its kink at t' = 0. The J3 terms enter at the 1e-7 level, so the inner tolerance is 1e-8.
        cuts = sorted({lo, hi, t, 0.0, *(c for c in (t - 1.0 / log_unit, t + 1.0 / log_unit) if lo < c < hi)})
        return sum(
            float(
                integrate.quad(
                    lambda tp: abs(g1(tp)) * abs(math.log(log_unit * abs(tp - t))),
                    a,
                    b,
                    epsabs=0.0,
                    epsrel=1e-8,
                    limit=400,
                )[0]
            )
            for a, b in zip(cuts[:-1], cuts[1:], strict=True)
            if b > a
        )

    j3 = qx(lambda t: g(t) * j3_inner(t))
    j6 = dbl(lambda tp, t: abs(g1(tp)) * g(t) * abs(tp - t))
    j7 = dbl(lambda tp, t: (g(t) * abs(g2(tp)) + g1(t) * g1(tp)) * (tp - t) ** 2)
    return {"I1": i1, "J2": j2, "J3": j3, "J4": j4, "J5": j5, "J6": j6, "J7": j7, "int_g1_sq": jp, "mean_x2": m2}


def ko_coefficients(w: dict[str, float]) -> list[float]:
    """The bracket coefficients of eq. (128) with a = b = 0 except the 197.9 multiplier, as eq. (130) groups them."""
    return [
        w["I1"],
        5.0 / 6.0 * w["J2"],
        23.0 / 30.0 * w["J3"] + 43.0 / 40.0 * w["J4"],
        16.0 * math.pi**2 * w["J4"],
        (163.0 * math.pi + 14.0) / (96.0 * math.pi) * w["J5"]
        + 7.0 * (2.0 * math.pi + 1.0) / (192.0 * math.pi) * (4.0 * w["J6"] + w["J7"]),
    ]


def bump_half_width(w: dict[str, float]) -> float:
    """T with (1/16 pi^2) I1 / (J4 T^4) = 3 / (32 pi^2 tau0^4)."""
    return float(TAU_FF) * (2.0 * w["I1"] / (3.0 * w["J4"])) ** 0.25


# Static orthonormal Ricci components (-,+,+,+) of the omega = 3 geometry from the Einstein equations, r0 = 1:
# kappa rho = -1/(3 r^4), p_r = 3 rho, kappa T = 4/(r^3 (3r + 1)).
_R = sp.Symbol("r", positive=True)
_KRHO = -1 / (3 * _R**4)
_KT = 4 / (_R**3 * (3 * _R + 1))
_KPT = (_KT - 2 * _KRHO) / 2
RICCI_STATIC = {"tt": _KRHO + _KT / 2, "rr": 3 * _KRHO - _KT / 2, "thth": _KPT - _KT / 2}


def ricci_ko_along(r: float) -> dict[str, float]:
    """Fermi-frame Ricci components on the radial geodesic from rest at infinity, in Kontou-Olum's sign convention.

    The radial boost (gamma = (3r + 1)/(3r)) of the static orthonormal frame is parallel transported along a radial
    geodesic, so the Fermi frame is the boosted static frame.
    """
    g2 = ((3 * r + 1) / (3 * r)) ** 2
    v2 = 1.0 - 1.0 / g2
    tt, rr, th = (float(RICCI_STATIC[k].subs(_R, r)) for k in ("tt", "rr", "thth"))
    btt = g2 * (tt + v2 * rr)
    brr = g2 * (v2 * tt + rr)
    btr = g2 * math.sqrt(v2) * (tt + rr)
    return {"tt": -btt, "rr": -brr, "thth": -th, "tr": -btr, "ii_minus_7tt": -(brr + 2 * th) + 7 * btt}


def _tau_of_s(s: float) -> float:
    return float(integrate.quad(cwl._dtau_ds_w3, 0.0, s, epsabs=0.0, epsrel=1e-13, limit=400)[0])


def _s_of_tau(tau: float) -> float:
    return float(optimize.brentq(lambda s: _tau_of_s(s) - tau, 0.0, 2.0 * tau + 1e-3, xtol=1e-15, rtol=1e-15))


def free_fall_compact(T: float, w: dict[str, float]) -> dict[str, Any]:
    """Window average of the density and the exact first-order Ricci term along the geodesic, both sides of the throat.

    Proper time t and the throat parameter s (r = 1 + s^2) are related by dt = (dtau/ds) ds; the geometry is mirror
    symmetric, so the half line doubles.
    """
    g, g1, g2 = _BUMP
    s_max = _s_of_tau(T)
    rho0 = cwl._free_fall_density_w3(1.0)

    def weight(s: float) -> float:
        x = _tau_of_s(s) / T
        return g(x) ** 2 * cwl._dtau_ds_w3(s) if x < 1.0 else 0.0

    norm = _q(weight, 0.0, s_max)
    mean = _q(lambda s: weight(s) * (cwl._free_fall_density_w3(1.0 + s * s) / rho0 - 1.0), 0.0, s_max) / norm

    def i2_integrand(s: float) -> float:
        x = _tau_of_s(s) / T
        if x >= 1.0:
            return 0.0
        f = ricci_ko_along(1.0 + s * s)["ii_minus_7tt"]
        # g g'' - g'^2 in proper time carries 1/T^2 from the two derivatives of g(t/T).
        return f * (g(x) * g2(x) - g1(x) ** 2) * cwl._dtau_ds_w3(s) / T**2

    i2 = 2.0 * _q(i2_integrand, 0.0, s_max)
    i1 = w["I1"] / T**3
    throat = ricci_ko_along(1.0)
    # Density curvature in proper time at the throat: rho(t)/rho0 - 1 = k t^2 + O(t^4).
    k_t2 = float(sp.diff(sp.log(-_free_fall_density_sympy()), _R).subs(_R, 1) / sp.Integer(1) / _dtau_ds0_sq())
    r_max = max(abs(throat[c]) for c in ("tt", "rr", "thth", "tr"))
    return {
        "half_width_T_r0_over_c": T,
        "window_mean_density_over_throat_minus_1": mean,
        "leading_order_prediction_k_mean_t2": k_t2 * w["mean_x2"] * T * T,
        "density_curvature_k_per_t2": k_t2,
        "I1_r0_units": i1,
        "I2_exact_r0_units": i2,
        "ricci_first_order_relative": i2 / (12.0 * i1),
        "ricci_ko_throat": throat,
        "r_max_throat": r_max,
        "r_max_envelope_relative": 5.0 / 6.0 * r_max * w["J2"] * T / w["I1"] * T,
        "r_max_t2": r_max * T * T,
    }


def _free_fall_density_sympy() -> sp.Expr:
    r = _R
    g2 = ((3 * r + 1) / (3 * r)) ** 2
    b = 1 - (r - 1) / (3 * r)
    phip = 1 / (r * (3 * r + 1))
    krho = -1 / (3 * r**4)
    kpr = -b / r**3 + 2 * (1 - b / r) * phip / r
    return g2 * (krho + (1 - 1 / g2) * kpr)


def _dtau_ds0_sq() -> sp.Expr:
    # (dtau/ds)^2 at s = 0 from the ledger's 6 sqrt(3) r^2 / sqrt((3r + 1)(6r + 1)); r - 1 = s^2 = t^2 / (dtau/ds)^2.
    return sp.Rational(108, 28)


def _derivative_component_max(item: tuple[int, str]) -> float:
    """max over y in [1e-6, 0.1] (r in [1, 1.01]) of |d^k R / dl^k| for one static Ricci component."""
    k, key = item
    y = sp.Symbol("y", positive=True)
    r = 1 + y**2
    dl_dy = 2 * r / sp.sqrt(r + sp.Rational(1, 3))
    e = RICCI_STATIC[key].subs(_R, r)
    for _ in range(k):
        e = sp.diff(e, y) / dl_dy
    f = sp.lambdify(y, e, "math")
    return max(abs(f(yv)) for yv in np.linspace(1e-6, 0.1, 201))


def derivative_scale_estimate() -> dict[str, float]:
    """max over the static components and r in [1, 1.01] of |d^k R / dl^k|, k = 2, 3, times the boost envelope.

    A scale estimate: the boost of a k-th derivative of a component is bounded by gamma^2 (1 + v)^2 gamma^k (1 + v)^k
    times the static values, and the angular derivatives of the Fermi components are left out. It is not a supremum
    over the causal diamond.
    """
    orders = (2, 3)
    items = [(k, key) for k in orders for key in RICCI_STATIC]
    maxima = dict(zip(items, ordered_map(_derivative_component_max, items, min_items=1), strict=True))
    out: dict[str, float] = {}
    gam = 4.0 / 3.0
    v = math.sqrt(7.0) / 4.0
    for k in orders:
        worst = max(maxima[(k, key)] for key in RICCI_STATIC)
        out[f"R{k}_static_max"] = worst
        out[f"R{k}_envelope"] = worst * (gam * (1 + v)) ** (2 + k)
    return out


_RIEMANN_PAIRS = ((0, 1), (0, 2), (1, 2), (2, 3))


@functools.cache
def _static_geometry() -> tuple[list[sp.Symbol], sp.Matrix, list[list[list[sp.Expr]]]]:
    """Coordinates, metric and Christoffel symbols of the static omega = 3 metric, built once per process."""
    t, r, th, ph = sp.symbols("t r theta phi", positive=True)
    xs = [t, r, th, ph]
    a = (3 * r / (3 * r + 1)) ** 2
    grr = 1 / (1 - (1 - (r - 1) / (3 * r)) / r)
    g = sp.diag(-a, grr, r**2, r**2 * sp.sin(th) ** 2)
    gi = g.inv()
    gam = [
        [
            [
                sum(
                    gi[i, d] * (sp.diff(g[d, j], xs[k]) + sp.diff(g[d, k], xs[j]) - sp.diff(g[j, k], xs[d]))
                    for d in range(4)
                )
                / 2
                for k in range(4)
            ]
            for j in range(4)
        ]
        for i in range(4)
    ]
    return xs, g, gam


def _riemann_pair_max(pair: tuple[int, int]) -> float:
    """max over r in {1 + 1e-9, 1.001, 1.01} of the orthonormal component R_ijij at theta = 1."""
    xs, g, gam = _static_geometry()
    i, j = pair
    up = sp.diff(gam[i][j][j], xs[i]) - sp.diff(gam[i][j][i], xs[j])
    up += sum(gam[i][i][e] * gam[e][j][j] - gam[i][j][e] * gam[e][j][i] for e in range(4))
    e = g[i, i] * up / sp.sqrt(sp.Abs(g[i, i] * g[j, j] * g[i, i] * g[j, j]))
    f = sp.lambdify((xs[1], xs[2]), e, "math")
    return max(abs(f(rv, 1.0)) for rv in (1.0 + 1e-9, 1.001, 1.01))


def riemann_scale() -> dict[str, float]:
    """The largest static orthonormal Riemann component near the throat, its boost envelope, and pi / sqrt(K).

    The radial boost mixes t and r with weights up to gamma^2 (1 + v)^2, which bounds every boosted component by
    that factor times the static maximum; pi / sqrt(K) with K that envelope is a conjugate-point scale estimate (Rauch
    comparison needs the sectional curvature along the whole segment, which the near-throat sample stands in for).
    """
    static = max(ordered_map(_riemann_pair_max, list(_RIEMANN_PAIRS), min_items=1))
    env = static * (4.0 / 3.0) ** 2 * (1.0 + math.sqrt(7.0) / 4.0) ** 2
    return {
        "riemann_static_max_r0_m2": static,
        "riemann_boost_envelope_r0_m2": env,
        "conjugate_distance_r0": math.pi / math.sqrt(env),
    }


def zero_mode_exact() -> dict[str, Any]:
    r = _R
    integrand = (3 * r + 1) / (3 * r**2 * sp.sqrt((r - 1) * (r + sp.Rational(1, 3))))
    closed = 1 + 2 * sp.pi / (3 * sp.sqrt(3))
    mp.mp.dps = 40
    # r = 1 + u^2 cancels sqrt(r - 1) against dr = 2u du.
    u = sp.Symbol("u", positive=True)
    reduced = sp.simplify(integrand.subs(r, 1 + u**2) * 2 * u)
    target = 2 * sp.sqrt(u**2 + sp.Rational(4, 3)) / (1 + u**2) ** 2
    require(
        all(abs(float((reduced - target).subs(u, uv))) < 1e-14 for uv in (0.25, 1.5, 7.0)), f"substitution: {reduced}"
    )
    f = sp.lambdify(u, reduced, "mpmath")
    val = mp.quad(f, [0, 1, 10, 100, mp.inf])
    require(abs(val - mp.mpf(str(sp.N(closed, 45)))) < mp.mpf("1e-30"), f"zero-mode integral {val} is not {closed}")
    slope = -1 / closed
    return {
        "integral_closed_form": str(closed),
        "slope_optical": float(sp.N(slope, 20)),
        "slope_proper": float(sp.N(slope * sp.Rational(4, 3), 20)),
    }


def static_radial_slope(ell: int = 0, lapse: bool = True, r_far: float = 1e4) -> float:
    """Numerical throat slope d ln psi / dx (optical x) of the static solution vanishing at r -> inf.

    u = psi and v = N r^2 dpsi/dl obey du/dl = v / (N r^2) and dv/dl = l(l+1) N u, integrated in y (r = 1 + y^2)
    from r_far with u = -(1/r + 1/(3 r^2)), the decaying solution to O(r^-3), to the throat; d ln psi / dx = N
    dpsi/dl / psi = v / (r^2 u). lapse = False sets N = 1, the mutant.
    """

    def n_of(rv: float) -> float:
        return 3 * rv / (3 * rv + 1) if lapse else 1.0

    def rhs(yv: float, z: np.ndarray) -> list[float]:
        rv = 1 + yv * yv
        dl = 2 * rv / math.sqrt(rv + 1.0 / 3.0)
        return [dl * z[1] / (n_of(rv) * rv * rv), dl * ell * (ell + 1) * n_of(rv) * z[0]]

    y_far = math.sqrt(r_far - 1)
    u0 = -(1 / r_far + 1 / (3 * r_far**2))
    dl_far = 2 * r_far / math.sqrt(r_far + 1.0 / 3.0)
    du_dy = (1 / r_far**2 + 2 / (3 * r_far**3)) * 2 * y_far
    v0 = n_of(r_far) * r_far**2 * du_dy / dl_far
    sol = integrate.solve_ivp(rhs, (y_far, 0.0), [u0, v0], method="DOP853", rtol=1e-12, atol=1e-30)
    u, v = sol.y[:, -1]
    return float(v / u)


def build_result() -> dict[str, Any]:
    gw = window_integrals("gauss")
    T = bump_half_width(window_integrals("bump"))
    bw = window_integrals("bump", log_unit=T)
    ff = free_fall_compact(T, bw)
    der = derivative_scale_estimate()
    coeffs = ko_coefficients(bw)
    i1 = bw["I1"] / T**3
    terms = {
        "r_max_J2": coeffs[1] * ff["r_max_throat"] / T / i1,
        "r2_J3_J4": coeffs[2] * der["R2_envelope"] * T / i1,
        "r2_ab_per_unit_24a_11b": coeffs[3] * der["R2_envelope"] * T / i1,
        "r3_J5_J6_J7": coeffs[4] * der["R3_envelope"] * T**2 / i1,
    }
    return {
        "script": "scripts/cataldo_qi_compact.py",
        "tau0_lorentzian_r0_over_c": float(TAU_FF),
        "gaussian_eq130_reproduced": ko_coefficients(gw),
        "bump_integrals_width_units": bw,
        "free_fall": ff,
        "eq128_terms_relative_to_flat": terms,
        "derivative_scale_estimate": der,
        "normal_neighborhood": riemann_scale() | {"sampling_extent_2T": 2 * T},
        "label": "first-order estimate: Kontou and Olum leave terms second order in the curvature unbounded",
        "static_zero_mode": zero_mode_exact()
        | {"numerical_slope_optical": static_radial_slope(), "mutant_no_lapse_slope": static_radial_slope(lapse=False)},
    }


def validate(res: dict[str, Any]) -> None:
    g = res["gaussian_eq130_reproduced"]
    for got, want in zip(g, KO_GAUSSIAN_EQ130, strict=True):
        require(abs(got - want) <= 0.006 * want + 0.006, f"Gaussian calibration {got} against eq. (130) {want}")
    ff = res["free_fall"]
    require(abs(ff["half_width_T_r0_over_c"] - 0.01163234) < 5e-9, f"half width moved: {ff['half_width_T_r0_over_c']}")
    require(abs(ff["window_mean_density_over_throat_minus_1"] + 19.61e-6) < 0.02e-6, f"window mean moved: {ff}")
    require(
        abs(ff["window_mean_density_over_throat_minus_1"] / ff["leading_order_prediction_k_mean_t2"] - 1) < 1e-3,
        f"window mean departs from its t^2 term: {ff}",
    )
    require(abs(ff["ricci_first_order_relative"] - 3.60e-6) < 0.01e-6, f"first-order Ricci term moved: {ff}")
    require(ff["ricci_first_order_relative"] < ff["r_max_envelope_relative"], "exact term exceeds its envelope")
    t = res["eq128_terms_relative_to_flat"]
    require(max(abs(t["r2_J3_J4"]), abs(t["r3_J5_J6_J7"])) < 1e-6, f"derivative terms not small: {t}")
    nn = res["normal_neighborhood"]
    require(nn["sampling_extent_2T"] < 0.1 * nn["conjugate_distance_r0"], f"window not inside the normal scale: {nn}")
    z = res["static_zero_mode"]
    require(abs(z["slope_optical"] - ZERO_MODE_SLOPE) < 1e-11, f"exact slope moved: {z}")
    require(abs(z["numerical_slope_optical"] - z["slope_optical"]) < 1e-8, f"static solver misses the zero mode: {z}")
    require(abs(z["mutant_no_lapse_slope"] - z["slope_optical"]) > 1e-2, f"no-lapse mutant passed: {z}")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    args = parser.parse_args()
    res = build_result()
    validate(res)
    text = json.dumps(res, indent=1, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
    elif args.check is not None:
        require(args.check.read_text(encoding="utf-8") == text, f"byte mismatch against {args.check}")
        print(f"cataldo_qi_compact check: PASS ({args.check})")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
