"""Enclosure of the zero-energy Wronskian of the even problem, and of the neutral stiffness C*.

The even equation of outer_potential_exact.py in the areal variable rho = r - 1 reads u'' = Q u on rho > 0, with
Q = s^2 (3 rho + 4) / (9 rho) + V_r(rho; C) and V_r = N(rho; C) / D(rho) exact (outer-potential-exact.json, key V_rho),
D = 576 rho^2 (rho + 1)^2 (3 rho + 4)^2. At s = 0 the equation is u'' = V_r u, and the script encloses three series
solutions in ball arithmetic (python-flint, PREC bits):

1. Throat. rho = 0 is a regular singular point: rho^2 Q -> 5/16, so the exponents are -1/4 and 5/4, which differ by
   3/2 and admit no logarithm. The even mode X(y), analytic in y^2 = rho with X(0) != 0, is u_e = rho^(-1/4) S(rho),
   S = sum a_n rho^n, a_0 = 1, with n (n - 3/2) a_n = sum_{k=1}^n p_k a_(n-k) and p_k the Taylor coefficients of
   P_0 = rho^2 Q. The nearest other singular point is rho = -1, so S converges for |rho| < 1.
2. Bridge. A Taylor basis at the regular point c (Q analytic for |rho - c| < c) carries (u, u') from rho_a to rho_b.
   Its Wronskian is exactly 1, so the inverse of the basis matrix is its adjugate.
3. Infinity. At s = 0 the point rho = infinity is a regular singular point as well: rho^2 V_r is analytic in t = 1/rho
   for |t| < 3/4 (the poles rho = -1, -4/3 sit at t = -1, -3/4; the series runs on |t| <= T_INF), with value
   V_inf = (C^2 - 8 C + 384) / 64 at t = 0.
   The decaying solution is u_d = rho^(1/2 - mu) sum c_n t^n, mu = sqrt(V_inf + 1/4), c_0 = 1, with
   n (n + 2 mu) c_n = sum_{k=1}^n pi_k c_(n-k). The factor n + 2 mu has no zero, so the series has no resonance.

Tail bounds. If |p_k| <= M R^-k for every k (Cauchy, with M the ball-arithmetic maximum of |P| on |z| = R) and
B_n = max_{j <= n} |a_j| R^j, the recursion gives |a_n| R^n <= M B_(n-1) / (n - 3/2) for the throat series. Once
n - 3/2 >= M, B_n stays at B_N. The Taylor recursion m (m - 1) b_m = sum_j q_j b_(m-2-j) gives
|b_m| R^m <= R^2 M B_(m-2) / m, and the infinity recursion gives the factor M / (n + 2 Re mu). The tail of each
series at |z| = r < R is then at most B_N q^(N+1) / (1 - q), q = r / R, and its derivative tail is at most
(B_N / r) q^(N+1) ((N+1) - N q) / (1 - q)^2. Every bound is formed in ball arithmetic from exact q, r and R and
rounded up once.

Scope of the controls. The junction controls test the truncation and the tails of the three series against one
another; an error in the equation itself solves a different equation consistently and passes them. The equation
rests on the exact parse of outer-potential-exact.json, checked term by term against D and the leading coefficient
of N, and the record states that dependence.

The Wronskian W(C) = u_e u_d' - u_e' u_d is constant in rho, because the equation has no first-derivative term. It is
real and continuous in real C, and it vanishes exactly when the zero-energy even solution regular at the throat decays
at infinity, which is the neutral stiffness C* where the real growing root s^2 crosses zero. A rigorous sign change of
W over a C interval therefore encloses C*. The winding of W around a circle in the complex C plane, certified by ball
evaluations on arcs, counts the zeros of W inside it and proves that the zero is unique there.

Usage: $PYTHON threshold_wronskian.py --self-test | --out FILE
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import flint
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

from parallel import ordered_map, workers  # noqa: E402

PREC = 192
TOL = 2.0**-110
RHO_A = (flint.fmpq(1, 2), flint.fmpq(3, 5))
CENTER = flint.fmpq(5, 4)
RHO_B = (flint.fmpq(2), flint.fmpq(9, 4))
R_THROAT = flint.fmpq(9, 10)
R_CENTER = flint.fmpq(23, 20)
T_INF = flint.fmpq(3, 5)
ARCS = 512
N_MAX = 4000
C_SOLVER = flint.fmpq(32770230, 10000000)
C_START = (flint.fmpq(327, 100), flint.fmpq(3285, 1000))
BRACKET_WIDTH = flint.fmpq(1, 10**12)
DISK_RADIUS = flint.fmpq(1, 20)
DISK_ARCS = 64
MAX_ARC_ROUNDS = 12
# Real intervals around the disk, with the sign W must keep there; the disk covers [13/4, 33/10].
EXCLUDE = (
    (flint.fmpq(16, 5), flint.fmpq(13, 4), -1),
    (flint.fmpq(33, 10), flint.fmpq(10), 1),
)
EXCLUDE_DEPTH = 16


def require(ok: bool, msg: str) -> None:
    if not ok:
        raise SystemExit(f"threshold_wronskian: {msg}")


def up(x: Any) -> float:
    """A float at or above every point of the arb x: its exact upper endpoint, rounded to a double and moved up one
    ulp; inf when x is not finite."""
    a = flint.arb(x)
    if not a.is_finite():
        return math.inf
    return math.nextafter(float(a.upper()), math.inf)


def down(x: Any) -> float:
    """A float at or below every point of the arb x; -inf when x is not finite."""
    a = flint.arb(x)
    if not a.is_finite():
        return -math.inf
    return math.nextafter(float(a.lower()), -math.inf)


def interval(x: Any) -> list[float]:
    """Outward float endpoints [lo, hi] of the arb x, for the record."""
    return [down(x), up(x)]


# ---------------------------------------------------------------------------- exact equation


def potential() -> tuple[list[tuple[flint.fmpq, flint.fmpq, flint.fmpq]], list[flint.fmpq]]:
    """N(rho; C) as [(a2, a1, a0)] per power of rho (coefficient a2 C^2 + a1 C + a0), and D(rho) as exact
    coefficients."""
    rec = json.loads((HERE / "outer-potential-exact.json").read_text())
    rho, c = sp.symbols("rho C")
    num, den = sp.fraction(sp.together(sp.sympify(rec["V_rho"], locals={"rho": rho, "C": c})))
    pn, pd = sp.Poly(num, rho), sp.Poly(den, rho)

    def q(x: Any) -> flint.fmpq:
        r = sp.Rational(x)
        return flint.fmpq(int(r.p), int(r.q))

    nterms = []
    for i in range(pn.degree() + 1):
        cc = sp.Poly(pn.coeff_monomial(rho**i), c)
        require(cc.degree() <= 2, "N is not quadratic in C")
        nterms.append((q(cc.coeff_monomial(c**2)), q(cc.coeff_monomial(c)), q(cc.coeff_monomial(1))))
    dterms = [q(pd.coeff_monomial(rho**i)) for i in range(pd.degree() + 1)]
    expected = sp.Poly(sp.expand(576 * rho**2 * (rho + 1) ** 2 * (3 * rho + 4) ** 2), rho)
    require(
        dterms == [q(expected.coeff_monomial(rho**i)) for i in range(7)], "D is not 576 rho^2 (rho+1)^2 (3 rho+4)^2"
    )
    require(len(nterms) == 5, "N is not of degree 4 in rho")
    require(nterms[0] == (0, 0, 2880), "rho^2 V_r at the throat is not 5/16")
    # N_4 / D_6 = (C^2 - 8 C + 384) / 64 = V_inf.
    require(nterms[4] == (81, -648, 31104), "the leading coefficient of N does not give V_inf")
    return nterms, dterms


def numerator_positive_above() -> flint.fmpq:
    """The least c_min with every rho-coefficient of N positive for real C > c_min: each quadratic coefficient has a
    positive leading term and a negative discriminant, and each linear one is positive above its root. Then V_r > 0
    for rho > 0 and C > c_min."""
    c_min: flint.fmpq | None = None
    for a2, a1, a0 in TERMS[0]:
        if a2 != 0:
            require(a2 > 0 and a1 * a1 - 4 * a2 * a0 < 0, "a quadratic coefficient of N changes sign")
        elif a1 != 0:
            require(a1 > 0, "a linear coefficient of N decreases in C")
            root = -a0 / a1
            c_min = root if c_min is None or root > c_min else c_min
        else:
            require(a0 > 0, "a constant coefficient of N is not positive")
    if c_min is None:
        raise SystemExit("threshold_wronskian: N has no linear coefficient")
    return c_min


TERMS = potential()


def num_coeffs(nterms: list[Any], c: flint.acb) -> list[flint.acb]:
    return [flint.acb(a2) * c * c + flint.acb(a1) * c + flint.acb(a0) for a2, a1, a0 in nterms]


def poly_eval(coef: list[flint.acb], z: flint.acb) -> flint.acb:
    v = flint.acb(0)
    for a in reversed(coef):
        v = v * z + a
    return v


def poly_shift(coef: list[flint.acb], c: flint.acb) -> list[flint.acb]:
    """Coefficients of p(c + x)."""
    out = [flint.acb(0)] * len(coef)
    for a in reversed(coef):
        out = [out[0] * c + a] + [out[k] * c + out[k - 1] for k in range(1, len(coef))]
    return out


def poly_add(a: list[flint.acb], b: list[flint.acb]) -> list[flint.acb]:
    n = max(len(a), len(b))
    return [(a[k] if k < len(a) else flint.acb(0)) + (b[k] if k < len(b) else flint.acb(0)) for k in range(n)]


def poly_mul(a: list[flint.acb], b: list[flint.acb]) -> list[flint.acb]:
    out = [flint.acb(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def poly_centered(coef: list[flint.acb], zm: flint.acb, r: flint.arb) -> flint.acb:
    """p(z) over |z - zm| <= r: the shifted coefficients at zm, with the terms of order >= 1 bounded by sum |c_k| r^k
    in ball arithmetic. Horner on the whole ball would multiply the large, cancelling coefficients by the full ball
    and widen it past use."""
    sh = poly_shift(coef, zm)
    total = flint.arb(0)
    for k in range(1, len(sh)):
        total += flint.arb(abs(sh[k]).upper()) * r**k
    bound = up(total)
    return sh[0] + flint.acb(flint.arb(0, bound), flint.arb(0, bound))


def fmpq_shift(coef: list[flint.fmpq], c: flint.fmpq) -> list[flint.fmpq]:
    out = [flint.fmpq(0)] * len(coef)
    for a in reversed(coef):
        out = [out[0] * c + a] + [out[k] * c + out[k - 1] for k in range(1, len(coef))]
    return out


_INVERSE: dict[tuple[str, ...], list[flint.fmpq]] = {}


def inverse_series(den: list[flint.fmpq], c: flint.fmpq, n: int) -> list[flint.fmpq]:
    """Exact Taylor coefficients of 1 / den at c, cached per (den, c). The denominators are free of s and C, so the
    division runs in rationals: the same recurrence in ball arithmetic widens the radii geometrically in the order,
    at the rate of the root of 1 - sum |b_j / b_0| x^j."""
    key = tuple(str(x) for x in den) + (str(c),)
    q = _INVERSE.get(key, [])
    if len(q) >= n:
        return q[:n]
    b = fmpq_shift(den, c)
    require(b[0] != 0, "denominator vanishes at the expansion point")
    inv = 1 / b[0]
    q = list(q)
    for k in range(len(q), n):
        s = flint.fmpq(1) if k == 0 else flint.fmpq(0)
        for j in range(1, min(k, len(b) - 1) + 1):
            s -= b[j] * q[k - j]
        q.append(s * inv)
    _INVERSE[key] = q
    return q


class Equation:
    """The exact even equation at one (s, C), with s and C complex balls. Each function the series need is a
    numerator polynomial (balls, ascending) over a denominator polynomial free of s and C (exact rationals)."""

    def __init__(self, s: flint.acb, c: flint.acb, terms: tuple[list[Any], list[Any]]) -> None:
        self.s2 = s * s
        num = num_coeffs(terms[0], c)
        den = list(terms[1])
        den1, den2 = den[1:], den[2:]
        a1 = [flint.acb(x) for x in den1]
        a2 = [flint.acb(x) for x in den2]
        # rho^2 Q = s^2 (4 rho + 3 rho^2) / 9 + N / D2, D2 = D / rho^2.
        self.p0_rat = (poly_add(num, poly_mul([flint.acb(0), self.s2 * 4 / 9, self.s2 * 3 / 9], a2)), den2)
        # Q = (s^2 (3 rho + 4) (D / rho) / 9 + N) / D.
        self.q_rat = (poly_add(num, poly_mul([self.s2 * 4 / 9, self.s2 * 3 / 9], a1)), den)
        # rho^2 V_r in t = 1 / rho: (sum n_i t^(4 - i)) / (sum d_i t^(6 - i)), s = 0 only.
        self.pinf_rat = ([num[len(num) - 1 - i] for i in range(len(num))], [den[6 - i] for i in range(5)])

    @staticmethod
    def value(rat: tuple[list[flint.acb], list[flint.fmpq]], z: flint.acb) -> flint.acb:
        return poly_eval(rat[0], z) / poly_eval([flint.acb(x) for x in rat[1]], z)

    @staticmethod
    def series(rat: tuple[list[flint.acb], list[flint.fmpq]], c: flint.fmpq, n: int) -> list[flint.acb]:
        """Taylor coefficients at the rational point c: the shifted numerator convolved with the exact inverse
        series."""
        top = poly_shift(rat[0], flint.acb(c))
        inv = inverse_series(rat[1], c, n)
        return [
            sum((top[i] * flint.acb(inv[k - i]) for i in range(min(k, len(top) - 1) + 1)), flint.acb(0))
            for k in range(n)
        ]


def circle_max(rat: tuple[list[flint.acb], list[flint.fmpq]], center: flint.acb, radius: flint.fmpq) -> float:
    """Upper bound of |num / den| on |z - center| = radius: centered forms at the midpoints of ARCS arcs, each arc
    inside the disk of radius R pi / ARCS about its midpoint."""
    best = 0.0
    two_pi = 2 * flint.arb.pi()
    # The arc of angle 2 pi / ARCS lies within its chord-length R pi / ARCS of the midpoint; the ball is taken as
    # the upper endpoint of that length.
    r = flint.arb(up(flint.arb(radius) * flint.arb.pi() / ARCS))
    den = [flint.acb(x) for x in rat[1]]
    for j in range(ARCS):
        zm = (
            center
            + flint.acb(radius) * flint.acb(0, (flint.arb(j) + flint.arb(flint.fmpq(1, 2))) * two_pi / ARCS).exp()
        )
        top = abs(poly_centered(rat[0], zm, r))
        bottom = abs(poly_centered(den, zm, r))
        require(bottom > 0 and top.is_finite(), "denominator not bounded away from zero on an arc")
        best = max(best, up(flint.arb(top.upper()) / flint.arb(bottom.lower())))
    return best


# ---------------------------------------------------------------------------- series solutions


def terms_needed(q: float, threshold: float) -> int:
    n = math.ceil(math.log(TOL) / math.log(q)) + 8
    n = max(n, math.ceil(threshold) + 2)
    require(n <= N_MAX, f"series needs {n} terms")
    return n


def scaled_max(coef: list[flint.acb], radius: flint.fmpq) -> flint.arb:
    """B_N = max_j |c_j| R^j, as an upper bound in ball arithmetic."""
    rr = flint.arb(radius)
    return flint.arb(max(up(abs(c) * rr**j) for j, c in enumerate(coef)))


def tail(b_n: flint.arb, q: flint.fmpq, r: flint.fmpq, n: int) -> tuple[float, float]:
    """Value and derivative tails beyond order n at |z| = r = q R, in ball arithmetic and rounded up."""
    qb = flint.arb(q)
    t0 = b_n * qb ** (n + 1) / (1 - qb)
    t1 = (b_n / flint.arb(r)) * qb ** (n + 1) * ((n + 1) - n * qb) / (1 - qb) ** 2
    return up(t0), up(t1)


def throat_series(eq: Equation, rho: flint.fmpq, bad: bool = False) -> tuple[flint.acb, flint.acb, dict[str, Any]]:
    """(u_e, u_e') at rho in (0, R_THROAT); bad adds 1e-6 to a_1 (a known-bad control)."""
    m = circle_max(eq.p0_rat, flint.acb(0), R_THROAT)
    qx = rho / R_THROAT
    q = float(qx)
    n = terms_needed(q, m + 1.5)
    p = eq.series(eq.p0_rat, flint.fmpq(0), n + 1)
    a = [flint.acb(1)]
    for k in range(1, n + 1):
        s = sum((p[j] * a[k - j] for j in range(1, k + 1)), flint.acb(0))
        a.append(s / (flint.acb(k) * (flint.acb(k) - flint.acb(flint.fmpq(3, 2)))))
    if bad:
        a[1] += flint.acb(flint.fmpq(1, 10**6))
    t0, t1 = tail(scaled_max(a, R_THROAT), qx, rho, n)
    z = flint.acb(rho)
    s_val = poly_eval(a, z)
    s_der = poly_eval([a[k] * k for k in range(1, n + 1)], z)
    s_val += flint.acb(flint.arb(0, t0), flint.arb(0, t0))
    s_der += flint.acb(flint.arb(0, t1), flint.arb(0, t1))
    lam = flint.acb(flint.fmpq(-1, 4))
    zl = z**lam
    u = zl * s_val
    du = zl * (lam * s_val / z + s_der)
    return u, du, {"terms": n, "M": m, "q": q, "tail": t0}


def taylor_basis(eq: Equation, c: flint.fmpq, x: flint.fmpq) -> tuple[list[list[flint.acb]], dict[str, Any]]:
    """Basis matrix [[phi1, phi2], [phi1', phi2']] at c + x for the Taylor basis at c (phi1 = 1, phi2' = 1 there)."""
    cc = flint.acb(c)
    m = circle_max(eq.q_rat, cc, R_CENTER)
    ax = x if x >= 0 else -x
    qx = ax / R_CENTER
    q = float(qx)
    n = terms_needed(q, up(flint.arb(R_CENTER) ** 2 * flint.arb(m)))
    qs = eq.series(eq.q_rat, c, n + 1)
    cols = []
    info = {"terms": n, "M": m, "q": q}
    for init in ((flint.acb(1), flint.acb(0)), (flint.acb(0), flint.acb(1))):
        b = [init[0], init[1]]
        for k in range(n - 1):
            s = sum((qs[j] * b[k - j] for j in range(k + 1)), flint.acb(0))
            b.append(s / ((k + 2) * (k + 1)))
        t0, t1 = tail(scaled_max(b, R_CENTER), qx, ax, n)
        z = flint.acb(x)
        v = poly_eval(b, z) + flint.acb(flint.arb(0, t0), flint.arb(0, t0))
        d = poly_eval([b[k] * k for k in range(1, n + 1)], z) + flint.acb(flint.arb(0, t1), flint.arb(0, t1))
        cols.append((v, d))
    return [[cols[0][0], cols[1][0]], [cols[0][1], cols[1][1]]], info


def infinity_series(eq: Equation, rho: flint.fmpq, bad: bool = False) -> tuple[flint.acb, flint.acb, dict[str, Any]]:
    """(u_d, u_d') at rho > 1 / T_INF for s = 0; bad adds 1e-6 to c_1 (a known-bad control)."""
    require(eq.s2 == flint.acb(0), "the infinity series holds at s = 0 only")
    m = circle_max(eq.pinf_rat, flint.acb(0), T_INF)
    t = 1 / rho
    qx = t / T_INF
    q = float(qx)
    v_inf = eq.value(eq.pinf_rat, flint.acb(0))
    mu = (v_inf + flint.acb(flint.fmpq(1, 4))).sqrt()
    mu_lo = down(mu.real)
    require(mu_lo > 0, "mu is not positive")
    n = terms_needed(q, m - 2 * mu_lo)
    pi = eq.series(eq.pinf_rat, flint.fmpq(0), n + 1)
    cs = [flint.acb(1)]
    for k in range(1, n + 1):
        s = sum((pi[j] * cs[k - j] for j in range(1, k + 1)), flint.acb(0))
        cs.append(s / (flint.acb(k) * (flint.acb(k) + 2 * mu)))
    if bad:
        cs[1] += flint.acb(flint.fmpq(1, 10**6))
    b_n = scaled_max(cs, T_INF)
    qb = flint.arb(qx)
    t0 = up(b_n * qb ** (n + 1) / (1 - qb))
    # sum (sigma - n) c_n t^n: |sigma - n| <= (|sigma| + 1) n for n >= 1, so its tail is at most (|sigma| + 1) times
    # the tail of sum n c_n t^n, which is at most B_N q^(N+1) ((N+1) - N q) / (1 - q)^2.
    sigma = flint.acb(flint.fmpq(1, 2)) - mu
    sig_abs = flint.arb(abs(sigma).upper())
    t1 = up((sig_abs + 1) * b_n * qb ** (n + 1) * ((n + 1) - n * qb) / (1 - qb) ** 2)
    zt = flint.acb(t)
    sv = poly_eval(cs, zt) + flint.acb(flint.arb(0, t0), flint.arb(0, t0))
    sd = poly_eval([(sigma - k) * cs[k] for k in range(n + 1)], zt) + flint.acb(flint.arb(0, t1), flint.arb(0, t1))
    z = flint.acb(rho)
    zs = z**sigma
    return zs * sv, zs * sd / z, {"terms": n, "M": m, "q": q, "mu": interval(mu.real)}


def wronskian(
    c: flint.acb, rho_a: flint.fmpq = RHO_A[0], rho_b: flint.fmpq = RHO_B[0], bad: str | None = None
) -> tuple[flint.acb, dict[str, Any]]:
    """W(C) = u_e u_d' - u_e' u_d at s = 0: throat series at rho_a, Taylor bridge to rho_b, infinity series at rho_b.
    bad is None, "throat" or "infinity" (known-bad controls)."""
    eq = Equation(flint.acb(0), c, TERMS)
    ue, due, i_throat = throat_series(eq, rho_a, bad == "throat")
    phi_a, i_a = taylor_basis(eq, CENTER, rho_a - CENTER)
    phi_b, i_b = taylor_basis(eq, CENTER, rho_b - CENTER)
    # (u, u') at the center = adj(Phi_a) (u, u')(rho_a), since det Phi_a = 1.
    w0 = phi_a[1][1] * ue - phi_a[0][1] * due
    w1 = -phi_a[1][0] * ue + phi_a[0][0] * due
    ub = phi_b[0][0] * w0 + phi_b[0][1] * w1
    dub = phi_b[1][0] * w0 + phi_b[1][1] * w1
    ud, dud, i_inf = infinity_series(eq, rho_b, bad == "infinity")
    return ub * dud - dub * ud, {"throat": i_throat, "bridge_a": i_a, "bridge_b": i_b, "infinity": i_inf}


def junctions(c: flint.acb) -> tuple[flint.acb, dict[str, Any]]:
    """W at the base junctions, checked against a second throat junction and a second infinity junction; info keeps
    the real parts of both alternates."""
    w, info = wronskian(c)
    w_a, _ = wronskian(c, rho_a=RHO_A[1])
    w_b, _ = wronskian(c, rho_b=RHO_B[1])
    require(w.overlaps(w_a) and w.overlaps(w_b), f"junction control failed at C = {c}")
    info["W_real_alt_throat"] = interval(w_a.real)
    info["W_real_alt_infinity"] = interval(w_b.real)
    return w, info


def pack(x: flint.arb) -> tuple[int, int, int, int]:
    """The exact midpoint and radius of x as integer mantissas and exponents, for transfer between processes."""
    mm, me = x.mid().man_exp()
    rm, re = x.rad().man_exp()
    return int(mm), int(me), int(rm), int(re)


def unpack(p: tuple[int, int, int, int]) -> flint.arb:
    two = flint.arb(2)
    mid = flint.arb(flint.fmpz(p[0])) * two ** p[1]
    radius = flint.arb(flint.fmpz(p[2])) * two ** p[3]
    return mid + flint.arb(0, up(radius))


def rad(w: flint.acb) -> float:
    """An upper bound of the distance from the midpoint of w to any point of w."""
    return up(flint.arb(up(w.real.rad())) + flint.arb(up(w.imag.rad())))


def sign_of(c: flint.fmpq) -> int:
    w, _ = junctions(flint.acb(c))
    require(w.imag.contains(0), "W at real C has a nonzero imaginary part")
    if w.real > 0:
        return 1
    if w.real < 0:
        return -1
    raise SystemExit(f"threshold_wronskian: sign of W undecided at C = {c}")


def sign_item(c: str) -> int:
    """Sign of W(0; C) at the rational C, 0 when the enclosure leaves it undecided (a worker item)."""
    flint.ctx.prec = PREC
    try:
        return sign_of(flint.fmpq(c))
    except SystemExit:
        return 0


def decided(sign: int, c: flint.fmpq) -> int:
    if sign == 0:
        raise SystemExit(f"threshold_wronskian: sign of W undecided at C = {c}")
    return sign


def bracket() -> dict[str, Any]:
    """Bisection of the start interval to BRACKET_WIDTH. Each round evaluates the signs at every dyadic point of a
    subtree of depth BRACKET_DEPTH through parallel.py and then takes the bisection steps those signs decide, so the
    bracket and the round count equal those of one-point bisection."""
    lo, hi = C_START
    ends = ordered_map(sign_item, [str(lo), str(hi)], min_items=1)
    s_lo, s_hi = (decided(s, c) for s, c in zip(ends, (lo, hi), strict=True))
    require(s_lo != s_hi, "no sign change on the start interval")
    depth = max(1, (workers() + 1).bit_length() - 1)
    rounds = 0
    while hi - lo > BRACKET_WIDTH:
        base, width, parts = lo, hi - lo, 2**depth
        points = [base + width * flint.fmpq(k, parts) for k in range(1, parts)]
        signs = ordered_map(sign_item, [str(p) for p in points], min_items=1)
        a, b = 0, parts
        while b - a > 1 and hi - lo > BRACKET_WIDTH:
            m = (a + b) // 2
            mid = (lo + hi) / 2
            require(mid == points[m - 1], "subtree point off the bisection path")
            if decided(signs[m - 1], mid) == s_lo:
                lo, a = mid, m
            else:
                hi, b = mid, m
            rounds += 1
    return {
        "lo": str(lo),
        "hi": str(hi),
        "lo_float": down(flint.arb(lo)),
        "hi_float": up(flint.arb(hi)),
        "sign_lo": s_lo,
        "rounds": rounds,
    }


def disk_point(item: tuple[str, str, str, str]) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int]]:
    """W at C = center + radius exp(2 pi i theta) for theta in the ball [a, b] (a point when a = b), packed."""
    flint.ctx.prec = PREC
    center, radius, a, b = (flint.fmpq(x) for x in item)
    theta = flint.arb((a + b) / 2, (b - a) / 2) if a != b else flint.arb(a)
    c = flint.acb(center) + flint.acb(radius) * flint.acb(0, theta * 2 * flint.arb.pi()).exp()
    w, _ = wronskian(c)
    return pack(w.real), pack(w.imag)


