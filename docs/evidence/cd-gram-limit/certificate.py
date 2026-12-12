"""Replay seven rational moment limits and integer path diagnostics without sampling."""

import argparse
import json
from fractions import Fraction
from pathlib import Path

import moments
import strata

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
    for k in range(1, 5):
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
    return dict(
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
        return
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        if args.check.read_bytes() != data:
            raise ValueError("record differs")
    else:
        with args.out.open("xb") as handle:
            handle.write(data)


if __name__ == "__main__":
    main()
