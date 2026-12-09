"""Exploratory first-order (Born) error of a Whittaker comparison for the outer tail of the even radial equation.

In the areal variable rho = r - 1 the outer equation is u'' = (kappa^2 (1 + a / rho) + V_r) u, kappa = s / sqrt(3),
a = 4/3
(outer_potential_exact.py). With V_r = V_inf / rho^2 + delta V, the delta V = 0 part is Whittaker's equation in
z = 2 kappa rho with k = -a kappa / 2 and m^2 = V_inf + 1/4. The decaying solution is u = W (1 + h), W = W_{k,m}(z),
and h solves h(rho) = int_rho^inf K(rho, tau) delta V(tau) (1 + h(tau)) d tau, with
K(rho, tau) = G(rho, tau) W(tau) / W(rho), G = [W(rho) Y(tau) - Y(rho) W(tau)] / Wr the Cauchy function of any second
solution Y (Wr = W Y' - W' Y, derivative in rho). Since (Y / W)' = Wr / W^2,
K(rho, tau) = W(tau)^2 int_rho^tau W^-2 d sigma,
which names neither Y nor Wr.

For each case the script prints, at rho_out = 396 and 1996 (outer_tail_olver.rho_out_floor of l_out = 400, 2000):
the Liouville-Green bound V of outer_tail_olver.variation at that point; the product majorants
int |delta V| |W Y| / |Wr| for Y = W_{-k,m}(-z) and Y = M_{k,m}(z); the sup-kernel integral
V_K = int |delta V| sup_{rho_out <= rho <= tau} |K(rho, tau)| d tau; the trivial-kernel value
int |delta V| (tau - rho_out) d tau, which is the bound that |W| nonincreasing gives; the signed first-order
h(rho_out); and the true h(rho_out) from inward integration of the full equation. Integrals use Gauss-Legendre
nodes in ln(tau) on [rho_out, 2e5]. Each value is a node-quadrature estimate: the tail beyond 2e5 is cut, the sup over a
node grid undershoots the sup, and the quadrature error has either sign. Exploratory: no enclosure.

Usage: $PYTHON whittaker_tail_explore.py --self-test | --out FILE
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import mpmath as mp
import numpy as np
import sympy as sp
from scipy import integrate

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import outer_tail_olver as oto  # noqa: E402

ope = oto.ope
cws = ope.cws
DPS = 30
A_COULOMB = mp.mpf(4) / 3
RHO_OUT: tuple[int, ...] = (396, 1996)  # outer_tail_olver.rho_out_floor of l_out = 400 and 2000
RHO_TAIL = 2.0e5  # the quadrature stops here
C_VALUES: tuple[str, ...] = ("16/5", "3277023/1000000", "8", "10")  # C = 8 gives m = 5/2, so 2 m = 5 is an integer
IM_S: tuple[float, ...] = (1e-4, 1.85e-3, 5e-3, 1.004e-2, 3e-2)
RE_S = 7e-4
NODES_PER_PANEL = 6
M_MAJORANT = 14.3586  # outer-potential-exact.md: abs(delta V) <= M / rho^3 on rho >= 5 for C in [16/5, 10]
CONTROL_C = 0.05  # control perturbation c / rho^2
EVALS = {"count": 0}


def require(ok: bool, msg: str) -> None:
    if not ok:
        raise SystemExit(f"whittaker_tail_explore: {msg}")


def rational(text: str) -> Any:
    frac = Fraction(text)
    return mp.mpf(frac.numerator) / frac.denominator


def tail_data() -> dict[str, Any]:
    return json.loads((HERE / "outer-potential-exact.json").read_text())


def delta_v(rho: Any, c: Any, num: list[Any], den: list[Any]) -> Any:
    """delta V = t^3 D(t, C), t = 1 / rho, from the rational remainder of outer-potential-exact.json."""
    t = 1 / rho

    def poly(terms: list[Any]) -> Any:
        return sum(mp.mpf(p) / q * t**i * c**j for i, j, p, q in terms)

    return t**3 * poly(num) / poly(den)


class Whittaker:
    """W, Y = W_{-k,m}(-z) and M = M_{k,m}(z) at z = 2 kappa rho, with the Wronskians of DLMF 13.14.26 and 13.14.30."""

    def __init__(self, c: Any, s: complex) -> None:
        self.kappa = mp.mpc(s) / mp.sqrt(3)
        self.vinf = (c * c - 8 * c + 384) / 64
        self.m = mp.sqrt(self.vinf + mp.mpf(1) / 4)
        self.k = -A_COULOMB * self.kappa / 2
        # -z lies in the lower half plane for Im kappa > 0, so the principal branch of W_{-k,m}(-z) is e^{-i pi} z.
        require(self.kappa.imag > 0, "the upper half plane only")
        self.wr_y = 2 * self.kappa * mp.exp(1j * mp.pi * self.k)
        self.wr_m = 2 * self.kappa * mp.gamma(1 + 2 * self.m) / mp.gamma(mp.mpf(1) / 2 + self.m - self.k)

    def z(self, rho: Any) -> Any:
        return 2 * self.kappa * rho

    def w(self, rho: Any) -> Any:
        EVALS["count"] += 1
        return mp.whitw(self.k, self.m, self.z(rho))

    def y(self, rho: Any) -> Any:
        EVALS["count"] += 1
        return mp.whitw(-self.k, self.m, -self.z(rho))

    def mm(self, rho: Any) -> Any:
        EVALS["count"] += 1
        return mp.whitm(self.k, self.m, self.z(rho))

    def log_derivative(self, rho: Any) -> Any:
        """W_rho / W from d/dz U(a, b, z) = -a U(a + 1, b + 1, z) (DLMF 13.3.22) and W = e^(-z/2) z^(m + 1/2) U."""
        EVALS["count"] += 2
        z = self.z(rho)
        a, b = mp.mpf(1) / 2 + self.m - self.k, 1 + 2 * self.m
        lz = -mp.mpf(1) / 2 + (self.m + mp.mpf(1) / 2) / z - a * mp.hyperu(a + 1, b + 1, z) / mp.hyperu(a, b, z)
        return 2 * self.kappa * lz


def log_nodes(n: int) -> list[tuple[float, float]]:
    """(tau, weight in tau) for Gauss-Legendre in ln(tau) on [396, 1996] and [1996, RHO_TAIL]."""
    xs, ws = np.polynomial.legendre.leggauss(n)
    out: list[tuple[float, float]] = []
    edges = [math.log(RHO_OUT[0]), math.log(RHO_OUT[1]), math.log(RHO_TAIL)]
    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        for x, wt in zip(xs, ws, strict=True):
            u = 0.5 * (hi + lo) + 0.5 * (hi - lo) * x
            out.append((math.exp(u), 0.5 * (hi - lo) * wt * math.exp(u)))
    return out


def true_h(c: float, s: complex, wh: Whittaker, vr: Any) -> dict[str, Any]:
    """Inward integration of the full equation from a start where |h| <= M / (2 rho_s) < 1e-4, normalized by W there."""
    kappa = complex(wh.kappa)
    rho_s = RHO_OUT[1] + max(4.0e4, 35.0 / kappa.real)
    ls = complex(wh.log_derivative(rho_s))

    def rhs(rho: float, y: Any) -> list[complex]:
        return [y[1], (kappa * kappa * (1 + 4.0 / 3.0 / rho) + vr(rho)) * y[0]]

    sol = integrate.solve_ivp(
        rhs,
        (rho_s, float(RHO_OUT[0])),
        np.array([1.0 + 0j, ls]),
        method="DOP853",
        rtol=1e-12,
        atol=1e-30,
        t_eval=[float(ro) for ro in reversed(RHO_OUT)],
    )
    require(sol.success and sol.y.shape[1] == 2, f"inward integration failed: {sol.message}")
    ws = wh.w(rho_s)
    out: dict[str, Any] = {"rho_start": rho_s, "start_h_bound": M_MAJORANT / (2 * rho_s)}
    for idx, ro in enumerate(reversed(RHO_OUT)):  # t_eval runs from the larger rho_out to the smaller
        u, v = complex(sol.y[0][idx]), complex(sol.y[1][idx])
        ratio = u * complex(ws / wh.w(ro))
        lw = complex(wh.log_derivative(ro))
        out[str(ro)] = {
            "h": abs(ratio - 1),
            "log_derivative_relative_error": abs(v / u / lw - 1),
            "h_prime": abs(ratio * (v / u - lw)),
        }
    return out


def lg_value(c: float, s: complex, num: list[Any], den: list[Any]) -> dict[str, float]:
    out = {}
    for ro in RHO_OUT:
        t_out = ope.up(oto.flint.arb(1) / ro)
        res = oto.variation((s, s, c, c, t_out, num, den, (4, 3)))
        out[str(ro)] = res["upper_box"]
    return out


def born_case(item: tuple[str, float, int]) -> dict[str, Any]:
    """Every first-order quantity of one (C, Im s) case."""
    c_text, im_s, n = item
    mp.mp.dps = DPS
    EVALS["count"] = 0
    rec = tail_data()
    num, den = rec["remainder_t"]["num"], rec["remainder_t"]["den"]
    c = rational(c_text)
    s = complex(RE_S, im_s)
    wh = Whittaker(c, s)
    nodes = [(float(RHO_OUT[0]), 0.0), *log_nodes(n)[:n], (float(RHO_OUT[1]), 0.0), *log_nodes(n)[n:]]
    rhos = [mp.mpf(r) for r, _ in nodes]
    wts = [mp.mpf(w) for _, w in nodes]
    wv = [wh.w(r) for r in rhos]
    yv = [wh.y(r) for r in rhos]
    mv = [wh.mm(r) for r in rhos] if c_text == "10" else []
    dv = [delta_v(r, c, num, den) for r in rhos]
    re_l = [float(wh.log_derivative(r).real) for r in rhos]
    rho = sp.Symbol("rho")
    cs = sp.Symbol("C")
    expr = sp.sympify(rec["V_rho"], locals={"C": cs, "rho": rho}).subs(cs, sp.Rational(c_text))
    vr = sp.lambdify(rho, expr, "numpy")
    truth = true_h(float(Fraction(c_text)), s, wh, vr)
    lg = lg_value(float(Fraction(c_text)), s, num, den)

    def kernel(i: int, j: int, second: str = "y") -> Any:
        if second == "y":
            return (wv[i] * yv[j] - yv[i] * wv[j]) / wh.wr_y * wv[j] / wv[i]
        return (wv[i] * mv[j] - mv[i] * wv[j]) / wh.wr_m * wv[j] / wv[i]

    cases: dict[str, Any] = {}
    for ro in RHO_OUT:
        first = next(i for i, r in enumerate(rhos) if abs(r - ro) < 1e-9)
        idx = [j for j in range(first, len(rhos))]
        trivial = sum(wts[j] * abs(dv[j]) * (rhos[j] - ro) for j in idx)
        v_k = sum(wts[j] * abs(dv[j]) * max([abs(kernel(i, j)) for i in range(first, j)] or [mp.mpf(0)]) for j in idx)
        born_y = sum(wts[j] * abs(dv[j]) * abs(wv[j] * yv[j] / wh.wr_y) for j in idx)
        born_m = sum(wts[j] * abs(dv[j]) * abs(wv[j] * mv[j] / wh.wr_m) for j in idx) if mv else None
        h1 = sum(wts[j] * dv[j] * kernel(first, j) for j in idx if j > first)
        d1 = sum(wts[j] * abs(dv[j]) * abs(wv[j] / wv[first]) ** 2 for j in idx)
        ratio = max(
            [abs(wv[j]) / abs(wv[i]) for i in range(first, len(rhos)) for j in range(i + 1, len(rhos))] or [mp.mpf(0)]
        )
        cases[str(ro)] = {
            "lg_V": lg[str(ro)],
            "lg_eps": math.expm1(lg[str(ro)]),
            "V_K": float(v_k),
            "eps_K": math.expm1(float(v_k)),
            "V_trivial_quadrature": float(trivial),
            "V_trivial_closed_form": M_MAJORANT / (2 * ro),
            "born_Y_diagonal": float(born_y),
            "born_M_diagonal": None if born_m is None else float(born_m),
            "h1_first_order": float(abs(h1)),
            "h_true": truth[str(ro)]["h"],
            "log_derivative_relative_error_true": truth[str(ro)]["log_derivative_relative_error"],
            "h_prime_true": truth[str(ro)]["h_prime"],
            "h_prime_first_order_bound": float(d1),
            "max_W_ratio_later_over_earlier": float(ratio),
            "max_Re_log_derivative": max(re_l[first:]),
        }
    return {
        "C": c_text,
        "s": [RE_S, im_s],
        "m": float(wh.m),
        "kappa_abs": float(abs(wh.kappa)),
        "turning_rho_estimate": float(wh.m / abs(wh.kappa)),
        "cases": cases,
        "truth_start": {"rho": truth["rho_start"], "h_bound": truth["start_h_bound"]},
        "evaluations": EVALS["count"],
    }


def control_row(item: tuple[str, float, float]) -> dict[str, Any]:
    """delta V = c / rho^2 shifts m to sqrt(m^2 + c): exact h = W_{k,m'} / W_{k,m} - 1 against the first-order sum."""
    c_text, im_s, pert = item
    mp.mp.dps = DPS
    wh = Whittaker(rational(c_text), complex(RE_S, im_s))
    ro = mp.mpf(RHO_OUT[0])
    m2 = mp.sqrt(wh.m**2 + pert)
    exact = mp.whitw(wh.k, m2, wh.z(ro)) / wh.w(ro) - 1
    xs, ws = np.polynomial.legendre.leggauss(48)
    lo, hi = math.log(float(ro)), math.log(5.0e6)
    total = mp.mpf(0)
    for x, wt in zip(xs, ws, strict=True):
        tau = mp.mpf(math.exp(0.5 * (hi + lo) + 0.5 * (hi - lo) * x))
        w_tau = wh.w(tau)
        k_val = (wh.w(ro) * wh.y(tau) - wh.y(ro) * w_tau) / wh.wr_y * w_tau / wh.w(ro)
        total += 0.5 * (hi - lo) * wt * tau * pert / tau**2 * k_val
    return {
        "exact_h_abs": float(abs(exact)),
        "born_over_exact": float(abs(total / exact - 1)),
        "reversed_kernel_over_exact": float(abs(-total / exact - 1)),
    }


def numeric_checks() -> dict[str, Any]:
    """Wronskians, the Whittaker equation and the kernel invariance at a complex kappa."""
    mp.mp.dps = DPS
    wh = Whittaker(rational("10"), complex(RE_S, 1.85e-3))
    rho = mp.mpf(1000)
    d_w = mp.diff(wh.w, rho)
    d_y = mp.diff(wh.y, rho)
    d_m = mp.diff(wh.mm, rho)
    wr_y = wh.w(rho) * d_y - d_w * wh.y(rho)
    wr_m = wh.w(rho) * d_m - d_w * wh.mm(rho)
    q0 = wh.kappa**2 * (1 + A_COULOMB / rho) + wh.vinf / rho**2
    residual = abs(mp.diff(wh.w, rho, 2) - q0 * wh.w(rho)) / abs(q0 * wh.w(rho))
    wrong = 2 * wh.kappa * mp.exp(-1j * mp.pi * wh.k)
    l_num = d_w / wh.w(rho)
    # kernel invariance under the choice of the second solution
    rho2 = mp.mpf(1500)
    k_y = (wh.w(rho) * wh.y(rho2) - wh.y(rho) * wh.w(rho2)) / wh.wr_y
    k_m = (wh.w(rho) * wh.mm(rho2) - wh.mm(rho) * wh.w(rho2)) / wh.wr_m
    # the reduction identity K = W(tau)^2 int_rho^tau W^-2, by Gauss-Legendre in sigma
    xs, wts = np.polynomial.legendre.leggauss(40)
    span = rho2 - rho
    integral = sum(
        span / 2 * mp.mpf(float(wt)) / wh.w(rho + span / 2 * (1 + mp.mpf(float(x)))) ** 2
        for x, wt in zip(xs, wts, strict=True)
    )
    k_red = wh.w(rho2) ** 2 * integral
    k_full = k_y * wh.w(rho2) / wh.w(rho)
    return {
        "wronskian_Y_relative_error": float(abs(wr_y / wh.wr_y - 1)),
        "wronskian_Y_wrong_branch_relative_difference": float(abs(wr_y / wrong - 1)),
        "wronskian_M_relative_error": float(abs(wr_m / wh.wr_m - 1)),
        "whittaker_equation_relative_residual": float(residual),
        "log_derivative_relative_error": float(abs(wh.log_derivative(rho) / l_num - 1)),
        "kernel_Y_over_M_difference": float(abs(k_y / k_m - 1)),
        "reduction_identity_relative_error": float(abs(k_red / k_full - 1)),
    }


def self_test() -> None:
    """Controls that can fail: the DLMF Wronskians, the Whittaker equation, the log-derivative formula, kernel
    invariance, the rho_out values, the rational remainder against the full potential, and the orientation of the
    kernel against an exactly solvable perturbation."""
    chk = numeric_checks()
    print(json.dumps(chk, indent=2))
    require(chk["wronskian_Y_relative_error"] < 1e-15, "Wronskian of W and W_{-k,m}(e^{-i pi} z)")
    require(chk["wronskian_Y_wrong_branch_relative_difference"] > 1e-4, "the branch control does not discriminate")
    require(chk["wronskian_M_relative_error"] < 1e-15, "Wronskian of W and M")
    require(chk["whittaker_equation_relative_residual"] < 1e-15, "W does not solve the equation")
    require(chk["log_derivative_relative_error"] < 1e-15, "log-derivative formula")
    require(chk["kernel_Y_over_M_difference"] < 1e-15, "the kernel depends on the second solution")
    require(chk["reduction_identity_relative_error"] < 1e-12, "K differs from W(tau)^2 int W^-2")
    require(tuple(oto.rho_out_floor(lo) for lo in (400, 2000)) == RHO_OUT, "RHO_OUT differs from rho_out_floor")
    mp.mp.dps = DPS
    rec = tail_data()
    num, den = rec["remainder_t"]["num"], rec["remainder_t"]["den"]
    rho, cs = sp.Symbol("rho"), sp.Symbol("C")
    expr = sp.sympify(rec["V_rho"], locals={"C": cs, "rho": rho})
    for c_text, r in (("10", 400), ("16/5", 1000)):
        exact = sp.N((expr - ((cs * cs - 8 * cs + 384) / 64) / rho**2).subs({cs: sp.Rational(c_text), rho: r}), 30)
        got = delta_v(mp.mpf(r), rational(c_text), num, den)
        require(abs(got - mp.mpf(str(exact))) < mp.mpf(10) ** -25 * abs(got), f"delta V at C = {c_text}, rho = {r}")
    row = control_row(("10", 1.85e-3, CONTROL_C))
    print(json.dumps(row, indent=2))
    require(row["born_over_exact"] < 0.15, f"first-order h against exact h: {row}")
    require(row["reversed_kernel_over_exact"] > 0.15, "the control does not discriminate the kernel sign")
    print("self-test ok")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--nodes", type=int, default=NODES_PER_PANEL)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    require(args.out is not None, "--out FILE or --self-test")
    items = [(c, im, args.nodes) for c in C_VALUES for im in IM_S]
    rows = cws.ordered_map(born_case, items, min_items=1)
    control = control_row(("10", 1.85e-3, CONTROL_C))
    rec = {
        "exploratory": True,
        "nodes_per_panel": args.nodes,
        "rho_out": list(RHO_OUT),
        "rho_tail": RHO_TAIL,
        "rows": rows,
        "control_delta_V_c_over_rho2": {"c": CONTROL_C, **control},
        "evaluations": sum(r["evaluations"] for r in rows),
    }
    args.out.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    for r in rows:
        for ro, v in r["cases"].items():
            print(
                f"C {r['C']:>16} Im s {r['s'][1]:.3e} rho_out {ro:>4} LG V {v['lg_V']:.4g}  V_K {v['V_K']:.3e}  "
                f"triv {v['V_trivial_quadrature']:.3e}  h1 {v['h1_first_order']:.3e}  h_true {v['h_true']:.3e}"
            )


if __name__ == "__main__":
    main()
