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
n - 3/2 >= M, B_n stays at B_N. The Taylor and infinity series obey the same bound with n + 2 and n + 2 mu in place of
n - 3/2 (the Taylor bound carries a factor R^2). The tail of each series at |z| = r < R is then at most
B_N q^(N+1) / (1 - q), q = r / R, and its derivative tail is at most (B_N / r) q^(N+1) ((N+1) - N q) / (1 - q)^2.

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


def require(ok: bool, msg: str) -> None:
    if not ok:
        raise SystemExit(f"threshold_wronskian: {msg}")


def up(x: Any) -> float:
    """An upper float of a nonnegative arb: the exact upper endpoint, rounded to a double and moved up one ulp."""
    return math.nextafter(float(flint.arb(x).upper()), math.inf)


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
        nterms.append((q(cc.coeff_monomial(c**2)), q(cc.coeff_monomial(c)), q(cc.coeff_monomial(1))))
    dterms = [q(pd.coeff_monomial(rho**i)) for i in range(pd.degree() + 1)]
    require(dterms[0] == 0 and dterms[1] == 0 and dterms[2] == 9216, "denominator is not 9216 rho^2 (1 + O(rho))")
    require(nterms[0] == (0, 0, 2880), "rho^2 V_r at the throat is not 5/16")
    return nterms, dterms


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


def series_div(a: list[flint.acb], b: list[flint.acb], n: int) -> list[flint.acb]:
    inv = 1 / b[0]
    q: list[flint.acb] = []
    for k in range(n):
        s = a[k] if k < len(a) else flint.acb(0)
        for j in range(1, min(k, len(b) - 1) + 1):
            s -= b[j] * q[k - j]
        q.append(s * inv)
    return q


def poly_add(a: list[flint.acb], b: list[flint.acb]) -> list[flint.acb]:
    n = max(len(a), len(b))
    return [(a[k] if k < len(a) else flint.acb(0)) + (b[k] if k < len(b) else flint.acb(0)) for k in range(n)]


