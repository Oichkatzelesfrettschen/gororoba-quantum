"""Search tangential responses beta_t(r) at omega = 3, p_x = 0 for a top growing s^2 below 9/16.

Finding 5 of the radial-stability section of docs/notes/topics/casimir-wormhole-zpe-reconciliation.md conjectures that
no tangential response Dp_t = beta_t(r) Drho removes the omega = 3 mode while p_x = 0, with the top growing s^2 at or
above 9/16 (constant beta_t gives 9/16 + 81/(64 beta_t) + ...). This script runs r-dependent profiles through the even
search row of scripts/cataldo_wormhole_stability.py (two grids, two map scales, unchanged), with the profile entering
the solver's own background substitution in place of a constant beta_t.

Usage: $PYTHON tangential_sweep.py --self-test | --list | --out FILE
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import sympy as sp

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import cataldo_wormhole_stability as cws  # noqa: E402

Y = cws.Y_
R = 1 + Y**2

# Each profile is beta_t as a function of the areal radius r = 1 + y^2 (r = 1 at the throat).
PROFILES: dict[str, sp.Expr] = {
    "const:0": sp.Integer(0),
    "const:100": sp.Integer(100),
    "const:1000": sp.Integer(1000),
    "decay:100/r": 100 / R,
    "decay:1000/r": 1000 / R,
    "decay:100/r^4": 100 / R**4,
    "decay:1000/r^4": 1000 / R**4,
    "decay:1000/r^8": 1000 / R**8,
    "rise:100(1-1/r)": 100 * (1 - 1 / R),
    "rise:1000(1-1/r)": 1000 * (1 - 1 / R),
    "rise:1000(1-1/r)^4": 1000 * (1 - 1 / R) ** 4,
    "bump:1000@r1.25": 1000 * sp.exp(-(((R - sp.Rational(5, 4)) / sp.Rational(1, 4)) ** 2)),
    "bump:1000@r2": 1000 * sp.exp(-(((R - 2) / sp.Rational(1, 2)) ** 2)),
    "bump:1000@r5": 1000 * sp.exp(-(((R - 5) / 1) ** 2)),
    "mixed:1000/r^4-10": 1000 / R**4 - 10,
    "mixed:1000-1010/r^4": 1000 - 1010 / R**4,
    "mixed:-10/r^4+1000(1-1/r^4)": -10 / R**4 + 1000 * (1 - 1 / R**4),
    "wave:500(1+cos(4(r-1)))": 500 * (1 + sp.cos(4 * (R - 1))),
    "wave:500(1+cos(r-1))": 500 * (1 + sp.cos(R - 1)),
    "step:1000+tanh": 500 * (1 + sp.tanh(4 * (R - 2))),
    "step:1000-tanh": 500 * (1 - sp.tanh(4 * (R - 2))),
}
NINE_SIXTEENTHS = 9 / 16

_original_substitution = cws._background_substitution


def _profile_substitution(beta_expr: sp.Expr) -> Any:
    """The solver's beta: closure with the constant replaced by beta_expr (omega = 3, alpha = 3, p_x = q_x = 0)."""
    red = cws.generic_reduction()
    n0, m0, rr, kr0, kpr0, kpt0, alpha, beta, px, qx = red["symbols"]
    om = sp.Integer(3)
    rep = {
        n0: sp.Rational(1, 2) * (om - 1) * sp.log(om * R / (om * R + 1)),
        m0: sp.log(2 * R / sp.sqrt(R + 1 / om)),
        rr: R,
    }
    kpt = red["theta_bg"].subs(rep).doit().subs(cws.TH_, sp.pi / 3)
    krho = -1 / (om * R**4)

    def sub(e: sp.Expr) -> sp.Expr:
        e = e.subs({kr0: krho, kpr0: om * krho, kpt0: kpt, alpha: om, beta: beta_expr, px: 0, qx: 0})
        return e.subs(rep).doit().subs(cws.TH_, sp.pi / 3)

    return sub


def _patched_substitution(omega: Any, closure: str) -> Any:
    if closure.startswith("profile:"):
        return _profile_substitution(PROFILES[closure.removeprefix("profile:")])
    return _original_substitution(omega, closure)


cws._background_substitution = _patched_substitution


def row(name: str) -> dict[str, Any]:
    out = cws._search_item(("3", "profile:" + name))
    out["profile"] = name
    out["beta_t"] = str(PROFILES[name])
    out["beta_t_at_throat"] = float(PROFILES[name].subs(Y, 0))
    return out


def self_test() -> None:
    """Control: constant beta_t = 100 through the profile path equals the solver's own beta:100 row exactly."""
    mine = cws._search_item(("3", "profile:const:100"))
    theirs = cws._search_item(("3", "beta:100"))
    keys = ("verdict", "growing_s2", "max_re_s2", "grids")
    if any(mine.get(k) != theirs.get(k) for k in keys):
        raise SystemExit(f"self-test failed: {[(k, mine.get(k), theirs.get(k)) for k in keys]}")
    print(f"self-test: profile path equals beta:100 (growing s^2 = {mine.get('growing_s2')})")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if args.list:
        for k, v in PROFILES.items():
            print(k, v)
        return 0
    if not args.out:
        ap.error("--out FILE, --list or --self-test")
    names = args.only or list(PROFILES)
    rows = cws.ordered_map(row, names, min_items=1)
    below = [r["profile"] for r in rows if "growing_s2" in r and r["growing_s2"] < NINE_SIXTEENTHS - 2e-3]
    record = {
        "solver": "scripts/cataldo_wormhole_stability.py",
        "grid_n": list(cws.GRID_N),
        "grid_scales": list(cws.GRID_SCALES),
        "rows": rows,
        "below_nine_sixteenths": below,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2, sort_keys=True, default=str)
        fh.write("\n")
    for r in rows:
        print(f"{r['profile']:32s} {r['verdict'][:40]:40s} {r.get('growing_s2', '')}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
