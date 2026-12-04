"""Continuation in the stiffness C of the even-mode pair at the Cataldo omega = 3 throat, with odd-branch checks.

The shooting solver of scripts/cataldo_wormhole_stability.py is a digest-pinned producer and keeps its bytes; this
script imports it and adds four computations for the declared stiffness response Dp_r = omega Drho + C/r^5 in the
displacement (closure "stiff:C"):

- track: the retained C = 10 root continued to C = 6, then C = 4, as one branch. Each step seeds Newton with a secant
  predictor in C and is accepted only when the root lands near the predictor, the eigenfunction on l <= 150 overlaps
  the previous one, and a winding count of one holds on a disk about the root inside the upper half plane. A rejected
  step halves the step in C. The outer radius scales as 14 / Re(s), the C = 10 product at l_out = 200, so the slowly
  decaying tail fits the box as the pair nears the edge of the continuum (Re(s) -> 0 at Re(s^2) < 0); the negative
  real s^2 axis is the branch cut of the outer root and a finite box seeds spurious roots along it.
- anchors: at each anchor C the root under the Dirichlet outer condition, a doubled outer radius, a halved step, moved
  match points and a larger throat start, with the match jumps and the array residual of the assembled mode.
- lagrange: the Lagrange identity of the Sturm-Liouville form (P X')' + q X = s^2 rho X on [y0, y_end],
  Im(s^2) int rho |X|^2 dy = [P Im(X' conj X)], evaluated from the assembled arrays at two throat starts. For the even
  branch X(0) != 0 and both sides grow as y0 -> 0; for the odd branch X ~ y^3 the throat term vanishes as y0^3 and the
  norm converges, so its eigenvalues are real.
- regularized_norm: parity makes rho |X|^2 = A y^-2 + O(1) and the throat flux beta / y + O(y) on the even branch,
  so the identity gives Im(s^2) N_fin = (outer flux) for the finite part N_fin of the weighted norm: a non-real
  eigenvalue is a neutral vector of the indefinite regularized form, and the real growing modes of the isotropic and
  C = 3.2 laws are its controls (negative finite parts).
- odd: the exponent-3 solution X ~ y^3 of the reduced equation (X'(0) = 0, so the comoving gauge stays regular at the
  throat), searched on the winding circles of the even replay and by sign changes of W on the positive real s^2 axis,
  with the finite-difference odd spectrum as the prediction. Odd perturbations with X'(0) != 0 need another gauge and
  lie outside this check.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_stability as cws  # noqa: E402

from parallel import ordered_map  # noqa: E402

require = cws.require

C_START = Fraction(10)
# The retained C = 10 root (docs/evidence/cataldo-stability-shooting/shooting.json); Newton refines it at Y0.
S2_START = complex(-1.657715, 0.176672)
ANCHORS: tuple[Fraction, ...] = (Fraction(6), Fraction(4))
# Finite-difference values of the reconciliation note (stability finding 3): predictions, never seeds.
FD_PREDICTION: dict[str, complex] = {"6": complex(-0.727, 0.0166), "4": complex(-0.192, 0.0)}
LRE_TARGET = 14.0
L_OUT_MIN, L_OUT_MAX = 200.0, 4000.0
Y0 = cws.SHOOT_Y0[1]
DC_START, DC_MIN, DC_MAX = Fraction(1, 10), Fraction(1, 320), Fraction(1, 4)
RESIDUAL_MAX = 1e-8
OVERLAP_MIN = 0.99
PREDICTOR_SLACK = 0.25
OVERLAP_L = 150.0
WINDING_POINTS = 256
RE_S_FLOOR = LRE_TARGET / L_OUT_MAX
IM_S2_FLOOR = 1e-5


def closure(c: Fraction) -> str:
    return f"stiff:{c}"


def l_out_for(re_s: float) -> float:
    return float(min(L_OUT_MAX, max(L_OUT_MIN, 50.0 * math.ceil(LRE_TARGET / re_s / 50.0))))


def _re_s(s2: complex) -> float:
    return float(np.sqrt(complex(s2)).real)


def _profile(prob: cws._Shooting, s2: complex) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    """The assembled mode on l <= OVERLAP_L, normalized by the throat series (X = 1 at y = 0)."""
    _, x, _, jumps = prob.mode(s2, "robin")
    keep = prob.nodes <= OVERLAP_L
    return prob.nodes[keep], x[keep], jumps


def _overlap(a: tuple[np.ndarray, np.ndarray], b: tuple[np.ndarray, np.ndarray]) -> float:
    """|<a, b>| / (|a| |b|) in L2(dl) on the common nodes; the node grids agree up to the shorter outer radius."""
    (la, xa), (lb, xb) = a, b
    k = min(len(la), len(lb))
    require(bool(np.array_equal(la[:k], lb[:k])), "overlap node grids differ")
    ls, u, v = la[:k], xa[:k], xb[:k]
    num = abs(np.trapezoid(u * np.conj(v), ls))
    return float(num / math.sqrt(np.trapezoid(np.abs(u) ** 2, ls) * np.trapezoid(np.abs(v) ** 2, ls)))


def _winding(prob: cws._Shooting, center: complex, radius: float, points: int, bc: str = "robin") -> dict[str, Any]:
    z = center + radius * np.exp(1j * np.linspace(0.0, 2.0 * np.pi, points + 1))
    w, wn = prob.matching(z, bc)
    phase = np.unwrap(np.angle(w))
    return {
        "count": int(round(float((phase[-1] - phase[0]) / (2.0 * np.pi)))),
        "max_phase_step": float(np.max(np.abs(np.diff(phase)))),
        "min_normalized_w": float(np.min(np.abs(wn))),
    }


def _step(c: Fraction, guess: complex, l_out: float) -> dict[str, Any]:
    prob = cws._Shooting(closure(c), l_out, Y0)
    s2, res = prob.root(guess, "robin")
    radius = float(min(0.5 * s2.imag, 0.05)) if s2.imag > 0 else 0.0
    wind = _winding(prob, s2, radius, WINDING_POINTS) if radius > 0 else {"count": None}
    ls, x, jumps = _profile(prob, s2)
    return {"s2": s2, "residual": res, "winding": wind, "radius": radius, "profile": (ls, x), "jumps": jumps}


def track(c_from: Fraction, s_from: complex, c_to: Fraction, log: Any = None) -> dict[str, Any]:
    """One branch from (c_from, s_from) down to c_to; stops early at the continuum edge or a lost step."""
    first = _step(c_from, s_from, l_out_for(_re_s(s_from)))
    require(first["residual"] < RESIDUAL_MAX and first["winding"]["count"] == 1, f"start root not isolated: {first}")
    rows = [_row(c_from, Fraction(0), first, l_out_for(_re_s(s_from)), None, None)]
    c, s, prof = c_from, first["s2"], first["profile"]
    prev: tuple[Fraction, complex] | None = None
    dc, easy, rejected, stop = DC_START, 0, [], "reached"
    while c > c_to:
        c_new = max(c - dc, c_to)
        pred = s if prev is None else s + (s - prev[1]) * float((c_new - c) / (c - prev[0]))
        if pred.imag <= IM_S2_FLOOR or _re_s(pred) <= RE_S_FLOOR:
            stop = "predictor leaves the resolved region (Im(s^2) or Re(s) below its floor)"
            break
        l_out = l_out_for(_re_s(pred))
        st = _step(c_new, pred, l_out)
        ov = _overlap(prof, st["profile"])
        err = abs(st["s2"] - pred)
        reasons = []
        if st["residual"] >= RESIDUAL_MAX:
            reasons.append("residual")
        if prev is not None and err > PREDICTOR_SLACK * abs(st["s2"] - s) + 1e-7:
            reasons.append("predictor")
        if ov < OVERLAP_MIN:
            reasons.append("overlap")
        if st["winding"]["count"] != 1:
            reasons.append("winding")
        if reasons:
            rejected.append({"c": str(c_new), "dc": str(dc), "reasons": reasons, "s2": [st["s2"].real, st["s2"].imag]})
            if log:
                log(f"reject C={c_new} dc={dc} {reasons} s2={st['s2']:.6f}")
            dc /= 2
            easy = 0
            if dc < DC_MIN:
                stop = f"lost: no accepted step below dC = {DC_MIN} from C = {c}"
                break
            continue
        rows.append(_row(c_new, c - c_new, st, l_out, err if prev is not None else None, ov))
        if log:
            log(f"accept C={c_new} s2={st['s2']:.6f} Re(s)={_re_s(st['s2']):.5f} l_out={l_out} ov={ov:.5f}")
        prev, c, s, prof = (c, s), c_new, st["s2"], st["profile"]
        easy += 1
        if easy >= 2 and dc < DC_MAX:
            dc, easy = min(dc * 2, DC_MAX), 0
        if s.imag <= IM_S2_FLOOR or _re_s(s) <= RE_S_FLOOR:
            stop = "root reached the floor of Im(s^2) or Re(s)"
            break
    return {"rows": rows, "rejected": rejected, "stop": stop, "last_c": str(c), "last_s2": [s.real, s.imag]}


def _row(c: Fraction, dc: Fraction, st: dict[str, Any], l_out: float, err: float | None, ov: float | None) -> dict:
    s2 = st["s2"]
    return {
        "c": str(c),
        "dc": str(dc),
        "s2": [s2.real, s2.imag],
        "re_s": _re_s(s2),
        "l_out": l_out,
        "normalized_residual": st["residual"],
        "predictor_error": err,
        "overlap_with_previous": ov,
        "winding": st["winding"],
        "winding_radius": st["radius"],
        "match_jumps": st["jumps"],
    }


ANCHOR_VARIANTS: tuple[tuple[str, str, float, float, float, float], ...] = (
    # name, outer condition, l_out factor, step, match, y0
    ("base", "robin", 1.0, cws.SHOOT_STEP, cws.SHOOT_MATCH, Y0),
    ("dirichlet", "dirichlet", 1.0, cws.SHOOT_STEP, cws.SHOOT_MATCH, Y0),
    ("double l_out", "robin", 2.0, cws.SHOOT_STEP, cws.SHOOT_MATCH, Y0),
    ("double l_out dirichlet", "dirichlet", 2.0, cws.SHOOT_STEP, cws.SHOOT_MATCH, Y0),
    ("half step", "robin", 1.0, cws.SHOOT_STEP / 2, cws.SHOOT_MATCH, Y0),
    ("match 8", "robin", 1.0, cws.SHOOT_STEP, 8.0, Y0),
    ("match 12", "robin", 1.0, cws.SHOOT_STEP, 12.0, Y0),
    ("y0 1e-5", "robin", 1.0, cws.SHOOT_STEP, cws.SHOOT_MATCH, cws.SHOOT_Y0[0]),
)


def anchor_variant(item: tuple[str, complex, float, tuple[str, str, float, float, float, float]]) -> dict[str, Any]:
    c_s, s2, l_out, (name, bc, factor, step, match, y0) = item
    prob = cws._Shooting(closure(Fraction(c_s)), l_out * factor, y0, step=step, match=match)
    root, res = prob.root(s2, bc)
    return {"c": c_s, "variant": name, "s2": [root.real, root.imag], "normalized_residual": res}


def anchor_constraints(item: tuple[str, complex, float]) -> dict[str, Any]:
    """Match jumps and the array residual of the assembled mode in l, X_ll + gamma X_l = (s^2 alpha - beta) X."""
    c_s, s2, l_out = item
    prob = cws._Shooting(closure(Fraction(c_s)), l_out, Y0)
    s2 = prob.root(s2, "robin")[0]
    y, x, xy, jumps = prob.mode(s2, "robin")
    al, be, ga = prob.at_nodes
    xl = xy * np.exp(-cws._m0(y))
    band = np.flatnonzero((prob.nodes >= 1.0) & (prob.nodes <= min(150.0, 0.75 * l_out)))
    ls, xb, vb = prob.nodes[band], x[band], xl[band]
    d1 = np.gradient(xb, ls)[1:-1]
    d2 = np.gradient(vb, ls)[1:-1]
    coef = (s2 * al[band] - be[band])[1:-1]
    rhs = coef * xb[1:-1] - ga[band][1:-1] * vb[1:-1]
    scale = np.abs(vb[1:-1]) + np.abs(xb[1:-1]) * np.abs(coef) + np.abs(ga[band][1:-1] * vb[1:-1])
    peak = int(np.argmax(np.abs(x)))
    return {
        "c": c_s,
        "s2": [s2.real, s2.imag],
        "match_value_jump": jumps["value"],
        "match_derivative_jump": jumps["derivative"],
        "array_derivative_consistency": float(np.max(np.abs(d1 - vb[1:-1]) / (np.abs(vb[1:-1]) + np.abs(xb[1:-1])))),
        "array_ode_residual": float(np.max(np.abs(d2 - rhs) / scale)),
        "abs_x_at_l_out_over_peak": float(np.abs(x[-1]) / np.abs(x[peak])),
        "peak_l": float(prob.nodes[peak]),
    }


class _Odd(cws._Shooting):
    """The exponent-3 solution X = y^3 (1 + O(y^2)) at the throat; the outer condition is the even solver's."""

    def _starts(self, s2: np.ndarray, bc: str) -> tuple[Any, Any, Any, Any]:
        _, _, xe, ve = super()._starts(s2, bc)
        y0 = self.y0
        x0 = np.full_like(s2, y0**3)
        v0 = np.full_like(s2, 3.0 * y0**2 * np.exp(-cws._m0(y0)))
        return x0, v0, xe, ve


