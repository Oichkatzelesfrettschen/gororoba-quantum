"""Count even radial modes of the Cataldo stiffness law in a rectangle of Re(s) > 0 by the argument principle.

The matching function W(s^2) of scripts/cataldo_wormhole_stability.py (_Shooting, robin outer start) is entire in s^2
except on the cut of the outer root's principal square root, the ray s^2 < (beta - gamma^2/4)/alpha < 0 at l_out. On
Re(s) >= delta > 0, s^2 avoids the negative real axis, so F(s) = W(s^2) is analytic there and its winding number on the
boundary of the rectangle [delta, S_re] x [-S_im, S_im] counts its zeros inside. The integration repeats the solver's
fourth-order Runge-Kutta step on its own tables and rescales both solutions by positive reals, which leaves arg W
unchanged and keeps l_out = 2000 free of overflow.

Usage: $PYTHON even_root_count.py --self-test | --time | --out FILE
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import cataldo_wormhole_stability as cws  # noqa: E402

DELTA = 7e-4
S_RE = 2.0
S_IM = 3.0
MAX_PHASE_STEP = 0.3
MAX_POINTS = 400000
MAX_ROUNDS = 40
# Quadrant split lines, away from every predicted zero: the real growing roots sit on Im(s) = 0 and every tracked root
# has Re(s) < 0.15.
SPLIT_RE = 0.5
SPLIT_IM = 0.3
DISCRETIZATIONS: dict[str, tuple[float, float]] = {"A": (400.0, 1e-5), "B": (2000.0, 1e-6)}
C_SAMPLE: tuple[str, ...] = (
    "10", "361/40", "321/40", "281/40", "6", "5", "9/2", "4", "15/4", "7/2", "17/5", "33/10", "13/4", "16/5",
)  # fmt: skip


def _run_scaled(prob: Any, s2: np.ndarray, i_from: int, i_to: int, x: Any, v: Any) -> tuple[Any, Any]:
    """The solver's RK4 step (_Shooting._run) with a positive rescaling of (x, v) every 64 steps."""
    (al, be, ga), (am, bm, gm) = prob.at_nodes, prob.at_mids
    step = 1 if i_to > i_from else -1
    count = 0
    for i in range(i_from, i_to, step):
        j, k = i + step, min(i, i + step)
        h = prob.nodes[j] - prob.nodes[i]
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
        count += 1
        if count % 64 == 0:
            m = np.maximum(np.abs(x), np.abs(v))
            x, v = x / m, v / m
    return x, v


def inward_phase(prob: Any, s2: np.ndarray) -> np.ndarray:
    """Im of the integral of the decaying local root r(s, l) from the match to l_out (trapezoid rule on the nodes).

    E(s) = exp(int r dl) is analytic and nonzero on Re(s) > 0, because gamma^2 + 4 (alpha s^2 - beta) avoids the
    negative real axis there for every l >= SHOOT_MATCH (the outer potential is positive). W E has the zeros of W and
    winds as W does, while E removes the phase l_out Im(kappa) that the inward solution gathers.
    """
    (al, be, ga) = prob.at_nodes
    i0, i1 = prob.i_match, len(prob.nodes) - 1
    total = np.zeros_like(s2)
    prev = None
    for lo in range(i0, i1 + 1, 256):
        hi = min(lo + 256, i1 + 1)
        a, b, g = al[lo:hi, None], be[lo:hi, None], ga[lo:hi, None]
        r = (-g - np.sqrt(g * g + 4 * (s2[None, :] * a - b) + 0j)) / 2
        h = np.diff(prob.nodes[lo:hi])[:, None]
        total = total + np.sum(0.5 * h * (r[1:] + r[:-1]), axis=0)
        if prev is not None:
            total = total + 0.5 * (prob.nodes[lo] - prob.nodes[lo - 1]) * (prev + r[0])
        prev = r[-1]
    return np.asarray(total.imag)


def cut_endpoint_max(prob: Any) -> float:
    """The largest (beta - gamma^2 / 4) / alpha from the match to l_out; E(s) is analytic on Re(s) >= DELTA when it is
    below DELTA^2."""
    (al, be, ga) = prob.at_nodes
    sl = slice(prob.i_match, len(prob.nodes))
    return float(np.max((be[sl] - ga[sl] ** 2 / 4) / al[sl]))


def matching_unit(prob: Any, s: np.ndarray) -> np.ndarray:
    """W(s^2) E(s) / |W(s^2) E(s)|-scaled: W over the positive scale |x_o||v_i| + |v_o||x_i|, times the phase of E."""
    s2 = s * s
    x0, v0, xe, ve = prob._starts(s2, "robin")
    xo, vo = _run_scaled(prob, s2, 0, prob.i_match, x0 * np.ones_like(s2), v0 * np.ones_like(s2))
    xi, vi = _run_scaled(prob, s2, len(prob.nodes) - 1, prob.i_match, xe, ve)
    w = xo * vi - vo * xi
    unit = w / (np.abs(xo) * np.abs(vi) + np.abs(vo) * np.abs(xi))
    return np.asarray(unit * np.exp(1j * inward_phase(prob, s2)))


