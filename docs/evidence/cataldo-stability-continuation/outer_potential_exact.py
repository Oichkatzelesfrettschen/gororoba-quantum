"""Exact outer potential of the even radial equation at omega = 3 under the stiffness law C/r^5 (SymPy, python-flint).

The solver's even equation c2 X'' + c1 X' + c0 X = s^2 (-d) X (scripts/cataldo_wormhole_stability.py, generic_reduction
on the stiff:C background) reads, in the areal radius r = 1 + y^2, X_rr + P X_r = (s^2 A - B) X with X_y = 2 y X_r and
X_yy = 2 X_r + 4 y^2 X_rr. Its Liouville form is u'' = (s^2 A + V_r) u with V_r = -B + P^2 / 4 + P_r / 2. The record
states P, A, B and V_r as exact rational functions of r, the coefficients c1 and c0 being affine in C; the series of
rho^2 V_r in 1 / rho with rho = r - 1, each coefficient a polynomial in C; and a rigorous upper bound (ball arithmetic)
of |rho^3 delta V| on rho >= rho0, uniform over C in [3.2, 10], with delta V = V_r - V_inf / rho^2.

Usage: $PYTHON outer_potential_exact.py --self-test | --out FILE
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import sys
from pathlib import Path
from typing import Any

import flint
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import throat_structure as ts  # noqa: E402

cws = ts.cws
R, RHO, T, CS = sp.symbols("r rho t C")
C_STAR = "3277023/1000000"
C_RANGE = ("16/5", "10")
SERIES_ORDER = 6
# Values printed in outer-tail-coulomb.md (90-digit evaluations fitted at nine radii), with their printed precision.
FITTED = {
    "0": {"V_inf": ("6", 1e-9), "b3": ("-13.4444", 1e-4), "b4": ("24.864", 1e-3), "b5": ("-41.58", 1e-2)},
    C_STAR: {"V_inf": ("5.75817", 1e-5), "b3": ("-13.0518", 1e-4), "b4": ("24.715", 1e-3), "b5": ("-42.20", 1e-2)},
}
GAMMA_RED_TEAM_C_STAR = 0.514
MAJORANT_RHO0: tuple[int, ...] = (5, 50, 390, 1990)
MAJORANT_TOL = 1e-3
flint.ctx.prec = 128


def require(ok: bool, msg: str) -> None:
    if not ok:
        raise SystemExit(f"outer_potential_exact: {msg}")


def equation_in_r(coeffs: tuple[sp.Expr, ...]) -> dict[str, sp.Expr]:
    """P, A, B of X_rr + P X_r = (s^2 A - B) X and V_r(rho), from (c2, c1, c0, d) as functions of y."""
    c2, c1, c0, d = coeffs
    y = ts.Y

    def to_r(e: sp.Expr) -> sp.Expr:
        return sp.cancel(sp.cancel(sp.together(e)).subs(y, sp.sqrt(R - 1)))

    p = to_r((2 * c2 + 2 * y * c1) / (4 * y**2 * c2))
    a = to_r(-d / (4 * y**2 * c2))
    b = to_r(c0 / (4 * y**2 * c2))
    v = sp.cancel(-b + p**2 / 4 + sp.diff(p, R) / 2)
    return {"P": p, "A": a, "B": b, "V_rho": sp.cancel(v.subs(R, 1 + RHO))}


def closure_item(c_s: str) -> dict[str, str]:
    """The exact equation in r for one rational C, from the solver's own background substitution."""
    eq = equation_in_r(ts.raw_coefficients(c_s))
    return {k: str(v) for k, v in eq.items()}


def symbolic_in_c(at0: tuple[sp.Expr, ...], at1: tuple[sp.Expr, ...]) -> tuple[sp.Expr, ...]:
    """(c2, c1, c0, d) as functions of y and C, from C = 0 and C = 1, with c2 and d free of C and c1, c0 affine in C."""
    c2, c1, c0, d = at0
    require(sp.simplify(at1[0] - c2) == 0 and sp.simplify(at1[3] - d) == 0, "c2 or d depends on C")
    return (c2, c1 + CS * (at1[1] - c1), c0 + CS * (at1[2] - c0), d)


def series_coefficients(v_rho: sp.Expr) -> list[sp.Expr]:
    """Coefficients e_k of rho^2 V_r = sum_k e_k rho^-k, k = 0 .. SERIES_ORDER - 1, exact in C."""
    w = sp.Symbol("w")
    ser = sp.series(sp.cancel(v_rho.subs(RHO, 1 / w) / w**2), w, 0, SERIES_ORDER).removeO()
    return [sp.expand(ser.coeff(w, k)) for k in range(SERIES_ORDER)]