def lagrange_identity(item: tuple[str, str, complex, float, float]) -> dict[str, Any]:
    """Im(s^2) int_{y0}^{y_end} rho |X|^2 dy against [P Im(X' conj X)] from the assembled arrays.

    P = exp(int c1/c2 dy) and rho = P w / c2 put the reduced equation in Sturm-Liouville form. The indicial exponents
    0 and 3 give c1/c2 = -2/y + O(y), so ln P = -2 ln y + int (c1/c2 + 2/y) dy with a smooth remainder.
    """
    branch, c_s, s2, l_out, y0 = item
    cls = _Odd if branch == "odd" else cws._Shooting
    prob = cls(closure(Fraction(c_s)), l_out, y0)
    s2 = prob.root(s2, "robin")[0]
    y, x, xy, _ = prob.mode(s2, "robin")
    f2, f1, _, w = prob.coeffs
    c2, c1, wt = (np.broadcast_to(np.asarray(f(y), dtype=float), y.shape) for f in (f2, f1, w))
    rem = c1 / c2 + 2.0 / y
    lnp = -2.0 * np.log(y) + np.concatenate([[0.0], np.cumsum(0.5 * (rem[1:] + rem[:-1]) * np.diff(y))])
    p = np.exp(lnp)
    rho = p * wt / c2
    norm = float(np.trapezoid(rho * np.abs(x) ** 2, y))
    flux = p * np.imag(xy * np.conj(x))
    lhs, rhs = s2.imag * norm, float(flux[-1] - flux[0])
    return {
        "branch": branch,
        "c": c_s,
        "y0": y0,
        "s2": [s2.real, s2.imag],
        "weighted_norm": norm,
        "throat_flux": float(flux[0]),
        "outer_flux": float(flux[-1]),
        "im_s2_times_norm": lhs,
        "flux_difference": rhs,
        "relative_mismatch": float(abs(lhs - rhs) / max(abs(lhs), abs(rhs), 1e-300)),
        "rho_min": float(np.min(rho)),
    }


