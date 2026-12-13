"""Exact controls for the comparisons in outer-connection-limits.md."""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from math import factorial
from pathlib import Path
from typing import Any

import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402


def check_degree(item: tuple[Any, Any, Any, int]) -> None:
    num, ceiling, c, degree = item
    q = sp.Poly(num.nth(degree), c)
    if q.degree() != 2 or q.LC() <= 0 or q.discriminant() >= 0:
        raise AssertionError(f"lower bound at degree {degree}")
    bound = ceiling.nth(degree)
    if bound.diff(c, 2) >= 0 or min(bound.subs(c, sp.Rational(16, 5)), bound.subs(c, 10)) < 0:
        raise AssertionError(f"upper bound at degree {degree}")


def check_global_potential_majorant() -> None:
    data = (HERE / "outer-potential-exact.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != "e0fe9386a7358f9453c0a29363bde3aeaed70f9a815c931fab428614a422c260":
        raise AssertionError("review the new rational input before parsing")
    x, c = sp.symbols("rho C", positive=True)
    v = sp.sympify(json.loads(data)["V_rho"], locals={"rho": x, "C": c})
    tail = sp.Rational(23, 4) + (c - 4) ** 2 / 64
    den = 576 * (x + 1) ** 2 * (3 * x + 4) ** 2
    num = sp.Poly(sp.cancel(den * x * (tail - x**2 * v)), x)
    ceiling = sp.Poly(sp.Rational(1033, 72) * den - num.as_expr(), x)
    if num.degree() != 4 or num.nth(0) != 0 or ceiling.degree() != 4 or ceiling.nth(0) <= 0:
        raise AssertionError("orders of the two sign tests")
    ordered_map(check_degree, [(num, ceiling, c, degree) for degree in range(1, 5)], min_items=1)
    if ceiling.nth(4).subs(c, 10) != 0:
        raise AssertionError("lost the sharp limiting case")


def check_inward_series() -> None:
    m = Fraction(1033, 72)
    c = Fraction(10646, 10000)
    if c * c < Fraction(17, 15) or m / 10 <= 1:
        raise AssertionError("amplitude majorant or radius-five control")
    a = m * c / 10
    terms = [a**n / (factorial(n) * factorial(n + 1)) for n in range(1, 10)]
    ratio = a / (10 * 11)
    if sum(terms[:-1]) + terms[-1] / (1 - ratio) >= 1:
        raise AssertionError("radius-ten correction disk reaches minus one")


def check_whittaker_zero() -> None:
    mu_squared = Fraction(105, 16)
    if not Fraction(5, 2) ** 2 < mu_squared < (Fraction(5, 2) + Fraction(1, 15)) ** 2:
        raise AssertionError("the denominator pole leaves the tested interval")


def check_quoted_radii_against_retained_endpoint() -> None:
    bracket = json.loads((HERE / "threshold-wronskian.json").read_bytes())["bracket"]
    track = json.loads((HERE / "continuation.json").read_bytes())["track"]
    (point,) = [v for segment in track for v in segment["rows"] if v["c"] == "105/32"]
    a, b = map(Fraction, point["s2"])
    if Fraction(105, 32) - Fraction(bracket["hi"]) <= Fraction(42, 10000) or abs(a) <= Fraction(11, 10000):
        raise AssertionError("quoted scales now cover an endpoint")
    edge = Fraction(7, 10000)
    if a >= 0 or b <= 0 or a * a + b * b >= (2 * edge**2 - a) ** 2:
        raise AssertionError("the retained point is outside the open strip before the left edge")


if __name__ == "__main__":
    check_global_potential_majorant()
    check_inward_series()
    check_whittaker_zero()
    check_quoted_radii_against_retained_endpoint()
    print("Potential, series, connection zero and endpoint controls pass.")