def remainder_polys(v_rho: sp.Expr, v_inf: sp.Expr) -> tuple[list[tuple[int, int, int, int]], ...]:
    """rho^3 delta V as num(t, C) / den(t, C) with t = 1 / rho: integer-coefficient term lists (i, j, p, q)."""
    dt = sp.cancel(((v_rho - v_inf / RHO**2) * RHO**3).subs(RHO, 1 / T))
    num, den = sp.fraction(dt)
    out = []
    for e in (num, den):
        poly = sp.Poly(sp.expand(e), T, CS)
        out.append([(int(i), int(j), int(sp.Rational(c).p), int(sp.Rational(c).q)) for (i, j), c in poly.terms()])
    return tuple(out)


def poly_ball(terms: list[tuple[int, int, int, int]], t: Any, c: Any) -> Any:
    total = flint.arb(0)
    for i, j, p, q in terms:
        total += flint.arb(p) / flint.arb(q) * t**i * c**j
    return total


def ball(lo: float, hi: float) -> Any:
    """The interval [lo, hi] as a ball: the union of the two exact float endpoints, so no rounding narrows it."""
    return flint.arb(lo).union(flint.arb(hi))


def outward(q: str) -> tuple[float, float]:
    """The nearest floats at or below and at or above the exact rational q, so a float box built on them contains q."""
    exact = sp.Rational(q)
    v = float(exact)
    lo = v if sp.Rational(v) <= exact else math.nextafter(v, -math.inf)
    hi = v if sp.Rational(v) >= exact else math.nextafter(v, math.inf)
    return lo, hi


def c_bounds() -> tuple[float, float]:
    """Float endpoints of a box that contains C_RANGE."""
    return outward(C_RANGE[0])[0], outward(C_RANGE[1])[1]


def up(x: Any) -> float:
    """A float at or above every point of the ball x: its upper endpoint, raised by a relative 1e-12 against the
    rounding of the conversion to float."""
    if not x.is_finite():
        return math.inf
    v = float(x.upper())
    return v + abs(v) * 1e-12 + 1e-300 if math.isfinite(v) else math.inf


def sup_abs_remainder(item: tuple[Any, ...]) -> dict[str, Any]:
    """Branch and bound for sup |num / den| over t in [0, 1 / rho0], C in C_RANGE: a rigorous upper bound and the
    largest midpoint value as its lower estimate."""
    rho0, num, den, c_lo, c_hi = item
    t_hi = up(flint.arb(1) / rho0)  # at or above 1 / rho0, so [0, t_hi] covers rho >= rho0

    def upper(box: tuple[float, float, float, float]) -> float:
        t, c = ball(box[0], box[1]), ball(box[2], box[3])
        dv = poly_ball(den, t, c)
        if dv.contains(0):
            return math.inf
        return up(abs(poly_ball(num, t, c) / dv))

    def point(tv: float, cv: float) -> float:
        return float(abs(poly_ball(num, flint.arb(tv), flint.arb(cv)) / poly_ball(den, flint.arb(tv), flint.arb(cv))))

    corners = [point(tv, cv) for tv in (0.0, t_hi) for cv in (c_lo, c_hi)]
    lower = max(corners)
    arg = [(tv, cv) for tv in (0.0, t_hi) for cv in (c_lo, c_hi)][corners.index(lower)]
    box0 = (0.0, t_hi, c_lo, c_hi)
    heap = [(-upper(box0), box0)]
    for _ in range(200000):
        neg, box = heap[0]
        if -neg <= lower * (1 + MAJORANT_TOL):
            break
        heapq.heappop(heap)
        t0, t1, c0, c1 = box
        tm, cm = (t0 + t1) / 2, (c0 + c1) / 2
        val = point(tm, cm)
        if val > lower:
            lower, arg = val, (tm, cm)
        for sub in ((t0, tm, c0, cm), (tm, t1, c0, cm), (t0, tm, cm, c1), (tm, t1, cm, c1)):
            heapq.heappush(heap, (-upper(sub), sub))
    return {
        "rho0": rho0,
        "upper_bound": -heap[0][0],
        "lower_estimate": lower,
        "argmax_rho": (1.0 / arg[0]) if arg[0] > 0 else "infinity",
        "argmax_C": arg[1],
        "converged": bool(-heap[0][0] <= lower * (1 + MAJORANT_TOL)),
    }


def gamma_red_team(a: sp.Expr, b3: float, b4: float, mu: float) -> float:
    """The kappa^2 ln kappa coefficient of ln(B/A), red-team formula (kappa2-log-extraction.md, decided there)."""
    af = float(a)
    return (
        -b4 / (2 * mu * (mu**2 - 1))
        - 2 * af * b3 / (mu * (4 * mu**2 - 1))
        + 3 * b3**2 / (2 * mu * (mu**2 - 1) * (4 * mu**2 - 1))
    )


