"""Counts of the k-potents x^k = x of the Cayley-Dickson algebras of dimension 4 and 8 over F_3, F_5 and F_7."""

from __future__ import annotations

import argparse
import json
import sys
from math import gcd, log
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))

from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

SCHEMA = "cd-potent-counts-v1"
DIMENSIONS = (4, 8)
FIELDS = (3, 5, 7)
EXPONENTS = tuple(range(2, 10))
CHUNK = 1 << 18


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def sign_table(dim: int, flipped: bool = False) -> np.ndarray:
    table = np.array([[cd_sign(dim, i, j) for j in range(dim)] for i in range(dim)], dtype=np.int64)
    if flipped:
        table[1, 2] = -table[1, 2]
    return table


def formula(dim: int, q: int, k: int) -> int:
    """The count for an odd prime power q, from the factorization of t^k - t over F_q."""
    p = next(d for d in range(2, q + 1) if q % d == 0)
    require(p > 2 and p ** round(log(q, p)) == q, f"{q} is an odd prime power")
    g, big = gcd(k - 1, q - 1), gcd(k - 1, q * q - 1)
    main, half = q ** (dim - 2), q ** (dim // 2 - 1)
    double = g if (k - 1) % p == 0 else 0
    return (g + 1) + (main + half) * (g + 1) * g // 2 + (main - half) * (big - g) // 2 + (main - 1) * double


def chunk_counts(item: tuple[int, int, bool, int]) -> list[int]:
    """The number of x with x^k = x for each exponent, among the CHUNK elements from index start."""
    dim, q, flipped, start = item
    table = sign_table(dim, flipped)
    index = np.arange(start, min(start + CHUNK, q**dim), dtype=np.int64)
    x = np.stack([index // q**i % q for i in range(dim)])
    power = x
    totals = []
    for _ in EXPONENTS:
        product = np.zeros_like(x)
        for i in range(dim):
            for j in range(dim):
                product[i ^ j] += table[i, j] * x[i] * power[j]
        power = product % q
        totals.append(int(np.count_nonzero((power == x).all(axis=0))))
    return totals


def counts(cases: list[tuple[int, int, bool]]) -> list[list[int]]:
    """The counts of each case (dimension, q, flipped table), by enumeration of all q^dimension elements."""
    items = [(*case, start) for case in cases for start in range(0, case[1] ** case[0], CHUNK)]
    totals = {case: [0] * len(EXPONENTS) for case in cases}
    for item, part in zip(items, ordered_map(chunk_counts, items, min_items=2), strict=True):
        totals[item[:3]] = [a + b for a, b in zip(totals[item[:3]], part, strict=True)]
    return [totals[case] for case in cases]


def build() -> dict:
    main = [(dim, q, False) for dim in DIMENSIONS for q in FIELDS]
    cases = main + [(4, q, True) for q in FIELDS]
    rows = [
        {"dimension": dim, "q": q, "k": k, "count": count, "formula": formula(dim, q, k)}
        for (dim, q, _), totals in zip(cases, counts(cases), strict=True)
        for k, count in zip(EXPONENTS, totals, strict=True)
    ]
    cut = len(main) * len(EXPONENTS)
    return {"schema": SCHEMA, "rows": rows[:cut], "flipped_table": rows[cut:]}


def verify(data: dict) -> None:
    require(data["schema"] == SCHEMA, "schema")
    expected = [(dim, q, k) for dim in DIMENSIONS for q in FIELDS for k in EXPONENTS]
    require([(r["dimension"], r["q"], r["k"]) for r in data["rows"]] == expected, "the cases of the record")
    for row in data["rows"]:
        require(row["formula"] == formula(row["dimension"], row["q"], row["k"]), "a stored formula value")
        require(row["count"] == row["formula"], f"count off the formula at {row}")
    for q in FIELDS:
        rows = [r for r in data["flipped_table"] if r["q"] == q]
        require([(r["dimension"], r["k"]) for r in rows] == [(4, k) for k in EXPONENTS], "the cases of the control")
        require(all(r["formula"] == formula(4, q, r["k"]) for r in rows), "a stored formula value of the control")
        require(any(r["count"] != formula(4, q, r["k"]) for r in rows), f"the flipped table passes at q = {q}")


def self_test() -> None:
    require(formula(4, 3, 2) == 2 + 9 + 3, "idempotents of the quaternions over F_3")
    require(formula(8, 5, 3) == 3 + 3 * (5**6 + 5**3), "tripotents of the octonions over F_5")
    require(counts([(4, 3, False)])[0][0] == 14, "enumerated idempotents over F_3")
    data: dict = {
        "schema": SCHEMA,
        "rows": [
            {"dimension": d, "q": q, "k": k, "count": formula(d, q, k), "formula": formula(d, q, k)}
            for d in DIMENSIONS
            for q in FIELDS
            for k in EXPONENTS
        ],
        "flipped_table": [
            {"dimension": 4, "q": q, "k": k, "count": 0, "formula": formula(4, q, k)} for q in FIELDS for k in EXPONENTS
        ],
    }
    verify(data)
    data["rows"][0]["count"] += 1
    try:
        verify(data)
    except AssertionError:
        print("self-test: pass")
        return
    raise AssertionError("the verifier accepts a changed count")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    data = build()
    text = json.dumps(data, indent=1) + "\n"
    if args.check:
        require(args.check.read_text() == text, "the replay differs from the retained record")
        verify(data)
        print("record: pass")
        return
    args.out.write_text(text)
    verify(data)
    print("record: written")


if __name__ == "__main__":
    main()
