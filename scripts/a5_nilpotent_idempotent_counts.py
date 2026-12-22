"""Nilpotent and idempotent counts of the Cayley-Dickson algebra A_n over F_p with the cd_core product.

The product is e_i e_j = s(i, j) e_(i ^ j) with s = gororoba_quantum.cd_core.cd_sign(2^n, i, j), coordinates in F_p, p
odd. Every element x of every Cayley-Dickson algebra over a field of characteristic other than 2 satisfies
x^2 = 2 Re(x) x - N(x), with N(x) the diagonal norm sum_k N(e_k) x_k^2. The record enumerates every element of
F_p^(2^n) and checks, with the product computed from the sign table and no use of that identity:

- the identity itself holds at every element;
- the elements with x^2 = 0 are exactly those with Re(x) = 0 and N(x) = 0, and number p^(2^n - 2);
- the elements with x^4 = (x^2)(x^2) = 0 are the same set;
- the idempotents other than 0 and 1 number p^(2^n - 2) + p^(2^(n-1) - 1);
- the idempotents plus the lines of square-zero elements number (p^h - 1)(p^(h-1) + 1)/(p - 1), h = 2^(n-1), the
  isotropic lines of the norm form.

The same counts are checked for the doubling (a, b)(c, d) = (ac + g conj(d) b, da + b conj(c)) at other parameters g,
every one nonzero in F_p, whose all -1 case equals cd_core on every basis pair of levels 1 to 5, and for seeded
generic sign tables that keep only e_0 = 1, e_i^2 = -1 and s(i, j) = -s(j, i) for distinct imaginary indices.

A second section reduces the left multiplications of the two-term elements e_i +- e_j at dimensions 16 and 32 modulo
2, 3, 5, 7 and 11, and checks the exact Gram spectrum {0, 2, 4} over Q.

Controls: one negated table entry s(1, 2) breaks the identity and the predicate, the case n = 1 lies outside the
idempotent formula and its count changes with the parameter, a zero parameter makes the norm degenerate and breaks the
idempotent formula at n = 2, and modulo 2 every two-term kernel has dimension D / 2. Elements are split into index
ranges that run through parallel.ordered_map. The generic tables come from one seeded generator, drawn before any
count.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402

Table = tuple[tuple[int, ...], ...]

SCHEMA = "a5-nilpotent-idempotent-counts/2"
CASES = ((2, 3), (2, 5), (2, 7), (3, 3), (3, 5), (3, 7), (4, 3))
CONTROLS = ((2, 3, True), (3, 3, True), (1, 3, False), (1, 5, False))
CONTROL_COUNTS = {
    (2, 3, True): {"nil2": 1, "idempotents": 8, "predicate_mismatches": 8, "basis_associator_failures": 10},
    (3, 3, True): {"nil2": 369, "idempotents": 432, "predicate_mismatches": 360},
    (1, 3, False): {"nil2": 1, "idempotents": 0, "predicate_mismatches": 0},
    (1, 5, False): {"nil2": 1, "idempotents": 2, "predicate_mismatches": 0},
}
# Doubling parameters (g_1, ..., g_n), first doubling first; 2 is a nonsquare modulo 3 and 5, 3 modulo 7.
PARAMETER_CASES: tuple[tuple[int, int, tuple[int, ...]], ...] = (
    (2, 3, (1, -1)),
    (2, 3, (2, 2)),
    (2, 3, (2, 1)),
    (2, 5, (1, -1)),
    (2, 5, (2, 2)),
    (2, 5, (2, 1)),
    (2, 7, (1, -1)),
    (2, 7, (3, 3)),
    (2, 7, (3, 1)),
    (3, 3, (1, 1, 1)),
    (3, 3, (2, 2, 2)),
    (3, 3, (2, 1, -1)),
    (3, 5, (1, 1, 1)),
    (3, 5, (2, 2, 2)),
    (3, 5, (2, 1, -1)),
)
# At n = 1 an idempotent 1/2 + v e_1 has g v^2 = 1/4, so the idempotent count is 1 + chi(g). A zero parameter makes the
# norm form degenerate, outside the hypothesis of the counts.
PARAMETER_CONTROLS: tuple[tuple[int, int, tuple[int, ...]], ...] = ((1, 3, (1,)), (2, 3, (1, 0)), (2, 3, (0, 1)))
PARAMETER_CONTROL_COUNTS = {
    (1, 3, (1,)): {"nil2": 1, "idempotents": 2, "identity_failures": 0, "predicate_mismatches": 0},
    (2, 3, (1, 0)): {"nil2": 9, "idempotents": 18, "identity_failures": 0, "predicate_mismatches": 0},
    (2, 3, (0, 1)): {"nil2": 9, "idempotents": 18, "identity_failures": 0, "predicate_mismatches": 0},
}
DECLARED_MAP_LEVELS = (1, 2, 3, 4, 5)
# ANU QRNG draw docs/evidence/anu_qrng/draw-2026-12-19T195420Z.json, index 0.
GENERIC_SEED = 23436
GENERIC_TABLES = 4
GENERIC_CASES = ((2, 3), (3, 3), (3, 5))
TWO_TERM_DIMENSIONS = (16, 32)
TWO_TERM_PRIMES = (2, 3, 5, 7, 11)
# The D = 32 row is the census gororoba_quantum/annihilator_strata.py asserts from its own block count.
TWO_TERM_NU = {16: {"0": 126, "4": 84}, 32: {"0": 342, "4": 168, "8": 168, "12": 252}}
CHUNK = 1 << 17


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _bar(k: int) -> int:
    return 1 if k == 0 else -1


def twisted_coefficient(n: int, gammas: tuple[int, ...], i: int, j: int) -> int:
    """Coefficient c with e_i e_j = c e_(i ^ j) for (a, b)(c, d) = (ac + g conj(d) b, da + b conj(c)), g = gammas[n-1].

    Index i < 2^(n-1) is (e_i, 0) and i >= 2^(n-1) is (0, e_(i - 2^(n-1))); conj fixes e_0 and negates every other
    basis element."""
    if n == 0:
        return 1
    half = 1 << (n - 1)
    sub = gammas[: n - 1]
    if i < half and j < half:
        return twisted_coefficient(n - 1, sub, i, j)
    if i < half:
        return twisted_coefficient(n - 1, sub, j - half, i)
    if j < half:
        return _bar(j) * twisted_coefficient(n - 1, sub, i - half, j)
    return gammas[n - 1] * _bar(j - half) * twisted_coefficient(n - 1, sub, j - half, i - half)


@cache
def cd_table(n: int) -> Table:
    dim = 1 << n
    return tuple(tuple(cd_sign(dim, i, j) for j in range(dim)) for i in range(dim))


@cache
def parameter_table(n: int, gammas: tuple[int, ...]) -> Table:
    require(len(gammas) == n, f"{n} doubling parameters, got {gammas}")
    dim = 1 << n
    return tuple(tuple(twisted_coefficient(n, gammas, i, j) for j in range(dim)) for i in range(dim))


def flipped(table: Table) -> Table:
    rows = [list(row) for row in table]
    rows[1][2] = -rows[1][2]
    return tuple(tuple(row) for row in rows)


def generic_tables(seed: int) -> dict[int, list[Table]]:
    """Sign tables with e_0 = 1, e_i^2 = -1 and s(i, j) = -s(j, i) for distinct imaginary i, j, the strict upper
    triangle drawn uniformly from {-1, +1}; every table is drawn here, before any count."""
    rng = np.random.default_rng(seed)
    out: dict[int, list[Table]] = {}
    for n in sorted({n for n, _ in GENERIC_CASES}):
        dim = 1 << n
        tables = []
        for _ in range(GENERIC_TABLES):
            s = [[1] * dim for _ in range(dim)]
            for i in range(1, dim):
                s[i][i] = -1
                for j in range(i + 1, dim):
                    value = 2 * int(rng.integers(0, 2)) - 1
                    s[i][j], s[j][i] = value, -value
            tables.append(tuple(tuple(row) for row in s))
        out[n] = tables
    return out


@cache
def kernels(table: Table) -> tuple[tuple[np.ndarray, np.ndarray], ...]:
    """Per left index i: the permutation k -> k ^ i and the coefficients c(i, k ^ i), so (a_i e_i) b has k-th entry
    c(i, k ^ i) a_i b_(k ^ i)."""
    dim = len(table)
    out = []
    for i in range(dim):
        perm = np.array([k ^ i for k in range(dim)], dtype=np.int64)
        signs = np.array([table[i][int(j)] for j in perm], dtype=np.int64)
        out.append((perm, signs))
    return tuple(out)


def norm_weights(table: Table) -> np.ndarray:
    """N(e_0) = 1 and N(e_k) = -c(k, k), the coefficient of e_0 in e_k e_k negated."""
    return np.array([1] + [-table[k][k] for k in range(1, len(table))], dtype=np.int64)


def multiply(a: np.ndarray, b: np.ndarray, p: int, table: Table) -> np.ndarray:
    out = np.zeros_like(a)
    for i, (perm, signs) in enumerate(kernels(table)):
        out += a[:, i : i + 1] * (b[:, perm] * signs)
    return out % p


def count_range(task: tuple[int, Table, int, int]) -> tuple[int, int, int, int, int]:
    """Counts over an index range: x^2 = 0, x^4 = 0, idempotents other than 0 and 1, identity failures,
    predicate mismatches."""
    p, table, start, stop = task
    dim = len(table)
    index = np.arange(start, stop, dtype=np.int64)
    x = np.empty((index.size, dim), dtype=np.int64)
    rest = index.copy()
    for k in range(dim):
        x[:, k] = rest % p
        rest //= p
    x2 = multiply(x, x, p, table)
    x4 = multiply(x2, x2, p, table)
    norm = (x * x * norm_weights(table)).sum(axis=1) % p
    rhs = (2 * x[:, :1] * x) % p
    rhs[:, 0] = (rhs[:, 0] - norm) % p
    zero_square = ~x2.any(axis=1)
    one = np.zeros(dim, dtype=np.int64)
    one[0] = 1
    idempotent = (x2 == x).all(axis=1) & x.any(axis=1) & ~(x == one).all(axis=1)
    predicate = (x[:, 0] == 0) & (norm == 0)
    return (
        int(zero_square.sum()),
        int((~x4.any(axis=1)).sum()),
        int(idempotent.sum()),
        int((rhs != x2).any(axis=1).sum()),
        int((predicate != zero_square).sum()),
    )


def basis_associator_failures(table: Table) -> int:
    """Ordered basis triples (i, j, k), e_0 included, with (e_i e_j) e_k != e_i (e_j e_k)."""
    dim = len(table)
    return sum(
        table[i][j] * table[i ^ j][k] != table[j][k] * table[i][j ^ k]
        for i in range(dim)
        for j in range(dim)
        for k in range(dim)
    )


def closed_forms(n: int, p: int) -> dict[str, int]:
    """The counts of a nondegenerate norm of square discriminant, with h = 2^(n-1)."""
    h = 1 << (n - 1)
    return {
        "formula_nil2": p ** (2 * h - 2),
        "formula_idempotents": p ** (2 * h - 2) + p ** (h - 1),
        "formula_isotropic_lines": (p**h - 1) * (p ** (h - 1) + 1) // (p - 1),
    }


def run_tables(specs: list[tuple[int, int, Table]]) -> list[dict[str, Any]]:
    """One row per (n, p, table). The index ranges of every table share one map, so tables of one to 44 ranges, below
    the pool's item threshold on their own, still run in the pool."""
    tasks: list[tuple[int, Table, int, int]] = []
    spans = []
    for n, p, table in specs:
        total = p ** (1 << n)
        first = len(tasks)
        tasks += [(p, table, start, min(total, start + CHUNK)) for start in range(0, total, CHUNK)]
        spans.append((first, len(tasks)))
    counts = parallel.ordered_map(count_range, tasks)
    return [table_row(*spec, counts[first:last]) for spec, (first, last) in zip(specs, spans, strict=True)]