def unpack_acb(p: tuple[tuple[int, int, int, int], tuple[int, int, int, int]]) -> flint.acb:
    return flint.acb(unpack(p[0]), unpack(p[1]))


def disk_winding(center: flint.fmpq, radius: flint.fmpq) -> dict[str, Any]:
    """Zeros of W in |C - center| < radius, by a certified winding: on every arc the ball enclosure of W satisfies
    |mid| > 2 rad, so W stays in a sector of half-angle below pi/6, the ratio W(end) / W(start) has positive real
    part, and the change of arg W over the arc is its principal argument. mu^2 = 6 + (C - 4)^2 / 64 has positive real
    part on the disk for radius < 1, so the series and W are holomorphic there."""
    require(radius < 1, "the disk leaves the region where Re mu^2 > 0 is shown")
    two_pi = 2 * flint.arb.pi()
    arcs = [(flint.fmpq(j, DISK_ARCS), flint.fmpq(j + 1, DISK_ARCS)) for j in range(DISK_ARCS)]
    margin = math.inf
    for _ in range(MAX_ARC_ROUNDS):
        vals = ordered_map(disk_point, [(str(center), str(radius), str(a), str(b)) for a, b in arcs], min_items=1)
        new: list[tuple[flint.fmpq, flint.fmpq]] = []
        for (a, b), packed in zip(arcs, vals, strict=True):
            w = unpack_acb(packed)
            mod = down(abs(w.mid()))
            if mod > 2 * rad(w):
                new.append((a, b))
                margin = min(margin, mod / rad(w))
            else:
                m = (a + b) / 2
                new.extend([(a, m), (m, b), (flint.fmpq(-1), flint.fmpq(-1))])
        if all(a >= 0 for a, _ in new):
            arcs = new
            break
        arcs = [ab for ab in new if ab[0] >= 0]
    else:
        raise SystemExit("threshold_wronskian: arc refinement incomplete")
    points = sorted({a for a, _ in arcs} | {b for _, b in arcs})
    pvals = ordered_map(disk_point, [(str(center), str(radius), str(p), str(p)) for p in points], min_items=1)
    values = {p: unpack_acb(v) for p, v in zip(points, pvals, strict=True)}
    total = flint.arb(0)
    for a, b in arcs:
        ratio = values[b] / values[a]
        require(ratio.real > 0, "an endpoint ratio leaves the right half-plane")
        total += ratio.arg()
    turns = total / two_pi
    n = round(float(turns.mid()))
    require(turns.contains(n) and not turns.contains(n - 1) and not turns.contains(n + 1), "winding undecided")
    return {
        "center": str(center),
        "radius": str(radius),
        "arcs": len(arcs),
        "zeros": n,
        "turns": interval(turns),
        "min_arc_margin": margin,
    }