def regularized_norm(item: tuple[str, str, complex, float, float, float]) -> dict[str, Any]:
    """The finite part N_fin = lim_{y0 -> 0} [int_{y0} rho |X|^2 dy - A / y0], A = lim y^2 rho |X|^2, of an even mode.

    Parity makes rho |X|^2 = A y^-2 + O(1) and the throat flux P Im(X' conj X) = beta / y + O(y), so the Lagrange
    identity gives Im(s^2) N_fin = (outer flux); a non-real eigenvalue of a decaying mode therefore has N_fin = 0 (a
    neutral vector of the indefinite regularized form), and a real one is unconstrained. The bounded integrand
    rho |X|^2 - A / y^2 is integrated on the nodes, so the 1/y0 part never enters the quadrature.
    """
    name, c_s, s2, l_out, y0, match = item
    prob = cws._Shooting(name if c_s == "-" else closure(Fraction(c_s)), l_out, y0, match=match)
    s2 = prob.root(s2, "robin")[0]
    y, x, _, _ = prob.mode(s2, "robin")
    f2, f1, _, w = prob.coeffs
    c2, c1, wt = (np.broadcast_to(np.asarray(f(y), dtype=float), y.shape) for f in (f2, f1, w))
    rem = c1 / c2 + 2.0 / y
    lnp = -2.0 * np.log(y) + np.concatenate([[0.0], np.cumsum(0.5 * (rem[1:] + rem[:-1]) * np.diff(y))])
    dens = np.exp(lnp) * wt / c2 * np.abs(x) ** 2
    a = float(y[0] ** 2 * dens[0])
    fin = float(np.trapezoid(dens - a / y**2, y) - a / y[-1])
    scale = float(np.trapezoid(np.abs(dens - a / y**2), y) + a / y[-1])
    return {
        "closure": prob_name(name, c_s),
        "s2": [s2.real, s2.imag],
        "y0": y0,
        "A": a,
        "finite_part": fin,
        "finite_part_over_scale": fin / scale,
    }