def poly_mul(a: list[flint.acb], b: list[flint.acb]) -> list[flint.acb]:
    out = [flint.acb(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def poly_centered(coef: list[flint.acb], zm: flint.acb, r: float) -> flint.acb:
    """p(z) over |z - zm| <= r: the shifted coefficients at zm, with the terms of order >= 1 bounded by sum |c_k| r^k.
    Horner on the whole ball loses every digit here, since the coefficients reach 4e4 and cancel."""
    sh = poly_shift(coef, zm)
    bound = sum(up(abs(sh[k])) * r**k for k in range(1, len(sh)))
    return sh[0] + flint.acb(flint.arb(0, bound), flint.arb(0, bound))


def fmpq_shift(coef: list[flint.fmpq], c: flint.fmpq) -> list[flint.fmpq]:
    out = [flint.fmpq(0)] * len(coef)
    for a in reversed(coef):
        out = [out[0] * c + a] + [out[k] * c + out[k - 1] for k in range(1, len(coef))]
    return out


def inverse_series(den: list[flint.fmpq], c: flint.fmpq, n: int) -> list[flint.fmpq]:
    """Exact Taylor coefficients of 1 / den at c. The denominators are free of s and C, so the division runs in
    rationals: the same recurrence in ball arithmetic widens the radii about 4.5-fold per term (the root of
    1 - sum |b_j / b_0| x^j) and loses every digit by order 100."""
    b = fmpq_shift(den, c)
    require(b[0] != 0, "denominator vanishes at the expansion point")
    inv = 1 / b[0]
    q: list[flint.fmpq] = []
    for k in range(n):
        s = flint.fmpq(1) if k == 0 else flint.fmpq(0)
        for j in range(1, min(k, len(b) - 1) + 1):
            s -= b[j] * q[k - j]
        q.append(s * inv)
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
    r = float(radius) * math.pi / ARCS * (1 + 1e-9)
    for j in range(ARCS):
        zm = (
            center
            + flint.acb(radius) * flint.acb(0, (flint.arb(j) + flint.arb(flint.fmpq(1, 2))) * two_pi / ARCS).exp()
        )
        top = up(abs(poly_centered(rat[0], zm, r)))
        bottom = math.nextafter(float(abs(poly_centered([flint.acb(x) for x in rat[1]], zm, r)).lower()), 0.0)
        require(bottom > 0 and math.isfinite(top), "denominator not bounded away from zero on an arc")
        best = max(best, top / bottom * (1 + 1e-12))
    return best


# ---------------------------------------------------------------------------- series solutions


def terms_needed(q: float, threshold: float) -> int:
    n = math.ceil(math.log(TOL) / math.log(q)) + 8
    n = max(n, math.ceil(threshold) + 2)
    require(n <= N_MAX, f"series needs {n} terms")
    return n


def tail(b_n: float, q: float, r: float, n: int) -> tuple[float, float]:
    """Value and derivative tails beyond order n at |z| = r = q R."""
    t0 = b_n * q ** (n + 1) / (1 - q)
    t1 = (b_n / r) * q ** (n + 1) * ((n + 1) - n * q) / (1 - q) ** 2
    return t0 * (1 + 1e-12), t1 * (1 + 1e-12)


def throat_series(eq: Equation, rho: flint.fmpq, bad: bool = False) -> tuple[flint.acb, flint.acb, dict[str, Any]]:
    """(u_e, u_e') at rho in (0, R_THROAT); bad adds 1e-6 to a_1 (a known-bad control)."""
    m = circle_max(eq.p0_rat, flint.acb(0), R_THROAT)
    q = float(rho / R_THROAT)
    n = terms_needed(q, m + 1.5)
    p = eq.series(eq.p0_rat, flint.fmpq(0), n + 1)
    a = [flint.acb(1)]
    for k in range(1, n + 1):
        s = sum((p[j] * a[k - j] for j in range(1, k + 1)), flint.acb(0))
        a.append(s / (flint.acb(k) * (flint.acb(k) - flint.acb(flint.fmpq(3, 2)))))
    if bad:
        a[1] += flint.acb(flint.fmpq(1, 10**6))
    rr = float(R_THROAT)
    b_n = max(up(abs(a[j])) * rr**j for j in range(n + 1))
    t0, t1 = tail(b_n, q, float(rho), n)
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
    rr = float(R_CENTER)
    q = abs(float(x)) / rr
    n = terms_needed(q, rr * rr * m)
    qs = eq.series(eq.q_rat, c, n + 1)
    cols = []
    info = {"terms": n, "M": m, "q": q}
    for init in ((flint.acb(1), flint.acb(0)), (flint.acb(0), flint.acb(1))):
        b = [init[0], init[1]]
        for k in range(n - 1):
            s = sum((qs[j] * b[k - j] for j in range(k + 1)), flint.acb(0))
            b.append(s / ((k + 2) * (k + 1)))
        b_n = max(up(abs(b[j])) * rr**j for j in range(n + 1))
        t0, t1 = tail(b_n, q, abs(float(x)), n)
        z = flint.acb(x)
        v = poly_eval(b, z) + flint.acb(flint.arb(0, t0), flint.arb(0, t0))
        d = poly_eval([b[k] * k for k in range(1, n + 1)], z) + flint.acb(flint.arb(0, t1), flint.arb(0, t1))
        cols.append((v, d))
    return [[cols[0][0], cols[1][0]], [cols[0][1], cols[1][1]]], info


def infinity_series(eq: Equation, rho: flint.fmpq, bad: bool = False) -> tuple[flint.acb, flint.acb, dict[str, Any]]:
    """(u_d, u_d') at rho > 1 / T_INF for s = 0; bad adds 1e-6 to c_1 (a known-bad control)."""
    m = circle_max(eq.pinf_rat, flint.acb(0), T_INF)
    t = 1 / rho
    q = float(t / T_INF)
    v_inf = eq.value(eq.pinf_rat, flint.acb(0))
    mu = (v_inf + flint.acb(flint.fmpq(1, 4))).sqrt()
    mu_lo = float(mu.real.lower())
    require(mu_lo > 0, "mu is not positive")
    n = terms_needed(q, m - 2 * mu_lo)
    pi = eq.series(eq.pinf_rat, flint.fmpq(0), n + 1)
    cs = [flint.acb(1)]
    for k in range(1, n + 1):
        s = sum((pi[j] * cs[k - j] for j in range(1, k + 1)), flint.acb(0))
        cs.append(s / (flint.acb(k) * (flint.acb(k) + 2 * mu)))
    if bad:
        cs[1] += flint.acb(flint.fmpq(1, 10**6))
    tt = float(T_INF)
    b_n = max(up(abs(cs[j])) * tt**j for j in range(n + 1))
    t0 = b_n * q ** (n + 1) / (1 - q) * (1 + 1e-12)
    # sum (sigma - n) c_n t^n: |sigma - n| <= |sigma| + n, so its tail is at most (|sigma| + 1) times the tail of
    # sum n c_n t^n, which is at most B_N q^(N+1) ((N+1) - N q) / (1 - q)^2.
    sigma = flint.acb(flint.fmpq(1, 2)) - mu
    sig_abs = up(abs(sigma))
    t1 = (sig_abs + 1) * b_n * q ** (n + 1) * ((n + 1) - n * q) / (1 - q) ** 2 * (1 + 1e-12)
    zt = flint.acb(t)
    sv = poly_eval(cs, zt) + flint.acb(flint.arb(0, t0), flint.arb(0, t0))
    sd = poly_eval([(sigma - k) * cs[k] for k in range(n + 1)], zt) + flint.acb(flint.arb(0, t1), flint.arb(0, t1))
    z = flint.acb(rho)
    zs = z**sigma
    return zs * sv, zs * sd / z, {"terms": n, "M": m, "q": q, "mu": [float(mu.real.mid()), up(mu.real.rad())]}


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
    """W at the base junctions, checked against a second throat junction and a second infinity junction."""
    w, info = wronskian(c)
    w_a, _ = wronskian(c, rho_a=RHO_A[1])
    w_b, _ = wronskian(c, rho_b=RHO_B[1])
    require(w.overlaps(w_a) and w.overlaps(w_b), f"junction control failed at C = {c}")
    return w, info


def rad(w: flint.acb) -> float:
    """An upper bound of the distance from the midpoint of w to any point of w."""
    return up(flint.arb(up(w.real.rad())) + flint.arb(up(w.imag.rad())))


def sign_of(c: flint.fmpq) -> int:
    w, _ = junctions(flint.acb(c))
    require(abs(w.imag.mid()) <= float(w.imag.rad()) + 1e-300, "W at real C has a nonzero imaginary part")
    if w.real > 0:
        return 1
    if w.real < 0:
        return -1
    raise SystemExit(f"threshold_wronskian: sign of W undecided at C = {c}")


def bracket() -> dict[str, Any]:
    lo, hi = C_START
    s_lo, s_hi = sign_of(lo), sign_of(hi)
    require(s_lo != s_hi, "no sign change on the start interval")
    rounds = 0
    while hi - lo > BRACKET_WIDTH:
        mid = (lo + hi) / 2
        s_mid = sign_of(mid)
        if s_mid == s_lo:
            lo = mid
        else:
            hi = mid
        rounds += 1
    return {
        "lo": str(lo),
        "hi": str(hi),
        "lo_float": float(lo),
        "hi_float": float(hi),
        "sign_lo": s_lo,
        "rounds": rounds,
    }


def disk_winding(center: flint.fmpq, radius: flint.fmpq) -> dict[str, Any]:
    """Zeros of W in |C - center| < radius, by a certified winding: on every arc the ball enclosure of W satisfies
    |mid| > 2 rad, so W stays in a sector of half-angle below pi/6, and the change of arg W over the arc is the
    principal argument of W(end) / W(start)."""
    two_pi = 2 * flint.arb.pi()
    arcs = [(flint.fmpq(j, DISK_ARCS), flint.fmpq(j + 1, DISK_ARCS)) for j in range(DISK_ARCS)]

    def at(theta: flint.arb) -> flint.acb:
        return flint.acb(center) + flint.acb(radius) * flint.acb(0, theta * two_pi).exp()

    for _ in range(MAX_ARC_ROUNDS):
        new: list[tuple[flint.fmpq, flint.fmpq]] = []
        for a, b in arcs:
            w, _ = wronskian(at(flint.arb((a + b) / 2, (b - a) / 2)))
            if float(abs(w.mid()).lower()) > 2 * rad(w):
                new.append((a, b))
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
    values = {p: wronskian(at(flint.arb(p)))[0] for p in points}
    total = flint.arb(0)
    for a, b in arcs:
        total += (values[b] / values[a]).arg()
    turns = total / two_pi
    n = round(float(turns.mid()))
    require(turns.contains(n) and not turns.contains(n - 1) and not turns.contains(n + 1), "winding undecided")
    return {
        "center": str(center),
        "radius": str(radius),
        "arcs": len(arcs),
        "zeros": n,
        "turns": [float(turns.mid()), up(turns.rad())],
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
    print(
        "self-test ok",
        float(w.real.mid()),
        rad(w),
        {k: v["terms"] for k, v in info.items()},
        {k: round(v["M"], 3) for k, v in info.items()},
    )


def build() -> dict[str, Any]:
    flint.ctx.prec = PREC
    br = bracket()
    controls = []
    for c in (flint.fmpq(16, 5), C_SOLVER, flint.fmpq(10)):
        w, info = junctions(flint.acb(c))
        controls.append({"C": str(c), "W": float(w.real.mid()), "W_rad": rad(w), "series": info})
    centre = flint.fmpq(round(br["lo_float"] * 10**8), 10**8)
    disk = disk_winding(centre, DISK_RADIUS)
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
        },
        "bracket": br,
        "solver_C_star": str(C_SOLVER),
        "solver_offset": [float(flint.fmpq(br["lo"]) - C_SOLVER), float(flint.fmpq(br["hi"]) - C_SOLVER)],
        "controls": controls,
        "disk": disk,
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
