"""Radial stability of Cataldo's Casimir-like wormholes under a declared anisotropic-fluid response, with a control.

The static profile p_t(r) of arXiv:2611.20168v1 does not say how tangential stress responds to a perturbation, so
this script declares the response and reports a bounded mode search, not a stability proof.

Declared model (comoving gauge, so every matter perturbation is Lagrangian):
- metric ds^2 = -e^{2 nu} dt^2 + e^{2 mu} dy^2 + R^2 dOmega^2, background r(y) = r0 (1 + y^2), which crosses the
  throat smoothly (y odd in proper distance), e^{mu} = dl/dy = 2 r / sqrt(r/r0 + 1/omega),
  e^{2 nu} = (omega r/(omega r + r0))^(omega - 1);
- fluid at rest in the coordinates, T = diag(-rho, p_r, p_t, p_t), so G^t_y = 0 at every order;
- radial response Dp_r = omega Drho (the background equation of state p_r = omega rho);
- tangential response Dp_t = beta_t Drho with one closure per run: "slope" beta_t = (dp_t/dr)/(drho/dr) along the
  background (p_t a function of rho alone), or "isotropic" beta_t = omega.

Checks before any mode search, each exact and failing loudly:
- the linearized Einstein tensor obeys the contracted Bianchi identity identically;
- the linearized fluid conservation, with rho, p_r, p_t taken from the linearized Einstein equations, reduces exactly to
  the time derivative of the G^t_y = 0 equation, so conservation and the field equations agree;
- the reduction to one equation for X = dR is second order (the third-derivative coefficient vanishes) and its
  time-derivative coefficient is -2 e^{-2 nu}/r;
- the background in the y coordinate gives kappa rho = -1/(omega r^4) and p_r = omega rho.

Throat condition: G^t_y = 0 gives d mu = (X' - nu' X)/r', regular at the throat (r' = 0) only for X'(0) = 0, so the
search covers modes even across the throat; odd modes need another gauge and lie outside it.

Control: the ghost-scalar Ellis-Bronnikov wormhole of Gonzalez, Guzman and Sarbach, Class. Quantum Grav. 26, 015010
(2009) (arXiv:0806.0608), eqs. (24), (28), (30)-(32): for gamma_1 = 0 the regular master equation is
chi_tt - chi_xx + W chi = 0 with W = -3/(1 + x^2)^2, and Table I gives tau_unstable / r_throat = 0.846. The same
discretization and solver must recover that growth time before any fluid result is reported.

A massless ghost scalar with a spacelike gradient has T_ab = -phi_a phi_b + (1/2) g_ab (dphi)^2, whose eigenvalues
give rho = p_r = -p_t; the omega = 1 run with the slope closure is therefore the ghost scalar itself, a second
control through an independent formulation.

Second control: Bronnikov, Lipatova, Novikov and Shatskiy, Grav. Cosmol. 19, 269 (2013) (arXiv:1312.6929v1), put
phantom dust and a source-free radial field on the same massless Ellis metric and prove, eqs. (8)-(12), that no
spherical mode grows for h(x) = a x^n / r^n with 0 < a < 1 and n even from 2 to 14. The same solver must return
"no growing mode" on their eq. (9) and must find the mode a lowered potential opens; with the ghost-scalar control it
separates the matter model from the metric. The same model enters the comoving reduction as a declared Lagrangian
reading of their response, reported beside the control.

Shooting replay (shooting_replay): the even reduced equation integrated in proper radial distance from the throat
series outward and from a decaying (robin) or vanishing (dirichlet) outer condition inward, matched by a Wronskian;
the y0 -> 0 limit of two throat starts removes the start bias. It recovers the isotropic omega = 3 mode of the
finite-difference and collocation spectra and the stiffness 3.2 mode, and finds the stiffness 10 pair that the
finite-difference grid finds and the collocation misses: s^2 = -1.657715 +- 0.176672 i, Re(s) = 0.06851 c/r0, an
oscillatory growing mode of that declared response law. The root holds under both outer conditions, two outer radii,
two starts, a halved step, a moved match point and a doubled throat mesh. A winding count of the matching function,
stable under doubled sampling, finds one eigenvalue in the disk around it, and the assembled mode is continuous at the
match. Near the pair the collocation spectrum moves with its order (no converged eigenvalue at the tested orders);
the cause of that slow convergence is a hypothesis.

The weight of the self-adjoint (Sturm-Liouville) form of the reduced equation grows as y^-2 at the throat, where the
even branch has X(0) != 0, so the naive weighted norm of that branch diverges; a variational bound over a response
class needs a variable regular at the throat. A non-real eigenvalue also shows that the stiffness law is not
self-adjoint in any inner product that normalizes its modes.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import sympy as sp
from scipy import integrate, linalg

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "gororoba_quantum") not in sys.path:
    sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402

GGS_TABLE_I_TAU_OVER_R_GAMMA0: float = 0.846
OMEGAS: tuple[str, ...] = ("3", "1", "-3/2")
CLOSURES: tuple[str, ...] = ("slope", "isotropic")
GRID_N: tuple[int, int] = (600, 1200)
GRID_SCALES: tuple[float, float] = (2.0, 4.0)
GROWTH_FLOOR: float = 1e-6  # Re(s^2) above this counts as growth; stable spectra sit below it on every grid

T_, Y_, TH_, PH_ = sp.symbols("t y theta phi", real=True)
EPS, KAPPA = sp.symbols("epsilon kappa", positive=True)
OM, S2 = sp.symbols("omega s2")
COORDS = (T_, Y_, TH_, PH_)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _zero(expr: sp.Expr) -> bool:
    e = sp.expand(sp.powsimp(sp.expand(sp.sympify(expr).doit()), combine="exp"))
    return sp.expand(sp.powsimp(e, combine="exp")) == 0


def einstein_mixed(nu: sp.Expr, mu: sp.Expr, rad: sp.Expr) -> tuple[sp.Matrix, list[Any]]:
    """Mixed Einstein tensor G^a_b and Christoffel symbols of the diagonal spherical metric."""
    g = sp.diag(-sp.exp(2 * nu), sp.exp(2 * mu), rad**2, rad**2 * sp.sin(TH_) ** 2)
    gi = [1 / g[i, i] for i in range(4)]
    gam = [
        [
            [
                sp.Rational(1, 2)
                * gi[a]
                * (sp.diff(g[a, b], COORDS[c]) + sp.diff(g[a, c], COORDS[b]) - sp.diff(g[b, c], COORDS[a]))
                for c in range(4)
            ]
            for b in range(4)
        ]
        for a in range(4)
    ]

    def ricci(b: int, c: int) -> sp.Expr:
        total = sp.Integer(0)
        for a in range(4):
            total += sp.diff(gam[a][b][c], COORDS[a]) - sp.diff(gam[a][b][a], COORDS[c])
            for d in range(4):
                total += gam[a][a][d] * gam[d][b][c] - gam[a][c][d] * gam[d][b][a]
        return total

    ric = sp.Matrix(4, 4, lambda a, b: gi[a] * ricci(a, b))
    scalar = sum(ric[i, i] for i in range(4))
    return ric - sp.eye(4) * scalar / 2, gam


def _divergence(tensor: sp.Matrix, gam: list[Any]) -> list[sp.Expr]:
    out = []
    for b in range(4):
        e = sp.Integer(0)
        for a in range(4):
            e += sp.diff(tensor[a, b], COORDS[a])
            for d in range(4):
                e += gam[a][a][d] * tensor[d, b] - gam[d][a][b] * tensor[a, d]
        out.append(e)
    return out


@functools.lru_cache(maxsize=1)
def generic_reduction() -> dict[str, Any]:
    """Linearize about a generic static background and reduce to c2 X'' + c1 X' + c0 X + d s^2 X = 0."""
    n0, m0, rr = (sp.Function(n)(Y_) for n in ("n0", "m0", "r"))
    nf, mf, xf = (sp.Function(n)(T_, Y_) for n in ("N", "M", "Xr"))
    gm, gam = einstein_mixed(n0 + EPS * nf, m0 + EPS * mf, rr + EPS * xf)

    def lin(e: sp.Expr) -> sp.Expr:
        return sp.expand(sp.diff(e, EPS).subs(EPS, 0).doit())

    bianchi = [lin(e) for e in _divergence(gm, gam)[:2]]
    require(all(_zero(e) for e in bianchi), "linearized Bianchi identity failed")
    rho1, pr1, pt1 = (sp.Function(n)(T_, Y_) for n in ("rho1", "pr1", "pt1"))
    bg = [gm[a, a].subs(EPS, 0) for a in range(3)]
    fluid = sp.diag(
        -(-bg[0] / KAPPA + EPS * rho1), bg[1] / KAPPA + EPS * pr1, bg[2] / KAPPA + EPS * pt1, bg[2] / KAPPA + EPS * pt1
    )
    cons_y = lin(_divergence(fluid, gam)[1])
    einstein_sub = {rho1: -lin(gm[0, 0]) / KAPPA, pr1: lin(gm[1, 1]) / KAPPA, pt1: lin(gm[2, 2]) / KAPPA}
    ty = lin(gm[0, 1])
    require(_zero(cons_y.subs(einstein_sub) + sp.diff(ty, T_) / KAPPA), "conservation does not reduce to G^t_y = 0")

    # Modes proportional to exp(s t).
    xx = sp.Function("X")(Y_)
    nn, mm = sp.Function("n")(Y_), sp.Function("mm")(Y_)
    kr0, kpr0, kpt0 = (sp.Function(n)(Y_) for n in ("krho0", "kpr0", "kpt0"))
    alpha, beta, px, qx = (sp.Function(n)(Y_) for n in ("alpha", "beta", "px", "qx"))
    mode = sp.exp(sp.sqrt(S2) * T_)
    gmode, _ = einstein_mixed(n0 + EPS * mode * nn, m0 + EPS * mode * mm, rr + EPS * mode * xx)

    def lin_mode(e: sp.Expr) -> sp.Expr:
        return sp.expand(sp.diff(e, EPS).subs(EPS, 0).doit() / mode)

    tt, yy, tym = lin_mode(gmode[0, 0]), lin_mode(gmode[1, 1]), lin_mode(gmode[0, 1])
    msol = sp.solve(tym, mm)[0]
    krho1 = sp.expand(-tt.subs(mm, msol).doit())
    kpr1, kpt1 = alpha * krho1 + px * xx, beta * krho1 + qx * xx
    rp = sp.diff(rr, Y_)
    n_prime = -(
        sp.diff(kpr1, Y_)
        + (krho1 + kpr1) * sp.diff(n0, Y_)
        + 2 * (kpr1 - kpt1) * rp / rr
        + 2 * (kpr0 - kpt0) * sp.diff(xx / rr, Y_)
    ) / (kr0 + kpr0)
    eq = sp.expand((yy.subs(mm, msol).doit().subs(sp.Derivative(nn, Y_), n_prime) - kpr1).doit())
    c3 = eq.coeff(sp.Derivative(xx, (Y_, 3)))
    require(_zero(c3), "reduction is not second order")
    c2 = eq.coeff(sp.Derivative(xx, (Y_, 2)))
    rest = sp.expand(eq - c2 * sp.Derivative(xx, (Y_, 2)))
    c1 = rest.coeff(sp.Derivative(xx, Y_))
    rest = sp.expand(rest - c1 * sp.Derivative(xx, Y_))
    c0s = rest.coeff(xx)
    require(_zero(rest - c0s * xx), "reduction left terms outside X, X', X''")
    d = c0s.coeff(S2)
    require(_zero(d + 2 * sp.exp(-2 * n0) / rr), f"time coefficient moved: {d}")
    # The angular equation G^theta_theta = kappa Dp_t, unused by the reduction, checks a reconstructed mode.
    theta = lin_mode(gmode[2, 2]).subs(sp.Derivative(nn, (Y_, 2)), sp.diff(n_prime, Y_))
    theta = theta.subs(sp.Derivative(nn, Y_), n_prime).subs(mm, msol).doit() - kpt1
    return {
        "theta_residual": theta,
        "x_function": xx,
        "c2": c2,
        "c1": c1,
        "c0": sp.expand(c0s - d * S2),
        "d": d,
        "theta_bg": bg[2],
        "symbols": (n0, m0, rr, kr0, kpr0, kpt0, alpha, beta, px, qx),
    }