def prob_name(name: str, c_s: str) -> str:
    return name if c_s == "-" else closure(Fraction(c_s))


def odd_fd_prediction(item: tuple[str, int]) -> dict[str, Any]:
    """The largest real parts of the finite-difference odd spectrum (parity -1) on one grid."""
    c_s, n = item
    fs, wt, _ = cws._background_lambdas(Fraction(3), closure(Fraction(c_s)))
    vals = cws._spectrum(fs, wt, n, cws.GRID_SCALES[0], parity=-1)
    top = sorted(vals, key=lambda v: -v.real)[:4]
    return {"c": c_s, "n": n, "top_s2": [[float(v.real), float(v.imag)] for v in top]}


def odd_scan(item: tuple[str, float, float, int, float]) -> dict[str, Any]:
    """Sign changes of the odd W on a real s^2 interval, each refined by Newton."""
    c_s, lo, hi, points, l_out = item
    prob = _Odd(closure(Fraction(c_s)), l_out, 1e-3)
    grid = np.linspace(lo, hi, points)
    w, wn = prob.matching(grid.astype(complex), "robin")
    wr = w.real
    roots = []
    for i in np.flatnonzero(np.sign(wr[1:]) != np.sign(wr[:-1])):
        r, res = prob.root(complex(0.5 * (grid[i] + grid[i + 1])), "robin")
        roots.append({"s2": [r.real, r.imag], "normalized_residual": res})
    return {
        "c": c_s,
        "interval": [lo, hi],
        "points": points,
        "max_abs_imag_w_over_abs_w": float(np.max(np.abs(w.imag) / np.maximum(np.abs(w), 1e-300))),
        "min_normalized_w": float(np.min(np.abs(wn))),
        "roots": roots,
    }


