"""Kernel dimensions of the sedenion-tower operands that the any-labeled A_5 ledger rows name.

Checked: each operand below has the stated kernel dimension of left multiplication over Q; a two-term
operand with coefficients +-1 has that dimension over F_3, F_5 and F_7 too, and D/2 over F_2; the 930 such
operands of dimension 32 have the stated census. The dimensions of the other operands over the four primes
are recorded without a stated value, and several differ from the one over Q. A second route recomputes every
finite-field dimension: the recursive doubling product in place of the sign function, and an elimination over
F_p in place of flint.
Signs come from cd_core.cd_sign. Arithmetic is exact (python-flint fmpz_mat and nmod_mat ranks). A rational
operand is scaled by the common denominator of its coefficients; a prime that divides it is not defined.
No random draw enters.

Run from this directory: operand_kernels.py --out FILE | --check operand-kernels.json | --self-test
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from flint import fmpz_mat, nmod_mat

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

PRIMES = (2, 3, 5, 7)


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def kernel_dims(item):
    """Kernel dimension of L_a over Q and F_p for a = sum of terms in the algebra of dimension dim."""
    label, dim, terms, stated = item
    den = math.lcm(*(Fraction(c).denominator for c in terms.values()))
    matrix = [[0] * dim for _ in range(dim)]
    for i, c in terms.items():
        value = int(Fraction(c) * den)
        for j in range(dim):
            matrix[i ^ j][j] += value * cd_core.cd_sign(dim, i, j)
    flat = [x for row in matrix for x in row]
    dims = {"Q": dim - fmpz_mat(dim, dim, flat).rank()}
    for p in PRIMES:
        dims[f"F{p}"] = None if den % p == 0 else dim - nmod_mat(dim, dim, [x % p for x in flat], p).rank()
    unit = all(abs(Fraction(c)) == 1 for c in terms.values())
    return {"operand": label, "dim": dim, "stated": stated, "kernel": dims, "terms": len(terms), "unit": unit}


def doubled(x, y, p):
    """Products x y of the columns of x and y over F_p, by (a, b)(c, d) = (ac - conj(d) b, da + b conj(c))."""
    if len(x) == 1:
        return x * y % p
    half = len(x) // 2
    a, b, c, d = x[:half], x[half:], y[:half], y[half:]
    bar = np.full((half, 1), -1)
    bar[0] = 1
    top = doubled(a, c, p) - doubled(bar * d, b, p)
    return np.concatenate([top, doubled(d, a, p) + doubled(b, bar * c, p)]) % p


def eliminated_rank(matrix, p):
    rows, rank = matrix % p, 0
    for col in range(rows.shape[1]):
        pivots = np.flatnonzero(rows[rank:, col])
        if not len(pivots):
            continue
        rows[[rank, rank + pivots[0]]] = rows[[rank + pivots[0], rank]]
        rows[rank] = rows[rank] * pow(int(rows[rank, col]), -1, p) % p
        rows[rank + 1 :] = (rows[rank + 1 :] - np.outer(rows[rank + 1 :, col], rows[rank])) % p
        rank += 1
        if rank == len(rows):
            break
    return rank


def second_route(item):
    """The finite-field dimensions of kernel_dims without cd_sign and without flint."""
    _, dim, terms, _ = item
    den = math.lcm(*(Fraction(c).denominator for c in terms.values()))
    a = np.zeros((dim, 1), dtype=np.int64)
    for i, c in terms.items():
        a[i] = int(Fraction(c) * den)
    unit = np.eye(dim, dtype=np.int64)
    columns = np.broadcast_to(a, unit.shape)
    return {f"F{p}": None if den % p == 0 else dim - eliminated_rank(doubled(columns % p, unit, p), p) for p in PRIMES}


def two(i, j, s=1):
    return {i: 1, j: s}


A16 = {1: 1, 10: 1, 18: 1, 25: -1}
C8 = {1: 1, 8: 1, 18: 1, 27: 1}
B12 = {1: 1, 10: 1, 20: 1, 31: 1}


def combine(base, direction, s):
    out = {k: Fraction(v) for k, v in base.items()}
    for k, v in direction.items():
        out[k] = out.get(k, 0) + s * v
    return {k: v for k, v in out.items() if v}


def items():
    named = [
        ("e1+e17", two(1, 17), 0),
        ("e1+e9", two(1, 9), 0),
        ("e1+e26", two(1, 26), 4),
        ("e2+e27", two(2, 27), 4),
        ("e17-e10", two(17, 10, -1), 4),
        ("e1+e10", two(1, 10), 8),
        ("e1-e10", two(1, 10, -1), 8),
        ("e1+e18", two(1, 18), 12),
        ("e17-e2", two(17, 2, -1), 12),
        ("e1+e24", two(1, 24), 12),
        ("B12", B12, 12),
        ("C8", C8, 8),
        ("A16", A16, 16),
        ("e1+e10-e18+e25", {1: 1, 10: 1, 18: -1, 25: 1}, 16),
    ]
    out = [(label, 32, terms, stated) for label, terms, stated in named]
    for t, stated in zip((0, Fraction(1, 2), 1, Fraction(3, 2), 2), (8, 4, 12, 4, 16), strict=True):
        terms = {
            1: Fraction(1),
            10: Fraction((t - 1) ** 2),
            18: t * (3 - t) / Fraction(2),
            25: -t * (t - 1) / Fraction(2),
        }
        out.append((f"rank path t={t}", 32, {k: v for k, v in terms.items() if v}, stated))
    half = Fraction(1, 2)
    for beta, stated in zip((-2, -1, -half, 0, half, 1, 2, 3), (8, 16, 8, 8, 8, 16, 8, 8), strict=True):
        out.append((f"A5-208 plane beta={beta}", 32, combine({1: 1, 10: 1}, {18: 1, 25: -1}, beta), stated))
    for beta, stated in zip((-2, -1, -half, 0, half, 1, 2, 3), (8, 8, 8, 12, 8, 8, 8, 8), strict=True):
        out.append((f"A5-209 plane beta={beta}", 32, combine({1: 1, 18: 1}, {8: 1, 27: 1}, beta), stated))
    chord = combine(C8, A16, -1)
    for s, stated in zip((0, -1, half, 1, 2), (16, 8, 8, 8, 8), strict=True):
        out.append((f"A5-210 chord s={s}", 32, combine(A16, chord, s), stated))
    for label, dim, i, j, stated in (
        ("n64", 64, 1, 33, 0),
        ("o64", 64, 1, 36, 28),
        ("n128", 128, 1, 65, 0),
        ("o128", 128, 4, 72, 60),
    ):
        out.append((label, dim, two(i, j), stated))
    return out


def census(dim=32):
    """Histogram of kernel dimension over every two-term operand of the algebra, per field."""
    hist = {}
    cases = [("", dim, {i: 1, j: s}, None) for i, j in itertools.combinations(range(1, dim), 2) for s in (1, -1)]
    for row in parallel.ordered_map(kernel_dims, cases):
        for field, nu in row["kernel"].items():
            per = hist.setdefault(field, {})
            per[str(nu)] = per.get(str(nu), 0) + 1
    return hist


def build_result():
    return {"operands": parallel.ordered_map(kernel_dims, items(), min_items=2), "two_term_census_32": census()}


def validate(result):
    for row in result["operands"]:
        dims = row["kernel"]
        require(dims["Q"] == row["stated"], f"{row['operand']}: Q {dims['Q']}, stated {row['stated']}")
        if row["terms"] == 2 and row["unit"]:
            require(dims["Q"] == dims["F3"] == dims["F5"] == dims["F7"], row["operand"] + ": field dependence")
            require(dims["F2"] == row["dim"] // 2, row["operand"] + ": F2 rank")
    control = next(r for r in result["operands"] if r["operand"] == "e1+e10")["kernel"]
    require(control["Q"] == 8 and control["F2"] == 16, "control e1+e10 does not fail over F_2")
    census32 = result["two_term_census_32"]
    for field in ("Q", "F3", "F5", "F7"):
        require(census32[field] == {"0": 342, "4": 168, "8": 168, "12": 252}, "census over " + field)
    require(census32["F2"] == {"16": 930}, "census over F2")


def check_second_route(result, second):
    for row, dims in zip(result["operands"], second, strict=True):
        first = {field: nu for field, nu in row["kernel"].items() if field != "Q"}
        require(first == dims, f"{row['operand']}: {first} by flint, {dims} by the doubling product")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out")
    group.add_argument("--check")
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    result = build_result()
    second = parallel.ordered_map(second_route, items(), min_items=2)
    validate(result)
    check_second_route(result, second)
    if args.self_test:
        census32 = result["two_term_census_32"]
        rejected = []
        wrong_operand = dict(result, operands=[kernel_dims(("e1+e10 given e1+e18", 32, two(1, 18), 8))])
        sign = cd_core.cd_sign
        cd_core.cd_sign = lambda dim, p, q: 1
        wrong_table = {"operands": [kernel_dims(item) for item in items()], "two_term_census_32": census32}
        cd_core.cd_sign = sign
        for mutant in (wrong_operand, wrong_table):
            try:
                validate(mutant)
            except SystemExit as exc:
                rejected.append(str(exc))
        wrong_field = json.loads(json.dumps(result))
        path = next(r for r in wrong_field["operands"] if r["operand"] == "rank path t=1/2")
        path["kernel"]["F3"] = path["kernel"]["Q"]
        try:
            check_second_route(wrong_field, second)
        except SystemExit as exc:
            rejected.append(str(exc))
        require(len(rejected) == 3, "mutant accepted")
        print("self-test ok", rejected)
        return 0
    text = json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"
    if args.out:
        with open(args.out, "w") as handle:
            handle.write(text)
    else:
        with open(args.check) as handle:
            require(handle.read() == text, "bytes differ")
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
