"""Hypotheses H1, H2 and H4 of the threshold expansion, evaluated at the neutral root of the Cataldo stiffness law.

docs/evidence/cataldo-stability-continuation/threshold-expansion.md reduces the passage of one root branch through
s^2 = 0 at the neutral root C* to four hypotheses. This script evaluates three of them with the digest-pinned
shooting solver of scripts/cataldo_wormhole_stability.py and the finite-part norm of
scripts/cataldo_stability_continuation.py, both imported and unchanged:

- H1 and H2: the partial derivatives in s^2 and in C, at (0, C*), of the log-derivative mismatch
  D = X_o (X_i' / X_i) - X_o' at the match point. D has the zeros of the solver's W = X_o X_i' - X_o' X_i and is free
  of the inward start X_i = 1 at l_out, whose size exp(kappa l_out) is not analytic at s^2 = 0. Every stencil point is
  real and lies on s^2 >= 0, right of the cut of the decaying outer root.
- the implicit-function slope -(dD/dC) / (dD/ds^2), compared with the retained slope of Re(s^2) in C;
- a control at the real growing root of C = 16/5, where the same slope must equal the direct slope of solved roots;
- H4: the finite part of the weighted norm of the threshold mode at C*, at two outer radii and two throat starts.

The predictions and their falsifiers are in threshold-hypotheses.md, committed before the first run of this script.
Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_stability_continuation as csc  # noqa: E402
import cataldo_wormhole_stability as cws  # noqa: E402

from parallel import ordered_map  # noqa: E402

require = cws.require

RECORD = ROOT / "docs/evidence/cataldo-stability-continuation/continuation.json"
Y0 = cws.SHOOT_Y0[1]
Y0_ALT = cws.SHOOT_Y0[0]
H_S2 = (1e-4, 2e-4)
DELTA_C = (Fraction(1, 10**4), Fraction(2, 10**4), Fraction(4, 10**4))
CONTROL_C, CONTROL_SEED, CONTROL_L_OUT = csc.REAL_LINK_C, csc.REAL_LINK_SEED, 2000.0
# Retained slope of Re(s^2) in C over the last two tracked rows (continuation.json, threshold.real_mode_link).
RETAINED_SLOPE = -0.264539701132168
# The control voids the threshold checks when the two slopes at the regular point disagree by more than this.
CONTROL_VOID = 1e-2
# Smallest admitted |X_i| / (|X_i| + |X_i'|) at the match, below which the division in D is ill-conditioned.
XI_MIN = 1e-3


def neutral_roots() -> list[tuple[float, Fraction]]:
    """(l_out, C*) from the record: the zero of W(0; C) for y0 = 1e-6 at each outer radius."""
    rec = json.loads(RECORD.read_text(encoding="utf-8"))
    return [
        (float(r["l_out"]), Fraction(r["c"]).limit_denominator(10**12)) for r in rec["threshold"]["threshold_direct"]
    ]


def mismatch(item: tuple[str, float, float, tuple[float, ...], complex | None]) -> dict[str, Any]:
    """D at the real s^2 points of one discretization, and the solver's root from SEED when one is given."""
    c_s, l_out, y0, points, seed = item
    prob = cws._Shooting(csc.closure(Fraction(c_s)), l_out, y0)
    root = None
    if seed is not None:
        r, res = prob.root(seed, "robin")
        require(
            abs(r.imag) < 1e-12 and res < csc.RESIDUAL_MAX, f"control root at C = {c_s} is not a real root: {r}, {res}"
        )
        root = r.real
    pts = [*points, root] if root is not None else list(points)
    s2 = np.asarray(pts, dtype=complex)
    x0, v0, xe, ve = prob._starts(s2, "robin")
    xo, vo = prob._run(s2, 0, prob.i_match, x0, v0)
    xi, vi = prob._run(s2, len(prob.nodes) - 1, prob.i_match, xe, ve)
    d = xo * vi / xi - vo
    # D = W / X_i shares the zeros of W only where X_i != 0 at the match; the record keeps the smallest |X_i| relative
    # to |X_i| + |X_i'| over the points, and validate() bounds it away from zero.
    xi_rel = np.abs(xi) / (np.abs(xi) + np.abs(vi))
    return {
        "c": c_s,
        "l_out": l_out,
        "y0": y0,
        "s2": [float(p) for p in pts],
        "d": [float(v.real) for v in d],
        "max_abs_imag_d": float(np.max(np.abs(d.imag))),
        "min_xi_relative": float(np.min(xi_rel)),
        "root": root,
    }


