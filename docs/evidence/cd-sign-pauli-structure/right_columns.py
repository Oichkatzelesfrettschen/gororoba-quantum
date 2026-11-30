"""Right multiplication in the Cayley-Dickson sign table: column flip sets and their F_2 degrees.

Statement S4 of README.md. For q > 0 the column x -> f_n(x, q) of the sign table, the sign of R_(e_q) = right
multiplication by e_q, equals c_q + 1 + u_q . x + 1_(G_n(q))(x) with G_n(q) = F_n(q) symdiff {0, q}, where (u, c, F) are
the row data of S2. G obeys G_3 = {} and, with D = 2^m,
G_(m+1)(p) = G_m(p) U (D + G_m(p)) for 0 < p < D, G_(m+1)(D) = {}, G_(m+1)(D + p') = F_m(p') U (D + F_m(p')),
so the column degree at level m + 1 of q = D + p' is the F_2 degree of 1_(F_m(p')) at level m. Equivalently
R_a = -C L_a C for pure imaginary a, with C = diag(1, -1, ..., -1).

--write recomputes right-columns.json; --check recomputes it and compares bytes; --self-test runs paired controls that
each must fail: the column flip set taken as F (the symmetric difference dropped), a G recursion with G(D) = {0, D}, one
flipped sign in a column, and C replaced by the identity in the operator identity.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cd_sign_pauli_structure as s2  # noqa: E402

cd_core = s2.cd_core
parallel = s2.parallel
RESULT = HERE / "right-columns.json"
LEVEL_MIN = s2.LEVEL_MIN
LEVEL_MAX = s2.LEVEL_MAX
FlipLevel = list[frozenset[int]]


def column_bits(n: int, q: int, flipped: tuple[int, int] | None = None) -> int:
    """Bit x of the result is f(x, q), with (-1)^f = cd_core.cd_sign(2^n, x, q); flipped names one (x, q) to negate."""
    dim = 1 << n
    bits = sum(s2.sign_bit(dim, x, q) << x for x in range(dim))
    if flipped is not None and flipped[1] == q:
        bits ^= 1 << flipped[0]
    return bits


def column_item(task: tuple[int, int]) -> int:
    n, q = task
    return column_bits(n, q)


def column_flips(level: s2.Level, drop_symdiff: bool = False) -> FlipLevel:
    """G(q) = F(q) symdiff {0, q} for q > 0 and G(0) = {}; drop_symdiff keeps F, the first control."""
    return [
        frozenset() if q == 0 else (f if drop_symdiff else f ^ frozenset({0, q})) for q, (_u, _c, f) in enumerate(level)
    ]


def double_columns(columns: FlipLevel, rows: s2.Level, wrong_d: bool = False) -> FlipLevel:
    """G of A_(m+1) from G and F of A_m, D = 2^m; wrong_d sets G(D) = {0, D}, the second control."""
    d = len(columns)
    out: FlipLevel = [frozenset()]
    out += [g | frozenset(d + x for x in g) for g in columns[1:]]
    out.append(frozenset({0, d}) if wrong_d else frozenset())
    out += [f | frozenset(d + x for x in f) for _u, _c, f in rows[1:]]
    return out


def column_levels(rows: dict[int, s2.Level], wrong_d: bool = False) -> dict[int, FlipLevel]:
    levels: dict[int, FlipLevel] = {LEVEL_MIN: [frozenset() for _ in range(1 << LEVEL_MIN)]}
    for n in range(LEVEL_MIN + 1, LEVEL_MAX + 1):
        levels[n] = double_columns(levels[n - 1], rows[n - 1], wrong_d)
    return levels


def column_mismatches(n: int, rows: s2.Level, columns: FlipLevel, measured: list[int]) -> int:
    """Columns q > 0 whose bits differ from c_q + 1 + u_q . x + 1_G(q)(x)."""
    count = 0
    for q in range(1, 1 << n):
        u, c, _f = rows[q]
        predicted = sum((c ^ 1 ^ s2.parity(u & x) ^ (x in columns[q])) << x for x in range(1 << n))
        count += predicted != measured[q]
    return count


def operator_failures(n: int, conjugate: bool = True) -> int:
    """Pairs (x, q), q > 0, where R_(e_q) e_x differs from -C L_(e_q) C e_x; conjugate=False drops C (control)."""
    dim = 1 << n

    def c(x: int) -> int:
        return 1 if x == 0 or not conjugate else -1

    return sum(
        cd_core.cd_sign(dim, x, q) != -c(x) * c(x ^ q) * cd_core.cd_sign(dim, q, x)
        for q in range(1, dim)
        for x in range(dim)
    )


def operator_item(n: int) -> int:
    return operator_failures(n)


def degree_item(task: tuple[int, int]) -> int:
    bits, n = task
    return int(s2.degree(bits, n))


def histogram(values: list[int]) -> dict[str, int]:
    return {str(key): values.count(key) for key in sorted(set(values))}


def measure() -> dict[int, list[int]]:
    tasks = [(n, q) for n in range(LEVEL_MIN, LEVEL_MAX + 1) for q in range(1 << n)]
    bits = parallel.ordered_map(column_item, tasks)
    out: dict[int, list[int]] = {n: [] for n in range(LEVEL_MIN, LEVEL_MAX + 1)}
    for (n, _q), value in zip(tasks, bits, strict=True):
        out[n].append(value)
    return out


def build_record(measured: dict[int, list[int]] | None = None) -> dict[str, Any]:
    columns_measured = measure() if measured is None else measured
    rows = s2.build_levels(s2.seed_level())
    recursion = column_levels(rows)
    # Every F_2 degree is independent of the others, so all of them go through one ordered_map.
    tasks = [(columns_measured[n][q], n) for n in range(LEVEL_MIN, LEVEL_MAX + 1) for q in range(1, 1 << n)]
    tasks += [
        (sum(1 << x for x in rows[n][p][2]), n) for n in range(LEVEL_MIN, LEVEL_MAX + 1) for p in range(1, 1 << n)
    ]
    degrees = iter(parallel.ordered_map(degree_item, tasks))
    column_degree_of = {n: [next(degrees) for _q in range(1, 1 << n)] for n in range(LEVEL_MIN, LEVEL_MAX + 1)}
    row_degree_of = {n: [next(degrees) for _p in range(1, 1 << n)] for n in range(LEVEL_MIN, LEVEL_MAX + 1)}
    levels: dict[str, Any] = {}
    for n in range(LEVEL_MIN, LEVEL_MAX + 1):
        direct = column_flips(rows[n])
        measured_n = columns_measured[n]
        column_degrees = column_degree_of[n]
        row_flip_degrees = row_degree_of[n]
        entry = {
            "columns": (1 << n) - 1,
            "column_mismatches": column_mismatches(n, rows[n], direct, measured_n),
            "recursion_differences": sum(a != b for a, b in zip(direct, recursion[n], strict=True)),
            "column_degree_histogram": histogram(column_degrees),
            "column_flip_size_histogram": histogram([len(direct[q]) for q in range(1, 1 << n)]),
            "row_flip_degree_histogram": histogram(row_flip_degrees),
            "max_column_degree": max(column_degrees),
        }
        if n > LEVEL_MIN:
            half = 1 << (n - 1)
            below = row_degree_of[n - 1]
            upper = column_degrees[half:]
            entry["upper_columns_matching_row_flip_degree_below"] = sum(
                a == max(b, 1) for a, b in zip(upper, below, strict=True)
            )
        levels[str(n)] = entry
    operator = parallel.ordered_map(operator_item, list(range(1, LEVEL_MAX + 1)))
    return {
        "schema": "cd-sign-right-columns-v1",
        "levels": levels,
        "operator_identity_failures": {str(n): value for n, value in enumerate(operator, start=1)},
    }


def expected_column_degrees(n: int) -> dict[str, int]:
    """n + 4 columns of degree 1 and 2^(k+1) - 1 of degree k for k = 2 to n - 2; at n = 3 all seven have degree 1."""
    out = {"1": n + 4}
    out.update({str(k): (1 << (k + 1)) - 1 for k in range(2, n - 1)})
    return out


def validate(record: dict[str, Any]) -> None:
    for n_text, entry in record["levels"].items():
        n = int(n_text)
        s2.require(entry["column_mismatches"] == 0, f"n = {n}: a column differs from its affine part plus G")
        s2.require(
            entry["column_degree_histogram"] == expected_column_degrees(n),
            f"n = {n}: the column degree histogram differs from the stated count",
        )
        s2.require(entry["recursion_differences"] == 0, f"n = {n}: the G recursion differs from F symdiff {{0, q}}")
        if n > LEVEL_MIN:
            s2.require(
                entry["upper_columns_matching_row_flip_degree_below"] == (1 << (n - 1)) - 1,
                f"n = {n}: an upper column degree differs from the row flip degree one level down",
            )
    s2.require(all(v == 0 for v in record["operator_identity_failures"].values()), "R = -C L C fails")


def render(record: dict[str, Any]) -> str:
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def self_test() -> None:
    rows = s2.build_levels(s2.seed_level())
    n = 4
    measured = [column_bits(n, q) for q in range(1 << n)]
    s2.require(column_mismatches(n, rows[n], column_flips(rows[n]), measured) == 0, "the clean column check fails")
    dropped = column_mismatches(n, rows[n], column_flips(rows[n], drop_symdiff=True), measured)
    s2.require(dropped > 0, "control 1: the column check accepts F in place of G")
    wrong = column_levels(rows, wrong_d=True)
    s2.require(column_flips(rows[5]) != wrong[5], "control 2: the recursion with G(D) = {0, D} is accepted")
    flipped = [column_bits(n, q, flipped=(3, 9)) for q in range(1 << n)]
    s2.require(column_mismatches(n, rows[n], column_flips(rows[n]), flipped) == 1, "control 3: a flipped sign passes")
    s2.require(operator_failures(3) == 0, "the clean operator identity fails")
    s2.require(operator_failures(3, conjugate=False) > 0, "control 4: R = -L passes without C")
    retained = json.loads(RESULT.read_text(encoding="utf-8"))
    validate(retained)
    retained["levels"]["5"]["column_degree_histogram"] = {"1": 9, "2": 3, "3": 7}
    try:
        validate(retained)
    except AssertionError:
        pass
    else:
        raise AssertionError("control 5: the count 2^k - 1 of degree k passes validate at n = 5")
    print(f"self-test: 5 controls rejected (control 1 leaves {dropped} columns)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    record = build_record()
    validate(record)
    text = render(record)
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
        print(f"wrote {RESULT.name}")
        return 0
    if RESULT.read_text(encoding="utf-8") != text:
        print("right-columns.json differs from the recomputed record", file=sys.stderr)
        return 1
    print("right-columns.json reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
