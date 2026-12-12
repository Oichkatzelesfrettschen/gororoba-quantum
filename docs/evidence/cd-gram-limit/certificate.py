"""Replay seven rational moment limits and integer path diagnostics without sampling."""

import argparse
import json
from fractions import Fraction
from pathlib import Path

import moments
import strata
import sympy as sp

EXPECTED = [
    Fraction(x) for x in ("1", "1", "2", "5", "2216/155", "87970/1953", "63332348/413385", "5019681961/9035415")
]


def integral(m: list[Fraction], edge: int) -> Fraction:
    q = [0, 2, -3, 1]
    return sum((a * b * (m[i + j + 1] - edge * m[i + j]) for i, a in enumerate(q) for j, b in enumerate(q)), Fraction())


def validate(m: list[Fraction]) -> None:
    if integral(m, 4) <= 0:
        raise ValueError("support witness failed")
    if m != EXPECTED or integral(m, 4) != Fraction(197991253, 63247905):
        raise ValueError("moment mismatch")


def direct_word(first: int) -> int:
    from itertools import product

    signs = [[strata.cd_sign(16, i, j) for j in range(16)] for i in range(16)]
    total = 0
    for a, b, c, start in product(range(16), repeat=4):
        vertex = start
        sign = 1
        for i, label in enumerate((c, b, a, first) * 2):
            sign *= signs[label][vertex if i % 2 == 0 else vertex ^ label]
            vertex ^= label
        total += sign
    return total


def edge_interval(m: list[Fraction]) -> list[str]:
    x = sp.Symbol("x")
    base = sp.Matrix(4, 4, lambda i, j: m[i + j])
    shifted = sp.Matrix(4, 4, lambda i, j: m[i + j + 1])
    poly = sp.Poly((x * base - shifted).det(), x)
    lo, hi = sp.Rational("4.393300"), sp.Rational("4.393301")
    if not base.is_positive_definite or poly.count_roots(lo, hi) != 1 or poly.count_roots(hi, sp.oo) != 0:
        raise ArithmeticError("edge interval")
    return [str(lo), str(hi)]


def self_test() -> None:
    validate(EXPECTED)
    if strata.pencil_dimensions() != (7, 4, 10):
        raise ArithmeticError("compression dimensions")
    for bad in (EXPECTED[:-1] + [EXPECTED[-1] - 4], [Fraction(x) for x in [1, 1, 2, 5, 14, 42, 132, 429]]):
        try:
            validate(bad)
        except ValueError as exc:
            if str(exc) != "support witness failed":
                raise
        else:
            raise ArithmeticError("accepted nonpositive witness")
    if moments.limit((0, 1, 0, 1)) != 0 or moments.limit((0, 1, 1, 0)) != 1:
        raise ArithmeticError("parity controls")
    wrong = EXPECTED[:-1] + [EXPECTED[-1] + 1]
    try:
        validate(wrong)
    except ValueError as exc:
        if str(exc) != "moment mismatch":
            raise
    else:
        raise ArithmeticError("wrong positive witness")
    direct = sum(moments.parallel.ordered_map(direct_word, list(range(16))))
    if moments.limit((0, 1, 2, 3) * 2, 4) != Fraction(direct, 16**5):
        raise ArithmeticError("finite crossing sign")
    for k in range(1, 6):
        if moments.moment(k) != EXPECTED[k]:
            raise ArithmeticError("lower moments")


def build_result() -> dict[str, object]:
    m = [Fraction(1)] + [moments.moment(k) for k in range(1, 8)]
    validate(m)
    weighted = [4 * m[i] - m[i + 1] for i in range(1, 6)]
    a, b, c, d, e = weighted
    determinant = a * c * e + 2 * b * c * d - a * d * d - e * b * b - c**3
    if determinant != Fraction(12118769228, 1877067604125):
        raise ArithmeticError("sixth moment determinant")
    ratio = 4 * integral(m, 0) / (integral(m, 0) - integral(m, 4))
    if ratio != Fraction(4448554021, 1062640692):
        raise ArithmeticError("weighted mean")
    counts = strata.census()
    if counts != {0: 342, 4: 168, 8: 168, 12: 252}:
        raise ValueError("two-term histogram")
    pencil = strata.pencil_dimensions()
    if pencil != (7, 4, 10):
        raise ArithmeticError("pencil dimensions")
    return dict(
        pencil=pencil,
        edge_interval=edge_interval(m),
        weighted_mean=str(ratio),
        determinant=str(determinant),
        moments=list(map(str, m)),
        witness=str(integral(m, 4)),
        two_term=counts,
        paths=strata.paths(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        args.check = Path(__file__).with_name("record.json")
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        if args.check.read_bytes() != data:
            raise ValueError("record differs")
    else:
        with args.out.open("xb") as handle:
            handle.write(data)


if __name__ == "__main__":
    main()
