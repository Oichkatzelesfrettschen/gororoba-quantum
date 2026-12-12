"""Check exact recursive quartics and rational consequences of seven supplied moments."""

import argparse
import hashlib
import json
from fractions import Fraction
from math import factorial
from pathlib import Path

from edge import base


def witness(dim: int) -> tuple[int, int]:
    terms = {1: 1}
    h = 8
    while h < dim:
        terms.update({h + (i ^ (h // 2)): v * base.cd_sign(h, h // 2, i) for i, v in terms.items()})
        h *= 2

    def trace(coefficients: dict[int, int]) -> int:
        rows: list[dict[int, int]] = [{} for _ in range(dim)]
        for j in range(dim):
            for i, v in coefficients.items():
                rows[i ^ j][j] = v * base.cd_sign(dim, i, j)
        entries: dict[tuple[int, int], int] = {}
        for row in rows:
            for j, u in row.items():
                for k, v in row.items():
                    entries[j, k] = entries.get((j, k), 0) + u * v
        return sum(x * x for x in entries.values())

    actual = Fraction(trace(terms), sum(x * x for x in terms.values()) ** 2)
    base.require(actual == Fraction(dim**2 + 32, 12) and trace({0: 1}) == dim, "recursive quartic")
    return dim, int(actual)


def tail(m: list[Fraction]) -> dict[str, str]:
    base.require(len(m) == 8 and m[:6] == [1, 1, 2, 5, Fraction(2216, 155), Fraction(87970, 1953)], "moment controls")

    base.require(m[6:] == [Fraction(63332348, 413385), Fraction(5019681961, 9035415)], "upper moments")

    def integrate(q: list[int], shift: int) -> Fraction:
        return sum((a * b * m[i + j + shift] for i, a in enumerate(q) for j, b in enumerate(q)), Fraction())

    q = [0, 2, -3, 1]
    w = integrate(q, 1) - 4 * integrate(q, 0)
    base.require(w == Fraction(197991253, 63247905), "seventh moment witness")
    base.require(Fraction(9, 10**10) ** 16 >= w**23 / factorial(23) ** 7 > Fraction(8, 10**10) ** 16, "tail bracket")
    p = [-55, 504, -528, 128]
    denominator = integrate(p, 0)
    base.require(denominator > 0, "zero polynomial norm")
    ratio = integrate(p, 1) / denominator
    base.require(ratio == Fraction(25632403303537, 5834732808609) > Fraction(4393, 1000), "support bound")
    return dict(integral=str(w), ratio=str(ratio))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("moments", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    payload = args.moments.read_bytes()
    base.require(
        hashlib.sha256(payload).hexdigest() == "d89bd318621796c1aea420a9a9dc7518728b7b1ebb4cb6849830da2f9c0e58bc",
        "moment record digest",
    )
    moments = list(map(Fraction, json.loads(payload)["moments"]))
    result = tail(moments)
    if args.self_test:
        for index in (6, 7):
            mutant = moments.copy()
            mutant[index] -= 4
            try:
                tail(mutant)
            except RuntimeError as exc:
                if str(exc) == "upper moments":
                    continue
                raise
            raise RuntimeError("mutated moment escaped")
        return
    values = base.parallel.ordered_map(witness, [8, 16, 32, 64, 128, 256], min_items=1)
    data = dict(tail=result, quartics=values)
    raw = (json.dumps(data, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        base.require(args.check.read_bytes() == raw, "bounds replay")
    else:
        args.out.write_bytes(raw)


if __name__ == "__main__":
    main()