def _boundary(n_edge: int, rect: tuple[float, float, float, float] = (DELTA, S_RE, -S_IM, S_IM)) -> np.ndarray:
    x0, x1, y0, y1 = rect
    a, b, c, d = complex(x0, y0), complex(x1, y0), complex(x1, y1), complex(x0, y1)
    t = np.linspace(0.0, 1.0, n_edge, endpoint=False)
    return np.concatenate([a + (b - a) * t, b + (c - b) * t, c + (d - c) * t, d + (a - d) * t])


def winding(
    f: Any, n_edge: int = 400, rect: tuple[float, float, float, float] = (DELTA, S_RE, -S_IM, S_IM)
) -> dict[str, Any]:
    """Winding number of f on the rectangle boundary, bisecting every segment whose phase step exceeds the limit."""
    s = _boundary(n_edge, rect)
    vals = f(s)
    rounds = 0
    while True:
        nxt = np.roll(vals, -1)
        steps = np.angle(nxt / vals)
        bad = np.nonzero(np.abs(steps) > MAX_PHASE_STEP)[0]
        if bad.size == 0 or s.size >= MAX_POINTS or rounds >= MAX_ROUNDS:
            break
        rounds += 1
        s_next = np.roll(s, -1)
        mids = 0.5 * (s[bad] + s_next[bad])
        mvals = f(mids)
        s = np.insert(s, bad + 1, mids)
        vals = np.insert(vals, bad + 1, mvals)
    nxt = np.roll(vals, -1)
    steps = np.angle(nxt / vals)
    total = float(np.sum(steps) / (2 * np.pi))
    return {
        "winding_raw": total,
        "winding": int(round(total)),
        "points": int(s.size),
        "max_phase_step": float(np.max(np.abs(steps))),
        "min_unit_modulus": float(np.min(np.abs(vals))),
        "refinement_capped": bool(s.size >= MAX_POINTS or rounds >= MAX_ROUNDS),
    }


def count_item(item: tuple[str, str]) -> dict[str, Any]:
    c, disc = item
    l_out, y0 = DISCRETIZATIONS[disc]
    t0 = time.perf_counter()
    prob = cws._Shooting(f"stiff:{c}", l_out, y0)
    t1 = time.perf_counter()
    endpoint = cut_endpoint_max(prob)
    f = lambda s: matching_unit(prob, s)  # noqa: E731
    res = winding(f)
    res["cut_endpoint_max"] = endpoint
    # E = exp(int r dl) is analytic and nonzero on the rectangle below this endpoint, so E/|E| has the boundary argument
    # of E, whose winding is zero, and W E/|E| winds as W does.
    res["outer_factor_analytic"] = bool(endpoint < DELTA**2)
    # Aliasing controls: a fourfold initial sampling, and the four quadrants, must give the same count.
    n4 = winding(f, n_edge=1600)
    res["winding_n4"] = n4["winding"]
    res["refinement_capped"] = bool(res["refinement_capped"] or n4["refinement_capped"])
    quads, capped = [], [res["refinement_capped"]]
    for rect in (
        (DELTA, SPLIT_RE, -S_IM, SPLIT_IM),
        (SPLIT_RE, S_RE, -S_IM, SPLIT_IM),
        (SPLIT_RE, S_RE, SPLIT_IM, S_IM),
        (DELTA, SPLIT_RE, SPLIT_IM, S_IM),
    ):
        q = winding(f, rect=rect)
        quads.append(q["winding"])
        capped.append(q["refinement_capped"])
    res["quadrant_windings"] = quads
    res["any_capped"] = bool(any(capped))
    res["alias_consistent"] = bool(res["winding_n4"] == res["winding"] == sum(quads) and not any(capped))
    res.update({"c": c, "discretization": disc, "l_out": l_out, "y0": y0})
    print(f"{c} {disc}: build {t1 - t0:.1f} s, count {time.perf_counter() - t1:.1f} s", file=sys.stderr, flush=True)
    return res


def self_test() -> None:
    """Counter control at C = 10 (discretization A): an injected zero inside adds one, outside adds none."""
    prob = cws._Shooting("stiff:10", 400.0, 1e-5)
    base = winding(lambda s: matching_unit(prob, s))["winding"]
    inside = winding(lambda s: matching_unit(prob, s) * (s - complex(1.0, 0.5)))["winding"]
    outside = winding(lambda s: matching_unit(prob, s) * (s - complex(-0.5, 0.5)))["winding"]
    if (inside - base, outside - base) != (1, 0):
        raise SystemExit(f"self-test failed: base {base}, inside {inside}, outside {outside}")
    print(f"self-test: base winding {base}; injected zero inside +1, outside +0")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--time", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if args.time:
        print(json.dumps(count_item(("10", "B")), indent=2))
        return 0
    if not args.out:
        ap.error("--out FILE, --time or --self-test")
    items = [(c, d) for c in C_SAMPLE for d in DISCRETIZATIONS]
    rows = cws.ordered_map(count_item, items, min_items=1)
    record = {
        "region": {"delta": DELTA, "s_re": S_RE, "s_im": S_IM},
        "max_phase_step": MAX_PHASE_STEP,
        "discretizations": DISCRETIZATIONS,
        "rows": rows,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2, sort_keys=True)
        fh.write("\n")
    for r in rows:
        print(
            r["c"], r["discretization"], r["winding"], r["winding_n4"], r["quadrant_windings"], r["alias_consistent"],
            r["points"], f"{r['min_unit_modulus']:.2e}",
        )  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
