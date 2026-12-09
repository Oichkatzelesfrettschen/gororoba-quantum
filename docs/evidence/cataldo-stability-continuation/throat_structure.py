"""Exact throat structure of the radial modes at omega = 3 under the stiffness law C/r^5 (symbolic, SymPy).

The even-mode operator of scripts/cataldo_wormhole_stability.py (generic_reduction: c2 X'' + c1 X' + c0 X = s^2 (-d)
X) has the Sturm-Liouville weight p (-d)/c2 with p = exp(int c1/c2). The record states, as exact expressions on the
omega = 3 background: c1/c2 = -2/y plus an odd remainder, so p = y^-2 (1 + O(y^2)); the weight ratio -d/c2; c0/c2 at
the throat; and the linearized G^t_y of a mode in the diagonal metric, solved for the perturbation of g_yy.

Usage: $PYTHON throat_structure.py --self-test | --out FILE
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import sympy as sp

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import cataldo_wormhole_stability as cws  # noqa: E402

OMEGA = Fraction(3)
CLOSURES: tuple[str, ...] = (
    "10", "361/40", "321/40", "281/40", "6", "5", "9/2", "4", "15/4", "7/2", "17/5", "33/10", "13/4", "16/5",
    "3277023/1000000",
)  # fmt: skip
Y = cws.Y_


def require(ok: bool, msg: str) -> None:
    if not ok:
        raise SystemExit(f"throat_structure: {msg}")


def raw_coefficients(c_s: str) -> tuple[sp.Expr, ...]:
    red = cws.generic_reduction()
    sub = cws._background_substitution(OMEGA, "stiff:" + c_s)
    return tuple(sp.simplify(sub(red[k])) for k in ("c2", "c1", "c0", "d"))


def even_operator(item: tuple[str, tuple[sp.Expr, ...]]) -> dict[str, Any]:
    """c1/c2, its remainder after -2/y with the remainder's even part, -d/c2, and c0/c2 at y = 0."""
    c_s, (c2, c1, c0, d) = item
    p = sp.simplify(c1 / c2)
    rem = sp.simplify(p + 2 / Y)
    weight = sp.simplify(-d / c2)
    return {
        "closure": "stiff:" + c_s,
        "c1_over_c2": str(sp.factor(p)),
        "remainder_even_part": str(sp.simplify(rem + rem.subs(Y, -Y))),
        "remainder_over_y_at_throat": str(sp.limit(rem / Y, Y, 0)),
        "weight_ratio": str(sp.expand(weight)),
        "weight_ratio_minus_closed_form": str(sp.simplify(weight - (sp.Rational(4, 3) * Y**2 + sp.Rational(16, 9)))),
        "c0_over_c2_at_throat": str(sp.limit(c0 / c2, Y, 0)),
    }


def comoving_constraint() -> dict[str, Any]:
    """The linearized G^t_y of a mode exp(s t) in the diagonal metric, and the g_yy perturbation it fixes."""
    n0, m0, rr = (sp.Function(n)(Y) for n in ("n0", "m0", "r"))
    xx, nn, mm = (sp.Function(n)(Y) for n in ("X", "n", "mm"))
    mode = sp.exp(sp.sqrt(cws.S2) * cws.T_)
    gmode, _ = cws.einstein_mixed(n0 + cws.EPS * mode * nn, m0 + cws.EPS * mode * mm, rr + cws.EPS * mode * xx)
    tym = sp.factor(sp.expand(sp.diff(gmode[0, 1], cws.EPS).subs(cws.EPS, 0).doit() / mode))
    msol = sp.solve(tym, mm)
    require(len(msol) == 1, "G^t_y is not linear in the g_yy perturbation")
    om = sp.Rational(OMEGA.numerator, OMEGA.denominator)
    r = 1 + Y**2
    rep = {n0: (om - 1) / 2 * sp.log(om * r / (om * r + 1)), m0: sp.log(2 * r / sp.sqrt(r + 1 / om)), rr: r}
    a, b, c = sp.symbols("a b c")
    on_bg = sp.simplify(msol[0].subs(rep).doit().subs(xx, a + b * Y + c * Y**2).doit())
    return {
        "G_ty_linear": str(tym),
        "mm": str(msol[0]),
        "mm_series_for_X_a_plus_b_y_plus_c_y2": str(sp.series(on_bg, Y, 0, 2).removeO()),
        "pole_coefficient": str(sp.simplify(sp.limit(on_bg * Y, Y, 0))),
        "nu_prime_at_throat": str(sp.diff(rep[n0], Y).subs(Y, 0)),
    }


def dependence_item(item: tuple[str, list[sp.Expr]]) -> dict[str, bool]:
    """Whether one coefficient is the same at every closure, and whether it is affine in C through all of them."""
    name, values = item
    cs = [sp.Rational(c_s) for c_s in CLOSURES]
    e0, e1 = values[0], values[1]
    slope = (e1 - e0) / (cs[1] - cs[0])
    return {
        f"{name}_affine_in_C": all(
            sp.simplify(v - e0 - slope * (c - cs[0])) == 0 for v, c in zip(values, cs, strict=True)
        ),
        f"{name}_free_of_C": all(sp.simplify(v - e0) == 0 for v in values),
    }


def closure_dependence(raw: list[tuple[sp.Expr, ...]]) -> dict[str, bool]:
    """Whether c2 and d are the same at every closure, and c1 and c0 affine in C through all of them."""
    names = ("c2", "c1", "c0", "d")
    items = [(name, [r[j] for r in raw]) for j, name in enumerate(names)]
    out: dict[str, bool] = {}
    for part in cws.ordered_map(dependence_item, items, min_items=1):
        out.update(part)
    return out


def build() -> dict[str, Any]:
    raw = cws.ordered_map(raw_coefficients, list(CLOSURES), min_items=1)
    rows = cws.ordered_map(even_operator, list(zip(CLOSURES, raw, strict=True)), min_items=1)
    dep = closure_dependence(raw)
    require(dep["c2_free_of_C"] and dep["d_free_of_C"], f"c2 or d depends on the closure: {dep}")
    require(dep["c1_affine_in_C"] and dep["c0_affine_in_C"], f"c1 or c0 is not affine in C: {dep}")
    for row in rows:
        require(row["remainder_even_part"] == "0", f"c1/c2 + 2/y has an even part at {row['closure']}")
        require(row["weight_ratio_minus_closed_form"] == "0", f"-d/c2 differs from 4y^2/3 + 16/9 at {row['closure']}")
    gauge = comoving_constraint()
    require(gauge["pole_coefficient"] == "b/2", f"pole of the g_yy perturbation: {gauge['pole_coefficient']}")
    return {"omega": str(OMEGA), "closure_dependence": dep, "even_operator": rows, "comoving_constraint": gauge}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    rec = build()
    if args.self_test:
        print("self-test ok")
        return
    require(args.out is not None, "--out FILE or --self-test")
    args.out.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    print(json.dumps(rec, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
