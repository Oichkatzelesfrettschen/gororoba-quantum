"""Exact conditional arithmetic with explicit carriers, observables and CD products.

Ordinary integer addition remains unchanged. Saturated counts use representatives
0, 1, 2, where 2 means at least two. The separate operation x diamond y = x+y+xy
uses ordinary integer coefficients and cd_core's signed XOR multiplication.
Its associator is the underlying product associator; it is not generally zero.
The rational Gram example measures a squared norm of an unnormalized sum.
"""

from __future__ import annotations

import argparse
import json
import platform
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

import parallel
from cd_core import cd_multiply_exact, cd_sign, triple_sign

Table = tuple[tuple[int, ...], ...]
Sparse = dict[int, int]


def saturate(value: int) -> int:
    """The natural-number quotient: distinguish zero, one and at least two."""
    if type(value) is not int or value < 0:
        raise ValueError("a count must be a nonnegative integer")
    return min(value, 2)


def saturated_tables() -> tuple[Table, Table]:
    """Addition and multiplication on the three canonical representatives."""
    return (
        tuple(tuple(saturate(a + b) for b in range(3)) for a in range(3)),
        tuple(tuple(saturate(a * b) for b in range(3)) for a in range(3)),
    )


@dataclass(frozen=True)
class _SemiringCase:
    addition: Table
    multiplication: Table

    def __call__(self, triple: tuple[int, int, int]) -> bool:
        a, b, c = triple
        add, mul = self.addition, self.multiplication
        return all(
            (
                add[a][0] == add[0][a] == a,
                mul[a][1] == mul[1][a] == a,
                mul[a][0] == mul[0][a] == 0,
                add[a][b] == add[b][a],
                mul[a][b] == mul[b][a],
                add[add[a][b]][c] == add[a][add[b][c]],
                mul[mul[a][b]][c] == mul[a][mul[b][c]],
                mul[a][add[b][c]] == add[mul[a][b]][mul[a][c]],
                mul[add[a][b]][c] == add[mul[a][c]][mul[b][c]],
            )
        )


def check_semiring_tables(addition: Table, multiplication: Table) -> None:
    """Check closure and every semiring law on all 27 ordered triples."""
    for table in (addition, multiplication):
        if len(table) != 3 or any(len(row) != 3 for row in table):
            raise ValueError("a saturation table must have three rows and columns")
        if any(type(value) is not int or value not in range(3) for row in table for value in row):
            raise ValueError("a saturation table must close on representatives 0, 1, 2")
    checks = parallel.ordered_map(_SemiringCase(addition, multiplication), list(product(range(3), repeat=3)))
    if not all(checks):
        raise ValueError("the supplied tables violate a semiring law")


def combine_counts(first: int, second: int) -> int:
    """Nonempty options from either input or an independently selectable pair."""
    if type(first) is not int or type(second) is not int or min(first, second) < 0:
        raise ValueError("option counts must be nonnegative integers")
    return first + second + first * second


def _add(first: Sparse, second: Sparse, scale: int = 1) -> Sparse:
    result = dict(first)
    for index, coefficient in second.items():
        result[index] = result.get(index, 0) + scale * coefficient
        if result[index] == 0:
            del result[index]
    return result


def _multiply(table: Table, first: Sparse, second: Sparse) -> Sparse:
    result: Sparse = {}
    for i, a in first.items():
        for j, b in second.items():
            index = i ^ j
            result[index] = result.get(index, 0) + table[i][j] * a * b
            if result[index] == 0:
                del result[index]
    return result


def _combine(table: Table, first: Sparse, second: Sparse, coupling: int) -> Sparse:
    return _add(_add(first, second), _multiply(table, first, second), coupling)


def _basis_sign(item: tuple[int, int, int]) -> int:
    return cd_sign(*item)


@dataclass(frozen=True)
class _BoundBasis:
    dimension: int
    table: Table

    def __call__(self, pair: tuple[int, int]) -> bool:
        i, j = pair
        first = tuple(int(index == i) for index in range(self.dimension))
        second = tuple(int(index == j) for index in range(self.dimension))
        reference = cd_multiply_exact(self.dimension, first, second)
        sparse = _multiply(self.table, {i: 1}, {j: 1})
        return all(value == sparse.get(index, 0) for index, value in enumerate(reference))


@dataclass(frozen=True)
class _TransportCase:
    dimension: int
    table: Table
    coupling: int

    def __call__(self, triple: tuple[int, int, int]) -> tuple[bool, int]:
        i, j, k = triple
        x, y, z = {i: 1}, {j: 1}, {k: 1}
        left = _combine(self.table, _combine(self.table, x, y, self.coupling), z, self.coupling)
        right = _combine(self.table, x, _combine(self.table, y, z, self.coupling), self.coupling)
        difference = _add(left, right, -1)
        left_sign, right_sign = triple_sign(self.dimension, i, j, k)
        coefficient = self.coupling**2 * (left_sign - right_sign)
        expected = {i ^ j ^ k: coefficient} if coefficient else {}
        return difference == expected, coefficient


