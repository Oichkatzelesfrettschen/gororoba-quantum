"""Throat-response probes E5 and E6 of the Casimir-like wormhole engineering note, with controls.

Claims (docs/evidence/cataldo-throat-response/prediction.md, committed before this script existed):

- E5: under the slope closure of scripts/cataldo_wormhole_stability.py plus a radial stiffness C/r^5 in the
  displacement, the real growing even mode of C = 0 reaches s^2 = 0 at one neutral C* in [3, 6], and a growing
  oscillating pair remains above it up to C = 10.
- E6: on two families of matched thin shells at the omega = 3 throat, the two-sided budgets M_r = int (rho + p_r) dV,
  M_t = int (rho + p_t) dV and M_E = int rho dV, in coordinate volume 4 pi r^2 dr with each shell counted as 4 pi a^2
  times its surface density, against the bare throat. Family A joins two copies of the Cataldo region r >= a by one
  shell; family B matches the Cataldo region 1 <= r <= a on each side to a Schwarzschild exterior of mass M = b(a)/2.

E6 inputs. Units G = c = r0 = 1, omega = 3: e^{nu} = 3r/(3r + 1), b(r) = 2/3 + 1/(3r). The matter of a static metric
-e^{2 Phi} dt^2 + dr^2/f + r^2 dOmega^2 follows from the Einstein tensor in the Morris-Thorne form, and a shell at r = a
carries sigma = -[K^theta_theta]/(4 pi) and P = ([K^tau_tau] + [K^theta_theta])/(8 pi), with K^tau_tau = Phi' sqrt(f)
and K^theta_theta = sqrt(f)/r on a side whose normal points to increasing r (the Lanczos equations as Poisson and
Visser, Phys. Rev. D 52, 7318 (1995), arXiv:gr-qc/9506083, apply them). sympy integrates the rational densities
exactly and keeps the shell terms as surds; each closed-form claim is compared at the seven radii of SHELL_RADII to
1e-50 at 60 digits, a sign is decided where its 60-digit value lies farther than 1e-40 from zero, and a value is
written at six significant digits, half-even, once a relative move of 1e-30 leaves its string unchanged.

E5 inputs. The coefficients of the reduced even-mode equation are linear in the radial stiffness and carry no
product of it with the tangential response (couplings() checks the generic reduction), so StiffSlope adds the
difference of the retained stiff:C and stiff:0 closures to the slope closure on the retained shooting solver. Successive
seeded solves walk C = 0, 1, ..., 10 from the retained slope root, each C starting from the root its predecessor
accepted; at each C the root is solved under both outer conditions, two outer radii and two throat starts, and a row is
accepted when every variant is finite, has Newton distance |W / W'| below 1e-9 and matching residual below 1e-4, is
real and above s^2 = 0.02, and all variants agree to 1e-4 relative. The walk stops at the first row that fails, and the
neutral C then solves W(s^2 = 0; C) = 0 by regula falsi to a bracket of 1e-7. A value is written at the most decimals,
up to four, that every variant shares. The sign changes of W on 0.001 <= s^2 <= 3 at outer radius 60, and the sign of
W(0; C) at outer radius 400, are recorded at each C; on the slope closure the outer start of W(0) is complex below
C = 8 sqrt(5) - 16. C = 15, 20, 30 and 40 are exploratory, seeded from the C = 10 root.

Controls. The Morris-Thorne densities reproduce the Cataldo rho and p_r = 3 rho and satisfy the static conservation law
exactly; the shell equations reproduce the Poisson-Visser Schwarzschild values; the bare budgets reproduce -4/3 and
-1/3. The isotropic closure through the same E5 code reproduces the retained neutral root 3.2770 and growth time
1.0731, and C = 0 reproduces the slope growth time 0.6712. --self-test refuses a reversed shell normal, p_t without
its Phi'^2 term, shells left out of the budget, a coupled stiffness, moved controls and each moved verdict.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
import sys
from collections.abc import Callable
from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_stability as cws  # noqa: E402
import numeric_platform as npf  # noqa: E402

from parallel import ordered_map  # noqa: E402

R_ = sp.Symbol("r", positive=True)
SHELL_RADII: tuple[Fraction, ...] = (
    Fraction(65, 64),
    Fraction(9, 8),
    Fraction(3, 2),
    Fraction(2),
    Fraction(4),
    Fraction(10),
    Fraction(100),
)
DIGITS = 60
SIGN_GAP = sp.Float("1e-40", DIGITS)
SIG_FIGS = 6

# E5 search settings.
Y0S = cws.SHOOT_Y0
REAL_GRID: tuple[Fraction, ...] = tuple(Fraction(k) for k in range(11))
# Exploratory: past the predicted range, where the tracked root still grows at C = 10.
BEYOND_GRID: tuple[Fraction, ...] = (Fraction(15), Fraction(20), Fraction(30), Fraction(40))
REAL_FLOOR = 0.02
AGREEMENT = 1e-4
# The matching residual bound of scripts/cataldo_stability_continuation.py, beside the Newton distance.
RESIDUAL_MAX = 1e-4
THRESHOLD_WIDTH = Fraction(1, 10**7)
W0_L_OUT = 400.0
REAL_FAST = (30.0, 60.0)
REAL_SLOW = (200.0, 800.0)
THRESHOLD_L_OUT = (400.0, 800.0)
ISOTROPIC_THRESHOLD = 3.27702239954364
SLOPE_S2 = 2.219692
ISOTROPIC_S2 = 0.8684
AXIS_LO, AXIS_HI, AXIS_POINTS, AXIS_L_OUT = 0.001, 3.0, 600, 60.0
NEWTON_DISTANCE_MAX = 1e-9
PREDICTED_C = (3.0, 6.0)
PREDICTED_TIME_10 = (5.0, 50.0)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


# ---------------------------------------------------------------------------------------------------- E6, exact
def matter(phi: sp.Expr, f: sp.Expr, drop: str = "") -> dict[str, sp.Expr]:
    """8 pi rho, 8 pi p_r and 8 pi p_t of -e^{2 phi} dt^2 + dr^2/f + r^2 dOmega^2, Morris-Thorne form, b = r (1 - f)."""
    b = R_ * (1 - f)
    db = sp.diff(b, R_)
    dphi = sp.diff(phi, R_)
    square = 0 if drop == "phi_squared" else dphi**2
    pt = f * (
        sp.diff(phi, R_, 2)
        + square
        - (db * R_ - b) / (2 * R_ * (R_ - b)) * dphi
        - (db * R_ - b) / (2 * R_**2 * (R_ - b))
        + dphi / R_
    )
    return {
        "rho": sp.simplify(db / R_**2),
        "p_r": sp.simplify(-b / R_**3 + 2 * f * dphi / R_),
        "p_t": sp.simplify(pt),
    }


def conservation_residual(phi: sp.Expr, f: sp.Expr, m: dict[str, sp.Expr]) -> sp.Expr:
    """p_r' + (rho + p_r) phi' - 2 (p_t - p_r)/r, zero for a static solution of the Einstein equations."""
    return sp.simplify(
        sp.diff(m["p_r"], R_) + (m["rho"] + m["p_r"]) * sp.diff(phi, R_) - 2 * (m["p_t"] - m["p_r"]) / R_
    )


CATALDO_PHI = sp.log(3 * R_ / (3 * R_ + 1))
CATALDO_F = 1 - (sp.Rational(2, 3) + 1 / (3 * R_)) / R_


def schwarzschild(mass: sp.Expr) -> tuple[sp.Expr, sp.Expr]:
    return sp.log(1 - 2 * mass / R_) / 2, 1 - 2 * mass / R_


def curvature(phi: sp.Expr, f: sp.Expr, a: sp.Expr, sign: int = 1) -> tuple[sp.Expr, sp.Expr]:
    """K^tau_tau and K^theta_theta at r = a for the normal along +sign d/dr."""
    root = sp.sqrt(f.subs(R_, a))
    return sign * sp.diff(phi, R_).subs(R_, a) * root, sign * root / a


def shell(inner: tuple[sp.Expr, sp.Expr], outer: tuple[sp.Expr, sp.Expr]) -> tuple[sp.Expr, sp.Expr]:
    """Lanczos: sigma = -[K^theta_theta]/(4 pi), P = ([K^tau_tau] + [K^theta_theta])/(8 pi), [K] = outer - inner."""
    jt, jq = outer[0] - inner[0], outer[1] - inner[1]
    return sp.simplify(-jq / (4 * sp.pi)), sp.simplify((jt + jq) / (8 * sp.pi))


def volume(density8pi: sp.Expr, lo: sp.Expr, hi: sp.Expr) -> sp.Expr:
    """int density dV over one side, dV = 4 pi r^2 dr, from the density times 8 pi."""
    # Measured with sympy 1.14.0 on x86-64: the Meijer G route took 1.6 s to 2.2 s per tangential integral, where the
    # antiderivative route returns the same value in 0.05 s; --check holds the record bytes.
    return sp.simplify(sp.integrate(density8pi * R_**2, (R_, lo, hi), meijerg=False) / 2)


def measures(bulk: dict[str, sp.Expr], sigma: sp.Expr, pressure: sp.Expr, a: sp.Expr, shells: int) -> dict[str, Any]:
    area = 4 * sp.pi * a**2 * shells
    return {
        "M_r": sp.simplify(bulk["M_r"] + area * sigma),
        "M_t": sp.simplify(bulk["M_t"] + area * (sigma + pressure)),
        "M_E": sp.simplify(bulk["M_E"] + area * sigma),
    }


def bulk_budget(m: dict[str, sp.Expr], lo: sp.Expr, hi: sp.Expr, sides: int = 2) -> dict[str, sp.Expr]:
    return {
        "M_r": sides * volume(m["rho"] + m["p_r"], lo, hi),
        "M_t": sides * volume(m["rho"] + m["p_t"], lo, hi),
        "M_E": sides * volume(m["rho"], lo, hi),
    }


def sign_of(value: sp.Expr) -> int:
    v = sp.N(value, DIGITS)
    require(bool(abs(v) > SIGN_GAP), f"a sign too close to zero to decide: {v}")
    return 1 if v > 0 else -1


def decimal(value: sp.Expr) -> str:
    """value at SIG_FIGS significant digits, half-even; stops on a value within 1e-30 relative of a rounding end."""
    v = Decimal(str(sp.N(value, DIGITS)))
    if v == 0:
        return "0"
    spec = f".{SIG_FIGS - 1}e"
    with localcontext() as ctx:
        ctx.prec = DIGITS
        ctx.rounding = ROUND_HALF_EVEN
        texts = {format(v * (1 + Decimal(k) * Decimal("1e-30")), spec) for k in (-1, 0, 1)}
    require(len(texts) == 1, f"a value on a rounding end: {v}")
    return texts.pop()


def close(x: sp.Expr, y: sp.Expr) -> bool:
    return bool(abs(sp.N(x - y, DIGITS)) < sp.Float("1e-50", DIGITS))


def e6_parts(drop: str = "", flip: bool = False, shell_terms: bool = True) -> dict[str, Any]:
    """The exact shell and bulk quantities of both families as functions of the shell radius A."""
    a = sp.Symbol("A", positive=True)
    cat = matter(CATALDO_PHI, CATALDO_F, drop)
    mass = sp.Symbol("M", positive=True)
    s_phi, s_f = schwarzschild(mass)
    sch = matter(s_phi, s_f, drop)
    # Family A: the shell's two sides both point away from it into r > a.
    left = curvature(CATALDO_PHI, CATALDO_F, a, sign=1 if flip else -1)
    right = curvature(CATALDO_PHI, CATALDO_F, a)
    sig_a, p_a = shell(left, right)
    # Family B, one side: Cataldo inside, Schwarzschild outside, normal toward increasing r on both.
    sig_b, p_b = shell(curvature(CATALDO_PHI, CATALDO_F, a), curvature(s_phi, s_f, a))
    weight = 1 if shell_terms else 0
    return {
        "A": a,
        "mass": mass,
        "cataldo": cat,
        "schwarzschild": sch,
        "flip": flip,
        "family_A": (sig_a * weight, p_a * weight),
        "family_B": (sig_b * weight, p_b * weight),
        "bare": bulk_budget(cat, sp.Integer(1), sp.oo),
        "exterior_A": bulk_budget(cat, a, sp.oo),
        "interior_B": bulk_budget(cat, sp.Integer(1), a),
    }


def e6_row(item: tuple[Fraction, dict[str, Any]]) -> tuple[dict[str, Any], dict[str, bool]]:
    """One shell radius: the written budgets of both families and the closed-form checks T1 to T5 there."""
    radius, ex = item
    a, at = ex["A"], sp.Rational(radius.numerator, radius.denominator)
    va = {k: v.subs(a, at) for k, v in ex["fam_a"].items()}
    vb = {k: v.subs(a, at) for k, v in ex["fam_b"].items()}
    bare = ex["bare"]
    root = sp.sqrt((3 * at + 1) * (at - 1) / 3)
    b_of_a = sp.Rational(2, 3) + 1 / (3 * at)
    row = {
        "a": str(radius),
        "family_A": {k: decimal(v) for k, v in va.items()},
        "family_B": {k: decimal(v) for k, v in vb.items()},
        "family_B_sigma": decimal(ex["sig_b"].subs(a, at)),
        "family_B_pressure": decimal(ex["p_b"].subs(a, at)),
        "A_exceeds_bare": {k: sign_of(abs(va[k]) - abs(bare[k])) > 0 for k in ("M_r", "M_E")},
        "B_below_bare": {k: sign_of(abs(bare[k]) - abs(vb[k])) > 0 for k in ("M_r", "M_E")},
        "B_t_against_bare": sign_of(vb["M_t"] - bare["M_t"]),
    }
    checks = {
        "T1_closed_form": close(va["M_r"], -2 * root - sp.Rational(4, 3) / at),
        "T2_closed_form": close(va["M_E"], -2 * root - sp.Rational(1, 3) / at),
        "T3_sigma_zero": close(ex["sig_b"].subs(a, at), 0),
        "T4_pressure": close(ex["p_b"].subs(a, at), 1 / (16 * sp.pi * at**3 * sp.sqrt(1 - b_of_a / at))),
        "T5_radial": close(vb["M_r"], -sp.Rational(4, 3) * (1 - 1 / at)),
        "T5_energy": close(vb["M_E"], -sp.Rational(1, 3) * (1 - 1 / at)),
    }
    return row, checks


def e6(parts: dict[str, Any]) -> dict[str, Any]:
    a, mass = parts["A"], parts["mass"]
    b_of_a = sp.Rational(2, 3) + 1 / (3 * a)
    sig_b, p_b = (sp.simplify(x.subs(mass, b_of_a / 2)) for x in parts["family_B"])
    sig_a, p_a = parts["family_A"]
    expressions = {
        "A": a,
        "fam_a": measures(parts["exterior_A"], sig_a, p_a, a, 1),
        "fam_b": measures(parts["interior_B"], sig_b, p_b, a, 2),
        "sig_b": sig_b,
        "p_b": p_b,
        "bare": parts["bare"],
    }
    found = ordered_map(e6_row, [(radius, expressions) for radius in SHELL_RADII], min_items=1)
    bare = parts["bare"]
    return {
        "bare": {k: decimal(v) for k, v in bare.items()},
        "bare_exact": {k: str(sp.nsimplify(v)) for k, v in bare.items() if k != "M_t"},
        "rows": [row for row, _ in found],
        "radius_checks": {name: all(checks[name] for _, checks in found) for name in found[0][1]},
    }


def e6_checks(parts: dict[str, Any], result: dict[str, Any]) -> dict[str, bool]:
    """The controls as exact identities, and the predictions T1 to T5 at every shell radius."""
    a = parts["A"]
    cat = parts["cataldo"]
    mass = parts["mass"]
    s_phi, s_f = schwarzschild(mass)
    sch = parts["schwarzschild"]
    pv_sigma = -sp.sqrt(1 - 2 * mass / a) / (2 * sp.pi * a)
    pv_pressure = (1 - mass / a) / (4 * sp.pi * a * sp.sqrt(1 - 2 * mass / a))
    sym = shell(curvature(s_phi, s_f, a, 1 if parts["flip"] else -1), curvature(s_phi, s_f, a))
    return {
        "cataldo_density": sp.simplify(cat["rho"] + 1 / (3 * R_**4)) == 0,
        "cataldo_radial_pressure": sp.simplify(cat["p_r"] - 3 * cat["rho"]) == 0,
        "cataldo_conservation": conservation_residual(CATALDO_PHI, CATALDO_F, cat) == 0,
        "schwarzschild_vacuum": all(sp.simplify(v) == 0 for v in sch.values()),
        "poisson_visser_sigma": sp.simplify(sym[0] - pv_sigma) == 0,
        "poisson_visser_pressure": sp.simplify(sym[1] - pv_pressure) == 0,
        "bare_radial": sp.simplify(parts["bare"]["M_r"] + sp.Rational(4, 3)) == 0,
        "bare_energy": sp.simplify(parts["bare"]["M_E"] + sp.Rational(1, 3)) == 0,
        **result["radius_checks"],
    }


def e6_record(drop: str = "", flip: bool = False, shell_terms: bool = True) -> dict[str, Any]:
    parts = e6_parts(drop, flip, shell_terms)
    result = e6(parts)
    checks = e6_checks(parts, result)
    rows = result["rows"]
    return {
        "bare": result["bare"],
        "bare_exact": result["bare_exact"],
        "checks": checks,
        "rows": rows,
        "verdicts": {
            "T1_A_exceeds_bare_in_M_r": all(r["A_exceeds_bare"]["M_r"] for r in rows),
            "T2_A_exceeds_bare_in_M_E": all(r["A_exceeds_bare"]["M_E"] for r in rows),
            "T5_B_below_bare_in_M_r": all(r["B_below_bare"]["M_r"] for r in rows),
            "T5_B_below_bare_in_M_E": all(r["B_below_bare"]["M_E"] for r in rows),
            "T6_B_M_t_above_bare_at": [r["a"] for r in rows if r["B_t_against_bare"] > 0],
        },
    }


CONTROLS_E6 = (
    "cataldo_density",
    "cataldo_radial_pressure",
    "cataldo_conservation",
    "schwarzschild_vacuum",
    "poisson_visser_sigma",
    "poisson_visser_pressure",
    "bare_radial",
    "bare_energy",
)


def validate_e6(rec: dict[str, Any]) -> None:
    for name in CONTROLS_E6:
        require(rec["checks"][name], f"E6 check {name} fails")
    failed = [name for name, ok in rec["checks"].items() if ok is False]
    require(not failed, f"E6 checks fail: {failed}")
    require(rec["bare"]["M_r"] == "-1.33333e+0" and rec["bare"]["M_E"] == "-3.33333e-1", f"bare budgets {rec['bare']}")
    require([r["a"] for r in rec["rows"]] == [str(x) for x in SHELL_RADII], "the shell radii moved")


# ---------------------------------------------------------------------------------------------------- E5, shooting
@cache
def _lambdas(name: str) -> tuple[list[Any], Any, Any]:
    return cws._background_lambdas(Fraction(3), name)


def couplings(expressions: list[sp.Expr]) -> list[tuple[int, int]]:
    """The monomials t^i u^j with i >= 2, or i >= 1 and j >= 1, of each expression after px -> t px, beta -> u beta."""
    *_, beta, px, _ = cws.generic_reduction()["symbols"]
    t, u = sp.symbols("t u")
    found: set[tuple[int, int]] = set()
    for e in expressions:
        poly = sp.Poly(sp.expand(e.subs({px: t * px, beta: u * beta}).doit()), t, u)
        found |= {(i, j) for i, j in poly.monoms() if i >= 2 or (i >= 1 and j >= 1)}
    return sorted(found)


def reduced_coefficients() -> list[sp.Expr]:
    red = cws.generic_reduction()
    return [red[k] for k in ("c2", "c1", "c0")]


class StiffSlope(cws._Shooting):
    """The slope closure plus the radial stiffness C/r^5 in the displacement, on the retained shooting solver.

    The reduced coefficients are linear in the stiffness px and carry no product of px with the tangential response
    beta (couplings() checks it on the generic reduction), and the slope and the stiff closures share the radial
    response omega. So the coefficients of slope plus C/r^5 are those of the slope closure plus the difference of the
    stiff closures at C and at 0.
    """

    def __init__(self, c: Fraction, l_out: float, y0: float, match: float = cws.SHOOT_MATCH) -> None:
        super().__init__("slope", l_out, y0, match=match)
        (a2, a1, a0), _, _ = _lambdas(f"stiff:{c}")
        (b2, b1, b0), _, _ = _lambdas("stiff:0")
        f2, f1, f0, w = self.coeffs

        def plus(f: Any, a: Any, b: Any) -> Any:
            return lambda y: f(y) + (a(y) - b(y))

        self.coeffs = (plus(f2, a2, b2), plus(f1, a1, b1), plus(f0, a0, b0), w)
        self.c0z = float(self.coeffs[2](1e-7))
        self.at_nodes = self._table(self.nodes)
        self.at_mids = self._table(0.5 * (self.nodes[1:] + self.nodes[:-1]))


def shooter(base: str, c: Fraction, l_out: float, y0: float, match: float = cws.SHOOT_MATCH) -> Any:
    if base == "slope":
        return StiffSlope(c, l_out, y0, match)
    return cws._Shooting(f"stiff:{c}", l_out, y0, match=match)


def newton_distance(prob: Any, s2: complex, bc: str) -> float:
    """|W / W'| at s2: the distance to the root by one Newton step, the convergence measure of the root."""
    d = 1e-7
    w, _ = prob.matching([s2, s2 + d], bc)
    return float(abs(w[0] * d / (w[1] - w[0])))