def exclusion_item(item: tuple[str, str, int]) -> tuple[str, str, int, str]:
    """Sign of W over the real ball [lo, hi]: the item's sign when W excludes zero with that sign, "split" when the
    ball is undecided, "wrong" when W has the opposite sign."""
    flint.ctx.prec = PREC
    lo, hi = flint.fmpq(item[0]), flint.fmpq(item[1])
    try:
        w, _ = wronskian(flint.acb(flint.arb((lo + hi) / 2, (hi - lo) / 2)))
    except SystemExit:
        return item[0], item[1], item[2], "split"
    if item[2] * w.real > 0:
        return item[0], item[1], item[2], "ok"
    if item[2] * w.real < 0:
        return item[0], item[1], item[2], "wrong"
    return item[0], item[1], item[2], "split"


def real_exclusion() -> dict[str, Any]:
    """W(C) != 0 on the real intervals EXCLUDE with the stated signs, by real C balls bisected breadth-first up to
    EXCLUDE_DEPTH."""
    pending = [(str(lo), str(hi), sign) for lo, hi, sign in EXCLUDE]
    balls = 0
    depth = 0
    while pending:
        require(depth <= EXCLUDE_DEPTH, f"undecided after depth {EXCLUDE_DEPTH}: {pending[:3]}")
        nxt: list[tuple[str, str, int]] = []
        for lo, hi, sign, verdict in ordered_map(exclusion_item, pending, min_items=1):
            require(verdict != "wrong", f"W has the opposite sign on [{lo}, {hi}]")
            if verdict == "ok":
                balls += 1
            else:
                mid = (flint.fmpq(lo) + flint.fmpq(hi)) / 2
                nxt.extend([(lo, str(mid), sign), (str(mid), hi, sign)])
        pending = nxt
        depth += 1
    return {
        "intervals": [[str(lo), str(hi), sign] for lo, hi, sign in EXCLUDE],
        "balls": balls,
        "depth": depth - 1,
    }