def _forward_richardson(d: dict[float, float], h: float) -> float:
    f1 = (d[h] - d[0.0]) / h
    f2 = (d[2 * h] - d[0.0]) / (2 * h)
    return 2 * f1 - f2


def _central(dp: float, dm: float, delta: float) -> float:
    return (dp - dm) / (2 * delta)


def _richardson_pairs(values: list[float]) -> list[float]:
    """(4 G(delta) - G(2 delta)) / 3 for consecutive central differences at delta, 2 delta, 4 delta."""
    return [(4 * a - b) / 3 for a, b in zip(values[:-1], values[1:], strict=True)]


def _estimate(values: list[float]) -> dict[str, Any]:
    best = values[0]
    spread = float(max(values) - min(values))
    return {"values": values, "value": best, "spread": spread, "relative_spread": abs(spread / best)}


def _threshold_keys(l_out: float, c_star: Fraction) -> list[tuple[str, float]]:
    return [(str(c_star), l_out)] + [(str(c_star + s * d), l_out) for d in DELTA_C for s in (1, -1)]


def threshold_partials(l_out: float, c_star: Fraction, ev: dict[tuple[str, float], dict[str, Any]]) -> dict[str, Any]:
    at = ev[(str(c_star), l_out)]
    d_s = dict(zip(at["s2"], at["d"], strict=True))
    ds2 = _estimate([_forward_richardson(d_s, h) for h in H_S2])
    cent = []
    for delta in DELTA_C:
        dp = ev[(str(c_star + delta), l_out)]["d"][0]
        dm = ev[(str(c_star - delta), l_out)]["d"][0]
        cent.append(_central(dp, dm, float(delta)))
    dc = _estimate(_richardson_pairs(cent))
    slope = -dc["value"] / ds2["value"]
    slope_err = abs(slope) * (dc["relative_spread"] + ds2["relative_spread"])
    return {
        "l_out": l_out,
        "c_star": float(c_star),
        "d_at_root": d_s[0.0],
        "d_at_root_over_d_s2_times_h": abs(d_s[0.0] / (ds2["value"] * H_S2[0])),
        "dd_ds2": ds2,
        "dd_dc_central": cent,
        "dd_dc": dc,
        "implicit_slope": slope,
        "implicit_slope_error": slope_err,
        "minus_retained_slope": slope - RETAINED_SLOPE,
        "max_abs_imag_d": max(ev[k]["max_abs_imag_d"] for k in _threshold_keys(l_out, c_star)),
        "min_xi_relative": min(ev[k]["min_xi_relative"] for k in _threshold_keys(l_out, c_star)),
    }


def control(ev: dict[tuple[str, float], dict[str, Any]], s_r: float) -> dict[str, Any]:
    at = ev[(str(CONTROL_C), CONTROL_L_OUT)]
    d_s = dict(zip(at["s2"], at["d"], strict=True))
    hs = H_S2
    cent_s = [_central(d_s[s_r + h], d_s[s_r - h], h) for h in (hs[0], 2 * hs[0], 4 * hs[0])]
    ds2 = _estimate(_richardson_pairs(cent_s))
    cent_c, cent_root = [], []
    for delta in DELTA_C:
        p, m = ev[(str(CONTROL_C + delta), CONTROL_L_OUT)], ev[(str(CONTROL_C - delta), CONTROL_L_OUT)]
        cent_c.append(_central(p["d"][0], m["d"][0], float(delta)))
        cent_root.append(_central(p["root"], m["root"], float(delta)))
    dc = _estimate(_richardson_pairs(cent_c))
    direct = _estimate(_richardson_pairs(cent_root))
    slope = -dc["value"] / ds2["value"]
    return {
        "c": str(CONTROL_C),
        "l_out": CONTROL_L_OUT,
        "real_root": s_r,
        "dd_ds2": ds2,
        "dd_dc": dc,
        "implicit_slope": slope,
        "direct_slope": direct,
        "relative_mismatch": abs(slope - direct["value"]) / abs(direct["value"]),
    }