def real_root(item: tuple[str, Fraction, complex, float, float]) -> dict[str, Any]:
    """The root near a real guess under both outer conditions on one solver, and, on the reference variant, the sign
    changes of W on the positive real axis [AXIS_LO, AXIS_HI].

    The two outer conditions share one solver because building its coefficient tables costs several times one root.
    """
    base, c, guess, l_out, y0 = item
    match = cws.SHOOT_MATCH_FAST if l_out <= REAL_FAST[1] else cws.SHOOT_MATCH
    prob = shooter(base, c, l_out, y0, match)
    out: dict[str, Any] = {"c": str(c), "l_out": l_out, "y0": y0, "roots": []}
    for bc in cws.SHOOT_BCS:
        s2, residual = prob.root(guess, bc)
        root = {"bc": bc, "s2": complex(s2), "residual": residual, "distance": newton_distance(prob, complex(s2), bc)}
        out["roots"].append(root)
    if y0 == Y0S[-1] and l_out == max(REAL_FAST if guess.real > 0.5 else REAL_SLOW):
        # A short box keeps exp(sqrt(s^2) l_out) finite up to s^2 = AXIS_HI.
        scan = prob if l_out == AXIS_L_OUT else shooter(base, c, AXIS_L_OUT, y0, cws.SHOOT_MATCH_FAST)
        w, _ = scan.matching(np.linspace(AXIS_LO, AXIS_HI, AXIS_POINTS), "robin")
        real = np.real(w)
        out["axis"] = {
            "sign_changes": int(np.sum(real[1:] * real[:-1] < 0) + np.sum(real == 0)),
            "real": bool(np.all(np.isfinite(w)) and np.all(np.abs(np.imag(w)) <= 1e-9 * np.abs(w))),
        }
    return out