def self_test() -> None:
    """Junction controls at C = 16/5 must pass, and each known-bad series must fail its junction."""
    flint.ctx.prec = PREC
    c = flint.acb(flint.fmpq(16, 5))
    w, info = junctions(c)
    bad_t = wronskian(c, bad="throat")[0], wronskian(c, rho_a=RHO_A[1], bad="throat")[0]
    bad_i = wronskian(c, bad="infinity")[0], wronskian(c, rho_b=RHO_B[1], bad="infinity")[0]
    require(not bad_t[0].overlaps(bad_t[1]), "the perturbed throat series passed its junction control")
    require(not bad_i[0].overlaps(bad_i[1]), "the perturbed infinity series passed its junction control")
    # A tail of order 4000 at q = 5/9 lies near 1e-1021, below the double range; its bound must stay positive.
    t0, t1 = tail(flint.arb(1), flint.fmpq(5, 9), flint.fmpq(1, 2), 4000)
    require(t0 > 0 and t1 > 0, "a tail bound underflowed to zero")
    x = flint.arb(flint.fmpq(1, 3)) + flint.arb(0, 1e-40)
    require(unpack(pack(x)).contains(x), "pack and unpack lose the ball")
    require(numerator_positive_above() == flint.fmpq(-74, 3), "the positivity bound of N moved")
    print(
        "self-test ok",
        float(w.real.mid()),
        rad(w),
        {k: v["terms"] for k, v in info.items() if isinstance(v, dict)},
        {k: round(v["M"], 3) for k, v in info.items() if isinstance(v, dict)},
    )