def _background_substitution(omega: Fraction, closure: str) -> Any:
    """The map from a generic reduced expression to a function of y for one omega and one closure."""
    red = generic_reduction()
    n0, m0, rr, kr0, kpr0, kpt0, alpha, beta, px, qx = red["symbols"]
    om = sp.Rational(omega.numerator, omega.denominator)
    r = 1 + Y_**2
    rep = {
        n0: sp.Rational(1, 2) * (om - 1) * sp.log(om * r / (om * r + 1)),
        m0: sp.log(2 * r / sp.sqrt(r + 1 / om)),
        rr: r,
    }
    kpt = red["theta_bg"].subs(rep).doit().subs(TH_, sp.pi / 3)
    krho = -1 / (om * r**4)
    a_r: sp.Expr = om
    p_x: sp.Expr = sp.Integer(0)
    q_x: sp.Expr = sp.Integer(0)
    if closure == "slope":
        # The slope reduces to a rational function of y; simplifying it first cuts the lambdify cost threefold.
        b = sp.simplify(sp.diff(kpt, Y_) / sp.diff(krho, Y_))
    elif closure == "isotropic":
        b = om
    elif closure.startswith("bronnikov"):
        # Bronnikov et al. (2013) eqs. (2), (6)-(7), (12) read as a Lagrangian response: phantom fluid with
        # Dp_f = h Drho_f, h = a x^n / r^n, plus a source-free radial field with kappa rho_em = 1/R^4 (q = r0 = 1).
        require(om == 1, "the Bronnikov model lives on the omega = 1 (Ellis) geometry")
        _, a_s, n_s = closure.split(":")
        x_proper = Y_ * sp.sqrt(2 + Y_**2)
        h = sp.Rational(a_s) * x_proper ** int(n_s) / r ** int(n_s)
        a_r, b = h, h
        p_x, q_x = 4 * (1 + h) / r**5, -4 * (1 - h) / r**5
    elif closure.startswith("stiff:"):
        # Barotropic radial and tangential response plus a non-barotropic radial stiffness C/r^5 in the displacement.
        a_r, b = om, om
        p_x = sp.Rational(closure.split(":")[1]) / r**5
    elif closure.startswith("beta:"):
        # Barotropic radial response with a constant tangential response beta_t.
        b = sp.Rational(closure.split(":")[1])
    else:
        raise RuntimeError(f"unknown closure {closure}")

    def sub(e: sp.Expr) -> sp.Expr:
        e = e.subs({kr0: krho, kpr0: om * krho, kpt0: kpt, alpha: a_r, beta: b, px: p_x, qx: q_x})
        return e.subs(rep).doit().subs(TH_, sp.pi / 3)

    return sub


def _background_lambdas(omega: Fraction, closure: str) -> tuple[list[Any], Any, Any]:
    red = generic_reduction()
    n0, m0 = red["symbols"][:2]
    sub = _background_substitution(omega, closure)

    def lam(e: sp.Expr) -> Any:
        return sp.lambdify(Y_, sub(e), "numpy")

    speed = (red["c2"] / (-red["d"])) * sp.exp(2 * m0 - 2 * n0)
    return [lam(red[k]) for k in ("c2", "c1", "c0")], lam(-red["d"]), lam(speed)


def background_check(omega: Fraction) -> dict[str, float]:
    """kappa rho = -1/(omega r^4) and p_r = omega rho in the y coordinate, at sample points."""
    red = generic_reduction()
    n0, m0, rr = red["symbols"][:3]
    om = sp.Rational(omega.numerator, omega.denominator)
    r = 1 + Y_**2
    rep = {
        n0: sp.Rational(1, 2) * (om - 1) * sp.log(om * r / (om * r + 1)),
        m0: sp.log(2 * r / sp.sqrt(r + 1 / om)),
        rr: r,
    }
    gm, _ = einstein_mixed(*(rep[k] for k in (n0, m0, rr)))
    worst = 0.0
    for yv in (sp.Rational(1, 7), sp.Rational(3, 4), sp.Integer(2), sp.Integer(9)):
        krho = (-gm[0, 0]).subs({Y_: yv, TH_: sp.pi / 3}).evalf(40)
        kpr = gm[1, 1].subs({Y_: yv, TH_: sp.pi / 3}).evalf(40)
        want = (-1 / (om * r**4)).subs(Y_, yv)
        worst = max(worst, float(abs(krho / want - 1)), float(abs(kpr / (om * want) - 1)))
    require(worst < 1e-30, f"background mismatch at omega={omega}: {worst}")
    return {"max_rel_residual": worst}