def real_variants(base: str, c: Fraction, guess: complex) -> list[tuple[str, Fraction, complex, float, float]]:
    radii = REAL_FAST if guess.real > 0.5 else REAL_SLOW
    return [(base, c, guess, lo, y0) for lo in radii for y0 in Y0S]


def accepted(roots: list[dict[str, Any]]) -> dict[str, bool]:
    """A row's gates: every variant finite, converged (Newton distance and matching residual), real, above the floor,
    and all variants within AGREEMENT of each other."""
    finite = all(
        cmath.isfinite(r["s2"]) and math.isfinite(r["distance"]) and math.isfinite(r["residual"]) for r in roots
    )
    converged = finite and all(
        0 <= r["distance"] < NEWTON_DISTANCE_MAX and 0 <= r["residual"] < RESIDUAL_MAX for r in roots
    )
    reals = [r["s2"].real for r in roots]
    real = finite and all(abs(r["s2"].imag) <= 1e-9 for r in roots)
    above = real and min(reals) >= REAL_FLOOR
    agree = converged and above and (max(reals) - min(reals)) / min(reals) <= AGREEMENT
    return {"converged": converged, "above_floor": above, "variants_agree": agree}


def track_real(base: str, grid: tuple[Fraction, ...], start: complex) -> list[dict[str, Any]]:
    """Successive seeded solves along grid: each C starts from the root its predecessor accepted, and the walk stops
    at the first row whose gates fail, keeping that row."""
    rows: list[dict[str, Any]] = []
    guess = start
    for c in grid:
        found = ordered_map(real_root, real_variants(base, c, guess), min_items=1)
        roots = [root for item in found for root in item["roots"]]
        axis = next(item["axis"] for item in found if "axis" in item)
        gates = accepted(roots)
        rows.append({"c": str(c), "roots": roots, "axis": axis, **gates})
        if not gates["variants_agree"]:
            break
        guess = complex(roots[0]["s2"].real, 0.0)
    return rows