def odd_winding(item: tuple[str, complex, float, int, float]) -> dict[str, Any]:
    c_s, center, radius, points, l_out = item
    prob = _Odd(closure(Fraction(c_s)), l_out, 1e-3)
    return {"c": c_s, "center": [center.real, center.imag], "radius": radius, "points": points} | _winding(
        prob, center, radius, points
    )


def odd_control(item: tuple[str, complex, float]) -> dict[str, Any]:
    """The odd W at an even eigenvalue: an odd solver that returned the even branch would vanish there."""
    name, s2, l_out = item
    match = cws.SHOOT_MATCH_FAST if name == "isotropic" else cws.SHOOT_MATCH
    prob = _Odd(name, l_out, 1e-3, match=match)
    even = cws._Shooting(name, l_out, Y0, match=match)
    s_even, res = even.root(s2, "robin")
    return {
        "closure": name,
        "even_root": [s_even.real, s_even.imag],
        "even_residual": res,
        "odd_normalized_w_at_even_root": float(np.abs(prob.matching(s_even, "robin")[1][0])),
    }


REAL_CONTROLS: tuple[tuple[str, str, complex, float, float], ...] = (
    ("stiff", "16/5", complex(0.0204, 0.0), 200.0, cws.SHOOT_MATCH),
    ("isotropic", "-", complex(0.8684, 0.0), 30.0, cws.SHOOT_MATCH_FAST),
)


