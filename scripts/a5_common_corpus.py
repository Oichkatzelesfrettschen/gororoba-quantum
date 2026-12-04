"""Common exact corpus of A_5 and A_6 for independent reproductions: sign tables, products, kernel ranks, one control.

Claim. docs/evidence/a5-common-corpus/predictions.md states C1 to C6 with their falsifiers, written before this
producer. The record is the shared input of reproductions outside this repository: a second implementation rebuilds
the sign tables, the signed products and the kernel nullities from its own product and compares them with corpus.json.
The twin control is the pair of scalar mutations t = 1/2 and t = 2: one kernel graph, different Gram traces.

Arithmetic. Python Fraction throughout, with one Gauss-Jordan reduction over Q written here; python-flint fmpq_mat
gives a second rank for each matrix. No random draw enters. Independent items map through parallel.ordered_map.

    "$PYTHON" -B -W error scripts/a5_common_corpus.py --out PATH
    "$PYTHON" -B -W error scripts/a5_common_corpus.py --check PATH
    "$PYTHON" -B -W error scripts/a5_common_corpus.py --self-test
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

SCHEMA = "a5-common-corpus/1"
A5 = 32
A6 = 64
Rows = list[list[Fraction]]
Terms = dict[int, int]
Sign = Callable[[int, int, int], int]
OPERANDS: dict[str, tuple[Terms, int]] = {
    "e1": ({1: 1}, 0),
    "1+e1": ({0: 1, 1: 1}, 0),
    "e1+e26": ({1: 1, 26: 1}, 4),
    "e1+e10": ({1: 1, 10: 1}, 8),
    "e3+e20": ({3: 1, 20: 1}, 12),
    "e1-e10+e18+e25": ({1: 1, 10: -1, 18: 1, 25: 1}, 16),
    "e1+e10+2(e20+e31)": ({1: 1, 10: 1, 20: 2, 31: 2}, 8),
}
"""Operand and predicted left and right nullity (C2)."""
TWIN_TS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(2))
TRACE_OPERANDS: tuple[str, ...] = ("e1", "e1+e10")
TRACES: dict[str, dict[str, str]] = {
    "e1": {"1/2": "19/2", "1": "32", "2": "122"},
    "e1+e10": {"1/2": "19", "1": "64", "2": "244"},
}
"""Gram traces Tr(L^T L) of the scalar mutations (C4)."""
INDEFINITE: dict[int, Fraction] = {10: Fraction(-1)}
"""The indefinite twist of C5: -1 on e_10, the identity on every other pure unit."""
PRODUCTS: tuple[tuple[int, Terms, Terms], ...] = (
    (A5, {1: 1, 10: 1}, {3: 1, 20: 1}),
    (A5, {3: 1, 20: 1}, {1: 1, 10: 1}),
    (A5, {0: 1, 1: 1}, {1: 1, 10: -1, 18: 1, 25: 1}),
    (A5, {1: 2, 26: -3}, {7: 1, 16: 5, 31: -1}),
    (A6, {1: 1, 33: 1}, {10: 1, 40: 1}),
    (A6, {33: 1, 62: 1}, {63: 1}),
    (A6, {1: 1, 42: 1}, {17: 1, 58: -1}),
    (A6, {0: 2, 32: 1, 63: -1}, {5: 1, 37: 3}),
)
"""Signed products of sparse integer operands in A_5 and A_6."""
CONVENTIONS: dict[str, str] = {
    "basis": "e_0 = 1; e_p e_q = sign(p, q) e_(p XOR q); index bit b is the b-th Cayley-Dickson doubling",
    "coefficient_field": "Q; operands and kernel vectors are integer vectors",
    "gram_trace": "Tr(L^T L) of the 32 x 32 left-multiplication matrix",
    "kernel_basis": "reduced row echelon basis of ker L_x over Q, each vector scaled to primitive integers",
    "lean_normalization": "CayleyDickson.Tower.mutMul t x y = (1 + t) (x y) + (1 - t) (y x) is twice x *_t y",
    "left_matrix": "column j of L_x is x e_j",
    "mutation": "x *_t y = (xy + yx)/2 + t (xy - yx)/2; t = 1 is the Cayley-Dickson product",
    "sign_rows": "row p is the hexadecimal integer whose bit q is 1 exactly when sign(p, q) = -1",
    "specification": "gororoba_quantum/cd_core.py cd_sign",
    "twist": "x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2), Q diagonal on the pure units",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_common_corpus: {message}")


def flipped_sign(dim: int, p: int, q: int) -> int:
    """The C6 mutant: the sign of e_1 e_10 negated."""
    sign = cd_core.cd_sign(dim, p, q)
    return -sign if (p, q) == (1, 10) else sign


def vector(dim: int, terms: Terms) -> list[Fraction]:
    out = [Fraction(0)] * dim
    for index, value in terms.items():
        out[index] = Fraction(value)
    return out


def sparse(values: list[Fraction]) -> dict[str, str]:
    return {str(index): str(value) for index, value in enumerate(values) if value}


def product(dim: int, x: list[Fraction], y: list[Fraction], sign: Sign = cd_core.cd_sign) -> list[Fraction]:
    out = [Fraction(0)] * dim
    for p, a in enumerate(x):
        if a:
            for q, b in enumerate(y):
                if b:
                    out[p ^ q] += sign(dim, p, q) * a * b
    return out


def left(dim: int, x: list[Fraction], sign: Sign = cd_core.cd_sign) -> Rows:
    """L_x with column j equal to x e_j."""
    rows = [[Fraction(0)] * dim for _ in range(dim)]
    for p, a in enumerate(x):
        if a:
            for j in range(dim):
                rows[p ^ j][j] += sign(dim, p, j) * a
    return rows


def right(dim: int, x: list[Fraction], sign: Sign = cd_core.cd_sign) -> Rows:
    """R_x with column j equal to e_j x."""
    rows = [[Fraction(0)] * dim for _ in range(dim)]
    for p, a in enumerate(x):
        if a:
            for j in range(dim):
                rows[j ^ p][j] += sign(dim, j, p) * a
    return rows


def twisted_left(dim: int, x: list[Fraction], diagonal: list[Fraction]) -> Rows:
    """Left matrix of (xy + yx)/2 + Q((xy - yx)/2) for the diagonal Q; a scalar diagonal t gives *_t."""
    lm, rm = left(dim, x), right(dim, x)
    return [
        [(lm[i][j] + rm[i][j]) / 2 + diagonal[i] * (lm[i][j] - rm[i][j]) / 2 for j in range(dim)] for i in range(dim)
    ]


def scalar(dim: int, t: Fraction) -> list[Fraction]:
    return [t] * dim


def twist(dim: int, entries: dict[int, Fraction]) -> list[Fraction]:
    return [entries.get(i, Fraction(1)) for i in range(dim)]


def reduce(rows: Rows) -> tuple[Rows, list[int]]:
    """Reduced row echelon form over Q and its pivot columns."""
    work = [row[:] for row in rows]
    pivots: list[int] = []
    rank = 0
    width = len(work[0])
    for column in range(width):
        pivot = next((i for i in range(rank, len(work)) if work[i][column]), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        lead = work[rank][column]
        work[rank] = [value / lead for value in work[rank]]
        for i, row in enumerate(work):
            if i != rank and row[column]:
                factor = row[column]
                work[i] = [a - factor * b for a, b in zip(row, work[rank], strict=True)]
        pivots.append(column)
        rank += 1
    return work[:rank], pivots


def flint_rank(rows: Rows) -> int:
    return int(fmpq_mat([[fmpq(v.numerator, v.denominator) for v in row] for row in rows]).rank())


def primitive(values: list[Fraction]) -> list[int]:
    scale = math.lcm(*(v.denominator for v in values))
    integers = [int(v * scale) for v in values]
    divisor = math.gcd(*integers)
    return [v // divisor for v in integers]


def kernel(rows: Rows) -> list[list[int]]:
    """Reduced basis of the right kernel: one primitive integer vector per free column, in column order."""
    reduced, pivots = reduce(rows)
    require(flint_rank(rows) == len(pivots), "the two ranks of one matrix differ")
    width = len(rows[0])
    basis: list[list[int]] = []
    for free in (c for c in range(width) if c not in pivots):
        values = [Fraction(0)] * width
        values[free] = Fraction(1)
        for row, column in zip(reduced, pivots, strict=True):
            values[column] = -row[free]
        basis.append(primitive(values))
    return basis


def same_kernel(first: Rows, second: Rows) -> bool:
    """Equal right kernels: equal ranks, and the stacked matrix has that rank too."""
    rank = flint_rank(first)
    return rank == flint_rank(second) == flint_rank(first + second)


def gram_trace(rows: Rows) -> Fraction:
    return sum((value * value for row in rows for value in row), Fraction(0))


def sign_row(job: tuple[int, int], sign: Sign = cd_core.cd_sign) -> str:
    """One row of a sign table as a bit mask in hexadecimal: bit q is set where e_p e_q carries -1."""
    dim, p = job
    return f"{sum(1 << q for q in range(dim) if sign(dim, p, q) == -1):0{dim // 4}x}"


def sign_rows(dim: int, sign: Sign = cd_core.cd_sign) -> list[str]:
    """The sign table of dimension dim; the cd_core table maps its independent rows through parallel.ordered_map."""
    jobs = [(dim, p) for p in range(dim)]
    if sign is cd_core.cd_sign:
        return parallel.ordered_map(sign_row, jobs)
    return [sign_row(job, sign) for job in jobs]


def operand_item(job: tuple[str, str]) -> dict[str, Any]:
    """Nullities, kernel basis and zero products of one operand; mode "flip" uses the C6 mutant sign."""
    name, mode = job
    sign: Sign = flipped_sign if mode == "flip" else cd_core.cd_sign
    x = vector(A5, OPERANDS[name][0])
    basis = kernel(left(A5, x, sign))
    embedded = vector(A6, OPERANDS[name][0])
    nonzero = 0
    for column in basis:
        y = [Fraction(v) for v in column]
        nonzero += int(any(product(A5, x, y, sign)))
        nonzero += int(any(product(A6, embedded, y + [Fraction(0)] * (A6 - A5), sign)))
    return {
        "kernel_basis": basis,
        "left_nullity": len(basis),
        "nonzero_kernel_products": nonzero,
        "right_nullity": A5 - flint_rank(right(A5, x, sign)),
        "terms": {str(i): c for i, c in OPERANDS[name][0].items()},
    }


def twin_item(job: tuple[str, str]) -> dict[str, Any]:
    """Kernel sameness against A_5 and the Gram trace of one operand under one scalar mutation or the C5 twist."""
    name, label = job
    x = vector(A5, OPERANDS[name][0])
    diagonal = twist(A5, INDEFINITE) if label == "indefinite" else scalar(A5, Fraction(label))
    mutated = twisted_left(A5, x, diagonal)
    return {"gram_trace": str(gram_trace(mutated)), "same_left_kernel": same_kernel(left(A5, x), mutated)}


def product_item(job: tuple[int, Terms, Terms]) -> dict[str, Any]:
    dim, x, y = job
    return {
        "dim": dim,
        "product": sparse(product(dim, vector(dim, x), vector(dim, y))),
        "x": {str(i): c for i, c in x.items()},
        "y": {str(i): c for i, c in y.items()},
    }


def run_item(job: tuple[str, Any]) -> Any:
    kind, payload = job
    if kind == "operand":
        return operand_item(payload)
    if kind == "twin":
        return twin_item(payload)
    return product_item(payload)


def twin_jobs() -> list[tuple[str, str]]:
    pure = [name for name, (terms, nullity) in OPERANDS.items() if nullity and 0 not in terms]
    jobs = [(name, str(t)) for name in pure for t in TWIN_TS]
    jobs += [(name, str(t)) for name in TRACE_OPERANDS for t in (*TWIN_TS, Fraction(1)) if (name, str(t)) not in jobs]
    return [*jobs, ("e1+e10", "indefinite")]


def build_result() -> dict[str, Any]:
    operand_jobs = [(name, "plain") for name in OPERANDS]
    twins = twin_jobs()
    jobs: list[tuple[str, Any]] = [("operand", job) for job in operand_jobs]
    jobs += [("twin", job) for job in twins]
    jobs += [("product", job) for job in PRODUCTS]
    jobs.append(("operand", ("e1+e10", "flip")))
    outputs = parallel.ordered_map(run_item, jobs, min_items=8)
    cursor = iter(outputs)
    operands = {name: next(cursor) for name, _ in operand_jobs}
    twin = {f"{name} t={label}": next(cursor) for name, label in twins}
    products = [next(cursor) for _ in PRODUCTS]
    mutant = next(cursor)
    return {
        "a5_sign_rows": sign_rows(A5),
        "a6_sign_rows": sign_rows(A6),
        "conventions": CONVENTIONS,
        "mutant_e1e10_sign_left_nullity": mutant["left_nullity"],
        "operands": operands,
        "products": products,
        "schema": SCHEMA,
        "twin": twin,
    }


TOP_KEYS = {
    "a5_sign_rows",
    "a6_sign_rows",
    "conventions",
    "mutant_e1e10_sign_left_nullity",
    "operands",
    "products",
    "schema",
    "twin",
}


def minus_count(rows: list[str]) -> int:
    return sum(int(row, 16).bit_count() for row in rows)


def validate(result: dict[str, Any]) -> None:
    require(set(result) == TOP_KEYS, "record: the top-level keys")
    require(result["schema"] == SCHEMA, "record: schema")
    require(result["conventions"] == CONVENTIONS, "record: conventions")
    for key, dim, count in (("a5_sign_rows", A5, 496), ("a6_sign_rows", A6, 2016)):
        rows = result[key]
        require(len(rows) == dim and minus_count(rows) == count, f"C1: {count} entries -1 in {key}")
        first_column_plus = all(int(row, 16) & 1 == 0 for row in rows)
        require(int(rows[0], 16) == 0 and first_column_plus, f"C1: row 0 and column 0 of {key}")
    require(set(result["operands"]) == set(OPERANDS), "C2: the operands")
    for name, (_, nullity) in OPERANDS.items():
        row = result["operands"][name]
        require(row["left_nullity"] == nullity == row["right_nullity"], f"C2: nullity {nullity} at {name}")
        require(len(row["kernel_basis"]) == nullity, f"C2: kernel basis at {name}")
        require(row["nonzero_kernel_products"] == 0, f"C3: zero products at {name}")
    twin = result["twin"]
    require(set(twin) == {f"{name} t={label}" for name, label in twin_jobs()}, "C4: the twin cells")
    for key, row in twin.items():
        require(row["same_left_kernel"] == (not key.endswith("indefinite")), f"C4 and C5: kernel at {key}")
    for name, by_t in TRACES.items():
        for label, trace in by_t.items():
            require(twin[f"{name} t={label}"]["gram_trace"] == trace, f"C4: Gram trace at {name}, t={label}")
    require(len(result["products"]) == len(PRODUCTS), "record: the products")
    require(result["mutant_e1e10_sign_left_nullity"] != 8, "C6: the sign mutant keeps nullity 8")


def self_test() -> None:
    """Each property holds on the record's input and fails on its mutant; validate rejects tampered records."""
    pairs: dict[str, tuple[bool, bool]] = {
        "sign count": (minus_count(sign_rows(A5)) == 496, minus_count(sign_rows(A5, flipped_sign)) != 496),
        "nullity under the sign mutant": (
            operand_item(("e1+e10", "plain"))["left_nullity"] == 8,
            operand_item(("e1+e10", "flip"))["left_nullity"] != 8,
        ),
        "kernel under an indefinite twist": (
            twin_item(("e1+e10", "2"))["same_left_kernel"],
            not twin_item(("e1+e10", "indefinite"))["same_left_kernel"],
        ),
        "Gram trace separates the twins": (
            twin_item(("e1+e10", "1/2"))["gram_trace"] == "19",
            twin_item(("e1+e10", "2"))["gram_trace"] != "19",
        ),
        "left and right products differ": (
            product_item((A5, {1: 1}, {2: 1}))["product"] == {"3": str(cd_core.cd_sign(A5, 1, 2))},
            product_item((A5, {2: 1}, {1: 1}))["product"] != product_item((A5, {1: 1}, {2: 1}))["product"],
        ),
    }
    for name, (baseline, mutant_fails) in pairs.items():
        require(baseline, f"self-test {name}: baseline")
        require(mutant_fails, f"self-test {name}: mutant")
    result = build_result()
    validate(result)
    tampers: tuple[tuple[tuple[str, ...], Any], ...] = (
        (("operands", "e1+e10", "left_nullity"), 9),
        (("twin", "e1+e10 t=2", "gram_trace"), "64"),
        (("twin", "e1+e10 t=indefinite", "same_left_kernel"), True),
        (("a5_sign_rows",), ["0" * 8] * A5),
        (("mutant_e1e10_sign_left_nullity",), 8),
    )
    for path, value in tampers:
        tampered = copy.deepcopy(result)
        target = tampered
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        try:
            validate(tampered)
        except SystemExit:
            continue
        require(False, f"self-test: validate accepts a tampered {'/'.join(path)}")
    print("self-test: PASS")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text = serialize(result)
    if args.out:
        args.out.write_text(text)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text, f"{args.check} differs from the recomputed record")
        print(f"{args.check} matches")


if __name__ == "__main__":
    main()