def w_zero(item: tuple[str, Fraction, float]) -> float:
    base, c, l_out = item
    prob = shooter(base, c, l_out, Y0S[-1])
    _, wn = prob.matching([0j], "robin")
    require(abs(wn[0].imag) <= 1e-9, f"W(0) is not real for {base} at C = {c}: {wn[0]}")
    return float(wn[0].real)


def w_zero_sign(item: tuple[str, Fraction, float]) -> int | str:
    """The sign of W(s^2 = 0; C) under the robin outer start, or "complex" where that start is complex.

    The start takes the decaying root of the local characteristic equation; at s^2 = 0 its discriminant is
    (gamma^2 - 4 beta) at the outer node, and on the slope closure l^2 (gamma^2 - 4 beta) tends to C^2/16 + 2C - 4,
    negative below C = 8 sqrt(5) - 16 = 1.8885, where the start and W(0) are complex.
    """
    base, c, l_out = item
    prob = shooter(base, c, l_out, Y0S[-1])
    _, wn = prob.matching([0j], "robin")
    return start_sign(complex(wn[0]))


def start_sign(w: complex) -> int | str:
    """The sign of a finite W(0): "complex" off the real axis, 0 at an exact zero, which validate_e5 refuses."""
    require(cmath.isfinite(w), f"W(0) is not finite: {w}")
    if abs(w.imag) > 1e-9:
        return "complex"
    return 0 if w.real == 0 else (1 if w.real > 0 else -1)