def build_result() -> dict[str, Any]:
    roots = neutral_roots()
    # Pass 1: the control root at C = 16/5, which the control stencil is centered on.
    s_r = mismatch((str(CONTROL_C), CONTROL_L_OUT, Y0, (), CONTROL_SEED))["root"]
    items: list[tuple[str, float, float, tuple[float, ...], complex | None]] = []
    s_pts = tuple(sorted({0.0, *H_S2, *(2 * h for h in H_S2)}))
    for l_out, c_star in roots:
        items.append((str(c_star), l_out, Y0, s_pts, None))
        for delta in DELTA_C:
            items += [(str(c_star + delta), l_out, Y0, (0.0,), None), (str(c_star - delta), l_out, Y0, (0.0,), None)]
    h0 = H_S2[0]
    ctrl_pts = tuple(s_r + k * h0 for k in (-4, -2, -1, 1, 2, 4))
    items.append((str(CONTROL_C), CONTROL_L_OUT, Y0, ctrl_pts, None))
    for delta in DELTA_C:
        for c in (CONTROL_C + delta, CONTROL_C - delta):
            items.append((str(c), CONTROL_L_OUT, Y0, (s_r,), complex(s_r, 0.0)))
    norm_items = [
        ("stiff", str(c_star), 0j, l_out, y0, cws.SHOOT_MATCH) for l_out, c_star in roots for y0 in (Y0, Y0_ALT)
    ]
    out = ordered_map(mismatch, items, min_items=1)
    norms = ordered_map(csc.regularized_norm, norm_items, min_items=1)
    ev = {(r["c"], r["l_out"]): r for r in out}
    return {
        "script": "scripts/cataldo_threshold_hypotheses.py",
        "inputs": {
            "neutral_roots": [{"l_out": lo, "c_star": str(cs)} for lo, cs in roots],
            "y0": Y0,
            "h_s2": list(H_S2),
            "delta_c": [str(d) for d in DELTA_C],
            "retained_slope": RETAINED_SLOPE,
        },
        "threshold": [threshold_partials(lo, cs, ev) for lo, cs in roots],
        "control": control(ev, s_r),
        "threshold_norm": [
            {
                "l_out": it[3],
                "c_star": it[1],
                "y0": n["y0"],
                "s2_landed": n["s2"],
                "finite_part": n["finite_part"],
                "finite_part_over_scale": n["finite_part_over_scale"],
                "A": n["A"],
                "outer_flux": n["outer_flux"],
            }
            for it, n in zip(norm_items, norms, strict=True)
        ],
        "evaluations": out,
    }


def validate(res: dict[str, Any]) -> None:
    ctrl = res["control"]
    require(ctrl["relative_mismatch"] < CONTROL_VOID, f"control slope mismatch voids the checks: {ctrl}")
    for t in res["threshold"]:
        require(t["max_abs_imag_d"] < 1e-9 * abs(t["dd_ds2"]["value"]), f"D is not real on the real stencil: {t}")
        require(t["d_at_root_over_d_s2_times_h"] < 1e-2, f"D(0, C*) is not small against the stencil: {t}")
        require(t["min_xi_relative"] > XI_MIN, f"X_i nearly vanishes at the match: {t}")
    for e in res["evaluations"]:
        require(e["min_xi_relative"] > XI_MIN, f"X_i nearly vanishes at the match: {e['c']}, {e['l_out']}")
    for n in res["threshold_norm"]:
        require(abs(n["A"] - 16.0 / 9.0) < 1e-6, f"throat coefficient moved: {n}")
        require(n["s2_landed"][1] == 0.0 and abs(n["s2_landed"][0]) < 1e-5, f"threshold mode left s^2 = 0: {n}")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="write the validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    args = parser.parse_args()
    res = build_result()
    text = json.dumps(res, indent=1, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.with_suffix(".unvalidated.json").write_text(text, encoding="utf-8")
    validate(res)
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        args.out.with_suffix(".unvalidated.json").unlink()
        return 0
    require(args.check.read_text(encoding="utf-8") == text, f"byte mismatch against {args.check}")
    print(f"cataldo_threshold_hypotheses check: PASS ({args.check})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
