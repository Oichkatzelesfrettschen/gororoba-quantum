"""Mismatch of the solver's Robin start against the Liouville-Green decaying solution (python-flint).

At l_out the solver imposes X = 1 and X' = Lambda_s, the root of smaller real part of t^2 + ga t - (al s^2 - be) = 0,
with (al, be, ga) the local coefficients of X'' + ga X' = (al s^2 - be) X in the proper distance l. This script bounds
Lambda_s - Lambda_true, with Lambda_true the l-logarithmic derivative of the decaying solution, uniformly over the
boundary of the count rectangle of even_root_count.py and over C in [16/5, 10].

Change of variables. With r = 1 + rho the areal radius, q = dr/dl = sqrt(rho (rho + 4/3)) / (rho + 1) and Q = q_r / q,
the solver's coefficients are al = q^2 A, be = q^2 B and ga = q (P - Q), where X_rr + P X_r = (s^2 A - B) X is the
equation of outer_potential_exact.py. The roots are Lambda = q tau with tau^2 + (P - Q) tau - (s^2 A - B) = 0, so
Lambda_s / q = -(P - Q) / 2 - D, D = sqrt((P - Q)^2 / 4 + s^2 A - B), principal branch.

Liouville transformation. X = exp(-int P / 2 d r) u turns the equation into u'' = (s^2 A + V_r) u. With the Langer split
of outer_tail_olver.py, f = kappa^2 (1 + a / rho) + mu^2 / rho^2 (kappa^2 = s^2 / 3, a = 4/3, mu^2 = V_inf + 1/4), the
decaying solution is u = f^(-1/4) exp(-xi) (1 + h), xi' = f^(1/2), and |h|, |f^(-1/2) h'| <= eps = exp(V) - 1 for
rho >= rho_out. Hence u'/u = -f^(1/2) - f'/(4 f) + f^(1/2) eta with eta = f^(-1/2) h' / (1 + h), and for eps < 1
|eta| <= eps / (1 - eps). Also Lambda_true / q = -P / 2 + u'/u.

Mismatch. P cancels:
    (Lambda_s - Lambda_true) / q = T - f^(1/2) eta,   T = Q / 2 + f' / (4 f) - (D - f^(1/2)).
With E = (P - Q)^2 / 4 - B - mu^2 / rho^2 (real, free of s), D^2 = f + E, and D - f^(1/2) = E / (D + f^(1/2)).
The script encloses T / f^(1/2) uniformly (balls over s and C) at the radius rho_l of l_out and adds eps / (1 - eps).

Usage: $PYTHON robin_start_term.py --self-test | --out FILE
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import flint
import mpmath as mp
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import outer_potential_exact as ope  # noqa: E402
import outer_tail_olver as oto  # noqa: E402

cws = ope.cws
flint.ctx.prec = 128
A_NUM, A_DEN = 4, 3  # the Coulomb coefficient a = 4/3 of f
L_OUTS: tuple[int, ...] = (2000, 10000, 400)
C_BOXES = 8
TOL_BOX = 0.05
MAX_ROUNDS = 40
MIN_SEG = 1e-14
RHO_PAD = 1e-9
R_SYM, C_SYM, RHO_SYM = sp.symbols("r C rho")


def rational_terms(expr: sp.Expr) -> tuple[list[tuple[int, int, int, int]], list[tuple[int, int, int, int]]]:
    """Numerator and denominator of expr(r = 1 + rho, C) as term lists (i, j, p, q) of p/q rho^i C^j."""
    num, den = sp.fraction(sp.cancel(sp.together(expr.subs(R_SYM, 1 + RHO_SYM))))
    out = []
    for e in (num, den):
        poly = sp.Poly(sp.expand(e), RHO_SYM, C_SYM)
        out.append([(int(i), int(j), int(sp.Rational(c).p), int(sp.Rational(c).q)) for (i, j), c in poly.terms()])
    return out[0], out[1]


def load_equation() -> dict[str, tuple[list[Any], list[Any]]]:
    """P and B of the exact equation, as term lists, from outer-potential-exact.json."""
    rec = json.loads((HERE / "outer-potential-exact.json").read_text())
    loc = {"r": R_SYM, "C": C_SYM}
    return {k: rational_terms(sp.sympify(rec[k], locals=loc)) for k in ("P", "B")}


def rational_ball(terms: tuple[list[Any], list[Any]], rho: Any, c: Any) -> Any:
    return ope.poly_ball(terms[0], rho, c) / ope.poly_ball(terms[1], rho, c)


def proper_distance(rho: Any) -> Any:
    """l(r) = sqrt((r - 1)(r + 1/3)) + (1/3) arccosh((3 r - 1) / 2) at r = 1 + rho, in balls."""
    z = (3 * rho + 2) / 2
    return (rho * (rho + flint.arb(4) / 3)).sqrt() + (z + (z * z - 1).sqrt()).log() / 3


def rho_of_l(l_out: int) -> tuple[float, float]:
    """Floats rho_lo < rho_l < rho_hi with l(rho_lo) < l_out < l(rho_hi) verified in balls; rho_l solves l = l_out."""
    mp.mp.dps = 40

    def ell(x: Any) -> Any:
        return mp.sqrt(x * (x + mp.mpf(4) / 3)) + mp.acosh((3 * x + 2) / 2) / 3

    root = float(mp.findroot(lambda x: ell(x) - l_out, l_out))
    lo, hi = root - RHO_PAD * max(1.0, root), root + RHO_PAD * max(1.0, root)
    ope.require(
        bool(proper_distance(flint.arb(lo)) < l_out) and bool(proper_distance(flint.arb(hi)) > l_out),
        f"rho bracket for l_out {l_out}",
    )
    ope.require(lo >= oto.rho_out_floor(l_out), f"rho_l below the Olver radius at l_out {l_out}")
    return lo, hi


def mismatch(s: Any, c: Any, rho: Any, eq: dict[str, Any], weak: bool = False) -> tuple[Any, Any, Any, Any]:
    """T and f^(1/2) as balls for s, C and rho balls, with the proof Re(D + f^(1/2)) > 0 required (else inf).

    Returns (T, sqrt f, E, D). weak drops the Q / 2 term, the wrong-formula control."""
    a = flint.arb(A_NUM) / A_DEN
    k2 = s * s / 3
    mu2 = (c * c - 8 * c + 384) / 64 + flint.arb(1) / 4
    f = k2 * (1 + a / rho) + mu2 / (rho * rho)
    fr = -k2 * a / (rho * rho) - 2 * mu2 / (rho * rho * rho)
    p, b = rational_ball(eq["P"], rho, c), rational_ball(eq["B"], rho, c)
    qq = (1 / rho + 1 / (rho + a)) / 2 - 1 / (rho + 1)
    e = (p - qq) ** 2 / 4 - b - mu2 / (rho * rho)
    sf = f.sqrt()
    d = (f + e).sqrt()
    s_sum = d + sf
    if not (bool(sf.real > 0) and bool(s_sum.real > 0)):
        return flint.acb("inf"), sf, e, d
    t = (0 if weak else qq / 2) + fr / (4 * f) - e / s_sum
    return t, sf, e, d


def trel_box(item: tuple[Any, ...]) -> dict[str, Any]:
    """Upper bounds of |T| / |f^(1/2)| and |T| over an s segment and a C box, and at the box centers."""
    s_lo, s_hi, c_lo, c_hi, rho_lo, rho_hi, eq = item
    sb = oto._sbox(s_lo, s_hi)
    sm = flint.acb((s_lo.real + s_hi.real) / 2, (s_lo.imag + s_hi.imag) / 2)
    cb, cm = ope.ball(c_lo, c_hi), flint.arb((c_lo + c_hi) / 2)
    rho = ope.ball(rho_lo, rho_hi)

    def val(sx: Any, cx: Any) -> tuple[float, float]:
        t, sf, _, _ = mismatch(sx, cx, rho, eq)
        return ope.up(abs(t) / abs(sf)), ope.up(abs(t))

    box, pnt = val(sb, cb), val(sm, cm)
    return {
        "rel_box": box[0],
        "abs_box": box[1],
        "rel_s_box": val(sb, cm)[0],
        "rel_c_box": val(sm, cb)[0],
        "rel_point": pnt[0],
    }


def eps_of(v_upper: float) -> tuple[float, float]:
    """eps = exp(V) - 1 and eta = eps / (1 - eps), upper floats (inf for eps >= 1)."""
    eps = ope.up(flint.arb(v_upper).exp() - 1)
    if eps >= 1:
        return eps, math.inf
    return eps, ope.up(flint.arb(eps) / (1 - flint.arb(eps)))


def enclose(
    l_out: int, eq: dict[str, Any], olver: dict[str, Any], c_lo: float, c_hi: float, tol: float = TOL_BOX
) -> dict[str, Any]:
    rho_lo, rho_hi = rho_of_l(l_out)
    cb = [(c_lo + (c_hi - c_lo) * k / C_BOXES, c_lo + (c_hi - c_lo) * (k + 1) / C_BOXES) for k in range(C_BOXES)]
    out: dict[str, Any] = {"l_out": l_out, "rho_l": [rho_lo, rho_hi], "edges": {}}
    for name, segs in oto.edges().items():
        work = [(a, b, c0, c1) for a, b in segs for c0, c1 in cb]
        done: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
        rounds = 0
        while work and rounds < MAX_ROUNDS:
            rounds += 1
            res = cws.ordered_map(trel_box, [(a, b, c0, c1, rho_lo, rho_hi, eq) for a, b, c0, c1 in work])
            nxt = []
            for key, r in zip(work, res, strict=True):
                a, b, c0, c1 = key
                if r["rel_box"] <= (1 + tol) * r["rel_point"] or abs(b - a) <= MIN_SEG:
                    done.append((key, r))
                    continue
                s_parts = (
                    [(a, (a + b) / 2), ((a + b) / 2, b)]
                    if r["rel_s_box"] > (1 + tol / 2) * r["rel_point"]
                    else [(a, b)]
                )
                c_parts = (
                    [(c0, (c0 + c1) / 2), ((c0 + c1) / 2, c1)]
                    if r["rel_c_box"] > (1 + tol / 2) * r["rel_point"]
                    else [(c0, c1)]
                )
                if len(s_parts) == len(c_parts) == 1:
                    s_parts = [(a, (a + b) / 2), ((a + b) / 2, b)]
                    c_parts = [(c0, (c0 + c1) / 2), ((c0 + c1) / 2, c1)]
                nxt += [(sa, sb, ca, cb2) for sa, sb in s_parts for ca, cb2 in c_parts]
            work = nxt
        complete = not work
        if work:
            res = cws.ordered_map(trel_box, [(a, b, c0, c1, rho_lo, rho_hi, eq) for a, b, c0, c1 in work])
            done += list(zip(work, res, strict=True))
        worst_key, worst = max(done, key=lambda kr: kr[1]["rel_box"])
        v_edge = olver["edges"][name]["V_upper"]
        eps, eta = eps_of(v_edge)
        out["edges"][name] = {
            "T_rel_upper": worst["rel_box"],
            "T_rel_point_max": max(r["rel_point"] for _, r in done),
            "T_abs_upper": max(r["abs_box"] for _, r in done),
            "at_s": [str(worst_key[0]), str(worst_key[1])],
            "at_C": [worst_key[2], worst_key[3]],
            "V_upper": v_edge,
            "eps": eps,
            "eta_upper": eta,
            "R_upper": worst["rel_box"] + eta,
            "boxes": len(done),
            "refinement_complete": complete,
            "rounds": rounds,
        }
        print(f"l_out {l_out} {name}: {out['edges'][name]}", file=sys.stderr, flush=True)
    out["T_rel_upper"] = max(e["T_rel_upper"] for e in out["edges"].values())
    out["R_upper"] = max(e["R_upper"] for e in out["edges"].values())
    return out


def equation_floats(eq: dict[str, Any]) -> Any:
    """Float functions (P, B) of (rho, C) for the controls."""

    def ev(terms: tuple[list[Any], list[Any]], rho: float, c: float) -> float:
        return float(rational_ball(terms, flint.arb(rho), flint.arb(c)).mid())

    return lambda rho, c: (ev(eq["P"], rho, c), ev(eq["B"], rho, c))


def solver_control(item: tuple[str, float, Any]) -> dict[str, Any]:
    """Local coefficients and Robin root of cws._Shooting at l_out = 200 against q^2 A, q^2 B, q (P - Q), q tau."""
    closure, c_val, eq = item
    l_out = 200
    shoot = cws._Shooting(closure, float(l_out), 1e-5, match=10.0, throat_nodes=50)
    al, be, ga = (float(t[-1]) for t in shoot.at_nodes)
    lo, hi = rho_of_l(l_out)
    rho = flint.arb((lo + hi) / 2)
    c = flint.arb(c_val)
    p, b = rational_ball(eq["P"], rho, c), rational_ball(eq["B"], rho, c)
    a_coef = (3 * (1 + rho) + 1) / (9 * rho)
    q = (rho * (rho + flint.arb(4) / 3)).sqrt() / (rho + 1)
    qq = (1 / rho + 1 / (rho + flint.arb(4) / 3)) / 2 - 1 / (rho + 1)
    s = complex(0.3, 0.2)
    _, _, _, ve = shoot._starts(np.array([s * s]), "robin")
    d = ((p - qq) ** 2 / 4 + flint.acb(s * s) * a_coef - b).sqrt()
    lam = complex(q * (-(p - qq) / 2 - d))
    return {
        "closure": closure,
        "al": [al, float(q * q * a_coef)],
        "be": [be, float(q * q * b)],
        "ga": [ga, float(q * (p - qq))],
        "lambda": [complex(ve[0]), lam],
    }


def true_log_derivative(s: complex, c_val: float, rho: float) -> complex:
    """u'/u of the decaying solution at rho by inward Riccati integration y' = s^2 A + V_r - y^2 (numerical control)."""
    rec = json.loads((HERE / "outer-potential-exact.json").read_text())
    v_e = sp.lambdify((RHO_SYM, C_SYM), sp.sympify(rec["V_rho"], locals={"rho": RHO_SYM, "C": C_SYM}), "numpy")
    fz = complex(s * s / 3 * (1 + 4 / 3 / rho) + ((c_val**2 - 8 * c_val + 384) / 64 + 0.25) / rho**2)
    rb = rho + min(60.0 / max(np.sqrt(fz).real, 1e-9), 3e7)

    def rhs(x: float, y: Any) -> list[float]:
        yy = y[0] + 1j * y[1]
        d = s * s * (3 * x + 4) / (9 * x) + v_e(x, c_val) - yy * yy
        return [d.real, d.imag]

    fb = s * s / 3 * (1 + 4 / 3 / rb) + ((c_val**2 - 8 * c_val + 384) / 64 + 0.25) / rb**2
    y0 = -np.sqrt(complex(fb))
    sol = solve_ivp(rhs, (rb, rho), [y0.real, y0.imag], method="DOP853", rtol=1e-12, atol=1e-18)
    return complex(sol.y[0, -1] + 1j * sol.y[1, -1])


def olver_control(item: tuple[complex, float, int, Any]) -> dict[str, Any]:
    """|eta| of the decaying solution against eps / (1 - eps) from the Olver bound at the same s and C (points)."""
    s, c_val, l_out, eq = item
    lo, hi = rho_of_l(l_out)
    rho_f = (lo + hi) / 2
    rec = json.loads((HERE / "outer-potential-exact.json").read_text())
    num, den = rec["remainder_t"]["num"], rec["remainder_t"]["den"]
    v = oto.variation((s, s, c_val, c_val, ope.up(flint.arb(1) / oto.rho_out_floor(l_out)), num, den, (4, 3)))[
        "upper_box"
    ]
    t, sf, _, d = mismatch(flint.acb(s), flint.arb(c_val), flint.arb(rho_f), eq)
    y_true = true_log_derivative(s, c_val, rho_f)
    f = complex(s * s / 3 * (1 + 4 / 3 / rho_f) + ((c_val**2 - 8 * c_val + 384) / 64 + 0.25) / rho_f**2)
    fr = -(s * s / 3) * (4 / 3) / rho_f**2 - 2 * ((c_val**2 - 8 * c_val + 384) / 64 + 0.25) / rho_f**3
    sfc = complex(sf)
    eta = (y_true + sfc + fr / (4 * f)) / sfc
    qq = (1 / rho_f + 1 / (rho_f + 4 / 3)) / 2 - 1 / (rho_f + 1)
    direct = qq / 2 - complex(d) - y_true  # (Lambda_s - Lambda_true) / q with P cancelled
    formula = complex(t) - sfc * eta
    t_weak = mismatch(flint.acb(s), flint.arb(c_val), flint.arb(rho_f), eq, weak=True)[0]
    gap_weak = abs(direct - (complex(t_weak) - sfc * eta)) / abs(sfc)
    return {
        "s": s,
        "C": c_val,
        "l_out": l_out,
        "V": v,
        "eta": abs(eta),
        "eta_bound": math.expm1(v) / (1 - math.expm1(v)) if math.expm1(v) < 1 else math.inf,
        "identity_gap": abs(direct - formula) / abs(sfc),
        "identity_gap_without_Q": gap_weak,
    }


def self_test() -> None:
    eq = load_equation()
    rows = cws.ordered_map(solver_control, [(f"stiff:{c}", c, eq) for c in (3.2, 10.0)], min_items=1)
    for row in rows:
        for key in ("al", "be", "ga"):
            x, y = row[key]
            ope.require(abs(x - y) <= 1e-8 * abs(x), f"solver coefficient {key} {row}")
        x, y = row["lambda"]
        ope.require(abs(x - y) <= 1e-8 * abs(x), f"Robin root {row}")
        print(f"solver control {row['closure']}: coefficients and Robin root agree to 1e-8")
    points = [
        (complex(7e-4, 1.85e-3), 10.0, 2000),
        (complex(7e-4, 1e-2), 3.2, 2000),
        (complex(2e-1, 2e-1), 10.0, 10000),
        (complex(7e-4, 3.0), 3.2, 10000),
    ]
    ctl = cws.ordered_map(olver_control, [(s, c, lo, eq) for s, c, lo in points], min_items=1)
    weak_fail = False
    for row in ctl:
        ope.require(row["identity_gap"] <= 1e-6, f"identity between the formula and the direct log-derivative {row}")
        ope.require(row["eta"] <= row["eta_bound"], f"Olver bound violated {row}")
        weak_fail = weak_fail or row["eta"] > math.expm1(row["V"] / 20)
        print(f"l_out {row['l_out']} s {row['s']} C {row['C']}: |eta| {row['eta']:.3e} <= {row['eta_bound']:.3e}")
    ope.require(weak_fail, "the V/20 bound never fails: the control does not discriminate")
    ope.require(ctl[0]["identity_gap_without_Q"] > 1e-5, f"dropping the Q / 2 term leaves the identity gap at {ctl[0]}")
    print("self-test ok")


def jsonable(x: Any) -> Any:
    """x with each infinite float replaced by the string "inf", so the record is strict JSON."""
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    if isinstance(x, dict):
        return {k: jsonable(v) for k, v in x.items()}
    if isinstance(x, list):
        return [jsonable(v) for v in x]
    return x


def build(out: Path | None = None, l_outs: tuple[int, ...] = L_OUTS, tol: float = TOL_BOX) -> dict[str, Any]:
    eq = load_equation()
    olver = json.loads((HERE / "outer-tail-olver.json").read_text())
    by_l = {b["l_out"]: b for b in olver["bounds"]}
    c_lo, c_hi = ope.c_bounds()
    rec: dict[str, Any] = {
        "rectangle": olver["rectangle"],
        "C_range": list(ope.C_RANGE),
        "bounds": [],
        "statement": (
            "(Lambda_s - Lambda_true) / (q f^(1/2)) = T / f^(1/2) - eta, |eta| <= eps / (1 - eps); "
            "R_upper = T_rel_upper + eta_upper"
        ),
    }
    rec["tol_box"] = tol
    for l_out in l_outs:
        rec["bounds"].append(enclose(l_out, eq, by_l[l_out], c_lo, c_hi, tol))
        if out is not None:
            out.write_text(json.dumps(jsonable(rec), indent=2, sort_keys=True, allow_nan=False) + "\n")
    return rec


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--l-outs", type=int, nargs="+", default=list(L_OUTS))
    ap.add_argument("--tol-box", type=float, default=TOL_BOX)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    ope.require(args.out is not None, "--out FILE or --self-test")
    rec = build(args.out, tuple(args.l_outs), args.tol_box)
    print(json.dumps([{k: b[k] for k in ("l_out", "T_rel_upper", "R_upper")} for b in rec["bounds"]], indent=2))


if __name__ == "__main__":
    main()