def spectrum_probe(item: tuple[str, int, float, int]) -> dict[str, Any]:
    """Exploratory: the converged finite-difference spectrum of the stiffness law at one C, map scale and grid pair.

    The slope law adds the stiffness difference to the slope closure as StiffSlope does; the isotropic law is the
    retained stiff:C closure. An eigenvalue counts when cws._converged matches it between n and 2 n.
    """
    law, c, scale, n = item
    if law == "slope":
        fs, weight, _ = cws._background_lambdas(Fraction(3), "slope")
        stiff, _, _ = cws._background_lambdas(Fraction(3), f"stiff:{c}")
        bare, _, _ = cws._background_lambdas(Fraction(3), "stiff:0")
        coeffs = [lambda y, f=f, a=a, b=b: f(y) + (a(y) - b(y)) for f, a, b in zip(fs, stiff, bare, strict=True)]
    else:
        coeffs, weight, _ = cws._background_lambdas(Fraction(3), f"stiff:{c}")
    conv = cws._converged(cws._spectrum(coeffs, weight, 2 * n, scale), cws._spectrum(coeffs, weight, n, scale))
    reals = sorted((round(v.real, 4) for v in conv if v.real > 1e-6 and abs(v.imag) < 1e-4), reverse=True)
    pairs = sorted({(round(v.real, 3), round(abs(v.imag), 3)) for v in conv if abs(v.imag) >= 1e-4})
    return {"law": law, "c": c, "scale": scale, "n": n, "real_growing_s2": reals, "pairs_s2": pairs}


