"""Validated even-mode impedance on a rotated radius."""

from __future__ import annotations

from typing import Any

from flint import acb, acb_poly, arb


def equation(c: Any, z: Any, x: Any) -> tuple[Any, Any]:
    den = 576 * (x + 1) ** 2 * (3 * x + 4) ** 2
    num = (
        2880
        + (576 * c + 14208) * x
        + (144 * c**2 - 912 * c + 55936) * x**2
        + (216 * c**2 - 1872 * c + 75456) * x**3
        + (81 * c**2 - 648 * c + 31104) * x**4
    )
    if isinstance(z, int) and z == 0:
        return den, num
    return den, num + den * z * (x * x * (arb(1) / 3) + x * (arb(4) / 9))


def throat(c: Any, z: Any, x: Any, p: int, n: int) -> tuple[Any, Any]:
    # The indicial gap bounds the normalized recurrence beyond degree n.
    den, num = equation(c, z, acb_poly([0, x]))
    a = arb(p) / 4
    terms = [acb(1)]
    for k in range(1, n + 1):
        terms.append(
            sum((num[j] - den[j] * (k - j + a) * (k - j + a - 1)) * terms[k - j] for j in range(1, min(k, 6) + 1))
            / (den[0] * k * (k + 2 * a - 1))
        )
    ratio = sum((abs(den[j]) * 2 + abs(num[j]) * 2 / n**2) * arb(3) ** j for j in range(1, 7)) / abs(den[0])
    if not ratio < 1:
        raise ArithmeticError("throat recurrence")
    tail = sum(abs(terms[n - j]) * arb(3) ** (-j) for j in range(6))
    error = arb(0, tail * (n + 5))
    scale = x**a
    return tuple(
        scale * (value + acb(error, error)) for value in (sum(terms), sum((k + a) * v for k, v in enumerate(terms)))
    )


def step(c: Any, z: Any, x: Any, h: Any, n: int) -> tuple[Any, ...]:
    # w runs from 0 to 1. The input columns use x u' and u.
    scale = acb_poly([1, h])
    den, num = equation(c, z, x * scale)
    den = den * scale**2
    num = num * h**2
    d = [den[j] / den[0] for j in range(7)]
    b = [num[j] / den[0] for j in range(7)]
    size = (1 + sum(abs(v) for v in b)).sqrt()
    factor = size.exp() / abs(den[0]) * (1 + h) / h

    def column(a: list[Any]) -> tuple[Any, Any]:
        second: list[Any] = []
        for k in range(n):
            f = sum(b[j] * a[k - j] for j in range(min(6, k) + 1)) - sum(
                d[j] * second[k - j] for j in range(1, min(6, k) + 1)
            )
            second.append(f.mid())
            a.append((f / ((k + 1) * (k + 2))).mid())
        poly = acb_poly(a)
        rem = sum(abs(t) for t in (poly.derivative().derivative() * den - poly * num).coeffs())
        err = arb(0, rem * factor)
        return sum(a) + acb(err, err), poly.derivative()(1) + acb(err, err)

    u, v = column([acb(1), acb(0)])
    r, s = column([acb(0), acb(h)])
    return u, r, v * (1 + h) / h, s * (1 + h) / h


def impedance(c: Any, z: Any) -> Any:
    c, z = acb(c), acb(z)
    d = acb(1) if z.real > 0 else acb(8, -15) / 17
    if not (
        c.imag == 0
        and c.real > 3
        and c.real < 11
        and (z * d * d).real > 0
        and ((z * d).real > 0 or (z * d).real ** 2 < 3 * (z * d * d).real)
    ):
        raise ArithmeticError("ray coercivity")
    x = d / 32
    e, g = throat(c, z, x, -1, 38)
    r, j = throat(c, z, x, 5, 38)
    while not abs(z) * abs(x) ** 2 > 1521:
        h = arb(3) / 8
        a, b, f, k = step(c, z, x, h, 96)
        e, g = a * e + b * g, f * e + k * g
        r, j = a * r + b * j, f * r + k * j
        x *= 1 + h
    den = j - r / 2
    energy = (den * r.conjugate()).real
    if not energy > 0:
        raise ArithmeticError("regular column")
    error = arb(0, 9 * abs(x) / (4 * energy))
    return -3 * (g - e / 2) / (2 * den) + acb(error, error)