def build() -> dict[str, Any]:
    closures = list(ts.CLOSURES) + ["0", "1"]
    per = dict(zip(closures, cws.ordered_map(closure_item, closures), strict=True))
    sym = equation_in_r(symbolic_in_c(ts.raw_coefficients("0"), ts.raw_coefficients("1")))
    for c_s, rec in per.items():
        for k in ("P", "A", "B", "V_rho"):
            require(
                sp.cancel(sym[k].subs(CS, sp.Rational(c_s)) - sp.sympify(rec[k], locals={"C": CS})) == 0,
                f"symbolic {k} differs from the solver substitution at C = {c_s}",
            )
    iso = equation_in_r(
        tuple(
            sp.simplify(cws._background_substitution(ts.OMEGA, "isotropic")(cws.generic_reduction()[k]))
            for k in ("c2", "c1", "c0", "d")
        )
    )
    require(sp.cancel(iso["V_rho"] - sym["V_rho"].subs(CS, 0)) == 0, "isotropic closure differs from C = 0")
    coeffs = series_coefficients(sym["V_rho"])
    v_inf = coeffs[0]
    require(sp.expand(v_inf - ((CS - 4) ** 2 / 64 + sp.Rational(23, 4))) == 0, "V_inf differs from tail_exact")
    fitted_check = {}
    for c_s, fits in FITTED.items():
        row = {}
        for idx, key in enumerate(("V_inf", "b3", "b4", "b5")):
            exact = float(coeffs[idx].subs(CS, sp.Rational(c_s)))
            ref, tol = fits[key]
            require(abs(exact - float(ref)) <= tol, f"{key} at C = {c_s}: exact {exact} against fitted {ref}")
            row[key] = {"exact": exact, "fitted": ref}
        fitted_check[c_s] = row
    cstar = sp.Rational(C_STAR)
    mu_star = float(sp.sqrt(v_inf.subs(CS, cstar) + sp.Rational(1, 4)))
    gamma = gamma_red_team(
        sp.Rational(4, 3), float(coeffs[1].subs(CS, cstar)), float(coeffs[2].subs(CS, cstar)), mu_star
    )
    require(abs(gamma - GAMMA_RED_TEAM_C_STAR) < 5e-3, f"gamma at C* from exact coefficients {gamma}")
    num, den = remainder_polys(sym["V_rho"], v_inf)
    c_lo, c_hi = c_bounds()
    majorant = cws.ordered_map(sup_abs_remainder, [(r0, num, den, c_lo, c_hi) for r0 in MAJORANT_RHO0], min_items=1)
    den_rho = sp.factor(sp.fraction(sym["V_rho"])[1])
    return {
        "P": str(sp.factor(sym["P"])),
        "A": str(sp.factor(sym["A"])),
        "B": str(sp.factor(sym["B"])),
        "V_rho": str(sym["V_rho"]),
        "V_rho_denominator": str(den_rho),
        "series_rho2_V": [str(sp.factor(e)) for e in coeffs],
        "series_note": "rho^2 V_r = sum_k e_k rho^-k; b_(k+2) = e_k; V_inf = e_0",
        "V_inf": str(sp.factor(v_inf)),
        "fitted_check": fitted_check,
        "gamma_red_team_at_C_star": gamma,
        "mu_at_C_star": mu_star,
        "remainder_num_terms": len(num),
        "remainder_den_terms": len(den),
        "remainder_t": {"num": num, "den": den},
        "majorant": majorant,
        "closures_checked": closures,
    }


def self_test() -> None:
    """Calibration of the branch and bound on a function with a known sup, and one exact closure."""
    num = [(0, 0, 1, 1), (1, 0, -3, 1)]  # 1 - 3 t
    den = [(0, 0, 1, 1)]
    res = sup_abs_remainder((1.0, num, den, 0.0, 1.0))  # sup |1 - 3 t| on [0, 1] is 2 at t = 1
    require(
        res["converged"] and abs(res["upper_bound"] - 2.0) < 3e-3 and res["upper_bound"] >= 2.0, f"calibration {res}"
    )
    bad = sup_abs_remainder((1.0, [(0, 0, 1, 1)], [(1, 0, 1, 1), (0, 0, -1, 2)], 0.0, 1.0))  # 1 / (t - 1/2): unbounded
    require(bad["upper_bound"] == float("inf") or not bad["converged"], f"unbounded control passed {bad}")
    print("self-test ok")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    require(args.out is not None, "--out FILE or --self-test")
    rec = build()
    args.out.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: rec[k] for k in ("V_inf", "series_rho2_V", "majorant", "gamma_red_team_at_C_star")}, indent=2))


if __name__ == "__main__":
    main()