SPECTRUM_PROBES: tuple[tuple[str, int, float, int], ...] = tuple(
    [("slope", c, scale, 600) for c in range(11) for scale in cws.GRID_SCALES]
    + [("isotropic", c, scale, n) for c in (0, 2, 4, 10) for scale in cws.GRID_SCALES for n in (600, 1200)]
)


def threshold(item: tuple[str, Fraction, Fraction, float]) -> dict[str, Any]:
    """C at which W(s^2 = 0; C) = 0 for the decaying outer root, Illinois regula falsi on [a, b]."""
    base, a, b, l_out = item
    fa, fb = w_zero((base, a, l_out)), w_zero((base, b, l_out))
    require(fa * fb < 0, f"W(0) keeps one sign on [{a}, {b}] for {base} at l_out = {l_out}: {fa}, {fb}")
    steps = 0
    while abs(b - a) > THRESHOLD_WIDTH and steps < 60:
        c = (b - Fraction(fb) * (b - a) / (Fraction(fb) - Fraction(fa))).limit_denominator(10**12)
        fc = w_zero((base, c, l_out))
        steps += 1
        if fc == 0:
            a, b = c, c
            break
        if fc * fb < 0:
            a, fa = b, fb
        else:
            fa /= 2
        b, fb = c, fc
    require(abs(b - a) <= THRESHOLD_WIDTH, f"the threshold bracket for {base} at l_out = {l_out} stayed open: {a}, {b}")
    return {"base": base, "l_out": l_out, "c": float(b), "width": float(abs(b - a)), "steps": steps}


def e5_search(base: str) -> dict[str, Any]:
    real = track_real(base, REAL_GRID, complex(SLOPE_S2 if base == "slope" else ISOTROPIC_S2, 0.0))
    stopped = not real[-1]["variants_agree"]
    thresholds: list[dict[str, Any]] = []
    if stopped:
        require(len(real) >= 2, f"the {base} branch stops at its first row: {real[-1]}")
        lo = Fraction(real[-2]["c"])
        items = [(base, lo, Fraction(real[-1]["c"]) + 1, lo_out) for lo_out in THRESHOLD_L_OUT]
        thresholds = ordered_map(threshold, items, min_items=1)
    signs = ordered_map(w_zero_sign, [(base, c, W0_L_OUT) for c in REAL_GRID], min_items=1)
    beyond = track_real(base, BEYOND_GRID, real[-1]["roots"][0]["s2"]) if not stopped else []
    return {
        "base": base,
        "real": real,
        "stopped": stopped,
        "thresholds": thresholds,
        "w0_signs": dict(zip([str(c) for c in REAL_GRID], signs, strict=True)),
        "beyond": beyond,
    }


def fixed(value: float, decimals: int) -> str:
    return format(value, f".{decimals}f")


def shared(values: list[float], decimals: int = 4) -> str:
    """The string every value gives at the most decimals, up to decimals, at which they all give one string."""
    for d in range(decimals, -1, -1):
        strings = {fixed(v, d) for v in values}
        if len(strings) == 1:
            return strings.pop()
    raise RuntimeError(f"values disagree at every precision: {values}")