def _operator(fs: list[Any], weight: Any, n: int, scale: float, parity: int = 1) -> np.ndarray:
    """Second-order finite differences on z in (0, 1), y = scale tan(pi z / 2); parity +1 even or -1 odd about y = 0."""
    dz = 1.0 / n
    z = (np.arange(1, n + 1) - 0.5) * dz
    yv = scale * np.tan(np.pi * z / 2)
    zy = (2 / np.pi) * np.cos(np.pi * z / 2) ** 2 / scale
    zyy = -np.pi * np.cos(np.pi * z / 2) * np.sin(np.pi * z / 2) * zy * (2 / np.pi) / scale
    c2, c1, c0 = (np.broadcast_to(np.asarray(f(yv), dtype=float), yv.shape) for f in fs)
    wt = np.broadcast_to(np.asarray(weight(yv), dtype=float), yv.shape)
    d1 = np.zeros((n, n))
    d2 = np.zeros((n, n))
    idx = np.arange(n)
    d1[idx[1:], idx[:-1]] = -0.5 / dz
    d1[idx[:-1], idx[1:]] = 0.5 / dz
    d2[idx, idx] = -2 / dz**2
    d2[idx[1:], idx[:-1]] = 1 / dz**2
    d2[idx[:-1], idx[1:]] = 1 / dz**2
    d1[0, 0] += -0.5 * parity / dz  # ghost X_0 = parity * X_1
    d2[0, 0] += parity / dz**2
    dy = zy[:, None] * d1
    dyy = (zy**2)[:, None] * d2 + zyy[:, None] * d1
    mat = c2[:, None] * dyy + c1[:, None] * dy + np.diag(c0)
    return np.asarray(mat / wt[:, None])


def _spectrum(fs: list[Any], weight: Any, n: int, scale: float, parity: int = 1) -> np.ndarray:
    return np.asarray(linalg.eigvals(_operator(fs, weight, n, scale, parity)))


def _spectrum_chebyshev(fs: list[Any], weight: Any, n: int, scale: float) -> np.ndarray:
    """The same operator by Chebyshev collocation on the whole line, y = scale x / sqrt(1 - x^2), X = 0 at both ends.

    An independent discretization: odd n keeps the nodes off the throat, and both parities appear in the spectrum.
    """
    x = np.cos(np.pi * np.arange(n + 1) / n)
    c = np.hstack([2.0, np.ones(n - 1), 2.0]) * (-1.0) ** np.arange(n + 1)
    d = np.outer(c, 1.0 / c) / (x[:, None] - x[None, :] + np.eye(n + 1))
    d -= np.diag(d.sum(axis=1))
    xi = x[1:-1]
    yv = scale * xi / np.sqrt(1.0 - xi**2)
    g = (1.0 - xi**2) ** 1.5 / scale  # dx/dy
    gp = -3.0 * xi * np.sqrt(1.0 - xi**2) / scale  # dg/dx
    d1 = d[1:-1, 1:-1]
    d2 = (d @ d)[1:-1, 1:-1]
    c2, c1, c0, wt = (np.broadcast_to(np.asarray(f(yv), dtype=float), yv.shape) for f in (*fs, weight))
    mat = c2[:, None] * ((g**2)[:, None] * d2 + (g * gp)[:, None] * d1) + c1[:, None] * (g[:, None] * d1) + np.diag(c0)
    return np.asarray(linalg.eigvals(mat / wt[:, None]))


def chebyshev_cross_check(item: tuple[str, str, int, float]) -> dict[str, Any]:
    """Largest real part and the eigenvalue nearest a stated complex target, from the collocation spectrum."""
    omega_s, closure, n, scale = item
    fs, weight, _ = _background_lambdas(Fraction(omega_s), closure)
    vals = _spectrum_chebyshev(fs, weight, n, scale)
    return {"omega": omega_s, "closure": closure, "n": n, "scale": scale, "spectrum": vals}


SHOOT_Y0: tuple[float, float] = (1e-5, 1e-6)
SHOOT_L_OUT: tuple[float, float] = (200.0, 800.0)
# A fast-decaying real mode loses digits to the inward growth past a few hundred decay lengths, so it shoots shorter.
SHOOT_L_OUT_FAST: tuple[float, float] = (30.0, 60.0)
SHOOT_STEP = 0.02
SHOOT_MATCH = 10.0
# The fast-decaying isotropic mode peaks at l = 3.5; a match past its peak lets the growing inward solution swamp the
# outward one (normalized W residual 1.6e-4 at l = 10 against 4.5e-7 at l = 3, the root unchanged to 1e-9).
SHOOT_MATCH_FAST = 3.0
SHOOT_BCS: tuple[str, str] = ("robin", "dirichlet")
SHOOT_TARGETS: tuple[tuple[str, complex], ...] = (
    ("isotropic", complex(0.8684, 0.0)),
    ("stiff:3.2", complex(0.0204, 0.0)),
    ("stiff:10", complex(-1.6577, 0.1767)),
)
CONSTRAINT_Y: tuple[float, ...] = (0.1, 0.5, 1.0, 2.0, 4.0, 8.0)


def _m0(y: Any) -> Any:
    r = 1 + y * y
    return np.log(2 * r / np.sqrt(r + 1 / 3))


def _m0_y(y: Any) -> Any:
    r = 1 + y * y
    return 2 * y / r - y / (r + 1 / 3)


