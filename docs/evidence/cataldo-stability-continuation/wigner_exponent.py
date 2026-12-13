"""Check the diagonal resonance of the full Cataldo tail."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

import sympy as sp
from flint import arb, ctx
from impedance import equation


def require(ok: bool, label: str) -> None:
    if not ok:
        raise ArithmeticError(label)


def resonance(mu: Any, a: Any, b: Any, c: Any, h: Any) -> Any:
    """Solve (D^2 + 2 mu D) P = U P through the first diagonal forcing."""
    base = mu**2 - sp.Rational(1, 4)
    u = b - 2 * base * h
    v = c - 3 * b * h + 3 * base * h**2
    p10 = u / (1 - 2 * mu)
    p20 = (v + u * p10) / (4 * (1 - mu))
    p02 = 1 / (4 * (1 + mu))
    p12 = (a + p10 + u * p02) / (1 + 2 * mu)
    return (-a * h + a * p10 + p20 + v * p02 + u * p12) / mu


def check() -> None:
    x, t, C, m, a, b, c, h = sp.symbols("x t C m a b c h")
    den, num = equation(C, 0, x)
    z = sp.Symbol("z")
    # Use exact rational constants for the same energy polynomial as the interval solver.
    with patch("impedance.arb", sp.Rational):
        full_den, full_num = equation(C, z, x)
    require(sp.expand(den - 576 * (x + 1) ** 2 * (3 * x + 4) ** 2) == 0, "exterior poles")
    energy = sp.cancel(full_num / full_den - num / den)
    require(sp.expand(energy - z * (x**2 / 3 + 4 * x / 9)) == 0, "energy polynomial")
    tail = sp.cancel((num / den).subs(x, 1 / t)).series(t, 0, 3).removeO().expand()
    square = 6 + (C - 4) ** 2 / 64
    b3 = -sp.Rational(121, 9) + 2 * C / 9 - C**2 / 32
    b4 = sp.Rational(2014, 81) - 43 * C / 216 + 3 * C**2 / 64
    require(sp.expand(tail - square + sp.Rational(1, 4) - b3 * t - b4 * t**2) == 0, "rational tail")
    scale = 2 * m * (m**2 - 1) * (4 * m**2 - 1)
    gamma = (-(4 * m**2 - 1) * c - 4 * (m**2 - 1) * a * b + 3 * b**2) / scale
    require(sp.cancel(resonance(m, a, b, c, h) - gamma) == 0, "translation invariance")
    alternate = gamma + (2 * m**2 - 2) * b**2 / scale
    # A translated inverse square with constant energy has an unchanged Bessel index.
    base = m**2 - sp.Rational(1, 4)
    pole = {a: 0, b: -2 * base * h, c: 3 * base * h**2}
    require(sp.cancel(gamma.subs(pole)) == 0, "translated inverse square")
    require(sp.cancel(alternate.subs(pole)) != 0, "competing numerator")
    raw = Path(__file__).with_name("threshold-wronskian.json").read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == "6f39142f52aa124dc4eccfda91718b9167abdd42409325f3647636f1e0cb3860",
        "neutral source",
    )
    bracket = json.loads(raw)["bracket"]
    with ctx.workprec(160):
        lo, hi = arb(bracket["lo"]), arb(bracket["hi"])
        require(lo < hi, "ordered bracket")
        value = lo.union(hi)
        mu = (6 + (value - 4) ** 2 / 64).sqrt()
        require(2 * mu > arb("4.90") and 2 * mu < arb("4.91"), "indicial gap")
        cube = -arb(121) / 9 + 2 * value / 9 - value**2 / 32
        quartic = arb(2014) / 81 - 43 * value / 216 + 3 * value**2 / 64
        shift = 2 * cube / (4 * mu**2 - 1)
        result = (-4 * shift / 3 - (quartic - 3 * cube * shift / 2) / (2 * (mu**2 - 1))) / mu
        require(cube < 0, "distinct quadratic predictions")
        require(abs(result - arb("0.5135528364720")) < arb("1e-13"), "neutral exponent")
        require(abs(-result / 3 + arb("0.1711842788240")) < arb("4e-14"), "relative width")
        print("gamma", result, "relative width coefficient", -result / 3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    check()