def real_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each tracked row with its gates; an accepted row carries its value at the precision its variants share, and a
    row whose gates fail carries the real part of each variant at four decimals, converged or not."""
    out = []
    for row in rows:
        reals = [r["s2"].real for r in row["roots"]]
        entry: dict[str, Any] = {
            "c": row["c"],
            "converged": row["converged"],
            "variants_agree": row["variants_agree"],
            "axis_sign_changes": row["axis"]["sign_changes"] if row["axis"]["real"] else None,
        }
        if row["variants_agree"]:
            entry["s2"] = shared(reals)
            entry["growth_time"] = shared([1 / math.sqrt(v) for v in reals])
        else:
            entry["s2_variants"] = [fixed(r["s2"].real, 4) for r in row["roots"]]
        out.append(entry)
    return out


def e5_record(found: dict[str, Any]) -> dict[str, Any]:
    thresholds = found["thresholds"]
    return {
        "base": found["base"],
        "real_branch": real_rows(found["real"]),
        "neutral_c": shared([t["c"] for t in thresholds]) if thresholds else None,
        "w0_sign": found["w0_signs"],
        "axis": {"s2_from": "1/1000", "s2_to": "3", "points": AXIS_POINTS, "l_out": "60"},
        "beyond_ten_exploratory": real_rows(found["beyond"]),
    }


def validate_e5(rec: dict[str, Any], control: dict[str, Any]) -> None:
    """The controls: the isotropic threshold, the C = 0 roots of the retained records, and the grid."""
    require(
        control["neutral_c"] == fixed(ISOTROPIC_THRESHOLD, 4), f"isotropic control threshold {control['neutral_c']}"
    )
    iso_first = control["real_branch"][0]
    require(
        iso_first["c"] == "0" and iso_first.get("growth_time") == "1.0731", f"C = 0 isotropic root moved: {iso_first}"
    )
    first = rec["real_branch"][0]
    require(first["c"] == "0" and first.get("growth_time") == "0.6712", f"C = 0 slope root moved: {first}")
    grid = [str(c) for c in REAL_GRID]
    require([r["c"] for r in rec["real_branch"]] == grid[: len(rec["real_branch"])], "the tracked grid has a gap")
    if rec["neutral_c"] is None:
        # One simple neutral point in [3, 6], the range S1 predicts, would give W(0; 3) and W(0; 6) opposite signs.
        ends = (rec["w0_sign"]["3"], rec["w0_sign"]["6"])
        require(ends[0] in (1, -1) and ends[0] == ends[1], f"W(0) changes sign or is complex on [3, 6]: {ends}")


def verdicts_e5(rec: dict[str, Any]) -> dict[str, Any]:
    """The predictions S1 to S4 of prediction.md, each true, false, or the reason it went untested.

    S1 and S2 read the tracked branch at the integer C of REAL_GRID; neither excludes a neutral point between grid
    points or on another branch.
    """
    c_star = rec["neutral_c"]
    tracked = rec["real_branch"]
    s1 = (
        c_star is not None and PREDICTED_C[0] <= float(c_star) <= PREDICTED_C[1] and float(c_star) > ISOTROPIC_THRESHOLD
    )
    if c_star is None:
        below = tracked
        complete = len(tracked) == len(REAL_GRID)
    else:
        below = [r for r in tracked if Fraction(r["c"]) < Fraction(c_star)]
        complete = len(below) == sum(1 for c in REAL_GRID if c < Fraction(c_star))
    s2 = complete and len(below) > 0 and all(r["variants_agree"] and float(r["s2"]) > 0 for r in below)
    return {
        "S1_neutral_c_in_range": s1,
        "S2_real_root_growing_below": s2,
        "S3_pair_at_every_tested_c": "untested: the record holds no pair search",
        "S4_time_at_ten_in_range": "untested: the record holds no pair search",
    }


# ---------------------------------------------------------------------------------------------------- record
def build_result() -> dict[str, Any]:
    e6rec = e6_record()
    validate_e6(e6rec)
    # Each search maps its own items through the pool, and a worker cannot open a pool, so the two run in turn.
    slope, iso = (e5_record(e5_search(base)) for base in ("slope", "isotropic"))
    validate_e5(slope, iso)
    slope["verdicts"] = verdicts_e5(slope)
    return {"e5_slope": slope, "e5_isotropic_control": iso, "e6": e6rec, "units": "G = c = r0 = 1, omega = 3"}


def rejection(message: str, attempt: Callable[[], Any]) -> None:
    try:
        attempt()
    except RuntimeError as error:
        require(str(error).startswith(message), f"rejected for another reason: {error}")
        return
    raise RuntimeError(f"accepted where it must stop: {message}")


def run_self_test() -> None:
    good6 = e6_record()
    validate_e6(good6)
    require(all(good6["checks"].values()), f"an E6 check fails on the record: {good6['checks']}")
    # Mutants: a shell side with its normal reversed, p_t without its Phi'^2 term, and shells left out of the budget.
    flipped = e6_record(flip=True)
    rejection("E6 check poisson_visser_sigma fails", lambda: validate_e6(flipped))
    require(not flipped["checks"]["T1_closed_form"], "T1 holds with a reversed normal")
    rejection("E6 check cataldo_conservation fails", lambda: validate_e6(e6_record(drop="phi_squared")))
    bare_shells = e6_record(shell_terms=False)
    require(not bare_shells["checks"]["T1_closed_form"], "T1 holds without the shell")
    require(not bare_shells["checks"]["T2_closed_form"], "T2 holds without the shell")
    rejection("E6 checks fail", lambda: validate_e6(bare_shells))
    # The stiffness enters linearly and apart from beta, so StiffSlope may add it to the slope coefficients.
    coefficients = reduced_coefficients()
    require(couplings(coefficients) == [], f"the stiffness couples: {couplings(coefficients)}")
    *_, beta, px, _ = cws.generic_reduction()["symbols"]
    require(couplings([coefficients[2] + px * beta]) == [(1, 1)], "a px beta product passes the coupling check")
    require(couplings([coefficients[2] + px**2]) == [(2, 0)], "a px^2 term passes the coupling check")
    # The row gates: a good row passes; NaN, a negative variant and a split each fail their gate.
    root = {"s2": complex(2.0, 0.0), "distance": 1e-12, "residual": 1e-9}
    require(all(accepted([root, root]).values()), "a good row fails its gates")
    nan = {**root, "distance": math.nan}
    require(not accepted([root, nan])["converged"], "a NaN distance passes the gate")
    require(not accepted([root, {**root, "s2": complex(-1.0, 0.0)}])["above_floor"], "a negative variant passes")
    require(not accepted([root, {**root, "s2": complex(2.01, 0.0)}])["variants_agree"], "a split row passes")
    require(not accepted([root, {**root, "residual": 1e-2}])["converged"], "a large residual passes the gate")
    require(not accepted([root, {**root, "residual": -1.0}])["converged"], "a negative residual passes the gate")
    require(not accepted([root, {**root, "distance": -1.0}])["converged"], "a negative distance passes the gate")
    # W(0) signs: a complex start, an exact zero and a non-finite value are never read as a sign.
    require(start_sign(complex(-2.0, 0.0)) == -1 and start_sign(complex(1.0, 1e-3)) == "complex", "W(0) signs")
    require(start_sign(0j) == 0, "an exact zero W(0) reads as a sign")
    rejection("W(0) is not finite", lambda: start_sign(complex(math.nan, 0.0)))
    rejection("W(0) is not finite", lambda: start_sign(complex(-1.0, math.nan)))
    control = {"neutral_c": fixed(ISOTROPIC_THRESHOLD, 4), "real_branch": [{"c": "0", "growth_time": "1.0731"}]}
    row = {"s2": "2.0000", "growth_time": "0.7071", "variants_agree": True}
    full = [{**row, "c": str(c)} for c in REAL_GRID]
    good: dict[str, Any] = {
        "base": "slope",
        "neutral_c": None,
        "real_branch": [{**full[0], "growth_time": "0.6712"}, *full[1:]],
        "w0_sign": {str(c): -1 for c in REAL_GRID},
    }
    validate_e5(good, control)
    verdict = verdicts_e5(good)
    require(
        verdict["S1_neutral_c_in_range"] is False and verdict["S2_real_root_growing_below"] is True,
        f"the verdicts of a branch without a crossing: {verdict}",
    )
    crossing = {**good, "neutral_c": "4.0000"}
    require(verdicts_e5(crossing)["S1_neutral_c_in_range"] is True, "S1 refuses a C* in its range")
    require(
        verdicts_e5({**good, "neutral_c": "3.1000"})["S1_neutral_c_in_range"] is False,
        "S1 accepts a C* below the isotropic threshold",
    )
    require(verdicts_e5({**good, "neutral_c": "2.5000"})["S1_neutral_c_in_range"] is False, "S1 misses its mutant")
    require(verdicts_e5(crossing)["S2_real_root_growing_below"] is True, "S2 refuses the rows below a C*")
    rejection("isotropic control threshold", lambda: validate_e5(good, {**control, "neutral_c": "3.2800"}))
    rejection(
        "C = 0 isotropic root moved",
        lambda: validate_e5(good, {**control, "real_branch": [{"c": "0", "growth_time": "0.6712"}]}),
    )
    rejection(
        "C = 0 slope root moved",
        lambda: validate_e5(
            {**good, "real_branch": [{"c": "0", "s2_variants": ["2.2197"], "variants_agree": False}]}, control
        ),
    )
    rejection(
        "the tracked grid has a gap",
        lambda: validate_e5({**good, "real_branch": [good["real_branch"][0], full[2]]}, control),
    )
    rejection(
        "W(0) changes sign or is complex on [3, 6]",
        lambda: validate_e5({**good, "w0_sign": {**good["w0_sign"], "6": 1}}, control),
    )
    truncated = {**good, "real_branch": good["real_branch"][:5]}
    require(verdicts_e5(truncated)["S2_real_root_growing_below"] is False, "S2 accepts a truncated branch")
    split = {
        **good,
        "real_branch": [*good["real_branch"][:-1], {"c": "10", "s2_variants": [], "variants_agree": False}],
    }
    require(verdicts_e5(split)["S2_real_root_growing_below"] is False, "S2 counts a row its variants split")
    negative = {**good, "real_branch": [*good["real_branch"][:-1], {**full[-1], "s2": "-0.0100"}]}
    require(verdicts_e5(negative)["S2_real_root_growing_below"] is False, "S2 misses a decayed root")
    require(
        shared([1.84122, 1.84131]) == "1.841" and shared([0.67121, 0.67124]) == "0.6712", "the shared precision moved"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the controls")
    group.add_argument("--explore", action="store_true", help="print the raw E5 search and E6 record")
    group.add_argument(
        "--explore-spectrum", action="store_true", help="print the exploratory finite-difference spectrum rows"
    )
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_throat_response self-test: PASS")
        return 0
    if args.explore_spectrum:
        for row in ordered_map(spectrum_probe, list(SPECTRUM_PROBES), min_items=1):
            print(json.dumps(row), flush=True)
        return 0
    if args.explore:
        e6rec = e6_record()
        print(json.dumps(e6rec, indent=1, default=str))
        for base in ("slope", "isotropic"):
            print(json.dumps(e5_search(base), indent=1, default=str), flush=True)
        return 0
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        npf.sidecar(args.out).write_text(npf.serialized(), encoding="utf-8")
        return 0
    if args.check is not None:
        if args.check.read_bytes() != data:
            require(False, f"byte mismatch against {args.check}: {npf.mismatch_detail(args.check)}")
        print(f"cataldo_throat_response check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