def table_row(n: int, p: int, table: Table, counts: list[tuple[int, int, int, int, int]]) -> dict[str, Any]:
    dim = 1 << n
    sums = [sum(column) for column in zip(*counts, strict=True)]
    require((sums[0] - 1) % (p - 1) == 0, f"A_{n} over F_{p}: square-zero set is not a union of lines")
    return {
        "n": n,
        "p": p,
        "dim": dim,
        "elements": p**dim,
        "nil2": sums[0],
        "nil4": sums[1],
        "idempotents": sums[2],
        "identity_failures": sums[3],
        "predicate_mismatches": sums[4],
        "isotropic_lines": sums[2] + (sums[0] - 1) // (p - 1),
        **closed_forms(n, p),
        "basis_associator_failures": basis_associator_failures(table),
    }


def run_table(n: int, p: int, table: Table) -> dict[str, Any]:
    return run_tables([(n, p, table)])[0]


Case = tuple[int, int, bool, tuple[int, ...] | None]


def case_table(case: Case) -> Table:
    n, _, flip, gammas = case
    table = cd_table(n) if gammas is None else parameter_table(n, gammas)
    return flipped(table) if flip else table


def label_case(row: dict[str, Any], case: Case) -> dict[str, Any]:
    _, _, flip, gammas = case
    return {**row, "flip": flip, "gammas": None if gammas is None else list(gammas)}