def build_result(log: Any = None) -> dict[str, Any]:
    legs = []
    c, s = C_START, S2_START
    for target in ANCHORS:
        leg = track(c, s, target, log)
        legs.append({"to": str(target)} | leg)
        if leg["stop"] != "reached":
            break
        c, s = Fraction(leg["last_c"]), complex(*leg["last_s2"])
    rows = [r for leg in legs for r in leg["rows"]]
    by_c = {r["c"]: r for r in rows}
    anchor_cs = [k for k in ("10", *(str(a) for a in ANCHORS)) if k in by_c]
    pts = [(k, complex(*by_c[k]["s2"]), by_c[k]["l_out"]) for k in anchor_cs]
    variants = ordered_map(anchor_variant, [(k, z, lo, v) for k, z, lo in pts for v in ANCHOR_VARIANTS], min_items=1)
    constraints = ordered_map(anchor_constraints, pts, min_items=1)
    lagrange = ordered_map(
        lagrange_identity, [("even", "10", pts[0][1], pts[0][2], y0) for y0 in cws.SHOOT_Y0], min_items=1
    )
    reg_items = [("stiff", k, z, lo, y0, cws.SHOOT_MATCH) for k, z, lo in pts for y0 in cws.SHOOT_Y0]
    reg_items += [(n, k, z, lo, y0, m) for n, k, z, lo, m in REAL_CONTROLS for y0 in cws.SHOOT_Y0]
    regularized = ordered_map(regularized_norm, reg_items, min_items=1)
    odd_fd = ordered_map(odd_fd_prediction, [("10", cws.GRID_N[0]), ("10", cws.GRID_N[1])], min_items=1)
    odd_scans = ordered_map(odd_scan, [("10", 1e-4, 1.0, 400, 300.0), ("10", 1.0, 4.0, 400, 300.0)], min_items=1)
    circles = [(cc, z, rr, n, lo) for cc, z, rr, n, lo in cws.SHOOT_WINDINGS if cc == "stiff:10"]
    odd_winds = ordered_map(
        odd_winding, [("10", z, rr, n * k, lo) for _, z, rr, n, lo in circles for k in (1, 2)], min_items=1
    )
    odd_ctrl = ordered_map(
        odd_control, [("isotropic", complex(0.8684, 0.0), 30.0), ("stiff:10", S2_START, 200.0)], min_items=1
    )
    return {
        "script": "scripts/cataldo_stability_continuation.py",
        "start": {"c": str(C_START), "s2": [S2_START.real, S2_START.imag]},
        "fd_prediction": {k: [v.real, v.imag] for k, v in FD_PREDICTION.items()},
        "track": legs,
        "anchor_variants": variants,
        "anchor_constraints": constraints,
        "lagrange_identity": lagrange,
        "regularized_norm": regularized,
        "odd": {"fd_prediction": odd_fd, "real_axis_scans": odd_scans, "windings": odd_winds, "controls": odd_ctrl},
    }