@dataclass(frozen=True)
class TransportResult:
    dimension: int
    coupling: int
    basis_products_bound: int
    ordered_triples: int
    positive_associators: int
    negative_associators: int
    zero_associators: int
    first_nonzero: tuple[int, int, int] | None
    first_coefficient: int | None


def check_cd_transport(dimension: int, coupling: int = 1, *, table: Table | None = None) -> TransportResult:
    """Bind a sparse product to cd_core, then check the deformed associator on every basis triple.

    A supplied table is a mutation-test seam. A different bilinear product can
    satisfy the generic transport identity, so basis binding is checked first.
    No floating arithmetic, provider access or randomness enters this check.
    """
    cd_sign(dimension, 0, 0)
    if type(coupling) is not int:
        raise ValueError("coupling must be an integer")
    pairs = list(product(range(dimension), repeat=2))
    if table is None:
        signs = parallel.ordered_map(_basis_sign, [(dimension, i, j) for i, j in pairs])
        table = tuple(tuple(signs[i * dimension : (i + 1) * dimension]) for i in range(dimension))
    if len(table) != dimension or any(len(row) != dimension for row in table):
        raise ValueError("the product table must match the algebra dimension")
    if any(type(value) is not int or value not in (-1, 1) for row in table for value in row):
        raise ValueError("the product table must contain integer signs")
    if not all(parallel.ordered_map(_BoundBasis(dimension, table), pairs)):
        raise ValueError("the product table differs from cd_core")
    triples = [(i, j, k) for i, j, k in product(range(dimension), repeat=3)]
    results = parallel.ordered_map(_TransportCase(dimension, table, coupling), triples)
    if not all(matches for matches, _ in results):
        raise RuntimeError("the deformed associator differs from coupling squared times the CD associator")
    nonzero = next(
        ((triple, coefficient) for triple, (_, coefficient) in zip(triples, results, strict=True) if coefficient), None
    )
    positive = sum(coefficient > 0 for _, coefficient in results)
    negative = sum(coefficient < 0 for _, coefficient in results)
    return TransportResult(
        dimension,
        coupling,
        len(pairs),
        len(triples),
        positive,
        negative,
        len(triples) - positive - negative,
        nonzero[0] if nonzero else None,
        nonzero[1] if nonzero else None,
    )


def exact_witnesses() -> dict[str, object]:
    """Exact finite witnesses; the norm and rounding observables are explicitly different from addition."""
    add, mul = saturated_tables()
    check_semiring_tables(add, mul)
    u = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
    v = (Fraction(1, 2),) * 4
    total = tuple(a + b for a, b in zip(u, v, strict=True))
    norm_u, norm_v = sum(x * x for x in u), sum(x * x for x in v)
    overlap = sum(a * b for a, b in zip(u, v, strict=True))
    norm_total = sum(x * x for x in total)
    probabilities = tuple(x * x / norm_total for x in total)
    x = Fraction(7, 5)
    return {
        "ordinary_integer_sum": 1 + 1,
        "ordinary_integer_equation": 1 + 1 == 3,
        "saturation": {
            "carrier": ["zero", "one", "at_least_two"],
            "addition": add,
            "multiplication": mul,
            "law_triples": 27,
            "one_plus_one": add[1][1],
            "three_numeral": saturate(3),
            "nontrivial": len({saturate(0), saturate(1), saturate(2)}) == 3,
            "cancellation_counterexample": {"left": [2, 0], "right": [2, 1], "common_result": add[2][0]},
        },
        "interaction": {
            "first_count": 1,
            "second_count": 1,
            "pair_count": 1,
            "combined_count": combine_counts(1, 1),
            "ordinary_distributivity_counterexample": [2 * combine_counts(1, 1), combine_counts(2, 2)],
        },
        "gram": {
            "u": [str(value) for value in u],
            "v": [str(value) for value in v],
            "squared_norms": [str(norm_u), str(norm_v)],
            "overlap": str(overlap),
            "cross_term": str(2 * overlap),
            "squared_norm_of_sum": str(norm_total),
            "normalized_probabilities": [str(value) for value in probabilities],
            "probability_sum": str(sum(probabilities)),
        },
        "rounding": {
            "rule": "floor(value + 1/2)",
            "inputs": [str(x), str(x)],
            "displayed_inputs": [(x + Fraction(1, 2)).__floor__()] * 2,
            "displayed_sum": (2 * x + Fraction(1, 2)).__floor__(),
            "sum_of_displays": 2 * (x + Fraction(1, 2)).__floor__(),
        },
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dimensions", nargs="+", type=int, default=[4, 8, 16, 32])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    record = {
        "schema_version": 1,
        "evidence_kind": "exact_integer_and_rational_runtime_checks",
        "python_version": platform.python_version(),
        "witnesses": exact_witnesses(),
        "cayley_dickson": [
            asdict(result) for result in parallel.ordered_map(check_cd_transport, args.dimensions, min_items=1)
        ],
    }
    rendered = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