def run_case(n: int, p: int, flip: bool, gammas: tuple[int, ...] | None = None) -> dict[str, Any]:
    case = (n, p, flip, gammas)
    return label_case(run_table(n, p, case_table(case)), case)


def run_enumerations(seed: int) -> dict[str, list[dict[str, Any]]]:
    groups: dict[str, list[Case]] = {
        "cases": [(n, p, False, None) for n, p in CASES],
        "controls": [(n, p, flip, None) for n, p, flip in CONTROLS],
        "parameters": [(n, p, False, gammas) for n, p, gammas in PARAMETER_CASES],
        "parameter_controls": [(n, p, False, gammas) for n, p, gammas in PARAMETER_CONTROLS],
    }
    cases = [case for group in groups.values() for case in group]
    tables = generic_tables(seed)
    generic = [(n, p, index, table) for n, p in GENERIC_CASES for index, table in enumerate(tables[n])]
    specs = [(case[0], case[1], case_table(case)) for case in cases] + [(n, p, table) for n, p, _, table in generic]
    rows = iter(run_tables(specs))
    out = {name: [label_case(next(rows), case) for case in group] for name, group in groups.items()}
    out["generic"] = [{**next(rows), "table_index": index} for _, _, index, _ in generic]
    return out


def declared_map() -> dict[str, Any]:
    """Basis pairs where the parameterized doubling at all -1 parameters differs from cd_core.cd_sign."""
    mismatches = sum(
        parameter_table(n, (-1,) * n)[i][j] != cd_table(n)[i][j]
        for n in DECLARED_MAP_LEVELS
        for i in range(1 << n)
        for j in range(1 << n)
    )
    return {"levels": list(DECLARED_MAP_LEVELS), "mismatches": mismatches}