def control_item(c: str) -> dict[str, Any]:
    flint.ctx.prec = PREC
    w, info = junctions(flint.acb(flint.fmpq(c)))
    return {"C": c, "W_real": interval(w.real), "W_imag": interval(w.imag), "series": info}


def build() -> dict[str, Any]:
    flint.ctx.prec = PREC
    br = bracket()
    controls = ordered_map(control_item, [str(c) for c in (flint.fmpq(16, 5), C_SOLVER, flint.fmpq(10))], min_items=1)
    lo_exact = flint.fmpq(br["lo"])
    center = flint.fmpq(int(lo_exact * 10**8 + flint.fmpq(1, 2)), 10**8)
    require(center - DISK_RADIUS <= EXCLUDE[0][1] and EXCLUDE[1][0] <= center + DISK_RADIUS, "the disk misses a gap")
    disk = disk_winding(center, DISK_RADIUS)
    exclusion = real_exclusion()
    return {
        "method": {
            "PREC": PREC,
            "RHO_A": [str(r) for r in RHO_A],
            "CENTER": str(CENTER),
            "RHO_B": [str(r) for r in RHO_B],
            "R_THROAT": str(R_THROAT),
            "R_CENTER": str(R_CENTER),
            "T_INF": str(T_INF),
            "ARCS": ARCS,
            "TOL": TOL,
            "EXCLUDE_DEPTH": EXCLUDE_DEPTH,
            "flint": flint.__version__,
            "sympy": sp.__version__,
            "python": sys.version.split()[0],
        },
        "bracket": br,
        "solver_C_star": str(C_SOLVER),
        "solver_offset": [
            down(flint.arb(flint.fmpq(br["lo"]) - C_SOLVER)),
            up(flint.arb(flint.fmpq(br["hi"]) - C_SOLVER)),
        ],
        "controls": controls,
        "disk": disk,
        "real_exclusion": exclusion,
        "numerator_positive_for_C_above": str(numerator_positive_above()),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    rec = build()
    text = json.dumps(rec, indent=1, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