def validate(res: dict[str, Any]) -> None:
    rows = [r for leg in res["track"] for r in leg["rows"]]
    for r in rows:
        require(r["normalized_residual"] < RESIDUAL_MAX, f"unconverged accepted step: {r}")
        require(r["winding"]["count"] == 1, f"accepted step without an isolated root: {r}")
        require(r["overlap_with_previous"] is None or r["overlap_with_previous"] >= OVERLAP_MIN, f"overlap: {r}")
    cs_ = [Fraction(r["c"]) for r in rows]
    require(all(a > b for a, b in zip(cs_[:-1], cs_[1:], strict=True)), "track not monotone in C")
    require(abs(complex(*rows[0]["s2"]) - S2_START) < 1e-5, f"start moved off the retained root: {rows[0]}")
    for lg in res["lagrange_identity"]:
        require(lg["relative_mismatch"] < 1e-3, f"Lagrange identity fails: {lg}")
    for rn in res["regularized_norm"]:
        if rn["s2"][1] > 1e-8:
            require(abs(rn["finite_part_over_scale"]) < 1e-3, f"complex mode with a nonzero finite-part norm: {rn}")
        else:
            require(rn["finite_part_over_scale"] < -0.5, f"real control lost its negative norm: {rn}")
        require(abs(rn["A"] - 16.0 / 9.0) < 1e-6, f"divergent coefficient moved: {rn}")
    odd = res["odd"]
    require(all(not s["roots"] for s in odd["real_axis_scans"]), f"odd real root: {odd['real_axis_scans']}")
    require(all(w["count"] == 0 and w["max_phase_step"] < 1.0 for w in odd["windings"]), f"odd winding: {odd}")
    require(all(c["odd_normalized_w_at_even_root"] > 0.5 for c in odd["controls"]), "odd solver hit an even root")
    require(all(f["top_s2"][0][0] < 1e-6 for f in odd["fd_prediction"]), f"odd FD growth: {odd['fd_prediction']}")
    validate_anchors(res)


def validate_anchors(res: dict[str, Any]) -> None:
    by_c: dict[str, list[complex]] = {}
    for v in res["anchor_variants"]:
        require(v["normalized_residual"] < 1e-6, f"anchor variant unconverged: {v}")
        by_c.setdefault(v["c"], []).append(complex(*v["s2"]))
    for c, roots in by_c.items():
        spread = max(abs(a - b) for a in roots for b in roots)
        require(spread < ANCHOR_SPREAD_MAX, f"anchor C = {c} moves with the discretization: {spread}")
    for cn in res["anchor_constraints"]:
        require(cn["match_value_jump"] < 1e-9 and cn["match_derivative_jump"] < 1e-6, f"assembly jump: {cn}")
        require(cn["array_ode_residual"] < 1e-3, f"array residual: {cn}")


ANCHOR_SPREAD_MAX = 1e-3


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="write the validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    args = parser.parse_args()

    def log(msg: str) -> None:
        print(msg, file=sys.stderr, flush=True)

    res = build_result(log)
    text = json.dumps(res, indent=1, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.with_suffix(".unvalidated.json").write_text(text, encoding="utf-8")
    validate(res)
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        args.out.with_suffix(".unvalidated.json").unlink()
        return 0
    require(args.check.read_text(encoding="utf-8") == text, f"byte mismatch against {args.check}")
    print(f"cataldo_stability_continuation check: PASS ({args.check})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
