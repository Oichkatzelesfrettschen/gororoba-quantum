"""Symbolic assembly and integer-relation check of the omega = 1 scalar intercept d.

Companion of scripts/cataldo_throat_hypotheses.py. Prediction record:
docs/evidence/cataldo-throat-hypotheses/prediction.md, addendum 5, committed before this script existed.

The omega = 1 scalar s-wave obeys u'' + (s^2 - V) u = 0 with V = (1 + x^2)^-2, and T = law (1 + s^2 D) with
law = 4 s^2/(4 s^2 + pi^2) and D = (8/3) ln(1/s) + d + e s + O(s^2 ln^2 s). Sections:

- symbolic: matched asymptotics in SymPy. The zero-energy solutions v = sqrt(1 + x^2) arccot x and
  w = sqrt(1 + x^2) (Wronskian 1) carry the inner solution f = A (v + s^2 v1) + B (w + s^2 w1), so f(0) = A pi/2 + B
  and f'(0) = -A, and T = s^2/|f(0) f'(0)|^2 for an even potential. The outer solution is e^(i rho) + s^2 f1(rho),
  rho = s x, with the first Born term f1 of the x^-4 tail in closed form through E1. Matching the x^0 and x^1
  coefficients in the overlap fixes A and B, and the series of T/law gives d and e;
- relation: R = D - (8/3) ln(1/s) at s = 1e-35 from the Taylor-Jost solver of cataldo_throat_hypotheses, in
  120-digit arithmetic, and PSLQ on (R, 1, gamma, ln 2, pi, ln 3, zeta(3)); e from s = 1e-18;
- log_squared: the s^2 ln^2(1/s) coefficient g of R (addendum 6) from second differences of
  Q = (R - d - (8/3) s)/s^2 at four values of s equally spaced in ln(1/s).

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import mpmath
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_throat_hypotheses as cth  # noqa: E402

from parallel import ordered_map  # noqa: E402

S_RELATION: str = "1e-35"
S_LINEAR: str = "1e-18"
RELATION_RUNS: tuple[tuple[str, int, float], ...] = (
    (S_RELATION, 120, 200.0),
    (S_RELATION, 140, 200.0),
    (S_RELATION, 120, 300.0),
)
LINEAR_RUN: tuple[str, int, float] = (S_LINEAR, 80, 200.0)
# Q = g L^2 + h L + k + O(s L) with L = ln(1/s); equal steps of 4 ln 10 make the second difference 2 g (4 ln 10)^2.
# g, h and k come from the three smallest s; the remainder of Q at s = 1e-10 measures the s^3 ln(1/s) term of D.
LOG_SQUARED_S: tuple[str, ...] = ("1e-10", "1e-14", "1e-18", "1e-22")
LOG_SQUARED_DIGITS: tuple[int, ...] = (120, 140)
G_EXPECTED = sp.Rational(32, 9)
PSLQ_DIGITS: int = 30
PSLQ_MAXCOEFF: int = 10**4
EXPECTED_RELATION: tuple[int, ...] = (9, -50, 24, 48, 0, 0, 0)
# R - (8/3) s drops the e s term, so the search runs past the 30 digits R itself allows.
LONG_PSLQ_DIGITS: int = 45
EXPECTED_LONG_RELATION: tuple[int, ...] = (9, -50, 24, 48, 0, 0, 0, 0)
EXPECTED_LINEAR: tuple[int, ...] = (3, -8, 0, 0, 0)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"cataldo_intercept_derivation: {message}")


def _zero(expr: Any) -> bool:
    return sp.simplify(expr) == 0


def inner_constants(c8_override: Any = None) -> dict[str, Any]:
    """I = int_0^inf (v^2 - 1) dx and C = lim (int_0^x v w - x^2/2 - (2/3) ln x), each from its integral."""
    x, p = sp.symbols("x phi", positive=True)
    v = sp.sqrt(1 + x**2) * sp.acot(x)
    w = sp.sqrt(1 + x**2)
    require(_zero(sp.diff(v, x, 2) - v / (1 + x**2) ** 2), "v solves the zero-energy equation")
    require(_zero(sp.diff(w, x, 2) - w / (1 + x**2) ** 2), "w solves the zero-energy equation")
    require(_zero(v * sp.diff(w, x) - sp.diff(v, x) * w - 1), "Wronskian v w' - v' w = 1")
    # C: an elementary antiderivative of v w = (1 + x^2)(pi/2 - arctan x), checked by differentiation.
    f_vw = (x + x**3 / 3) * (sp.pi / 2 - sp.atan(x)) + x**2 / 6 + sp.log(1 + x**2) / 3
    require(_zero(sp.diff(f_vw, x) - (1 + x**2) * (sp.pi / 2 - sp.atan(x))), "antiderivative of v w")
    c8 = sp.limit(f_vw - f_vw.subs(x, 0) - x**2 / 2 - sp.Rational(2, 3) * sp.log(x), x, sp.oo)
    c_used = c8 if c8_override is None else c8_override
    # I: x = cot(phi) turns v^2 - 1 into phi^2/sin^2(phi) - 1 and dx into -csc^2(phi) dphi, so
    # I = int_0^(pi/2) (phi^2 - sin^2 phi) csc^4 phi dphi. One integration by parts with
    # d(-(cot + cot^3/3)) = csc^4 leaves int_0^(pi/2) g with g = (2 phi - sin 2 phi)(cot phi + cot^3 phi/3).
    g = (2 * p - sp.sin(2 * p)) * (sp.cot(p) + sp.cot(p) ** 3 / 3)
    boundary = -(p**2 - sp.sin(p) ** 2) * (sp.cot(p) + sp.cot(p) ** 3 / 3)
    require(_zero(sp.diff(boundary, p) + g - (p**2 - sp.sin(p) ** 2) / sp.sin(p) ** 4), "integration by parts")
    require(sp.limit(boundary, p, 0, "+") == 0 and sp.limit(boundary, p, sp.pi / 2, "-") == 0, "boundary terms")
    # g = (4/3) phi cot phi + E with E elementary-integrable; FE is its antiderivative.
    e_part = (
        sp.Rational(2, 3) * p * sp.cot(p) / sp.sin(p) ** 2
        - 2 * sp.cos(p) ** 2
        - sp.Rational(2, 3) * sp.cos(p) ** 4 / sp.sin(p) ** 2
    )
    require(_zero(g - sp.Rational(4, 3) * p * sp.cot(p) - e_part), "split of g")
    fe = -p * sp.cot(p) ** 2 / 3 + sp.cot(p) / 3 - p / 3 - sp.sin(2 * p) / 3
    require(_zero(sp.diff(fe, p) - e_part), "antiderivative of the elementary part")
    fe_range = sp.limit(fe, p, sp.pi / 2, "-") - sp.limit(fe, p, 0, "+")
    # int_0^(pi/2) phi cot phi = -int_0^(pi/2) ln sin phi = (pi/2) ln 2 (Euler's integral), checked to 50 digits.
    euler = sp.pi / 2 * sp.log(2)
    with mpmath.workdps(50):
        quad = mpmath.quad(lambda t: t * mpmath.cot(t), [0, mpmath.pi / 2])
        require(abs(quad - mpmath.pi / 2 * mpmath.log(2)) < mpmath.mpf(10) ** -45, "Euler's integral")
    i_val = sp.simplify(sp.Rational(4, 3) * euler + fe_range)
    # Cross-check by quadrature in x on [0, 1] and in y = 1/x on [0, 1], at 80 digits for the cancellation of
    # (1 + y^2) arctan(y)^2 - y^2 near y = 0.
    with mpmath.workdps(80):
        head = mpmath.quad(lambda t: (1 + t * t) * mpmath.acot(t) ** 2 - 1, [0, 1])
        tail = mpmath.quad(lambda y: ((1 + y * y) * mpmath.atan(y) ** 2 - y * y) / y**4, [0, 1])
        i_quad = head + tail
        require(abs(i_quad - sp.N(i_val, 80)) < mpmath.mpf(10) ** -30, f"I quadrature {i_quad}")
    return {"x": x, "v": v, "w": w, "f_vw": f_vw, "C_true": c8, "C": c_used, "I": i_val}


def born_term() -> tuple[Any, Any]:
    """f1 with f1'' + f1 = rho^-4 e^(i rho) and f1 -> 0 at infinity, and its expansion at small rho."""
    rho = sp.symbols("rho", positive=True)
    f1 = sp.exp(sp.I * rho) * (1 / (6 * rho**2) + sp.I / (3 * rho)) - sp.Rational(2, 3) * sp.exp(
        -sp.I * rho
    ) * sp.expint(1, -2 * sp.I * rho)
    require(_zero(sp.diff(f1, rho, 2) + f1 - sp.exp(sp.I * rho) / rho**4), "f1 solves the Born equation")
    return rho, sp.expand(sp.series(f1, rho, 0, 2).removeO())


def symbolic_assembly(c8_override: Any = None) -> dict[str, Any]:
    k = inner_constants(c8_override)
    x, v, w = k["x"], k["v"], k["w"]
    s = sp.symbols("s", positive=True)
    big_l, log_s = sp.symbols("L log_s", real=True)  # L stands for ln x
    rho, f1_small = born_term()
    v_inf = sp.series(v, x, sp.oo, 6).removeO()
    w_inf = sp.series(w, x, sp.oo, 6).removeO()
    vv_tail = sp.integrate(sp.series(v**2 - 1, x, sp.oo, 6).removeO(), (x, x, sp.oo))
    int_vv = x + k["I"] - vv_tail
    # int_0^x v w at large x; its constant term is C_true, replaced by C in the mutant of the self-test.
    int_vw = sp.expand(sp.series(k["f_vw"] - k["f_vw"].subs(x, 0), x, sp.oo, 6).removeO() - k["C_true"] + k["C"])
    int_ww = x + x**3 / 3
    v1 = sp.expand(-w_inf * int_vv + v_inf * int_vw)
    w1 = sp.expand(-w_inf * int_vw + v_inf * int_ww)
    a2, a3, b1, b2, b3 = sp.symbols("a2 a3 b1 b2 b3")
    amp_a = 1 + a2 * s**2 + a3 * s**3
    amp_b = b1 * s + b2 * s**2 + b3 * s**3
    inner = sp.expand(amp_a * (v_inf + s**2 * v1) + amp_b * (w_inf + s**2 * w1)).subs(sp.log(x), big_l)
    outer_plane = sum((sp.I * s * x) ** n / sp.factorial(n) for n in range(4))
    outer_born = f1_small.subs(sp.log(rho), log_s + big_l).subs(rho, s * x)
    outer = sp.expand(outer_plane + s**2 * outer_born)
    diff = sp.expand(outer - inner)

    def coef(power_x: int, power_l: int, power_s: int) -> Any:
        term = diff.coeff(big_l, power_l) if power_l else diff.subs(big_l, 0)
        term = sp.expand(term)
        term = term.coeff(x, power_x) if power_x else sp.expand(term).as_independent(x, as_Add=True)[0]
        term = sp.expand(term)
        return term.coeff(s, power_s) if power_s else term.as_independent(s, as_Add=True)[0]

    equations = [coef(0, 0, n) for n in (2, 3)] + [coef(1, 0, n) for n in (1, 2, 3)]
    solution = sp.solve(equations, [a2, a3, b1, b2, b3], dict=True)
    require(len(solution) == 1, f"matching solution count {len(solution)}")
    sol = solution[0]
    # The lowest orders hold by the normalization a0 = 1 and the choices a1 = b0 = 0; checked, not assumed.
    consistency = {
        "x0_L0_s0": coef(0, 0, 0).subs(sol),
        "x0_L0_s1": coef(0, 0, 1).subs(sol),
        "x1_L0_s0": coef(1, 0, 0).subs(sol),
        "x0_L1_s2": coef(0, 1, 2).subs(sol),
        "x1_L1_s3": coef(1, 1, 3).subs(sol),
        "x2_L0_s2": coef(2, 0, 2).subs(sol),
        "x3_L0_s3": coef(3, 0, 3).subs(sol),
    }
    for name, value in consistency.items():
        require(_zero(value), f"overlap consistency {name} = {value}")
    amp_a_s, amp_b_s = amp_a.subs(sol), amp_b.subs(sol)
    product = sp.expand((amp_a_s * sp.pi / 2 + amp_b_s) * (-amp_a_s))
    modulus = sp.expand(product * sp.conjugate(product))
    ratio = sp.series((sp.pi**2 / 4 + s**2) / modulus, s, 0, 4).removeO()
    d_series = sp.expand((ratio - 1) / s**2)
    log_coefficient = sp.simplify(d_series.coeff(log_s, 1).subs(s, 0))
    d_val = sp.simplify(d_series.subs(log_s, 0).subs(s, 0))
    e_val = sp.simplify(sp.expand(d_series).coeff(s, 1).subs(log_s, 0))
    d_closed = sp.Rational(50, 9) - sp.Rational(8, 3) * sp.EulerGamma - sp.Rational(16, 3) * sp.log(2)
    return {
        "I": k["I"],
        "C": k["C"],
        "f1_small_rho": f1_small,
        "A": amp_a_s,
        "B": amp_b_s,
        "log_coefficient": log_coefficient,
        "d": d_val,
        "e": e_val,
        "d_minus_closed": sp.simplify(d_val - d_closed),
        "e_minus_8_3": sp.simplify(e_val - sp.Rational(8, 3)),
    }


def high_precision_r(item: tuple[str, int, float]) -> str:
    """R = D - (8/3) ln(1/s) as a string of up to 85 digits, from the Taylor-Jost solver at the given digits and
    matching radius."""
    s_text, digits, match = item
    with mpmath.workdps(digits):
        s_ = mpmath.mpf(s_text)
        s2 = s_ * s_
        big = mpmath.mpf(match) / s_
        u, du = cth._jost_right(s_, big, "ellis")
        x = big
        while x > -big:
            radius = mpmath.sqrt(1 + x * x) / 2
            h = -min(radius, mpmath.mpf(cth.ARB_OSC) / s_, x + big)
            u, du = cth._taylor_step(x, h, u, du, s2, "ellis")
            x += h
        f, df = cth._jost_right(s_, -x, "ellis")
        inc, dinc = mpmath.conj(f), -mpmath.conj(df)
        ref, dref = f, -df
        amp = (u * dref - du * ref) / (inc * dref - dinc * ref)
        trans = 1 / abs(amp) ** 2
        law = 4 * s2 / (4 * s2 + mpmath.pi**2)
        r_val = (trans / law - 1) / s2 - mpmath.mpf(8) / 3 * mpmath.log(1 / s_)
        return mpmath.nstr(r_val, min(85, digits - 5))


def d_closed_mp() -> Any:
    return mpmath.mpf(50) / 9 - mpmath.mpf(8) / 3 * mpmath.euler - mpmath.mpf(16) / 3 * mpmath.log(2)


def relation(value: Any, basis: list[Any]) -> list[int] | None:
    with mpmath.workdps(PSLQ_DIGITS):
        vec = [mpmath.mpf(value)] + [mpmath.mpf(b) for b in basis]
        # mpmath's default tolerance is 2^(-0.75 prec), about 23 digits at 30; the stated 30-digit search uses 1e-28.
        found = mpmath.pslq(vec, tol=mpmath.mpf(10) ** (2 - PSLQ_DIGITS), maxcoeff=PSLQ_MAXCOEFF, maxsteps=10**6)
    if found is None:
        return None
    sign = 1 if found[0] > 0 else -1
    return [sign * c for c in found]


def linear_relation(value: Any) -> list[int] | None:
    with mpmath.workdps(16):
        found = mpmath.pslq(
            [mpmath.mpf(value), 1, mpmath.pi, mpmath.euler, mpmath.log(2)],
            tol=mpmath.mpf(10) ** -11,
            maxcoeff=100,
            maxsteps=10**5,
        )
    return None if found is None else [c if found[0] > 0 else -c for c in found]


def log_squared(r_texts: list[str]) -> dict[str, Any]:
    """g, h and k of Q = g L^2 + h L + k through the three smallest s (equal steps in L = ln(1/s)), the remainder of
    Q at the largest s divided by s L (the s^3 ln(1/s) coefficient of D), and the third difference of all four.
    Call at 60 digits or more."""
    s_vals = [mpmath.mpf(t) for t in LOG_SQUARED_S]
    pairs = zip(r_texts, s_vals, strict=True)
    q = [(mpmath.mpf(r) - d_closed_mp() - mpmath.mpf(8) / 3 * s) / (s * s) for r, s in pairs]
    big_l = [mpmath.log(1 / s) for s in s_vals]
    step = big_l[2] - big_l[1]
    g = (q[3] - 2 * q[2] + q[1]) / (2 * step * step)
    h = (q[2] - q[1]) / step - g * (big_l[2] + big_l[1])
    k = q[1] - g * big_l[1] ** 2 - h * big_l[1]
    remainder = q[0] - (g * big_l[0] ** 2 + h * big_l[0] + k)
    return {
        "g": g,
        "h": h,
        "k": k,
        "s_log_coefficient": remainder / (s_vals[0] * big_l[0]),
        "third": q[3] - 3 * q[2] + 3 * q[1] - q[0],
    }


def h_closed_mp() -> Any:
    """h = (8/3) d + 152/135 - 32/(3 pi^2), matched from the ln x part of the second inner correction v_2 against the
    outer region; the second Born term does not enter at this order."""
    return mpmath.mpf(8) / 3 * d_closed_mp() + mpmath.mpf(152) / 135 - mpmath.mpf(32) / (3 * mpmath.pi**2)


def long_relation(value: Any) -> list[int] | None:
    with mpmath.workdps(LONG_PSLQ_DIGITS):
        with mpmath.workdps(LONG_PSLQ_DIGITS + 10):
            basis = [mpmath.mpf(1), mpmath.euler, mpmath.log(2), mpmath.pi, mpmath.log(3), mpmath.zeta(3), mpmath.pi**2]
        vec = [mpmath.mpf(value)] + [mpmath.mpf(b) for b in basis]
        found = mpmath.pslq(vec, tol=mpmath.mpf(10) ** (2 - LONG_PSLQ_DIGITS), maxcoeff=PSLQ_MAXCOEFF, maxsteps=10**6)
    if found is None:
        return None
    sign = 1 if found[0] > 0 else -1
    return [sign * c for c in found]


def relation_basis() -> list[Any]:
    with mpmath.workdps(PSLQ_DIGITS + 10):
        return [mpmath.mpf(1), mpmath.euler, mpmath.log(2), mpmath.pi, mpmath.log(3), mpmath.zeta(3)]


def build_result() -> dict[str, Any]:
    sym = symbolic_assembly()
    require(sym["d_minus_closed"] == 0 and sym["e_minus_8_3"] == 0, "symbolic d or e")
    require(sym["log_coefficient"] == sp.Rational(-8, 3), "log coefficient")
    log_items = [(s_text, digits, 200.0) for digits in LOG_SQUARED_DIGITS for s_text in LOG_SQUARED_S]
    runs = ordered_map(high_precision_r, list(RELATION_RUNS) + [LINEAR_RUN] + log_items, min_items=2)
    # Every perturbation and residual is formed at 90 digits: at the ambient 15 digits a shift of 1e-20 rounds away,
    # and below 85 digits the two solver precisions of the log-squared runs would parse to the same value.
    with mpmath.workdps(90):
        r_main = mpmath.mpf(runs[0])
        refine = [abs(mpmath.mpf(r) - r_main) for r in runs[1:3]]
        gap = r_main - d_closed_mp()
        r_shifted = r_main + mpmath.mpf("1e-20")
        shift = r_shifted - r_main
        e_num = (mpmath.mpf(runs[3]) - d_closed_mp()) / mpmath.mpf(S_LINEAR)
        e_gap = e_num - mpmath.mpf(8) / 3
        e_shifted = e_num + mpmath.mpf("1e-9")
        g_by_digits = [log_squared(runs[4 + 4 * i : 8 + 4 * i]) for i in range(len(LOG_SQUARED_DIGITS))]
        g_main = g_by_digits[0]
        g_gap = g_main["g"] - mpmath.mpf(32) / 9
        g_change = abs(g_by_digits[1]["g"] - g_main["g"])
        h_gap = g_main["h"] - h_closed_mp()
        r_long = r_main - mpmath.mpf(8) / 3 * mpmath.mpf(S_RELATION)
        r_long_shifted = r_long + mpmath.mpf("1e-35")
    long_found = long_relation(r_long)
    long_perturbed = long_relation(r_long_shifted)
    found = relation(r_main, relation_basis())
    perturbed = relation(r_shifted, relation_basis())
    lin = linear_relation(e_num)
    lin_perturbed = linear_relation(e_shifted)
    return {
        "symbolic": {
            "I": str(sym["I"]),
            "C": str(sym["C"]),
            "f1_small_rho": str(sym["f1_small_rho"]),
            "A": str(sym["A"]),
            "B": str(sym["B"]),
            "log_coefficient": str(sym["log_coefficient"]),
            "d": str(sym["d"]),
            "e": str(sym["e"]),
            "d_minus_closed": str(sym["d_minus_closed"]),
            "e_minus_8_3": str(sym["e_minus_8_3"]),
        },
        "relation": {
            "s": S_RELATION,
            "runs_digits_match": [list(r[1:]) for r in RELATION_RUNS],
            "R_45_digits": mpmath.nstr(r_main, 45),
            "R_minus_d_closed": mpmath.nstr(gap, 3),
            "refinement_changes": [mpmath.nstr(c, 3) for c in refine],
            "basis": ["R", "1", "gamma", "ln 2", "pi", "ln 3", "zeta(3)"],
            "pslq_digits": PSLQ_DIGITS,
            "pslq_maxcoeff": PSLQ_MAXCOEFF,
            "relation": found,
            "applied_shift": mpmath.nstr(shift, 3),
            "relation_on_R_plus_1e-20": perturbed,
            "long_search": {
                "value": "R - (8/3) s",
                "basis": ["R - (8/3) s", "1", "gamma", "ln 2", "pi", "ln 3", "zeta(3)", "pi^2"],
                "pslq_digits": LONG_PSLQ_DIGITS,
                "relation": long_found,
                "relation_on_value_plus_1e-35": long_perturbed,
            },
        },
        "linear": {
            "s": S_LINEAR,
            "digits_match": list(LINEAR_RUN[1:]),
            "e_numeric": mpmath.nstr(e_num, 15),
            "e_minus_8_3": mpmath.nstr(e_gap, 3),
            "basis": ["e", "1", "pi", "gamma", "ln 2"],
            "relation": lin,
            "relation_on_e_plus_1e-9": lin_perturbed,
        },
        "log_squared": {
            "s": list(LOG_SQUARED_S),
            "digits": list(LOG_SQUARED_DIGITS),
            "match": 200.0,
            "fit_points": list(LOG_SQUARED_S[1:]),
            "g": mpmath.nstr(g_main["g"], 15),
            "g_minus_32_9": mpmath.nstr(g_gap, 3),
            "h": mpmath.nstr(g_main["h"], 11),
            "h_closed": "(8/3) d + 152/135 - 32/(3 pi^2)",
            "h_minus_closed": mpmath.nstr(h_gap, 3),
            "k": mpmath.nstr(g_main["k"], 10),
            "s_log_coefficient_of_D": mpmath.nstr(g_main["s_log_coefficient"], 5),
            "third_difference_all_four": mpmath.nstr(g_main["third"], 3),
            "g_change_at_higher_digits": mpmath.nstr(g_change, 3),
        },
    }


def validate(result: dict[str, Any]) -> None:
    rel = result["relation"]
    require(rel["relation"] == list(EXPECTED_RELATION), f"relation {rel['relation']}")
    require(rel["relation_on_R_plus_1e-20"] is None, "a relation on the perturbed R")
    require(abs(float(rel["R_minus_d_closed"])) < 1e-33, f"R - d_closed {rel['R_minus_d_closed']}")
    require(all(float(c) < 1e-40 for c in rel["refinement_changes"]), f"refinements {rel['refinement_changes']}")
    require(abs(float(rel["applied_shift"]) / 1e-20 - 1.0) < 1e-3, f"applied shift {rel['applied_shift']}")
    lin = result["linear"]
    require(abs(float(lin["e_minus_8_3"])) < 1e-12, f"e - 8/3 {lin['e_minus_8_3']}")
    require(lin["relation"] == list(EXPECTED_LINEAR), f"linear relation {lin['relation']}")
    require(lin["relation_on_e_plus_1e-9"] is None, "a linear relation on the perturbed e")
    long = rel["long_search"]
    require(long["relation"] == list(EXPECTED_LONG_RELATION), f"long relation {long['relation']}")
    require(long["relation_on_value_plus_1e-35"] is None, "a long relation on the perturbed value")
    sq = result["log_squared"]
    require(abs(float(sq["g_minus_32_9"])) < 1e-12, f"g - 32/9 {sq['g_minus_32_9']}")
    require(abs(float(sq["h_minus_closed"])) < 1e-10, f"h - closed {sq['h_minus_closed']}")
    require(
        10.35 < float(sq["s_log_coefficient_of_D"]) < 10.99, f"s ln(1/s) coefficient {sq['s_log_coefficient_of_D']}"
    )
    require(float(sq["g_change_at_higher_digits"]) < 1e-12, f"g change {sq['g_change_at_higher_digits']}")


def run_self_test() -> None:
    # Mutant: C = 1 in place of 8/9 moves the assembled d by 4/9.
    mutant = symbolic_assembly(c8_override=sp.Integer(1))
    require(sp.simplify(mutant["d_minus_closed"] - sp.Rational(4, 9)) == 0, f"C mutant {mutant['d_minus_closed']}")
    # Mutant: the Born term without its E1 part fails its equation.
    rho = sp.symbols("rho", positive=True)
    bad = sp.exp(sp.I * rho) * (1 / (6 * rho**2) + sp.I / (3 * rho))
    require(not _zero(sp.diff(bad, rho, 2) + bad - sp.exp(sp.I * rho) / rho**4), "Born mutant passes")
    # Mutant: PSLQ finds no relation for a number unrelated to the basis.
    with mpmath.workdps(PSLQ_DIGITS + 10):
        unrelated = mpmath.sqrt(2) + mpmath.e
    require(relation(unrelated, relation_basis()) is None, "PSLQ relation for sqrt(2) + e")
    # Known-good: the closed form itself returns the expected relation.
    with mpmath.workdps(PSLQ_DIGITS + 10):
        closed = d_closed_mp()
    require(relation(closed, relation_basis()) == list(EXPECTED_RELATION), "PSLQ on the closed form")
    # Mutant: a shift of 1e-20 formed at the ambient 15 digits rounds away, so the control must be formed at 60.
    with mpmath.workdps(60):
        anchor = d_closed_mp()
    with mpmath.workdps(15):
        coarse = +anchor
        require(coarse + mpmath.mpf("1e-20") == coarse, "a 1e-20 shift survived at 15 digits")
    with mpmath.workdps(60):
        high = anchor + mpmath.mpf("1e-20")
        require(abs((high - anchor) / mpmath.mpf("1e-20") - 1) < mpmath.mpf(10) ** -3, "a 60-digit shift moved")
    # Known-good and mutant for the log-squared extraction: Q = (32/9) L^2 + 2 L + 1 + (32/3) s L returns g = 32/9 and
    # the s L coefficient 32/3; an added L^3 term moves g.
    with mpmath.workdps(60):
        fake = []
        cubic = []
        for t in LOG_SQUARED_S:
            s_ = mpmath.mpf(t)
            big = mpmath.log(1 / s_)
            base = d_closed_mp() + mpmath.mpf(8) / 3 * s_
            fake.append(base + s_ * s_ * (mpmath.mpf(32) / 9 * big**2 + 2 * big + 1 + mpmath.mpf(32) / 3 * s_ * big))
            cubic.append(fake[-1] + s_ * s_ * big**3 / 1000)
        good = log_squared([mpmath.nstr(f, 58) for f in fake])
        bad = log_squared([mpmath.nstr(f, 58) for f in cubic])
        require(abs(good["g"] - mpmath.mpf(32) / 9) < mpmath.mpf(10) ** -12, f"log-squared known-good {good['g']}")
        require(abs(good["s_log_coefficient"] / (mpmath.mpf(32) / 3) - 1) < 1e-2, "known-good s L coefficient")
        require(abs(bad["g"] - mpmath.mpf(32) / 9) > mpmath.mpf(10) ** -3, "log-squared cubic mutant")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the mutant controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_intercept_derivation self-test: PASS")
        return 0
    result = build_result()
    validate(result)
    data = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_intercept_derivation check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
