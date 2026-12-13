"""Exact coefficient and tail checks for the rotated Cataldo equation."""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from math import factorial
from pathlib import Path
from typing import Any

import sympy as sp
from flint import arb, ctx
from impedance import equation, impedance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ArithmeticError(reason)


def static(item: tuple[int, int, int, int]) -> None:
    a, b, r, length = item
    t, c = sp.symbols("t c", real=True)
    x = t * (a - b * sp.I) / r
    den, num = equation(c, 0, x)
    square = sp.expand(den * sp.conjugate(den))
    real = sp.re(sp.expand(num * sp.conjugate(den)))
    u = t / (t + length)
    bounds = [sp.Rational(1, 2) if length else sp.Rational(1, 10)]
    if length:
        bounds.append((sp.Rational(3, 4) + 3 * u / 2) ** 2 - 3 * u * (1 - u) / 2)
    for bound in bounds:
        poly = sp.Poly(sp.cancel((real + (sp.Rational(1, 4) - bound) * square) * (t + length) ** 2), t)
        for k in (3, 6, 9):
            controls: list[list[Any]] = [[], [], []]
            for h in poly.all_coeffs():
                p = sp.Poly(h, c)
                require(p.degree() <= 2, "stiffness degree")
                controls[0].append(p.eval(k))
                controls[1].append(p.eval(k) + sp.Rational(3, 2) * p.diff().eval(k))
                controls[2].append(p.eval(k + 3))
            for row in controls:
                for _ in range(129):
                    if min(row) >= 0:
                        break
                    row = [v + w for v, w in zip([0, *row], [*row, 0], strict=True)]
                require(min(row) >= 0, f"static {item} {k}")


def coefficients() -> None:
    raw = (HERE / "outer-potential-exact.json").read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == "e0fe9386a7358f9453c0a29363bde3aeaed70f9a815c931fab428614a422c260",
        "potential digest",
    )
    x, c = sp.symbols("rho C", positive=True)
    v = sp.sympify(json.loads(raw)["V_rho"], locals={"rho": x, "C": c})
    den, num = equation(c, 0, x)
    require(sp.cancel(x * x * v * den - num) == 0, "potential")
    require(sp.cancel((x * x * v).diff(x)).subs(x, 0) == c / 16 + sp.Rational(43, 96), "linear correction")
    ordered_map(static, [(1, 0, 1, 4), (3, 4, 5, 4), (8, 15, 17, 8), (0, 1, 1, 0)], min_items=1)


def transverse(r: Fraction) -> tuple[int, Fraction]:
    if not 0 <= r <= Fraction(3, 4):
        raise ValueError("scaled frequency")
    a = Fraction(1033, 72) * r * Fraction(1415, 1000)
    for n in range(2, 17):
        first = Fraction(n, factorial(n) * factorial(n + 1)) * a**n
        ratio = a / (n * (n + 2))
        if ratio >= 1:
            continue
        tail = first / (1 - ratio)
        if tail < Fraction(1, 10**6):
            return n - 1, 25_000_000 * tail / (1 - 52501 * tail)
    raise ArithmeticError("transverse remainder")


def real_sign(pair: tuple[int, int]) -> None:
    c, sign = pair
    ctx.prec = 192
    z = arb(49) / 10**8 if c != 3200000 else arb(4)
    value = impedance(arb(c) / 10**6, z)
    require(value.real * sign > 0 and value.imag.contains(0), "real crossing")


if __name__ == "__main__":
    coefficients()
    transverse(Fraction(3, 4))
    ordered_map(real_sign, [(3277020, -1), (3277021, 1), (3200000, 1)], min_items=1)
    print("Static comparisons, transverse bound and real edge signs pass.")
