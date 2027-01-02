"""Enclosure of the decaying outer log-derivative of the exact even equation by a Taylor-model Riccati integration.

In the areal variable rho = r - 1 the even equation reads u'' = Q u with Q = (s^2 / 3)(1 + a / rho) + V_r(rho; C),
a = 4/3, and V_r the exact rational potential of outer_potential_exact.py (outer-potential-exact.json, key V_rho). For
Re(s) > 0 the decaying solution u is unique up to a factor, and L = u' / u solves the Riccati equation L' = Q - L^2.

The script encloses L at a radius rho_end below an anchor radius rho_1 by four steps.

1. Anchor. At rho_1 the Liouville-Green bound of outer_tail_olver.py gives u'/u = -f^(1/2) - f' / (4 f) + f^(1/2) eta
   with |eta| <= eps / (1 - eps), eps = exp(V) - 1 (the derivation is the docstring of robin_start_term.py).
2. Approximate solution. On each step [rho_j - h, rho_j] the approximant L~ is a polynomial in x = rho - rho_j,
   ds = s - s_c and dC = C - C_c, built in double precision from the Taylor recursion
   (n + 1) L_(n+1) = Q_n - sum_i L_i L_(n-i).
3. Defect. D = dL~/dx + L~^2 - Q is a polynomial whose coefficient moduli are bounded with a stated floating-point
   rounding bound (defect_coefficients); the x-Taylor tail of Q beyond order N is bounded by a Cauchy estimate on a disk
   of radius R.
4. Error. For each fixed (s, C) the error e = L - L~ satisfies de/dt = (2 L~ + e) e + D with t = rho_j - rho, so
   d|e|/dt <= (2 Re L~ + |e|) |e| + |D|. A scalar comparison bound per step carries |e| inward, with sup Re L~ over the
   step box. No complex rectangle is propagated, so the rotation of L~ costs no wrapping. The jump between the end
   polynomial of a step and the start polynomial of the next is bounded in balls and added.

Every bound is an upper float of a ball (ope.up). The parameter box of a left-edge segment is the rectangle
[DELTA_LO, DELTA_HI] x [Im s_lo, Im s_hi]; powers of ds are evaluated over that rectangle, so the first-order term of a
nearly real coefficient keeps its small real part.

Usage: $PYTHON outer_tail_riccati.py --self-test | --probe | --out FILE
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import flint
import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import outer_potential_exact as ope  # noqa: E402
import outer_tail_olver as oto  # noqa: E402

cws = ope.cws
flint.ctx.prec = 128
A_NUM, A_DEN = 4, 3
N_X = 30  # Taylor order in x
K_S = 8  # Taylor order in ds
K_C = 8  # Taylor order in dC (one C box spans [16/5, 10]; mu(C) has its nearest complex singularity about 20 away)
R_FACTOR = 3.0  # Cauchy radius over step length
STEP_FRACTION = 0.25  # first trial step over rho_j
FLOOR_RATIO = 0.75
DEF_TOL = 1e-9  # defect bound per unit length, relative to |L~(rho_j)|, accepted per step
MIN_STEP = 1e-3
MAX_STEPS = 20000
VERBOSE = False
T0 = time.time()
ANCHOR_SUB = 32
RHO_1 = 9995.0  # outer_tail_olver.rho_out_floor(10000)
RHO_SYM, C_SYM = sp.symbols("rho C")


# ---------------------------------------------------------------------------- exact coefficients


def potential_terms(comparison: bool = False) -> dict[str, Any]:
    """V_r = num(rho, C) / den(rho) as integer coefficient lists, den free of C; comparison takes V_inf / rho^2."""
    rec = json.loads((HERE / "outer-potential-exact.json").read_text())
    loc = {"rho": RHO_SYM, "C": C_SYM}
    if comparison:
        v = sp.sympify(rec["V_inf"], locals=loc) / RHO_SYM**2
    else:
        v = sp.sympify(rec["V_rho"], locals=loc)
    num, den = sp.fraction(sp.cancel(sp.together(v)))
    ope.require(not den.has(C_SYM), "denominator of V_r depends on C")
    pn, pd = sp.Poly(sp.expand(num), RHO_SYM, C_SYM), sp.Poly(sp.expand(den), RHO_SYM)
    num_terms = [(int(i), int(j), sp.Rational(c)) for (i, j), c in pn.terms()]
    den_terms = [(int(i), sp.Rational(c)) for (i,), c in pd.terms()]
    return {"num": num_terms, "den": den_terms, "deg_c": max(j for _, j, _ in num_terms)}


def _q(c: Any) -> Any:
    return flint.arb(int(c.p)) / int(c.q)


def shifted(terms_num: list[Any], terms_den: list[Any], rho_j: Any, c_c: Any) -> tuple[list[Any], list[Any]]:
    """Exact Taylor data at rho_j: num(rho_j + x, C_c + dC) as a list over x-degree of lists over dC-degree (balls),
    and den(rho_j + x) as a list over x-degree."""
    deg_rho = max(i for i, _, _ in terms_num)
    deg_c = max(j for _, j, _ in terms_num)
    num = [[flint.arb(0) for _ in range(deg_c + 1)] for _ in range(deg_rho + 1)]
    for i, j, c in terms_num:
        cv = _q(c)
        for a in range(i + 1):  # (rho_j + x)^i = sum_a binom(i, a) rho_j^(i - a) x^a
            ra = cv * math.comb(i, a) * rho_j ** (i - a)
            for b in range(j + 1):  # (C_c + dC)^j = sum_b binom(j, b) C_c^(j - b) dC^b
                num[a][b] += ra * math.comb(j, b) * c_c ** (j - b)
    deg_d = max(i for i, _ in terms_den)
    den = [flint.arb(0) for _ in range(deg_d + 1)]
    for i, c in terms_den:
        cv = _q(c)
        for a in range(i + 1):
            den[a] += cv * math.comb(i, a) * rho_j ** (i - a)
    return num, den


def v_series(terms: dict[str, Any], rho_j: Any, c_c: Any, n_max: int) -> list[list[Any]]:
    """Taylor coefficients V_n(dC), n = 0 .. n_max, of V_r(rho_j + x; C_c + dC) in x, each a list over dC-degree."""
    num, den = shifted(terms["num"], terms["den"], rho_j, c_c)
    dc = len(num[0])
    out: list[list[Any]] = []
    for n in range(n_max + 1):
        acc = [num[n][b] if n < len(num) else flint.arb(0) for b in range(dc)]
        for i in range(1, min(n, len(den) - 1) + 1):
            for b in range(dc):
                acc[b] -= den[i] * out[n - i][b]
        out.append([a / den[0] for a in acc])
    return out


def q_ball(s: Any, c: Any, rho: Any, terms: dict[str, Any]) -> Any:
    """Q(rho; s, C) for balls."""
    a = flint.arb(A_NUM) / A_DEN
    num = flint.arb(0)
    for i, j, cv in terms["num"]:
        num += _q(cv) * rho**i * c**j
    den = flint.arb(0)
    for i, cv in terms["den"]:
        den += _q(cv) * rho**i
    return s * s / 3 * (1 + a / rho) + num / den


# ---------------------------------------------------------------------------- polynomial helpers (numpy, approximate)


def conv2(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Truncated product of two (K_S + 1, K_C + 1) coefficient arrays in (ds, dC)."""
    ks, kc = a.shape
    out = np.zeros_like(a)
    for k in range(ks):
        for j in range(kc):
            if a[k, j] != 0:
                out[k:, j:] += a[k, j] * b[: ks - k, : kc - j]
    return out


