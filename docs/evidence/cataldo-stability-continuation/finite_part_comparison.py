"""Check the rational inequalities and finite-part constants used in finite-part-comparison.md."""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def check_trial(item: tuple[Any, Any]) -> None:
    coeff, c = item
    q = sp.Poly(coeff, c)
    require(q.degree() == 2 and q.LC() > 0 and q.discriminant() < 0, "trial quadratic")


def check_stiffness(item: tuple[Any, Any]) -> None:
    coeff, c = item
    require(sp.Poly(coeff, c).degree() <= 1 and coeff.diff(c) <= 0 and coeff.subs(c, 10) > 0, "stiffness bound")


def check_primitive(item: tuple[Any, ...]) -> None:
    x, z, trial, factor, pole, constant, primitive = item
    integrand = sp.cancel((factor * trial**2).subs(x, z**2) * 2 * z)
    require(sp.cancel(primitive.diff(z) - integrand) == 0, "primitive")
    value = sp.limit(primitive, z, sp.oo) - sp.limit(primitive + pole / z, z, 0, dir="+")
    require(value == constant, "finite part")


def main() -> None:
    raw = (HERE / "outer-potential-exact.json").read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == "e0fe9386a7358f9453c0a29363bde3aeaed70f9a815c931fab428614a422c260",
        "potential input changed",
    )
    data = json.loads(raw)
    x, c, z = sp.symbols("x C z", positive=True)
    v = sp.sympify(data["V_rho"], locals={"rho": x, "C": c})
    weight = sp.sympify(data["A"], locals={"r": x + 1})
    require(sp.cancel(weight - (3 * x + 4) / (9 * x)) == 0, "spectral weight")
    den = 576 * x**2 * (1 + x) ** 2 * (3 * x + 4) ** 2
    trial = x ** sp.Rational(-1, 4) / (1 + x)
    a = sp.Poly(sp.cancel(den * (v - trial.diff(x, 2) / trial) / x), x)
    b = sp.Poly(sp.cancel(den * (1 / (16 * x) - v.diff(c)) / x**2), x)
    require(a.degree() == b.degree() == 3, "unexpected order")
    ordered_map(check_trial, [(coeff, c) for coeff in a.all_coeffs()[:-1]], min_items=1)
    require(a.nth(0) == 576 * c - 480 and a.nth(0).subs(c, sp.Rational(16, 5)) > 0, "linear term")
    require(a.nth(0).subs(c, 0) < 0, "trial negative control")
    ordered_map(check_stiffness, [(coeff, c) for coeff in b.all_coeffs()], min_items=1)
    require(b.nth(0).subs(c, 11) < 0, "stiffness negative control")
    cases = [
        (weight, sp.Rational(8, 9), -sp.pi / 2, -8 / (9 * z) - sp.atan(z) - z / (9 * (1 + z**2))),
        (1 / (16 * x), sp.Rational(1, 8), -3 * sp.pi / 32, -1 / (8 * z) - 3 * sp.atan(z) / 16 - z / (16 * (1 + z**2))),
    ]
    ordered_map(check_primitive, [(x, z, trial, *case) for case in cases], min_items=1)
    raw_threshold = (HERE / "threshold-wronskian.json").read_bytes()
    require(
        hashlib.sha256(raw_threshold).hexdigest() == "6f39142f52aa124dc4eccfda91718b9167abdd42409325f3647636f1e0cb3860",
        "threshold input changed",
    )
    threshold = json.loads(raw_threshold)
    bracket = threshold["bracket"]
    require(Fraction(16, 5) < Fraction(bracket["lo"]) < Fraction(bracket["hi"]) < Fraction(105, 32), "bracket")
    require(bracket["sign_lo"] == -1 and threshold["disk"]["zeros"] == 1, "orientation or multiplicity")
    left, mid, right = threshold["controls"]
    require(Fraction(bracket["hi"]) < Fraction(mid["C"]) < Fraction(105, 32) and mid["W_real"][0] > 0, "upper control")
    require(left["C"] == "16/5" and left["W_real"][1] < 0 and right["C"] == "10" and right["W_real"][0] > 0, "signs")
    print("Both coefficient comparisons, negative controls, finite parts and threshold inputs pass.")


if __name__ == "__main__":
    main()