def left_matrix(dim: int, i: int, j: int, sign: int) -> list[list[int]]:
    """Integer matrix of b -> (e_i + sign e_j) b: column k holds (e_i + sign e_j) e_k."""
    m = [[0] * dim for _ in range(dim)]
    for k in range(dim):
        m[i ^ k][k] += cd_sign(dim, i, k)
        m[j ^ k][k] += sign * cd_sign(dim, j, k)
    return m


def rank_mod(matrix: list[list[int]], p: int) -> int:
    rows = [[v % p for v in row] for row in matrix]
    rank = 0
    for col in range(len(rows[0])):
        pivot = next((r for r in range(rank, len(rows)) if rows[r][col]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        inverse = pow(rows[rank][col], -1, p)
        rows[rank] = [v * inverse % p for v in rows[rank]]
        for r in range(len(rows)):
            if r != rank and rows[r][col]:
                factor = rows[r][col]
                rows[r] = [(a - factor * b) % p for a, b in zip(rows[r], rows[rank], strict=True)]
        rank += 1
    return rank


def rank_rational(matrix: list[list[int]]) -> int:
    rows = [[Fraction(v) for v in row] for row in matrix]
    rank = 0
    for col in range(len(rows[0])):
        pivot = next((r for r in range(rank, len(rows)) if rows[r][col]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for r in range(len(rows)):
            if r != rank and rows[r][col]:
                factor = rows[r][col] / rows[rank][col]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[rank], strict=True)]
        rank += 1
    return rank


def gram_spectrum_holds(matrix: list[list[int]]) -> bool:
    """G = L^T L satisfies G (G - 2) (G - 4) = 0 and tr G = 2D; with G symmetric this fixes the eigenvalues to
    {0, 2, 4}, and the trace then forces the multiplicities of 0 and 4 to agree. The trace condition holds for every
    two-term L by construction, since each column has two entries +-1."""
    m = np.array(matrix, dtype=np.int64)
    gram = m.T @ m
    eye = np.eye(len(matrix), dtype=np.int64)
    product = gram @ (gram - 2 * eye) @ (gram - 4 * eye)
    return not product.any() and int(np.trace(gram)) == 2 * len(matrix)


def two_term_row(task: tuple[int, int, int, int]) -> tuple[int, int, int, bool, tuple[int, ...]]:
    dim, i, j, sign = task
    m = left_matrix(dim, i, j, sign)
    return (i, j, sign, gram_spectrum_holds(m), (rank_rational(m), *(rank_mod(m, p) for p in TWO_TERM_PRIMES)))


def two_term_kernels(dim: int) -> dict[str, Any]:
    tasks = [(dim, i, j, sign) for i in range(1, dim) for j in range(i + 1, dim) for sign in (1, -1)]
    rows = parallel.ordered_map(two_term_row, tasks)
    nu = {(i, j, sign): dim - ranks[0] for i, j, sign, _, ranks in rows}
    odd = [p for p in TWO_TERM_PRIMES if p % 2]
    return {
        "dim": dim,
        "elements": len(rows),
        "nu_histogram": {str(k): v for k, v in sorted(Counter(nu.values()).items())},
        "gram_failures": sum(not ok for *_, ok, _ in rows),
        "sign_dependent_pairs": sum(nu[(i, j, 1)] != nu[(i, j, -1)] for i, j, sign in nu if sign == 1),
        "odd_prime_rank_mismatches": {
            str(p): sum(ranks[1 + TWO_TERM_PRIMES.index(p)] != ranks[0] for *_, ranks in rows) for p in odd
        },
        "f2_kernel_dimension": dim // 2,
        "f2_rank_other_than_half": sum(ranks[1 + TWO_TERM_PRIMES.index(2)] != dim // 2 for *_, ranks in rows),
    }


def compute() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        **run_enumerations(GENERIC_SEED),
        "declared_map": declared_map(),
        "generic_seed": GENERIC_SEED,
        "two_term_kernels": [two_term_kernels(dim) for dim in TWO_TERM_DIMENSIONS],
    }


def require_counts(r: dict[str, Any], label: str) -> None:
    formulas = closed_forms(r["n"], r["p"])
    require({k: r[k] for k in formulas} == formulas, f"{label}: closed forms differ from those of (n, p)")
    require(r["identity_failures"] == 0, f"{label}: x^2 = 2 Re(x) x - N(x) fails at {r['identity_failures']} elements")
    require(r["predicate_mismatches"] == 0, f"{label}: nilpotent set differs from Re = 0, N = 0")
    require(r["nil2"] == r["formula_nil2"], f"{label}: nilpotent count {r['nil2']}")
    require(r["nil4"] == r["nil2"], f"{label}: x^4 = 0 count {r['nil4']}")
    require(r["idempotents"] == r["formula_idempotents"], f"{label}: idempotent count {r['idempotents']}")
    require(r["isotropic_lines"] == r["formula_isotropic_lines"], f"{label}: isotropic lines {r['isotropic_lines']}")


def validate(result: dict[str, Any]) -> None:
    require(result["schema"] == SCHEMA, f"schema {result['schema']!r}")
    require([(r["n"], r["p"]) for r in result["cases"]] == list(CASES), "case list")
    require([(r["n"], r["p"], r["flip"]) for r in result["controls"]] == list(CONTROLS), "control list")
    for r in result["cases"] + result["controls"]:
        require(r["gammas"] is None, f"A_{r['n']} over F_{r['p']}: parameters {r['gammas']} on a cd_core row")
    require(not any(r["flip"] for r in result["cases"] + result["parameters"]), "a case row carries the flipped sign")
    controls = [(r["n"], r["p"], tuple(r["gammas"])) for r in result["parameter_controls"]]
    require(controls == list(PARAMETER_CONTROLS), "parameter control list")
    for r in result["cases"]:
        require_counts(r, f"A_{r['n']} over F_{r['p']}")
        # A5-649: (D - 2)(D - 4)(D + 6)/2 ordered basis triples have a nonzero associator for every D >= 4.
        d = r["dim"]
        require(
            r["basis_associator_failures"] == (d - 2) * (d - 4) * (d + 6) // 2,
            f"A_{r['n']}: {r['basis_associator_failures']} basis associators",
        )
    for r in result["controls"]:
        expected = CONTROL_COUNTS[(r["n"], r["p"], r["flip"])]
        got = {k: r[k] for k in expected}
        require(got == expected, f"control {(r['n'], r['p'], r['flip'])}: {got}")
        if r["flip"]:
            require(r["identity_failures"] > 0, f"control {(r['n'], r['p'])}: the identity survives a flipped sign")
        else:
            require(r["identity_failures"] == 0, f"control {(r['n'], r['p'])}: identity")
    by_key = {(r["n"], r["p"], r["flip"]): r for r in result["controls"]}
    n1 = by_key[(1, 3, False)]
    require(n1["idempotents"] != n1["formula_idempotents"], "n = 1 lies inside the idempotent formula")
    expected_map = {"levels": list(DECLARED_MAP_LEVELS), "mismatches": 0}
    require(result["declared_map"] == expected_map, f"declared map: {result['declared_map']}")
    params = [(r["n"], r["p"], tuple(r["gammas"])) for r in result["parameters"]]
    require(params == list(PARAMETER_CASES), "parameter case list")
    for r in result["parameters"]:
        require_counts(r, f"A_{r['n']} over F_{r['p']} at parameters {r['gammas']}")
    unflipped = {(r["n"], r["p"]): r["idempotents"] for r in result["cases"] + result["controls"] if not r["flip"]}
    for r in result["parameter_controls"]:
        key = (r["n"], r["p"], tuple(r["gammas"]))
        expected = PARAMETER_CONTROL_COUNTS[key]
        require({k: r[k] for k in expected} == expected, f"parameter control {key}")
        require(r["idempotents"] != unflipped[(r["n"], r["p"])], f"parameter control {key}: no change")
    require(result["generic_seed"] == GENERIC_SEED, "generic seed")
    require(len(result["generic"]) == GENERIC_TABLES * len(GENERIC_CASES), "generic table count")
    for r in result["generic"]:
        label = f"generic table {r['table_index']} at A_{r['n']} over F_{r['p']}"
        require_counts(r, label)
        if r["n"] >= 3:
            require(r["basis_associator_failures"] > 0, f"{label}: associative")
    require([r["dim"] for r in result["two_term_kernels"]] == list(TWO_TERM_DIMENSIONS), "two-term dimensions")
    for r in result["two_term_kernels"]:
        label = f"two-term kernels at D = {r['dim']}"
        dim = r["dim"]
        require(r["elements"] == (dim - 1) * (dim - 2), f"{label}: {r['elements']} elements")
        require(r["nu_histogram"] == TWO_TERM_NU[dim], f"{label}: histogram {r['nu_histogram']}")
        require(r["gram_failures"] == 0, f"{label}: Gram spectrum outside {{0, 2, 4}}")
        require(r["sign_dependent_pairs"] == 0, f"{label}: kernel dimension depends on the relative sign")
        no_mismatch = {str(p): 0 for p in TWO_TERM_PRIMES if p % 2}
        require(r["odd_prime_rank_mismatches"] == no_mismatch, f"{label}: {r['odd_prime_rank_mismatches']}")
        require(r["f2_rank_other_than_half"] == 0, f"{label}: rank over F_2 other than D / 2")


def self_test() -> None:
    def control(baseline: bool, mutant: bool, name: str) -> None:
        require(baseline and not mutant, f"control {name}: baseline {baseline}, mutant {mutant}")

    base = run_case(2, 3, False)
    flip = run_case(2, 3, True)
    control(base["identity_failures"] == 0, flip["identity_failures"] == 0, "identity under one negated sign")
    control(base["predicate_mismatches"] == 0, flip["predicate_mismatches"] == 0, "nilpotent predicate")
    control(base["nil2"] == base["formula_nil2"], flip["nil2"] == flip["formula_nil2"], "nilpotent count")
    control(
        base["idempotents"] == base["formula_idempotents"],
        run_case(1, 3, False)["idempotents"] == run_case(1, 3, False)["formula_idempotents"],
        "idempotent formula at n = 2 against n = 1",
    )
    twisted = run_case(2, 3, False, (2, 2))
    control(
        twisted["idempotents"] == base["idempotents"],
        run_case(1, 3, False, (1,))["idempotents"] == run_case(1, 3, False, (-1,))["idempotents"],
        "parameter independence at n = 2 against n = 1",
    )
    generic = generic_tables(GENERIC_SEED)[2][0]
    control(
        run_table(2, 3, generic)["identity_failures"] == 0,
        run_table(2, 3, flipped(generic))["identity_failures"] == 0,
        "generic antisymmetric table against one symmetric pair",
    )
    ranks = {(i, j): rank_rational(left_matrix(16, i, j, 1)) for i in range(1, 16) for j in range(i + 1, 16)}
    # A singular element whose rational rank differs from D / 2, so its F_2 rank D / 2 must differ from it.
    i, j = next(key for key, rank in ranks.items() if rank not in (16, 8))
    m = left_matrix(16, i, j, 1)
    control(rank_mod(m, 3) == rank_rational(m), rank_mod(m, 2) == rank_rational(m), "kernel reduction at 3 against 2")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test: 7 paired controls pass")
        return 0
    result = compute()
    validate(result)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
        return 0
    if args.check.read_text(encoding="utf-8") != text:
        print("record differs from its recomputation", file=sys.stderr)
        return 1
    print("record matches its recomputation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