class _Shooting:
    """Even radial modes at omega = 3 by two-sided shooting in proper radial distance l, dl = e^{mu} dy.

    The reduced equation c2 X'' + c1 X' + c0 X = s^2 w X has a regular singular point at the throat: c1 ~ -4/y, with
    indicial exponents 0 and 3. The even solution starts from its series X = 1 + a2 y^2, a2 = (c0(0) - s^2 w(0))/4, at
    y0; the truncated y^4 term seeds the odd y^3 solution with amplitude of order y0, so the root moves linearly in
    y0, and two values of y0 bound that error. The inward solution starts at l_out from the decaying root of the
    local characteristic equation (robin) or from X = 0 (dirichlet); the two meet at l = SHOOT_MATCH, and
    W(s^2) = X_o X_i' - X_o' X_i vanishes at an eigenvalue. Fixed-step fourth-order Runge-Kutta, vectorized over s^2.
    """

    def __init__(
        self,
        closure: str,
        l_out: float,
        y0: float,
        step: float = SHOOT_STEP,
        match: float = SHOOT_MATCH,
        throat_nodes: int = 800,
    ) -> None:
        (f2, f1, f0), w, _ = _background_lambdas(Fraction(3), closure)
        self.coeffs = (f2, f1, f0, w)
        self.c0z, self.wz, self.y0 = float(f0(1e-7)), float(w(1e-7)), y0
        l0 = float(integrate.solve_ivp(lambda t, u: [np.exp(_m0(t))], (0, y0), [0.0], rtol=1e-13, atol=1e-16).y[0, -1])
        nodes = np.concatenate([np.geomspace(l0, 1.0, throat_nodes), np.arange(1.0, l_out + 0.5 * step, step)[1:]])
        nodes[-1] = l_out
        self.yl = integrate.solve_ivp(
            lambda t, u: [np.exp(-_m0(u[0]))], (l0, l_out), [y0], rtol=1e-13, atol=1e-15, dense_output=True
        )
        self.nodes = nodes
        self.at_nodes = self._table(nodes)
        self.at_mids = self._table(0.5 * (nodes[1:] + nodes[:-1]))
        self.i_match = int(np.argmin(np.abs(nodes - match)))

    def _table(self, ls: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        f2, f1, f0, w = self.coeffs
        y = self.yl.sol(ls)[0]
        c2, c1, c0, wt = (np.broadcast_to(np.asarray(f(y), dtype=float), y.shape) for f in (f2, f1, f0, w))
        e = np.exp(_m0(y))
        return wt / (c2 * e * e), c0 / (c2 * e * e), (c1 / c2 + _m0_y(y)) / e

    def _run(self, s2: np.ndarray, i_from: int, i_to: int, x: Any, v: Any, keep: bool = False) -> Any:
        (al, be, ga), (am, bm, gm) = self.at_nodes, self.at_mids
        path = [(i_from, x, v)] if keep else []
        step = 1 if i_to > i_from else -1
        for i in range(i_from, i_to, step):
            j, k = i + step, min(i, i + step)
            h = self.nodes[j] - self.nodes[i]
            a1, a2, a3 = s2 * al[i] - be[i], s2 * am[k] - bm[k], s2 * al[j] - be[j]
            k1x, k1v = v, a1 * x - ga[i] * v
            k2x = v + 0.5 * h * k1v
            k2v = a2 * (x + 0.5 * h * k1x) - gm[k] * k2x
            k3x = v + 0.5 * h * k2v
            k3v = a2 * (x + 0.5 * h * k2x) - gm[k] * k3x
            k4x = v + h * k3v
            k4v = a3 * (x + h * k3x) - ga[j] * k4x
            x = x + h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
            v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            if keep:
                path.append((j, x, v))
        return path if keep else (x, v)

    def _starts(self, s2: np.ndarray, bc: str) -> tuple[Any, Any, Any, Any]:
        a2 = (self.c0z - s2 * self.wz) / 4.0
        x0, v0 = 1 + a2 * self.y0**2, 2 * a2 * self.y0 * np.exp(-_m0(self.y0))
        last = len(self.nodes) - 1
        if bc == "dirichlet":
            return x0, v0, np.zeros_like(s2), np.ones_like(s2)
        al, be, ga = (t[last] for t in self.at_nodes)
        disc = np.sqrt(ga * ga + 4 * (s2 * al - be) + 0j)
        r1, r2 = (-ga - disc) / 2, (-ga + disc) / 2
        return x0, v0, np.ones_like(s2), np.where(r1.real < r2.real, r1, r2)

    def matching(self, s2: Any, bc: str) -> tuple[np.ndarray, np.ndarray]:
        s2 = np.atleast_1d(np.asarray(s2, dtype=complex))
        x0, v0, xe, ve = self._starts(s2, bc)
        xo, vo = self._run(s2, 0, self.i_match, x0, v0)
        xi, vi = self._run(s2, len(self.nodes) - 1, self.i_match, xe, ve)
        w = xo * vi - vo * xi
        return w, w / (np.abs(xo) * np.abs(vi) + np.abs(vo) * np.abs(xi))

    def root(self, guess: complex, bc: str) -> tuple[complex, float]:
        s, d = complex(guess), 1e-7
        for _ in range(50):
            w, _ = self.matching([s, s + d], bc)
            step = w[0] * d / (w[1] - w[0])
            s -= step
            if abs(step) < 1e-13 * max(1.0, abs(s)):
                break
        return s, float(np.abs(self.matching(s, bc)[1][0]))

    def mode(self, s2: complex, bc: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict[str, float]]:
        """The eigenfunction X(y) and dX/dy on the nodes, outward branch to the match, scaled inward branch beyond.

        The jumps compare the assembled function with the outward branch at the match: the value and the l-derivative
        of the scaled inward branch, each relative to the outward one. Both vanish at an eigenvalue and the derivative
        jump grows off it, so they test the assembly, which the angular equation cannot see.
        """
        s = np.array([s2])
        x0, v0, xe, ve = self._starts(s, bc)
        out = self._run(s, 0, self.i_match, x0, v0, keep=True)
        inn = self._run(s, len(self.nodes) - 1, self.i_match, xe, ve, keep=True)
        scale = out[-1][1][0] / inn[-1][1][0]
        pts = {i: (x[0], v[0]) for i, x, v in out}
        pts.update({i: (x[0] * scale, v[0] * scale) for i, x, v in inn if i > self.i_match})
        (_, xo, vo), (_, xi, vi) = out[-1], inn[-1]
        jumps = {
            "value": float(abs(xo[0] - scale * xi[0]) / abs(xo[0])),
            "derivative": float(abs(vo[0] - scale * vi[0]) / max(abs(vo[0]), abs(xo[0]))),
        }
        idx = np.array(sorted(pts))
        y = self.yl.sol(self.nodes[idx])[0]
        x = np.array([pts[i][0] for i in idx])
        xl = np.array([pts[i][1] for i in idx])
        return y, x, xl * np.exp(_m0(y)), jumps


def shooting_root(item: tuple[str, complex, str, float, float]) -> dict[str, Any]:
    """One eigenvalue by Newton iteration on W(s^2) from a guess, for one outer condition, l_out and y0."""
    closure, guess, bc, l_out, y0 = item
    prob = _Shooting(closure, l_out, y0, match=SHOOT_MATCH_FAST if closure == "isotropic" else SHOOT_MATCH)
    s2, res = prob.root(guess, bc)
    return {
        "closure": closure,
        "bc": bc,
        "l_out": l_out,
        "y0": y0,
        "s2": [s2.real, s2.imag],
        "re_s": float(np.sqrt(s2).real),
        "normalized_residual": res,
    }


def shooting_winding(item: tuple[str, complex, float, int, float]) -> dict[str, Any]:
    """Winding number of W(s^2) around a circle in the upper half plane at one sampling: the eigenvalue count inside.

    The circle stays off the negative real axis, the branch cut of the outer root, so W is analytic inside.
    shooting_replay runs each circle at the stated sampling and at twice it, as separate pool items; agreement, a
    largest phase step well below pi and a normalized W bounded away from zero make the count independent of the
    sampling.
    """
    closure, center, radius, points, l_out = item
    prob = _Shooting(closure, l_out, SHOOT_Y0[1])
    w, wn = prob.matching(center + radius * np.exp(1j * np.linspace(0, 2 * np.pi, points + 1)), "robin")
    phase = np.unwrap(np.angle(w))
    return {
        "closure": closure,
        "center": [center.real, center.imag],
        "radius": radius,
        "points": points,
        "winding": int(round(float((phase[-1] - phase[0]) / (2 * np.pi)))),
        "max_phase_step": float(np.max(np.abs(np.diff(phase)))),
        "min_normalized_w": float(np.min(np.abs(wn))),
    }


def _winding_pair(single: dict[str, Any], double: dict[str, Any]) -> dict[str, Any]:
    """One circle's count at two samplings; the count stands only when both agree."""
    counts = [single["winding"], double["winding"]]
    return {
        "closure": single["closure"],
        "center": single["center"],
        "radius": single["radius"],
        "points": [single["points"], double["points"]],
        "winding": counts[0] if counts[0] == counts[1] else None,
        "winding_by_sampling": counts,
        "max_phase_step": [single["max_phase_step"], double["max_phase_step"]],
        "min_normalized_w": min(single["min_normalized_w"], double["min_normalized_w"]),
    }


@functools.lru_cache(maxsize=4)
def _theta_residual_lambda(closure: str) -> Any:
    """G^theta_theta - kappa Dp_t of a mode, linear in X..X'''' with coefficients in y and s^2."""
    red = generic_reduction()
    expr = _background_substitution(Fraction(3), closure)(red["theta_residual"])
    xs = sp.symbols("x0:5")
    for k in range(4, 0, -1):
        expr = expr.subs(sp.Derivative(red["x_function"], (Y_, k)), xs[k])
    expr = expr.subs(red["x_function"], xs[0])
    require(expr.free_symbols <= {Y_, S2, *xs}, f"unreduced terms in the angular equation: {expr.free_symbols}")
    terms = sp.lambdify((Y_, S2, *xs), [sp.diff(expr, v) for v in xs], "numpy")
    return terms


def _derivatives(f: Any, y: float, h: float = 1e-3) -> tuple[float, float, float]:
    """f, f' and f'' by eighth-order central differences of a smooth coefficient function."""
    c1 = np.array([1 / 280, -4 / 105, 1 / 5, -4 / 5, 0, 4 / 5, -1 / 5, 4 / 105, -1 / 280])
    c2 = np.array([-1 / 560, 8 / 315, -1 / 5, 8 / 5, -205 / 72, 8 / 5, -1 / 5, 8 / 315, -1 / 560])
    v = np.array([float(f(y + k * h)) for k in range(-4, 5)])
    return float(v[4]), float(c1 @ v / h), float(c2 @ v / h**2)


def mode_constraints(closure: str, s2: complex, eval_offset: complex = 0j, at_root: bool = True) -> dict[str, Any]:
    """Reconstruct the mode and evaluate the angular Einstein equation, which the reduction leaves unused.

    The residual of the angular equation vanishes for any local solution of the reduced equation (the contracted
    Bianchi identity), at any s^2 and for any (X, X'), so it checks the symbolic reduction, not the eigenvalue and not
    the assembled mode; the match jumps of _Shooting.mode check the assembly. With at_root the mode is built at the
    root of this discretization nearest s2, since the y0 -> 0 limit differs from it by the start bias and a fast
    decaying mode amplifies that offset at the match. X'' to X'''' follow from the reduced equation at s2 +
    eval_offset while the angular equation keeps s2, so a nonzero offset is the mutant. The metric perturbation
    d mu = (X' - nu' X)/r' and kappa D rho stay finite at the throat because the even branch has X'(0) = 0.
    """
    fast = closure == "isotropic"
    prob = _Shooting(
        closure,
        (SHOOT_L_OUT_FAST if fast else SHOOT_L_OUT)[0],
        SHOOT_Y0[1],
        match=SHOOT_MATCH_FAST if fast else SHOOT_MATCH,
    )
    if at_root:
        s2 = prob.root(s2, "robin")[0]
    s_eval = s2 + eval_offset
    y, x, xy, jumps = prob.mode(s2, "robin")
    f2, f1, f0, w = prob.coeffs
    terms = _theta_residual_lambda(closure)
    worst = 0.0
    for yv in CONSTRAINT_Y:
        i = int(np.argmin(np.abs(y - yv)))
        yi, x0, x1 = float(y[i]), x[i], xy[i]
        (c2, c2p, c2pp), (c1, c1p, c1pp), (c0, c0p, c0pp), (wt, wp, wpp) = (
            _derivatives(f, yi) for f in (f2, f1, f0, w)
        )
        g, gp, gpp = s_eval * wt - c0, s_eval * wp - c0p, s_eval * wpp - c0pp
        x2 = (g * x0 - c1 * x1) / c2
        x3 = (gp * x0 + g * x1 - c1p * x1 - c1 * x2 - c2p * x2) / c2
        x4 = (gpp * x0 + 2 * gp * x1 + g * x2 - c1pp * x1 - 2 * c1p * x2 - c1 * x3 - c2pp * x2 - 2 * c2p * x3) / c2
        parts = [complex(a) * b for a, b in zip(terms(yi, s2, 0, 0, 0, 0, 0), (x0, x1, x2, x3, x4), strict=True)]
        worst = max(worst, abs(sum(parts)) / sum(abs(p) for p in parts))
    # The assembled arrays themselves against the reduced equation in l, X_ll + gamma X_l = (s^2 alpha - beta) X, by
    # second-order differences on the uniform l grid from l = 1 to 150 (both branches and the match): the derivative
    # array must be the difference quotient of the value array, and the second difference must close the equation.
    al, be, ga = prob.at_nodes
    xl_arr = xy * np.exp(-_m0(y))
    band = np.flatnonzero((prob.nodes >= 1.0) & (prob.nodes <= 150.0))
    ls = prob.nodes[band]
    xb, vb = x[band], xl_arr[band]
    d1 = np.gradient(xb, ls)[1:-1]
    d2 = np.gradient(vb, ls)[1:-1]
    rhs = ((s2 * al[band] - be[band]) * xb - ga[band] * vb)[1:-1]
    scale_v = np.abs(vb[1:-1]) + np.abs(xb[1:-1]) * np.abs(s2 * al[band] - be[band])[1:-1]
    consistency = float(np.max(np.abs(d1 - vb[1:-1]) / (np.abs(vb[1:-1]) + np.abs(xb[1:-1]))))
    ode_residual = float(np.max(np.abs(d2 - rhs) / (scale_v + np.abs(ga[band][1:-1] * vb[1:-1]))))
    peak = int(np.argmax(np.abs(x)))
    far = int(np.argmin(np.abs(prob.nodes - 150.0)))
    return {
        "closure": closure,
        "s2": [s2.real, s2.imag],
        "angular_equation_max_relative_residual": worst,
        "match_value_jump": jumps["value"],
        "match_derivative_jump": jumps["derivative"],
        "array_derivative_consistency": consistency,
        "array_ode_residual": ode_residual,
        "abs_x_at_l_out_over_peak": float(np.abs(x[-1]) / np.abs(x[peak])),
        "peak_y": float(y[peak]),
        "peak_l": float(prob.nodes[min(peak, len(prob.nodes) - 1)]),
        # Only inside the integration domain; the isotropic control ends at l = 30.
        "abs_x_at_l150_over_peak": (float(np.abs(x[far]) / np.abs(x[peak])) if prob.nodes[-1] >= 150.0 else None),
    }


SHOOT_WINDINGS: tuple[tuple[str, complex, float, int, float], ...] = (
    ("stiff:10", complex(-2.0, 1.2), 1.15, 3000, 300.0),
    ("stiff:10", complex(0.3, 0.6), 0.55, 2000, 300.0),
    ("isotropic", complex(-2.0, 1.2), 1.15, 3000, 30.0),
)


SHOOT_REFINE_ISO = ("isotropic half step", SHOOT_STEP / 2, SHOOT_MATCH_FAST, 800, 1e-6)
SHOOT_REFINE: tuple[tuple[str, float, float, int, float], ...] = (
    ("base", SHOOT_STEP, SHOOT_MATCH, 800, 1e-6),
    ("half step", SHOOT_STEP / 2, SHOOT_MATCH, 800, 1e-6),
    ("match 8", SHOOT_STEP, 8.0, 800, 1e-6),
    ("match 12", SHOOT_STEP, 12.0, 800, 1e-6),
    ("throat nodes 1600", SHOOT_STEP, SHOOT_MATCH, 1600, 1e-6),
    ("y0 1e-3", SHOOT_STEP, SHOOT_MATCH, 800, 1e-3),
    ("y0 1e-4", SHOOT_STEP, SHOOT_MATCH, 800, 1e-4),
)


def shooting_refinement(item: tuple[str, float, float, int, float]) -> dict[str, Any]:
    """The stiffness 10 root (robin, l_out = 200) under one change of step, match point, throat mesh or start.

    A label starting with "isotropic" refines the isotropic control instead, at its own outer radius.
    """
    label, step, match, throat_nodes, y0 = item
    iso = label.startswith("isotropic")
    closure, l_out, guess = (
        ("isotropic", SHOOT_L_OUT_FAST[0], 0.8684 + 0j) if iso else ("stiff:10", SHOOT_L_OUT[0], -1.6577 + 0.1767j)
    )
    prob = _Shooting(closure, l_out, y0, step=step, match=match, throat_nodes=throat_nodes)
    s2, res = prob.root(guess, "robin")
    return {"label": label, "s2": [s2.real, s2.imag], "normalized_residual": res}


def shooting_replay(fd_probe: list[dict[str, Any]], search: list[dict[str, Any]]) -> dict[str, Any]:
    """Two-sided shooting of three targets over both outer conditions, two outer radii and two throat starts."""
    items = [
        (closure, guess, bc, l_out, y0)
        for closure, guess in SHOOT_TARGETS
        for bc in SHOOT_BCS
        for l_out in (SHOOT_L_OUT_FAST if closure == "isotropic" else SHOOT_L_OUT)
        for y0 in SHOOT_Y0
    ]
    roots = ordered_map(shooting_root, items, min_items=1)
    sampled = ordered_map(
        shooting_winding,
        [(c, z, r, n * k, lo) for c, z, r, n, lo in SHOOT_WINDINGS for k in (1, 2)],
        min_items=1,
    )
    windings = [_winding_pair(sampled[2 * i], sampled[2 * i + 1]) for i in range(len(SHOOT_WINDINGS))]
    refine_rows = ordered_map(shooting_refinement, [*SHOOT_REFINE, SHOOT_REFINE_ISO], min_items=1)
    refine = {r["label"]: complex(*r["s2"]) for r in refine_rows}
    iso_base = next(
        complex(*r["s2"])
        for r in roots
        if (r["closure"], r["bc"], r["l_out"], r["y0"]) == ("isotropic", "robin", SHOOT_L_OUT_FAST[0], 1e-6)
    )
    base = refine["base"]
    numerics = ("half step", "match 8", "match 12", "throat nodes 1600")
    # Linear start bias: (s(1e-3) - s(1e-6)) / (s(1e-4) - s(1e-6)) = 999/99 when the shift is a y0 + O(y0^2).
    y0_ratio = (refine["y0 1e-3"] - base) / (refine["y0 1e-4"] - base)

    def extrapolated(closure: str) -> complex:
        # The root moves linearly in y0 (see _Shooting), so two starts give the y0 -> 0 value.
        last = [complex(*r["s2"]) for r in roots if r["closure"] == closure and r["bc"] == "robin"][-2:]
        ratio = SHOOT_Y0[0] / SHOOT_Y0[1]
        return last[1] + (last[1] - last[0]) / (ratio - 1)

    pair = [complex(*r["s2"]) for r in roots if r["closure"] == "stiff:10"]
    limits = {c: extrapolated(c) for c, _ in SHOOT_TARGETS}
    s10, s_iso = limits["stiff:10"], limits["isotropic"]
    checks = ordered_map(
        _constraint_item,
        [
            ("stiff:10", s10, 0j, True),
            ("stiff:10", s10, 0.01 + 0j, True),
            ("isotropic", s_iso, 0j, True),
            ("stiff:10", s10 + 0.01, 0j, False),
        ],
        min_items=1,
    )
    fd = next(r for r in fd_probe if r["closure"] == "stiff:10")
    iso = next(r for r in search if (r["omega"], r["closure"]) == ("3", "isotropic"))
    near = ordered_map(chebyshev_cross_check, [("3", "stiff:10", n, 16.0) for n in (401, 801, 1201)], min_items=1)
    return {
        "method": "two-sided shooting in proper radial distance l (RK4, step 0.02), matched at l = 10; Newton on "
        "W(s^2); even series start at y0; outer robin (decaying local root) or dirichlet at l_out; refinement by "
        "half step, match at 8 and 12 and a doubled throat mesh",
        "roots": roots,
        "windings": windings,
        "constraints": {
            "mode": checks[0],
            "mutant_s2_plus_0.01": checks[1],
            "isotropic": checks[2],
            "off_eigenvalue_s2_plus_0.01": checks[3],
        },
        "refinement": {k: [v.real, v.imag] for k, v in refine.items()},
        "refinement_residuals": {r["label"]: r["normalized_residual"] for r in refine_rows},
        "isotropic_half_step_shift": float(abs(refine["isotropic half step"] - iso_base)),
        "refinement_max_shift": float(max(abs(refine[k] - base) for k in numerics)),
        "y0_bias_ratio": [y0_ratio.real, y0_ratio.imag],
        "y0_bias_coefficient": [
            ((refine["y0 1e-3"] - base) / (1e-3 - 1e-6)).real,
            ((refine["y0 1e-3"] - base) / (1e-3 - 1e-6)).imag,
        ],
        "stiff10_spread": float(max(abs(p - q) for p in pair for q in pair)),
        "stiff10_fd_candidate_distance": float(abs(s10 - complex(*fd["complex_candidate_s2"]))),
        "stiff10_growth_time_over_r0": float(1.0 / np.sqrt(s10).real),
        "y0_limit_s2": {c: [v.real, v.imag] for c, v in limits.items()},
        "stiff10_re_s": float(np.sqrt(s10).real),
        "isotropic_minus_fd": float(s_iso.real - iso["growing_s2"]),
        "stiff32_minus_fd": float(
            limits["stiff:3.2"].real - next(r for r in fd_probe if r["closure"] == "stiff:3.2")["growing_s2"]
        ),
        "chebyshev_near_pair_scale16": [
            {"n": r["n"], "nearest_distance": float(np.min(np.abs(r["spectrum"] - s10)))} for r in near
        ],
        "reading": "the stiffness 10 pair is an eigenvalue of the reduced even-mode equation under the tested outer "
        "conditions, radii, starts and refinements: an oscillatory growing mode of the declared response law, not a "
        "statement about Casimir-like matter at large",
    }


def _constraint_item(item: tuple[str, complex, complex, bool]) -> dict[str, Any]:
    closure, s2, offset, at_root = item
    return mode_constraints(closure, s2, offset, at_root)


def _converged(a: np.ndarray, b: np.ndarray, tol: float = 2e-3) -> list[complex]:
    return [complex(e) for e in a if np.min(np.abs(b - e)) / max(1.0, abs(e)) < tol]


def _growing(vals: list[complex]) -> list[complex]:
    return sorted((v for v in vals if v.real > GROWTH_FLOOR), key=lambda v: -v.real)


def _complex_pairs(vals: list[complex], tol: float = 2e-3) -> list[complex]:
    """Converged s^2 off the real axis by more than twice the match tolerance, upper half plane, fastest first.

    A non-real s^2 has a square root with Re(s) > 0, so such an eigenvalue of the reduced equation would be an
    oscillatory growing mode; an imaginary part inside the tolerance cannot be told from a real eigenvalue of the
    coarser grid. A match on this finite-difference grid is a candidate: the collocation spectrum of
    _spectrum_chebyshev decides whether a second discretization carries it.
    """
    keep = [v for v in vals if v.real <= GROWTH_FLOOR and v.imag > 2.0 * tol * max(1.0, abs(v))]
    return sorted(keep, key=lambda v: -float(np.sqrt(v).real))


def _overstable(vals: list[complex]) -> int:
    """Converged pairs with Re(s^2) <= 0 and Im(s^2) != 0: oscillatory growth the real-mode verdict does not cover."""
    return sum(1 for v in vals if v.real <= GROWTH_FLOOR and abs(v.imag) > 1e-6)


def ggs_control_exact() -> dict[str, Any]:
    """GGS eqs. (24), (28), (31)-(32) at gamma_1 = 0, b = 1: V, Psi_0 and W = -V + 2 (Psi_0'/Psi_0)^2 exactly."""
    x = sp.symbols("x", positive=True)
    phi1_sq_kappa = -2  # eq. (14): -kappa Phi_1^2 = 2 (1 + gamma_1^2)
    cx = x / (1 + x**2)
    v = 1 / (1 + x**2) - cx**2 - phi1_sq_kappa * (1 / (1 + x**2)) / (x**2)
    require(sp.simplify(v - (3 * x**2 + 2) / (x**2 * (1 + x**2) ** 2)) == 0, f"V moved: {v}")
    psi0 = sp.sqrt(1 + x**2) / x
    require(sp.simplify(-sp.diff(psi0, x, 2) + v * psi0) == 0, "Psi_0 is not a static solution")
    w = sp.simplify(-v + 2 * (sp.diff(psi0, x) / psi0) ** 2)
    require(sp.simplify(w + 3 / (1 + x**2) ** 2) == 0, f"W moved: {w}")
    return {"V": str(sp.factor(v)), "Psi0": str(psi0), "W": str(sp.factor(w))}


def _control_item(item: tuple[int, float]) -> float:
    n, scale = item
    fs = [lambda v: np.ones_like(v), lambda v: np.zeros_like(v), lambda v: 3.0 / (1.0 + v**2) ** 2]
    vals = _spectrum(fs, lambda v: np.ones_like(v), n, scale)
    return float(np.max(vals.real))


BRONNIKOV_CASES: tuple[tuple[str, int], ...] = (("1/2", 2), ("9/10", 4), ("1/4", 14))
BRONNIKOV_MUTANT_WELL = 16.0
CLOSURE_PROBES: tuple[tuple[str, str], ...] = (
    ("3", "stiff:4"),
    ("3", "beta:100"),
    ("3", "stiff:3.2"),
    ("3", "stiff:3.3"),
    ("3", "beta:1000"),
    ("3", "beta:-100"),
    ("3", "stiff:10"),
)


def _bronnikov_eq9(a: float, n: int, mutant_well: float = 0.0) -> tuple[list[Any], Any]:
    """Bronnikov et al. (2013) eq. (9) as h eta'' + (h' - 2h/(r^2 x)) eta' - U eta = s^2 eta, s^2 = -omega^2.

    The mutant well mutant_well x^2/r^6 vanishes at the throat, where h(0) = 0 degenerates the operator; a well there
    opens only an edge band that converges as 1/N, so the mutant tests a discrete interior mode instead.
    """

    def h(x: np.ndarray) -> np.ndarray:
        return np.asarray(a * x**n / (1.0 + x**2) ** (n / 2))

    def hp(x: np.ndarray) -> np.ndarray:
        r2 = 1.0 + x**2
        return np.asarray(a * n * x ** (n - 1) / r2 ** (n / 2) - a * n * x ** (n + 1) / r2 ** (n / 2 + 1))

    def c1(x: np.ndarray) -> np.ndarray:
        return np.asarray(hp(x) - 2.0 * h(x) / ((1.0 + x**2) * x))

    def c0(x: np.ndarray) -> np.ndarray:
        r2 = 1.0 + x**2
        u = (12.0 * h(x) * x**2 + 3.0 * h(x) - 3.0 * hp(x) * x * r2 + 1.0) / r2**2
        return np.asarray(-(u - mutant_well * x**2 / r2**3))

    return [h, c1, c0], (lambda x: np.ones_like(x))


def _bronnikov_item(item: tuple[str, int, float], grid: tuple[int, int] = GRID_N) -> dict[str, Any]:
    a_s, n, well = item
    fs, wt = _bronnikov_eq9(float(Fraction(a_s)), n, well)
    out: dict[str, Any] = {"a": a_s, "n": n, "mutant_well": well}
    for parity, name in ((1, "even"), (-1, "odd")):
        lo = _spectrum(fs, wt, grid[0], GRID_SCALES[0], parity)
        hi = _spectrum(fs, wt, grid[1], GRID_SCALES[0], parity)
        out[name] = [[g.real, g.imag] for g in _growing(_converged(hi, lo))[:3]]
        wide = [_spectrum(fs, wt, n_grid, GRID_SCALES[1], parity) for n_grid in grid]
        out[name + "_max_re_s2"] = float(max(np.max(v.real) for v in (lo, hi, *wide)))
        out[name + "_overstable_candidates"] = _overstable(_converged(hi, lo))
    out["growing"] = bool(out["even"] or out["odd"])
    top = max(out["even_max_re_s2"], out["odd_max_re_s2"])
    out["unresolved"] = bool(not out["growing"] and top > GROWTH_FLOOR)
    return out


def _search_row(
    item: tuple[str, str], grid: tuple[int, int] = GRID_N
) -> tuple[dict[str, Any], dict[str, tuple[np.ndarray, np.ndarray]]]:
    """One search row, and the spectra it read: the coarse and the fine grid at each map scale."""
    omega_s, closure = item
    omega = Fraction(omega_s)
    fs, weight, speed = _background_lambdas(omega, closure)
    out: dict[str, Any] = {"omega": omega_s, "closure": closure}
    grids: dict[str, dict[str, Any]] = {}
    spectra: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for scale in GRID_SCALES:
        lo = _spectrum(fs, weight, grid[0], scale)
        hi = _spectrum(fs, weight, grid[1], scale)
        spectra[str(scale)] = (lo, hi)
        conv = _converged(hi, lo)
        grids[str(scale)] = {
            "max_re_s2_n_lo": float(np.max(lo.real)),
            "max_re_s2_n_hi": float(np.max(hi.real)),
            "converged_growing_s2": [[g.real, g.imag] for g in _growing(conv)[:4]],
            "overstable_candidates": _overstable(conv),
            "overstable_s2": [[v.real, v.imag] for v in _complex_pairs(conv)[:4]],
        }
    lo_top = grids[str(GRID_SCALES[0])]["max_re_s2_n_lo"]
    top_ratio = grids[str(GRID_SCALES[0])]["max_re_s2_n_hi"] / lo_top if lo_top > GROWTH_FLOOR else None
    ys = np.array([0.05, 0.5, 1.0, 3.0, 10.0])
    out["radial_signal_speed_sq_samples"] = [float(v) for v in np.broadcast_to(speed(ys), ys.shape)]
    out["grids"] = grids
    out["max_re_s2_resolution_ratio"] = top_ratio
    out["ill_posed"] = bool(top_ratio is not None and top_ratio > 2.5)
    out["max_re_s2"] = max(max(g["max_re_s2_n_lo"], g["max_re_s2_n_hi"]) for g in grids.values())
    a = grids[str(GRID_SCALES[0])]["converged_growing_s2"]
    b = grids[str(GRID_SCALES[1])]["converged_growing_s2"]
    if out["ill_posed"]:
        out["verdict"] = "ill-posed: growth rate unbounded with resolution (negative radial signal speed squared)"
    elif a and b and abs(a[0][0] - b[0][0]) / a[0][0] < 2e-3 and max(abs(a[0][1]), abs(b[0][1])) < 2e-3 * a[0][0]:
        out["growing_s2"] = a[0][0]
        out["tau_over_r0"] = 1.0 / float(np.sqrt(a[0][0]))
        out["verdict"] = "growing mode found, converged in resolution and map scale"
    elif not a and not b and out["max_re_s2"] > GROWTH_FLOOR:
        out["verdict"] = "unresolved: positive Re(s^2) with no eigenvalue converged across the two grids"
    elif not a and not b:
        pa = [complex(*v) for v in grids[str(GRID_SCALES[0])]["overstable_s2"]]
        pb = [complex(*v) for v in grids[str(GRID_SCALES[1])]["overstable_s2"]]
        match = next((p for p in pa for q in pb if abs(p - q) / max(1.0, abs(p)) < 2e-3), None)
        if match is not None:
            out["complex_candidate_s2"] = [match.real, match.imag]
            out["complex_candidate_re_s"] = float(np.sqrt(match).real)
            out["verdict"] = "unresolved: complex s^2 candidate matched across grids and map scales"
        elif any(g["overstable_candidates"] for g in grids.values()):
            out["verdict"] = "unresolved: complex candidate without a converged match across map scales"
        else:
            out["verdict"] = "none found in this bounded search"
    else:
        out["verdict"] = "unresolved: grids disagree"
    return out, spectra


def _search_item(item: tuple[str, str], grid: tuple[int, int] = GRID_N) -> dict[str, Any]:
    return _search_row(item, grid)[0]


def _cross_check_summary(probe: list[dict[str, Any]]) -> dict[str, Any]:
    """Collocation spectrum (n = 301, scale 4) against two finite-difference rows: a real mode, a complex candidate."""
    iso, stiff = ordered_map(
        chebyshev_cross_check, [("3", "isotropic", 301, 4.0), ("3", "stiff:10", 301, 4.0)], min_items=1
    )
    cand = complex(*next(r for r in probe if r["closure"] == "stiff:10")["complex_candidate_s2"])
    near = stiff["spectrum"][int(np.argmin(np.abs(stiff["spectrum"] - cand)))]
    return {
        "grid": "Chebyshev collocation, n = 301, y = 4 x / sqrt(1 - x^2)",
        "isotropic_top_s2": float(np.max(iso["spectrum"].real)),
        "stiff10_candidate_s2": [cand.real, cand.imag],
        "stiff10_nearest_s2": [float(near.real), float(near.imag)],
        "stiff10_nearest_distance": float(abs(near - cand)),
    }


def build_result() -> dict[str, Any]:
    red = generic_reduction()
    exact = ggs_control_exact()
    control = ordered_map(_control_item, [(n, s) for s in GRID_SCALES for n in GRID_N], min_items=1)
    bgc = dict(zip(OMEGAS, ordered_map(background_check, [Fraction(o) for o in OMEGAS], min_items=1), strict=True))
    search = ordered_map(
        _search_item,
        [(o, c) for o in OMEGAS for c in CLOSURES] + [("1", f"bronnikov:{a}:{n}") for a, n in BRONNIKOV_CASES],
        min_items=1,
    )
    bronnikov = ordered_map(
        _bronnikov_item,
        [(a, n, 0.0) for a, n in BRONNIKOV_CASES] + [("1/2", 2, BRONNIKOV_MUTANT_WELL)],
        min_items=1,
    )
    probe = ordered_map(_search_item, list(CLOSURE_PROBES), min_items=1)
    tau_ctrl = 1.0 / float(np.sqrt(control[1]))
    return {
        "script": "scripts/cataldo_wormhole_stability.py",
        "declared_model": {
            "gauge": "comoving; fluid at rest in (t, y); r(y) = r0 (1 + y^2); r0 = c = 1 units",
            "radial_response": "Dp_r = omega Drho",
            "tangential_closures": {"slope": "beta_t = (dp_t/dr)/(drho/dr)", "isotropic": "beta_t = omega"},
            "parity": "even across the throat (X'(0) = 0); odd modes excluded by the comoving gauge",
            "time_coefficient": str(-red["d"]),
        },
        "consistency_checks": {
            "linearized_bianchi": "zero identically",
            "conservation_vs_einstein": "residual equals -(1/kappa) d/dt of the G^t_y equation",
            "second_order_reduction": True,
            "background": bgc,
        },
        "control_ellis_bronnikov": {
            "source": "Gonzalez, Guzman, Sarbach, CQG 26, 015010 (2009), eqs. (24), (28), (30)-(32), Table I",
            "exact": exact,
            "s2_by_grid": control,
            "tau_over_r_throat": tau_ctrl,
            "published_tau_over_r_throat": GGS_TABLE_I_TAU_OVER_R_GAMMA0,
        },
        "control_bronnikov_2013": {
            "source": "Bronnikov, Lipatova, Novikov, Shatskiy, Grav. Cosmol. 19, 269 (2013), arXiv:1312.6929v1, "
            "eqs. (8)-(9), (12): no growing spherical mode for h = a x^n / r^n, 0 < a < 1, n even in 2..14",
            "cases": bronnikov,
            "mutant": "U lowered by 16 x^2/(1 + x^2)^3, zero at the throat, must open a converged interior mode",
        },
        "search": search,
        "closure_probe": {
            "question": "does a response that keeps the background remove the omega = 3 mode",
            "rows": probe,
        },
        "chebyshev_cross_check": _cross_check_summary(probe),
        "shooting": shooting_replay(probe, search),
        "claim_bound": "a bounded search over even modes on two grids and two map scales, plus a shooting replay of "
        "three targets; no growing mode is no proof, and a growing mode belongs to its declared response law alone",
    }


def validate(result: dict[str, Any]) -> None:
    ctrl = result["control_ellis_bronnikov"]
    require(abs(ctrl["tau_over_r_throat"] - GGS_TABLE_I_TAU_OVER_R_GAMMA0) < 1e-3, f"control failed: {ctrl}")
    spread = max(ctrl["s2_by_grid"]) - min(ctrl["s2_by_grid"])
    require(spread < 1e-4, f"control not converged: {ctrl['s2_by_grid']}")
    rows = {(r["omega"], r["closure"]): r for r in result["search"]}
    scalar = rows[("1", "slope")]
    require("growing_s2" in scalar, f"omega=1 slope run lost its mode: {scalar}")
    require(abs(scalar["tau_over_r0"] - ctrl["tau_over_r_throat"]) < 1e-3, f"ghost-scalar equivalence failed: {scalar}")
    iso = rows[("1", "isotropic")]
    require(abs(iso.get("growing_s2", 0.0) - scalar["growing_s2"]) > 0.1, "isotropic closure must differ from scalar")
    for a_s, n_s in BRONNIKOV_CASES:
        row = rows[("1", f"bronnikov:{a_s}:{n_s}")]
        require(row["verdict"].startswith("none found"), f"comoving Bronnikov reading disagrees: {row}")
    bron = result["control_bronnikov_2013"]["cases"]
    stable = [c for c in bron if c["mutant_well"] == 0.0]
    require(all(not c["growing"] and not c["unresolved"] for c in stable), f"Bronnikov stable verdict lost: {bron}")
    require(any(c["growing"] for c in bron if c["mutant_well"] > 0.0), f"Bronnikov mutant found no mode: {bron}")
    require(
        not any(c["even_overstable_candidates"] or c["odd_overstable_candidates"] for c in bron),
        f"overstable pair in the Bronnikov control: {bron}",
    )
    probe = {r["closure"]: r for r in result["closure_probe"]["rows"]}
    stiff4 = probe["stiff:4"]
    require(
        "growing_s2" not in stiff4 and stiff4["max_re_s2"] <= GROWTH_FLOOR, f"radial stiffness kept the mode: {probe}"
    )
    require(stiff4["verdict"].startswith("unresolved: complex candidate"), f"stiffness 4 candidate unreported: {probe}")
    stiff10 = probe["stiff:10"]
    require(stiff10["verdict"].startswith("unresolved: complex s^2 candidate"), f"stiffness 10 pair lost: {probe}")
    require(abs(stiff10["complex_candidate_re_s"] - 0.0685) < 1e-3, f"stiffness 10 candidate moved: {probe}")
    cross = result["chebyshev_cross_check"]
    require(abs(cross["isotropic_top_s2"] - rows[("3", "isotropic")]["growing_s2"]) < 1e-4, f"collocation: {cross}")
    shoot = result["shooting"]
    require(shoot["stiff10_spread"] < 1e-5, f"stiffness 10 root moved with l_out, outer condition or y0: {shoot}")
    require(shoot["stiff10_fd_candidate_distance"] < 1e-4, f"shooting and finite differences disagree: {shoot}")
    require(abs(shoot["stiff10_re_s"] - 0.068512) < 1e-5, f"stiffness 10 growth rate moved: {shoot}")
    require(abs(shoot["isotropic_minus_fd"]) < 1e-5, f"shooting lost the isotropic control: {shoot}")
    require(abs(shoot["stiff32_minus_fd"]) < 1e-3, f"shooting lost the near-threshold control: {shoot}")
    require(all(r["normalized_residual"] < 1e-3 for r in shoot["roots"]), f"unconverged shooting root: {shoot}")
    wind = [w["winding"] for w in shoot["windings"]]
    require(wind == [1, 0, 0], f"eigenvalue count in the upper half plane moved: {shoot['windings']}")
    require(
        all(max(w["max_phase_step"]) < 1.0 and w["min_normalized_w"] > 0.05 for w in shoot["windings"]),
        f"winding count not resolved by its sampling: {shoot['windings']}",
    )
    require(shoot["refinement_max_shift"] < 1e-6, f"stiffness 10 root moved under refinement: {shoot['refinement']}")
    require(shoot["isotropic_half_step_shift"] < 1e-6, f"isotropic control moved under step halving: {shoot}")
    ratio = complex(*shoot["y0_bias_ratio"])
    require(abs(ratio - 999 / 99) < 0.2, f"throat start bias is not linear in y0: {ratio}")
    cons = shoot["constraints"]
    require(cons["mode"]["angular_equation_max_relative_residual"] < 1e-8, f"angular equation fails: {cons}")
    require(cons["isotropic"]["angular_equation_max_relative_residual"] < 1e-8, f"angular equation fails: {cons}")
    for name, jump in (("mode", 1e-6), ("isotropic", 1e-6)):
        require(
            cons[name]["match_value_jump"] < 1e-9 and cons[name]["match_derivative_jump"] < jump,
            f"assembled mode jumps at the match: {cons[name]}",
        )
        require(
            cons[name]["array_derivative_consistency"] < 1e-3 and cons[name]["array_ode_residual"] < 1e-3,
            f"assembled mode arrays violate the reduced equation: {cons[name]}",
        )
    require(cons["mode"]["abs_x_at_l_out_over_peak"] < 0.1, f"stiffness 10 mode not decayed at l_out: {cons}")
    require(
        cons["off_eigenvalue_s2_plus_0.01"]["array_ode_residual"] > 1e-2,
        f"array residual does not separate an eigenvalue from a nearby s^2: {cons}",
    )
    require(
        cons["off_eigenvalue_s2_plus_0.01"]["match_derivative_jump"] > 1e-2,
        f"match jump does not separate an eigenvalue from a nearby s^2: {cons}",
    )
    require(
        cons["mutant_s2_plus_0.01"]["angular_equation_max_relative_residual"] > 1e-4,
        f"constraint mutant passed: {cons}",
    )
    require(cross["stiff10_nearest_distance"] > 0.1, f"collocation now carries the stiffness 10 candidate: {cross}")
    require(probe["beta:100"].get("growing_s2", 0.0) > 9 / 16, f"tangential response removed the mode: {probe}")
    require(0.0 < probe["stiff:3.2"].get("growing_s2", 0.0) < 0.05, f"mode lost below the stiffness threshold: {probe}")
    require(probe["stiff:3.3"]["verdict"].startswith("none found"), f"mode kept above the stiffness threshold: {probe}")
    large = probe["beta:1000"].get("growing_s2", 0.0)
    require(9 / 16 < large < probe["beta:100"]["growing_s2"], f"large tangential response left its bracket: {probe}")
    require(probe["beta:-100"]["verdict"].startswith("unresolved"), f"unconverged growth read as a verdict: {probe}")
    for key in (("3", "slope"), ("3", "isotropic")):
        require("growing_s2" in rows[key], f"omega = 3 lost its growing mode: {rows[key]}")
    for row in result["search"]:
        if not row["ill_posed"]:
            seen = [g["overstable_candidates"] for g in row["grids"].values()]
            require(not any(seen), f"overstable pair outside the real-mode verdict: {row}")
    for key in (("-3/2", "slope"), ("-3/2", "isotropic")):
        require(rows[key]["ill_posed"], f"phantom branch expected ill-posed: {rows[key]}")


def run_self_test() -> None:
    result = build_result()
    validate(result)
    # Mutant: dropping the factor 3 in W (W = -1/(1+x^2)^2) must move the control growth time off 0.846.
    fs = [lambda v: np.ones_like(v), lambda v: np.zeros_like(v), lambda v: 1.0 / (1.0 + v**2) ** 2]
    top = float(np.max(_spectrum(fs, lambda v: np.ones_like(v), GRID_N[0], GRID_SCALES[0]).real))
    require(abs(1.0 / np.sqrt(top) - GGS_TABLE_I_TAU_OVER_R_GAMMA0) > 0.1, f"weakened-W mutant passed: {top}")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    group.add_argument("--self-test", action="store_true", help="run the control and the mutant")
    group.add_argument("--row", metavar="OMEGA:CLOSURE", help="print one search row, for example 3:beta:-100")
    parser.add_argument("--grid", default=None, metavar="N_LO,N_HI", help="grid pair of --row (default 600,1200)")
    args = parser.parse_args()
    if args.row is not None:
        omega_s, closure = args.row.split(":", 1)
        n_lo, n_hi = (int(v) for v in (args.grid or f"{GRID_N[0]},{GRID_N[1]}").split(","))
        print(json.dumps(_search_item((omega_s, closure), (n_lo, n_hi)), indent=1, sort_keys=True))
        return 0
    if args.self_test:
        run_self_test()
        print("cataldo_wormhole_stability self-test: PASS")
        return 0
    result = build_result()
    validate(result)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check is not None:
        require(args.check.read_text(encoding="utf-8") == text, f"byte mismatch against {args.check}")
        print(f"cataldo_wormhole_stability check: PASS ({args.check})")
        return 0
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
