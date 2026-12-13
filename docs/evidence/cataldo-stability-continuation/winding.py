"""Check a Chebyshev cover of the Cataldo pair by interval arithmetic."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from flint import acb, acb_poly, arb, ctx
from impedance import impedance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

N = 42


def require(condition: bool, label: str) -> None:
    if not condition:
        raise ArithmeticError(label)


def evaluate(data: tuple[str, str, list[list[str]], int]) -> tuple[str, str, str, str]:
    ctx.prec = 192
    a, b, coeff, j = data
    mid, width, p, scale = parameters(a, b, coeff)
    t = (arb(2 * j + 1) / (2 * N)).cos_pi()
    c = mid + width * t
    z = p(t)
    h = scale / 10**8
    require(z.real + h < 0, "rotated samples")
    f = impedance(c, z)
    g = (impedance(c, z + h) - f) / h
    return tuple(str(x) for x in (f.real, f.imag, g.real, g.imag))  # type: ignore[return-value]


def parameters(a: str, b: str, coeff: list[list[str]]) -> tuple[Any, ...]:
    mid = (arb(a) + arb(b)) / 2
    width = (arb(b) - arb(a)) / 2
    x = acb_poly([0, 1])
    prev = acb_poly([1])
    cur = x
    p = acb_poly([acb(*coeff[0])])
    for pair in coeff[1:]:
        p += cur * acb(*pair)
        prev, cur = cur, 2 * x * cur - prev
    return mid, width, p, abs(acb(*coeff[0]))


def check_angle(data: tuple[str, str, list[list[str]], int, int]) -> None:
    ctx.prec = 192
    a, b, coeff, ring, j = data
    mid, width, p, scale = parameters(a, b, coeff)
    rho, r = (arb("3.5"), scale / 10**8) if ring == 0 else (arb("1.02"), scale / 10)
    d = acb(8, -15) / 17
    angle = arb(2 * j + 1, 1) / 256
    t = acb((rho + 1 / rho) * angle.cos_pi(), (rho - 1 / rho) * angle.sin_pi()) / 2
    c = mid + width * t
    z = p(t)
    lead = (z * d * d).real - r
    loss = abs((z * d).real) + r
    require(c.real > 3 and c.real < 11 and abs(c.imag) < 1 and abs(z) + r < 3, "outer domain")
    require(lead > 0 and (arb("0.4") - abs(c.imag) / 2) * 27 * lead > 4 * loss**2, "energy margin")
    if rho < 2:
        require(abs(c.imag) < scale and abs(z) + r < 2 * scale, "inner domain")


def check_edge(data: tuple[str, str, list[list[str]], int]) -> int:
    ctx.prec = 192
    a, b, coeff, j = data
    _, _, p, scale = parameters(a, b, coeff)
    radius = scale / 10**10
    edge = arb(7) / 10000
    t = arb(2 * j - 127, 1) / 128
    z = p(t) + acb(arb(0, radius), arb(0, radius))
    require(z.real < 0 and z.imag > 0 and abs(z) < 3, "physical root")
    test = z.imag**2 - 4 * edge**2 * (edge**2 - z.real)
    if test < 0:
        return -1
    elif test > 0:
        return 1
    else:
        dz = p.derivative()(t) + acb(arb(0, 10000 * radius), arb(0, 10000 * radius))
        require(2 * z.imag * dz.imag + 4 * edge**2 * dz.real > 0, "transversality")
        return 0


def cosine_weight(data: tuple[list[tuple[str, str]], int, int]) -> str:
    ctx.prec = 192
    values, constant, k = data
    value: Any = sum(acb(x, y) * (arb(k * (2 * j + 1)) / (2 * N)).cos_pi() for j, (x, y) in enumerate(values)) / N
    return str(abs(value - constant) if k == 0 else 2 * abs(value) * arb("1.02") ** k)


def norm(data: list[tuple[str, str]], constant: int) -> Any:
    weights = ordered_map(cosine_weight, [(data, constant, k) for k in range(N)], min_items=1)
    return sum(arb(v) for v in weights)


def sample_row(a: str, b: str, coeff: list[list[str]]) -> list[Any]:
    return ordered_map(evaluate, [(a, b, coeff, j) for j in range(N)], min_items=1)


def certify(a: str, b: str, coeff: list[list[str]]) -> str:
    mid, width, p, scale = parameters(a, b, coeff)
    require(p.degree() <= 9 and width > 0 and scale > arb("0.001") and scale < 2, "predictor")
    ordered_map(check_angle, [(a, b, coeff, ring, j) for ring in range(2) for j in range(256)], min_items=1)
    samples = sample_row(a, b, coeff)
    error = 8 * 10**6 * (arb("1.02") / arb("3.5")) ** N
    radius = scale / 10**10
    defect = norm([(x, y) for x, y, _, _ in samples], 0) + error
    spread = norm([(x, y) for _, _, x, y in samples], 2) + 2 * error * 10**8 / scale
    require(defect < radius / 2 and spread < 1, f"Rouche {a} {defect} {spread}")
    edge = arb(7) / 10000
    if a == "3.28125":
        require(abs(p(-1) - acb("-0.00111833070853", "6.27441e-10")) + radius < arb("1e-12"), "Newton endpoint")
    sides = ordered_map(check_edge, [(a, b, coeff, j) for j in range(128)], min_items=1)
    if all(x == -1 for x in sides):
        return "left"
    if all(x == 1 for x in sides):
        return "right"
    require(sides[0] == -1 and sides[-1] == 1 and -1 not in sides[sides.index(1) :], "crossing")
    for point, sign in (("4.21044", -1), ("4.21045", 1)):
        y = (arb(point) - mid) / width
        require(abs(y) < 1, "crossing bracket")
        z = p(y) + acb(arb(0, radius), arb(0, radius))
        require(sign * (z.imag**2 - 4 * edge**2 * (edge**2 - z.real)) > 0, "crossing sign")
    return "crossing"


def main() -> None:
    ctx.prec = 192
    last = "3.28125"
    states = []
    for line in (HERE / "impedance-cover.txt").read_text().splitlines():
        a, b, coeff = json.loads(line)
        require(a == last, "gap")
        state = certify(a, b, coeff)
        print(a, b, state, flush=True)
        states.append(state)
        last = b
    require(
        last == "10.0"
        and states.count("crossing") == 1
        and states == sorted(states, key=["left", "crossing", "right"].index),
        "cover",
    )


if __name__ == "__main__":
    main()