def conv2_stack(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """conv2(a[i], b[i]) for every i, on finite entries.

    Each output adds the same products in the same order, so every bit agrees. conv2 skips a zero of a; here its
    products are zeros, which change no sum.
    """
    _, ks, kc = a.shape
    out = np.zeros_like(a)
    for k in range(ks):
        for j in range(kc):
            out[:, k:, j:] += a[:, k, j, None, None] * b[:, : ks - k, : kc - j]
    return out


def series_inv(a: np.ndarray) -> np.ndarray:
    ks, kc = a.shape
    out = np.zeros_like(a)
    out[0, 0] = 1 / a[0, 0]
    for k in range(ks):
        for j in range(kc):
            if k == j == 0:
                continue
            acc = 0j
            for p in range(k + 1):
                for q in range(j + 1):
                    if (p, q) != (0, 0):
                        acc += a[p, q] * out[k - p, j - q]
            out[k, j] = -acc / a[0, 0]
    return out


def series_sqrt(a: np.ndarray) -> np.ndarray:
    """Principal square root (Re > 0 at the constant term)."""
    ks, kc = a.shape
    out = np.zeros_like(a)
    out[0, 0] = np.sqrt(a[0, 0])
    for k in range(ks):
        for j in range(kc):
            if k == j == 0:
                continue
            acc = a[k, j]
            for p in range(k + 1):
                for q in range(j + 1):
                    if (p, q) not in ((0, 0), (k, j)):
                        acc -= out[p, q] * out[k - p, j - q]
            out[k, j] = acc / (2 * out[0, 0])
    return out


# ---------------------------------------------------------------------------- the parameter box


class Box:
    """Parameter box: s in the rectangle [s_lo, s_hi] (axis-parallel), C in [c_lo, c_hi]; centers are floats."""

    def __init__(self, s_lo: complex, s_hi: complex, c_lo: float, c_hi: float) -> None:
        self.s_lo, self.s_hi, self.c_lo, self.c_hi = s_lo, s_hi, c_lo, c_hi
        self.s_c = complex((s_lo.real + s_hi.real) / 2, (s_lo.imag + s_hi.imag) / 2)
        self.c_c = (c_lo + c_hi) / 2
        self.s_ball = oto._sbox(s_lo, s_hi)
        self.c_ball = ope.ball(c_lo, c_hi)
        sc = flint.acb(self.s_c.real, self.s_c.imag)
        self.ds = self.s_ball - sc  # rectangle around 0, as a ball
        self.dc = self.c_ball - flint.arb(self.c_c)
        self.rs = ope.up(abs(self.ds))  # disk radius covering the rectangle
        self.rc = ope.up(abs(self.dc))

    def describe(self) -> dict[str, Any]:
        return {"s_lo": repr(self.s_lo), "s_hi": repr(self.s_hi), "C": [self.c_lo, self.c_hi]}


def poly_over_box(coef: list[list[Any]], box: Box) -> Any:
    """Ball value of sum_kj coef[k][j] ds^k dC^j over the box (Horner in dC inside Horner in ds)."""
    out = flint.acb(0)
    for k in range(len(coef) - 1, -1, -1):
        inner = flint.acb(0)
        for j in range(len(coef[k]) - 1, -1, -1):
            inner = inner * box.dc + coef[k][j]
        out = out * box.ds + inner
    return out


def abs_sum(coef: Any, rs: float, rc: float) -> float:
    """Upper bound of sum |c_kj| rs^k rc^j for a nested list of acb."""
    tot = flint.arb(0)
    for k, row in enumerate(coef):
        for j, c in enumerate(row):
            tot += abs(c) * flint.arb(rs) ** k * flint.arb(rc) ** j
    return ope.up(tot)


# ---------------------------------------------------------------------------- anchor


def principal_root(f: Any) -> Any:
    """Principal square root of an acb ball by the mean-value form about its midpoint.

    Arb's acb sqrt forms (|f| +- Re f) / 2 and loses a wide ball near either real half-axis to cancellation. With c the
    exact midpoint and r an upper bound of |f - c|, every point z of the ball satisfies |sqrt(z) - sqrt(c)| <= r / (2
    sqrt(|c| - r)) on the segment from c, provided |c| > r and the ball does not meet the cut (the closed negative real
    axis), where the principal root is analytic; otherwise the plain ball sqrt is returned."""
    c = flint.acb(f.mid())
    r = abs(f - c).upper()
    on_cut = bool(f.real.lower() <= 0) and f.imag.contains(0)
    ac = abs(c)
    if on_cut or not bool(ac > r):
        return f.sqrt()
    bound = flint.arb(r) / (2 * (ac - r).sqrt())
    b = flint.arb(0, ope.up(bound))
    return c.sqrt() + flint.acb(b, b)


def sub_boxes(box: Box, n: int) -> list[Box]:
    """n sub-rectangles of the s rectangle of box, cut across its longer side, with the C interval of box."""
    a, b = box.s_lo, box.s_hi
    if abs(b.imag - a.imag) >= abs(b.real - a.real):
        cuts = [a.imag + (b.imag - a.imag) * i / n for i in range(n + 1)]
        cuts[-1] = b.imag
        return [
            Box(complex(a.real, lo), complex(b.real, hi), box.c_lo, box.c_hi)
            for lo, hi in zip(cuts[:-1], cuts[1:], strict=True)
        ]
    cuts = [a.real + (b.real - a.real) * i / n for i in range(n + 1)]
    cuts[-1] = b.real
    return [
        Box(complex(lo, a.imag), complex(hi, b.imag), box.c_lo, box.c_hi)
        for lo, hi in zip(cuts[:-1], cuts[1:], strict=True)
    ]


def anchor(box: Box, rho_1: float, eps: float) -> tuple[np.ndarray, float]:
    """Start polynomial in (ds, dC) at rho_1 and the bound of |L(rho_1) - P| over the box."""
    a = A_NUM / A_DEN
    s_poly = np.zeros((K_S + 1, K_C + 1), dtype=complex)
    s_poly[0, 0], s_poly[1, 0] = box.s_c, 1.0
    c_poly = np.zeros((K_S + 1, K_C + 1), dtype=complex)
    c_poly[0, 0], c_poly[0, 1] = box.c_c, 1.0
    s2 = conv2(s_poly, s_poly)
    mu2 = (conv2(c_poly, c_poly) - 8 * c_poly) / 64
    mu2[0, 0] += 384 / 64 + 0.25
    f = s2 / 3 * (1 + a / rho_1) + mu2 / rho_1**2
    fp = -s2 / 3 * a / rho_1**2 - 2 * mu2 / rho_1**3
    p = -series_sqrt(f) - conv2(fp, series_inv(f)) / 4
    # Rigorous mismatch by the mean-value form about the box center.
    ab = flint.arb(A_NUM) / A_DEN
    r1 = flint.arb(rho_1)

    def lam(s: Any, c: Any) -> tuple[Any, Any, Any, Any]:
        mu2b = (c * c - 8 * c + 384) / 64 + flint.arb(1) / 4
        fb = s * s / 3 * (1 + ab / r1) + mu2b / (r1 * r1)
        fpb = -s * s / 3 * ab / (r1 * r1) - 2 * mu2b / (r1 * r1 * r1)
        sf = principal_root(fb)
        val = -sf - fpb / (4 * fb)
        fs, fps = 2 * s / 3 * (1 + ab / r1), -2 * s / 3 * ab / (r1 * r1)
        mc = (2 * c - 8) / 64
        fc, fpc = mc / (r1 * r1), -2 * mc / (r1 * r1 * r1)
        d_s = -fs / (2 * sf) - (fps * fb - fpb * fs) / (4 * fb * fb)
        d_c = -fc / (2 * sf) - (fpc * fb - fpb * fc) / (4 * fb * fb)
        return val, d_s, d_c, sf

    sc = flint.acb(box.s_c.real, box.s_c.imag)
    v0, _, _, _ = lam(sc, flint.arb(box.c_c))
    sf_b = flint.acb(0)
    for sub in sub_boxes(box, ANCHOR_SUB):
        _, _, _, sf_sub = lam(sub.s_ball, box.c_ball)
        sf_b = sf_b.union(sf_sub) if sf_b != 0 else sf_sub
    # Re s > 0 on the box puts f in the open cone of kappa^2 and the positive reals (outer_tail_olver.py), off the cut
    # of the principal root; the union of the sub-box roots then contains f^(1/2) at every point of the box. A ball of
    # f that reaches 0 gives a non-finite derivative bound, which the sub-box loop below rejects.
    ope.require(box.s_lo.real > 0 and box.s_hi.real > 0, "anchor box leaves Re(s) > 0")
    ope.require(sf_b.is_finite(), "f^(1/2) not finite on the anchor box")
    ope.require(0 <= eps < 1, f"anchor eps {eps} outside [0, 1)")
    pc = [[flint.acb(complex(p[k, j]).real, complex(p[k, j]).imag) for j in range(K_C + 1)] for k in range(K_S + 1)]
    p_s = [[pc[k][j] * k for j in range(K_C + 1)] for k in range(1, K_S + 1)]
    p_c = [[pc[k][j] * j for j in range(1, K_C + 1)] for k in range(K_S + 1)]
    g0 = abs(v0 - pc[0][0])
    # The derivative balls are evaluated on ANCHOR_SUB sub-rectangles of the s box, since one wide ball through the
    # square root inflates them by the full variation of f over the box.
    gs, gc = flint.arb(0), flint.arb(0)
    for sub in sub_boxes(box, ANCHOR_SUB):
        _, ds_b, dc_b, _ = lam(sub.s_ball, box.c_ball)
        rel = Box(box.s_lo, box.s_hi, box.c_lo, box.c_hi)
        rel.ds = sub.s_ball - sc
        vs = abs(ds_b - poly_over_box(p_s, rel)).upper()
        vc = abs(dc_b - poly_over_box(p_c, rel)).upper()
        # A non-finite ball compares false against gs and would drop out of max() unseen.
        ope.require(vs.is_finite() and vc.is_finite(), "anchor derivative bound not finite on a sub-box")
        gs = max(gs, vs)
        gc = max(gc, vc)
    eta = flint.arb(eps) / (1 - flint.arb(eps))
    err = g0 + gs * box.rs + gc * box.rc + abs(sf_b) * eta
    if VERBOSE:
        print(
            f"anchor g0 {ope.up(g0):.3g} gs*rs {ope.up(gs * box.rs):.3g} gc*rc {ope.up(gc * box.rc):.3g} "
            f"lg {ope.up(abs(sf_b) * eta):.3g} |P0| {abs(p[0, 0]):.3g}",
            file=sys.stderr,
            flush=True,
        )
    return p, ope.up(err)


# ---------------------------------------------------------------------------- one step


def taylor_q(box: Box, rho_j: float, terms: dict[str, Any]) -> list[list[list[Any]]]:
    """Ball coefficients Q_n[k][j], n <= N_X, k <= 2, j <= deg_c, of Q(rho_j + x; s_c + ds, C_c + dC)."""
    rj = flint.arb(rho_j)
    vs = v_series(terms, rj, flint.arb(box.c_c), N_X)
    sc = flint.acb(box.s_c.real, box.s_c.imag)
    s2 = [sc * sc, 2 * sc, flint.acb(1)]  # (s_c + ds)^2 in ds
    a = flint.arb(A_NUM) / A_DEN
    out = []
    for n in range(N_X + 1):
        a_n = (1 if n == 0 else 0) + a * (-1) ** n / rj ** (n + 1)  # (1 + a / (rho_j + x)) coefficient
        dc = len(vs[n])
        row = [[flint.acb(0) for _ in range(dc)] for _ in range(3)]
        for k in range(3):
            row[k][0] += s2[k] * a_n / 3
        for j in range(dc):
            row[0][j] += vs[n][j]
        out.append(row)
    return out


def q_tail_bound(box: Box, rho_j: float, h: float, terms: dict[str, Any]) -> float:
    """Cauchy bound of the x-Taylor tail of Q beyond order N_X on |x| <= h, from |Q| on the disk of radius
    R_FACTOR h."""
    # The disk radius is rounded up, so the disk holds the circle of radius R_FACTOR h on which the Cauchy estimate
    # is stated.
    r = ope.up(flint.arb(R_FACTOR) * flint.arb(h))
    rb = flint.acb(flint.arb(rho_j, r), flint.arb(0, r))
    m = abs(q_ball(box.s_ball, box.c_ball, rb, terms))
    if not m.is_finite():
        return math.inf
    ratio = flint.arb(1) / R_FACTOR
    return ope.up(m * ratio ** (N_X + 1) / (1 - ratio))


def approx_taylor(start: np.ndarray, qn: list[list[list[Any]]]) -> np.ndarray:
    """L~ coefficients T[n, k, j] by the Riccati recursion from the start polynomial, Q at ball midpoints."""
    qa = np.zeros((N_X + 1, K_S + 1, K_C + 1), dtype=complex)
    for n, row in enumerate(qn):
        for k, r2 in enumerate(row):
            for j, c in enumerate(r2):
                if j <= K_C:
                    qa[n, k, j] = complex(c.mid())
    t = np.zeros((N_X + 1, K_S + 1, K_C + 1), dtype=complex)
    t[0] = start
    for n in range(N_X):
        products = conv2_stack(t[: n // 2 + 1], t[n - n // 2 : n + 1][::-1])
        acc = np.zeros((K_S + 1, K_C + 1), dtype=complex)
        for i in range((n + 1) // 2):
            acc += 2 * products[i]
        if n % 2 == 0:
            acc += products[n // 2]
        t[n + 1] = (qa[n] - acc) / (n + 1)
    return t


U_ROUND = 2.0**-53


def defect_coefficients(t: np.ndarray, qn: list[list[list[Any]]]) -> np.ndarray:
    """Upper bounds of the moduli of the coefficients of dL~/dx + L~^2 - Q_N in (x, ds, dC).

    The product L~^2 is formed by direct convolution in double precision (numpy.convolve on the Kronecker-flattened
    arrays: sums of complex products, no transform; the padding adds exact zeros). Each output coefficient is a sum
    of at most m = (N_X + 1)(K_S + 1)(K_C + 1) complex products. Rounding bound, derived here: with u = 2^-53 and
    k u < 1, a chain of k roundings multiplies a value by a factor within (1 + u)^k - 1 <= k u / (1 - k u) = gamma_k of
    1. With x = a + ib and y = c + id,
    the real part of a product is fl(fl(ac) - fl(bd)): each of ac and bd carries its own factor within gamma_2 of 1
    after the subtraction, so its error is at most gamma_2 (|ac| + |bd|) <= gamma_2 |x| |y|, and likewise for the
    imaginary part with ad and bc. A sum of m terms adds at most m - 1 further roundings to each product, so the
    error of each part of the coefficient is at most gamma_(m + 1) sum |x_i| |y_i|, and of its modulus at most
    2 gamma_(m + 1) sum |x_i| |y_i| <= gamma (|L~| * |L~|) with gamma = 4 (m + 4) u / (1 - 4 (m + 4) u), which also
    covers the three additions of the defect. These factors hold in the normal range; the underflow allowance below
    covers the rest. The Q coefficients
    enter as doubles; the distance from each double to its ball covers both the ball radius and the conversion.
    """
    qa = np.zeros((2 * N_X + 1, 2 * K_S + 1, 2 * K_C + 1), dtype=complex)
    qr = np.zeros(qa.shape)
    for n, row in enumerate(qn):
        for k, r2 in enumerate(row):
            for j, c in enumerate(r2):
                qa[n, k, j] = complex(c.mid())
                qr[n, k, j] = ope.up(abs(c - flint.acb(qa[n, k, j].real, qa[n, k, j].imag)))
    sq = _kron_square(t)
    asq = _kron_square(np.abs(t).astype(complex)).real
    d = sq.copy()
    d[:N_X, : K_S + 1, : K_C + 1] += t[1:] * np.arange(1, N_X + 1)[:, None, None]
    d -= qa
    m = (N_X + 1) * (K_S + 1) * (K_C + 1) + 4
    gam = 4 * m * U_ROUND / (1 - 4 * m * U_ROUND)
    dpart = np.zeros_like(asq)
    dpart[:N_X, : K_S + 1, : K_C + 1] += np.abs(t[1:]) * np.arange(1, N_X + 1)[:, None, None]
    # Underflow: each product or sum that lands below the normal range adds an absolute error of at most one
    # subnormal ulp (2^-1074) per real part, which relative factors do not cover; m operations per coefficient,
    # for the real and imaginary parts and the final evaluation, give at most 16 m ulps.
    eta = 16 * m * 2.0**-1074
    return np.abs(d) * (1 + gam) + gam * (asq + dpart + np.abs(qa)) * (1 + gam) + qr + eta


def _kron_square(t: np.ndarray) -> np.ndarray:
    """Full product of the (N_X + 1, K_S + 1, K_C + 1) array with itself, shape (2 N_X + 1, 2 K_S + 1, 2 K_C + 1)."""
    sk, sc = 2 * K_S + 1, 2 * K_C + 1
    flat = np.zeros((N_X + 1) * sk * sc, dtype=complex)
    pad = np.zeros((N_X + 1, sk, sc), dtype=complex)
    pad[:, : K_S + 1, : K_C + 1] = t
    flat[:] = pad.reshape(-1)
    prod = np.convolve(flat, flat)
    size = (2 * N_X + 1) * sk * sc
    ope.require(not np.any(prod[size:]), "Kronecker product overflow")
    return prod[:size].reshape(2 * N_X + 1, sk, sc)


def defect_bound(coef: np.ndarray, box: Box, h: float) -> float:
    """Upper bound of |dL~/dx + L~^2 - Q_N| over |x| <= h and the box, from defect_coefficients (the Q tail is added
    separately). The polynomial with nonnegative coefficients is evaluated by nested Horner in rc, rs and h, so no
    power of h is formed alone. Each multiply-add of nonnegative values rounds twice, and the nesting depth is below
    the operation count ops, so the computed value is within gamma_ops of the exact sum, covered by
    (1 + 4 ops u)(1 + 4 u). A multiplication that underflows adds at most 2^-1075 in absolute value, and the later
    multiplications scale it by at most A = max(1, h)^(2 N_X) max(1, rs)^(2 K_S) max(1, rc)^(2 K_C); the allowance
    2 ops 2^-1074 A covers every such term."""
    acc = coef[:, :, -1].copy()
    for j in range(coef.shape[2] - 2, -1, -1):
        acc = acc * box.rc + coef[:, :, j]
    acc2 = acc[:, -1].copy()
    for k in range(acc.shape[1] - 2, -1, -1):
        acc2 = acc2 * box.rs + acc[:, k]
    tot = float(acc2[-1])
    for n in range(acc2.shape[0] - 2, -1, -1):
        tot = tot * h + float(acc2[n])
    ops = 2 * coef.size
    amp = max(1.0, h) ** (2 * N_X) * max(1.0, box.rs) ** (2 * K_S) * max(1.0, box.rc) ** (2 * K_C)
    return tot * (1 + 4 * ops * U_ROUND) * (1 + 4 * U_ROUND) + 2 * ops * 2.0**-1074 * amp + 1e-300


def coef_balls(t: np.ndarray, n: int) -> list[list[Any]]:
    return [
        [flint.acb(complex(t[n, k, j]).real, complex(t[n, k, j]).imag) for j in range(K_C + 1)] for k in range(K_S + 1)
    ]


def sup_re(t: np.ndarray, box: Box, h: float) -> float:
    """Upper bound of Re L~ over x in [-h, 0] and the box."""
    c0 = poly_over_box(coef_balls(t, 0), box)
    rest = flint.arb(0)
    hb = flint.arb(h)
    for n in range(1, N_X + 1):
        rest += abs(poly_over_box(coef_balls(t, n), box)) * hb**n
    return ope.up(c0.real + rest)


def end_poly(t: np.ndarray, x: float, box: Box) -> tuple[np.ndarray, float]:
    """Start polynomial of the next step (L~ at x, in double precision) and the ball bound of the jump."""
    p = np.zeros((K_S + 1, K_C + 1), dtype=complex)
    for n in range(N_X, -1, -1):
        p = p * x + t[n]
    xb = flint.arb(x)
    jump = []
    for k in range(K_S + 1):
        row = []
        for j in range(K_C + 1):
            acc = flint.acb(0)
            for n in range(N_X, -1, -1):
                acc = acc * xb + flint.acb(complex(t[n, k, j]).real, complex(t[n, k, j]).imag)
            row.append(acc - flint.acb(p[k, j].real, p[k, j].imag))
        jump.append(row)
    return p, abs_sum(jump, box.rs, box.rc)


def propagate(e0: float, g: float, d: float, h: float) -> float:
    """Upper bound at t = h of the solution of E' = g E + d, E(0) = e0 (comparison ODE), in balls. The solution grows
    with g, so the caller passes an upper float of g."""
    gb, hb = flint.arb(g), flint.arb(h)
    if g == 0:
        return ope.up(flint.arb(e0) + flint.arb(d) * hb)
    ex = (gb * hb).exp()
    return ope.up(flint.arb(e0) * ex + flint.arb(d) * (ex - 1) / gb)


# ---------------------------------------------------------------------------- the integration


def olver_eps(box: Box, rho_1: float, comparison: bool = False) -> float:
    """eps = exp(V) - 1 for the decaying data at rho_1 over the box (outer_tail_olver.variation, rigorous box bound)."""
    if comparison:
        num, den = [], []
    else:
        rec = json.loads((HERE / "outer-potential-exact.json").read_text())
        num, den = rec["remainder_t"]["num"], rec["remainder_t"]["den"]
    t_out = ope.up(flint.arb(1) / rho_1)
    v = oto.variation((box.s_lo, box.s_hi, box.c_lo, box.c_hi, t_out, num, den, (A_NUM, A_DEN)))
    return ope.up(flint.arb(v["upper_box"]).exp() - 1)


def integrate(box: Box, rho_1: float, eps: float, rho_end: Any, terms: dict[str, Any]) -> dict[str, Any]:
    """Inward integration from rho_1 through the end intervals (lo, hi), largest first; returns the enclosure at each
    (a single interval returns its enclosure, a list returns {"ends": [...]})."""
    single = isinstance(rho_end, tuple)
    ends = [rho_end] if single else sorted(rho_end, reverse=True)
    ope.require(all(0 < e[0] <= e[1] < rho_1 for e in ends), "end interval outside (0, rho_1)")
    out_ends: list[dict[str, Any]] = []
    start, err = anchor(box, rho_1, eps)
    e_anchor = err
    rho_j = rho_1
    steps, min_damp, max_rel_defect = 0, 0.0, 0.0
    lo, hi = ends[0]
    while True:
        steps += 1
        ope.require(steps <= MAX_STEPS, "step cap")
        h = min(STEP_FRACTION * rho_j, rho_j - lo)
        qn = taylor_q(box, rho_j, terms)
        t = approx_taylor(start, qn)
        scale = max(abs(t[0, 0, 0]), 1e-300)
        coef = defect_coefficients(t, qn)
        prev = None
        while True:
            d = ope.up(flint.arb(defect_bound(coef, box, h)) + flint.arb(q_tail_bound(box, rho_j, h, terms)))
            if d <= DEF_TOL * scale or h <= MIN_STEP:
                break
            if prev is not None and d > FLOOR_RATIO * prev[1]:
                # Halving no longer lowers the bound: the floor of the (ds, dC) truncation is reached; keep the longer
                # step.
                h, d = prev
                break
            prev = (h, d)
            h = max(h / 2, MIN_STEP)
        # Snap the step so that it ends at hi or at lo and never inside (lo, hi): the enclosure over [lo, hi] below
        # then evaluates the step polynomial only on [-h, 0]. The trial bounds above are recomputed whenever the
        # step length changes, since rho_j - h rounds and the snap changes h. With 2 rho_new >= rho_j the difference
        # rho_j - rho_new is exact (Sterbenz), so h_taken is the step the polynomial covers.
        rho_new = rho_j - h
        if rho_new < hi:
            rho_new = lo if rho_j <= hi else hi
        h_taken = rho_j - rho_new
        ope.require(2 * rho_new >= rho_j and rho_new + h_taken == rho_j, "inexact step")
        if h_taken != h:
            h = h_taken
            d = ope.up(flint.arb(defect_bound(coef, box, h)) + flint.arb(q_tail_bound(box, rho_j, h, terms)))
        ope.require(math.isfinite(d), f"defect not finite at rho {rho_j}")
        if VERBOSE:
            print(
                f"step {steps} rho {rho_j:.6g} h {h:.4g} d {d:.3g} err {err:.3g} t {time.time() - T0:.1f}",
                file=sys.stderr,
                flush=True,
            )
        sre = sup_re(t, box, h)
        cap = 2 * max(err, 1e-300) + 2 * d * h + 1e-300
        g = ope.up(2 * flint.arb(sre) + flint.arb(cap))
        e_new = propagate(err, g, d, h)
        ope.require(e_new <= cap, f"comparison cap exceeded at rho {rho_j}: err {err}, sup Re {sre}, defect {d}, h {h}")
        max_rel_defect = max(max_rel_defect, d * h / scale)
        min_damp = min(min_damp, -sre) if steps > 1 else -sre
        if rho_new == lo:
            # Enclosure over [lo, hi]: L~ over x in [lo - rho_j, hi - rho_j], error at most the larger of the two
            # endpoint bounds plus d h (the comparison bound is monotone between them up to that term).
            ope.require(hi <= rho_j, "the last step starts inside the end interval")
            e_cover = ope.up(flint.arb(max(err, e_new)) + flint.arb(d) * h)
            xb = ope.ball(lo, hi) - flint.arb(rho_j)
            val = flint.acb(0)
            for n in range(N_X, -1, -1):
                val = val * xb + poly_over_box(coef_balls(t, n), box)
            center = flint.acb(0)
            for n in range(N_X, -1, -1):
                center = center * flint.arb(lo - rho_j) + flint.acb(complex(t[n, 0, 0]).real, complex(t[n, 0, 0]).imag)
            low = abs(val).lower()
            # Relative to abs(L~); relative to abs(L) the bound is e / (low - e) when low > e.
            rel = ope.up(flint.arb(e_cover) / low) if low > 0 else math.inf
            cser = (float(center.real.mid()), float(center.imag.mid()))
            out_ends.append(
                {
                    "rho_end": [lo, hi],
                    "L_center": list(cser),
                    "L_box_mid": [float(val.real.mid()), float(val.imag.mid())],
                    # Measured from the serialized center: L~ over the box and [lo, hi] lies within it of L_center.
                    "L_box_rad": ope.up(abs(val - flint.acb(*cser))),
                    "L_abs_lower": math.nextafter(float(low), 0.0),
                    "error_bound": e_cover,
                    "relative_error_bound": rel,
                    "steps": steps,
                }
            )
            if len(out_ends) == len(ends):
                head = {
                    "box": box.describe(),
                    "rho_1": rho_1,
                    "eps_anchor": eps,
                    "anchor_error": e_anchor,
                    "steps": steps,
                    "max_step_defect_rel": max_rel_defect,
                    "min_damping": min_damp,
                }
                if single:
                    return {**head, **{k: v for k, v in out_ends[0].items() if k != "steps"}}
                return {**head, "ends": out_ends}
            lo, hi = ends[len(out_ends)]
        start, jump = end_poly(t, -h, box)
        err = ope.up(flint.arb(e_new) + flint.arb(jump))
        rho_j = rho_new


# ---------------------------------------------------------------------------- controls and runs


def self_test() -> None:
    """Known-good: the Whittaker comparison equation at a point, against mpmath whitw. Known-bad: a perturbed anchor
    with no declared error must miss the reference."""
    import mpmath as mp

    draw = np.random.default_rng(12163)
    a, b = (draw.normal(size=(5, 4, 6)) + 1j * draw.normal(size=(5, 4, 6)) for _ in range(2))
    a[:, 1, 2], a[2], b[3, 0] = 0, 0, -0.0
    one_by_one = np.stack([conv2(x, y) for x, y in zip(a, b, strict=True)])
    ope.require(conv2_stack(a, b).tobytes() == one_by_one.tobytes(), "the stacked products differ from conv2")
    mp.mp.dps = 40
    terms = potential_terms(comparison=True)
    s, c = complex(7e-4, 0.0185), 10.0
    box = Box(s, s, c, c)
    v = oto.variation((s, s, c, c, ope.up(flint.arb(1) / 9995), [], [], (A_NUM, A_DEN)))
    eps = ope.up(flint.arb(v["upper_box"]).exp() - 1)
    res = integrate(box, 9995.0, eps, (396.0, 396.0), terms)
    kappa = mp.sqrt(mp.mpc(s) ** 2 / 3)
    k, m = -mp.mpf(2) / 3 * kappa, mp.sqrt(mp.mpf(c * c - 8 * c + 384) / 64 + mp.mpf(1) / 4)
    rho = mp.mpf(396)
    w = lambda r: mp.whitw(k, m, 2 * kappa * r)  # noqa: E731
    ref = mp.diff(w, rho) / w(rho)
    got = complex(*res["L_center"])
    dist = abs(complex(ref) - got)
    print(json.dumps({"reference": [float(ref.real), float(ref.imag)], "enclosure": res}, indent=1))
    ope.require(dist <= res["error_bound"], f"known-good control: |ref - L~| = {dist} above {res['error_bound']}")
    ope.require(res["relative_error_bound"] < 1e-5, "known-good control: enclosure too wide")
    # Known-bad: shift the anchor by 1 percent with eps = 0; the reference must fall outside the claimed radius.
    orig = anchor

    def bad_anchor(bx: Box, r1: float, e: float) -> tuple[np.ndarray, float]:
        p, _ = orig(bx, r1, 0.0)
        p[0, 0] *= 1 + 1e-2
        return p, 0.0

    globals()["anchor"] = bad_anchor
    try:
        bad = integrate(box, 600.0, 0.0, (396.0, 396.0), terms)
    finally:
        globals()["anchor"] = orig
    bdist = abs(complex(ref) - complex(*bad["L_center"]))
    ope.require(bdist > bad["error_bound"], f"known-bad control passed: {bdist} within {bad['error_bound']}")
    print("self-test ok", dist, res["error_bound"], bdist, bad["error_bound"])


def worst_box_probe(n_sub: int = 1, c_parts: int = oto.C_BOXES) -> dict[str, Any]:
    """The falsifier of obstruction 5 in whittaker-tail-comparison.md, at the left-edge LG segment containing
    Im s = 0.1 and the C box containing 10, rho_out = 396."""
    terms = potential_terms()
    ims = [0.0] + [1e-5 * (oto.S_IM / 1e-5) ** (k / 72) for k in range(73)]
    seg = next((a, b) for a, b in zip(ims[:-1], ims[1:], strict=True) if a <= 0.1 <= b)
    c_lo, c_hi = ope.c_bounds()
    cw = (c_hi - c_lo) / c_parts
    box = Box(complex(oto.DELTA_LO, seg[0]), complex(oto.DELTA_HI, seg[1]), c_hi - cw, c_hi)
    if n_sub > 1:
        box = next(b for b in sub_boxes(box, n_sub) if b.s_lo.imag <= 0.1 <= b.s_hi.imag)
    global VERBOSE
    VERBOSE = True
    t0 = time.time()
    eps = olver_eps(box, RHO_1)
    print(f"olver eps {eps} after {time.time() - t0:.1f} s", file=sys.stderr, flush=True)
    res = integrate(box, RHO_1, eps, (396.0, 396.0), terms)
    res["eps"] = eps
    res["seconds"] = time.time() - t0
    return res


L_OUTS: tuple[int, ...] = (2000, 400)
IM_SPLIT = 0.1  # the Riccati covers the left edge up to the LG segment containing this Im s; LG covers the rest
WIDTH_MAX = 1.1e-3  # largest Im width of a left-edge Riccati box; the transient exp(2 kappa (rho - rho_1)) sets it
WIDTH_REL = 0.2  # largest Im width over |s_lo|
REL_TARGET = 1e-4  # a box whose bound exceeds it is halved, at most MAX_HALVINGS times
MAX_HALVINGS = 2
RHO_1_TRACKED = 1.0e5
RHO_TRACKED_END = 5.0
TRACKED_C: tuple[str, ...] = ("10", "6", "4", "7/2", "67/20", "33/10", "105/32")


def lg_segments() -> list[tuple[float, float]]:
    ims = [0.0] + [1e-5 * (oto.S_IM / 1e-5) ** (k / 72) for k in range(73)]
    return list(zip(ims[:-1], ims[1:], strict=True))


def left_edge_boxes() -> list[tuple[complex, complex]]:
    """Left-edge s rectangles from Im s = 0 through the LG segment containing IM_SPLIT, each LG segment cut into equal
    pieces no wider than min(WIDTH_MAX, WIDTH_REL |s_lo|); the pieces tile each segment exactly."""
    out: list[tuple[complex, complex]] = []
    for a, b in lg_segments():
        if a > IM_SPLIT:
            break
        s_lo = abs(complex(oto.DELTA, a))
        width = min(WIDTH_MAX, WIDTH_REL * s_lo)
        n = max(1, math.ceil((b - a) / width))
        cuts = [a + (b - a) * i / n for i in range(n + 1)]
        cuts[0], cuts[-1] = a, b
        out.extend(
            (complex(oto.DELTA_LO, lo), complex(oto.DELTA_HI, hi)) for lo, hi in zip(cuts[:-1], cuts[1:], strict=True)
        )
    return out


def rho_end_intervals() -> list[tuple[float, float]]:
    import robin_start_term as rst

    return [rst.rho_of_l(l_out) for l_out in L_OUTS]


def left_box_item(item: tuple[Any, ...]) -> dict[str, Any]:
    """One left-edge rectangle over the whole C range, halved while its bound exceeds REL_TARGET."""
    s_lo, s_hi, ends, depth = item
    terms = potential_terms()
    c_lo, c_hi = ope.c_bounds()
    box = Box(s_lo, s_hi, c_lo, c_hi)
    t_item = time.time()
    try:
        eps = olver_eps(box, RHO_1)
        res = integrate(box, RHO_1, eps, ends, terms)
        worst = max(e["relative_error_bound"] for e in res["ends"])
        failure = None
    except SystemExit as exc:
        res, worst, failure = None, math.inf, str(exc)
    print(
        f"left Im [{s_lo.imag:.6g}, {s_hi.imag:.6g}] depth {depth} worst {worst:.3g} {time.time() - t_item:.1f} s",
        file=sys.stderr,
        flush=True,
    )
    if worst <= REL_TARGET or depth >= MAX_HALVINGS:
        over = [] if worst <= REL_TARGET or not res else [{"s_lo": repr(s_lo), "s_hi": repr(s_hi), "worst": worst}]
        return {
            "boxes": [res] if res else [],
            "failed": [] if res else [{"s_lo": repr(s_lo), "s_hi": repr(s_hi), "reason": failure}],
            "over_target": over,
            "halvings": depth,
            "halved": [],
        }
    parts = oto.split_s(s_lo, s_hi)
    subs = [left_box_item((a, b, ends, depth + 1)) for a, b in parts]
    parent = {"s_lo": repr(s_lo), "s_hi": repr(s_hi), "depth": depth, "worst": worst}
    return {
        "boxes": [bx for s in subs for bx in s["boxes"]],
        "failed": [f for s in subs for f in s["failed"]],
        "over_target": [o for s in subs for o in s["over_target"]],
        "halvings": max(s["halvings"] for s in subs),
        "halved": [parent] + [p for s in subs for p in s["halved"]],
    }


def lg_item(item: tuple[Any, ...]) -> dict[str, Any]:
    """LG bound V over rho >= rho_lo for one s rectangle and C box, refined as in outer_tail_olver.enclose."""
    s_lo, s_hi, c_lo, c_hi, rho_lo = item
    rec = json.loads((HERE / "outer-potential-exact.json").read_text())
    num, den = rec["remainder_t"]["num"], rec["remainder_t"]["den"]
    t_out = ope.up(flint.arb(1) / rho_lo)
    work = [(s_lo, s_hi, c_lo, c_hi)]
    worst = 0.0
    for _ in range(oto.MAX_ROUNDS):
        nxt: list[tuple[complex, complex, float, float]] = []
        for a, b, c0, c1 in work:
            v = oto.variation((a, b, c0, c1, t_out, num, den, (A_NUM, A_DEN)))
            if v["upper_box"] <= (1 + oto.TOL_S) * v["upper_point"] or abs(b - a) <= oto.MIN_SEG:
                worst = max(worst, v["upper_box"])
                continue
            nxt.extend((p, q, c0, c1) for p, q in oto.split_s(a, b))
        work = nxt
        if not work:
            break
    ope.require(not work, "LG refinement incomplete")
    return {"s_lo": repr(s_lo), "s_hi": repr(s_hi), "C": [c_lo, c_hi], "rho_lo": rho_lo, "V_upper": worst}


def tracked_item(item: tuple[str, list[float], bool]) -> dict[str, Any]:
    """Enclosure at a tracked root: s = principal sqrt(s^2) as a double, and a C box of the two doubles around the exact
    rational C; the comparison flag takes V_inf / rho^2."""
    c_s, s2, comparison = item
    s = complex(s2[0], s2[1]) ** 0.5
    c_lo, c_hi = ope.outward(c_s)
    terms = potential_terms(comparison)
    box = Box(s, s, c_lo, c_hi)
    t_item = time.time()
    eps = olver_eps(box, RHO_1_TRACKED, comparison)
    res = integrate(box, RHO_1_TRACKED, eps, (RHO_TRACKED_END, RHO_TRACKED_END), terms)
    print(f"tracked C {c_s} comparison {comparison} {time.time() - t_item:.1f} s", file=sys.stderr, flush=True)
    return {"C": c_s, "s": [s.real, s.imag], "comparison": comparison, **res}


def tracked_rows() -> list[tuple[str, list[float]]]:
    rec = json.loads((HERE / "continuation.json").read_text())
    rows = {r["c"]: r["s2"] for t in rec["track"] for r in t["rows"]}
    return [(c, rows[c]) for c in TRACKED_C]


def build() -> dict[str, Any]:
    ends = rho_end_intervals()
    left = cws.ordered_map(left_box_item, [(a, b, ends, 0) for a, b in left_edge_boxes()], min_items=1)
    boxes = [bx for r in left for bx in r["boxes"]]
    failed = [f for r in left for f in r["failed"]]
    halved = [p for r in left for p in r["halved"]]
    over_target = [o for r in left for o in r["over_target"]]
    per_end = []
    for i, (lo, hi) in enumerate(ends if boxes else ()):
        worst = max(boxes, key=lambda bx: bx["ends"][i]["relative_error_bound"])
        per_end.append(
            {
                "l_out": L_OUTS[i],
                "rho_l": [lo, hi],
                "relative_error_bound_max": worst["ends"][i]["relative_error_bound"],
                "argmax_box": worst["box"],
            }
        )
    c_lo, c_hi = ope.c_bounds()
    cb = [
        (c_lo + (c_hi - c_lo) * k / oto.C_BOXES, c_lo + (c_hi - c_lo) * (k + 1) / oto.C_BOXES)
        for k in range(oto.C_BOXES)
    ]
    first_above = next(i for i, (a, b) in enumerate(lg_segments()) if a <= IM_SPLIT <= b) + 1
    upper_segs = lg_segments()[first_above:]
    lg_items = [
        (complex(oto.DELTA_LO, a), complex(oto.DELTA_HI, b), c0, c1, lo)
        for (lo, _hi) in ends
        for a, b in upper_segs
        for c0, c1 in cb
    ]
    lg = cws.ordered_map(lg_item, lg_items, min_items=1)
    lg_summary = []
    for lo, _hi in ends:
        vs = [r["V_upper"] for r in lg if r["rho_lo"] == lo]
        vmax = max(vs)
        lg_summary.append({"rho_lo": lo, "V_upper_max": vmax, "eps_upper": ope.up(flint.arb(vmax).exp() - 1)})
    tracked = cws.ordered_map(
        tracked_item, [(c, s2, cmp) for c, s2 in tracked_rows() for cmp in (False, True)], min_items=1
    )
    deltas = []
    for c_s, _ in tracked_rows():
        ex = next(r for r in tracked if r["C"] == c_s and not r["comparison"])
        co = next(r for r in tracked if r["C"] == c_s and r["comparison"])
        le, lc = flint.acb(*ex["L_center"]), flint.acb(*co["L_center"])
        r_ex = flint.arb(ex["error_bound"]) + flint.arb(ex["L_box_rad"])
        r_co = flint.arb(co["error_bound"]) + flint.arb(co["L_box_rad"])
        num = abs(le - lc) + r_ex + r_co
        den = abs(lc) - r_co
        ope.require(den > 0, f"comparison enclosure reaches zero at C = {c_s}")
        deltas.append(
            {
                "C": c_s,
                "delta_upper": ope.up(num / den),
                "delta_center": float((abs(le - lc) / abs(lc)).mid()),
                "relative_error_bound_exact": ex["relative_error_bound"],
                "relative_error_bound_comparison": co["relative_error_bound"],
            }
        )
    return {
        "method": {
            "N_X": N_X,
            "K_S": K_S,
            "K_C": K_C,
            "R_FACTOR": R_FACTOR,
            "STEP_FRACTION": STEP_FRACTION,
            "DEF_TOL": DEF_TOL,
            "FLOOR_RATIO": FLOOR_RATIO,
            "RHO_1": RHO_1,
            "IM_SPLIT": IM_SPLIT,
            "WIDTH_MAX": WIDTH_MAX,
            "WIDTH_REL": WIDTH_REL,
            "REL_TARGET": REL_TARGET,
            "MAX_HALVINGS": MAX_HALVINGS,
            "RHO_1_TRACKED": RHO_1_TRACKED,
            "RHO_TRACKED_END": RHO_TRACKED_END,
        },
        "C_range": list(ope.C_RANGE),
        "left_edge": {
            "boxes": boxes,
            "failed": failed,
            "halved": halved,
            "over_target": over_target,
            "max_halvings": max(r["halvings"] for r in left),
            "per_end": per_end,
            "initial_boxes": len(left),
            "final_boxes": len(boxes),
        },
        "lg_above_split": {"items": lg, "summary": lg_summary},
        "tracked": {"rows": tracked, "delta": deltas},
    }


def finite_or_none(value: Any) -> Any:
    """The record with every nonfinite float (a failed box's bound) written as null, so the record is written."""
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {k: finite_or_none(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [finite_or_none(v) for v in value]
    return value


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--n-sub", type=int, default=1)
    ap.add_argument("--c-parts", type=int, default=oto.C_BOXES)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if args.probe:
        print(json.dumps(worst_box_probe(args.n_sub, args.c_parts), indent=1))
        return
    ope.require(args.out is not None, "--out FILE, --self-test or --probe")
    rec = build()
    args.out.write_text(json.dumps(finite_or_none(rec), indent=1, sort_keys=True, allow_nan=False) + "\n")
    print(
        json.dumps(
            {
                "per_end": rec["left_edge"]["per_end"],
                "failed": len(rec["left_edge"]["failed"]),
                "lg": rec["lg_above_split"]["summary"],
                "delta": rec["tracked"]["delta"],
            },
            indent=1,
        )
    )
    # The record is written first, so a failed or over-target box stays visible in it; the exit status reports it.
    ope.require(not rec["left_edge"]["failed"], "a left-edge box failed")
    ope.require(not rec["left_edge"]["over_target"], "a left-edge box ended above REL_TARGET")


if __name__ == "__main__":
    main()
