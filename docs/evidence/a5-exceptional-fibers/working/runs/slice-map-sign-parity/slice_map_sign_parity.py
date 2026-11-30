"""The sign-parity law of the induced slice maps of E8-bar, same-sign X, W8 and Iso into N+ and N-.

Reads only the retained Q(i) records induced-*.json of the four induced-slice-map runs (ledger rows A5-598, A5-644,
A5-724, A5-727). Each holds the lift G, rows indexed by the weight-slice generators and columns by the header
generators, and the two selections, one-based indices into itertools.combinations(range(1, 10), 4). For a quadruple q
and a set S, p_S(q) = (-1)^|q cap S|. Predictions Q1 to Q4 are in predictions.md.

The support of G splits into blocks (sign_blocks), each with its own sign freedom, so the law is tested entrywise:
G+[i, j] / G-[i, j] = sigma p_W(weight i) p_H(header j) (Q2), and conj(G-[i, j]) / G-[i, j] =
tau p_W(weight i) p_B(header j) (Q3). law_pairs lists every pair of sets that fits, the control that the sets are not
forced by the selections, and common_to_all_fibers their intersection over the four fibers.

--write writes result.json; --check recomputes it and compares bytes; --self-test requires three tampered inputs to
fail: one entry of G at N+ negated (Q2), the header parity set {1, 2, 4} in place of {1, 2, 3} (Q2), and one entry of G
at N- multiplied by 1 + i (Q1 and Q3).
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

import sympy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402

RUNS = HERE.parent
RESULT = HERE / "result.json"
# Fiber -> (run directory, N- record, N+ record).
FIBERS = {
    "E8-bar": ("e8-induced-slice-map", "induced-nm.json", "induced-np.json"),
    "X": ("x-induced-slice-map", "induced-xm.json", "induced-xp.json"),
    "W8": ("w8-induced-slice-map", "induced-wm.json", "induced-wp.json"),
    "Iso": ("iso-induced-slice-map", "induced-im.json", "induced-ip.json"),
}
QUADRUPLES = list(itertools.combinations(range(1, 10), 4))
HEADER_SET = (1, 2, 3)
WEIGHT_SET = (1, 3, 7)
CONJUGATION_SET = (4, 8, 9)
# Found after the run as common to all four fibers (common_to_all_fibers); Q3 as predicted used CONJUGATION_SET.
COMMON_CONJUGATION_SET = (4, 5, 8, 9)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def gaussian(entry: str) -> sympy.Expr:
    return sympy.nsimplify(sympy.sympify(entry.replace("i", "I")))


def parity(quadruple: tuple[int, ...], subset: tuple[int, ...]) -> int:
    return -1 if len(set(quadruple) & set(subset)) % 2 else 1


def load(fiber: str) -> dict[str, Any]:
    directory, minus, plus = FIBERS[fiber]
    records = [json.loads((RUNS / directory / name).read_text(encoding="utf-8")) for name in (minus, plus)]
    require(records[0]["selected_header"] == records[1]["selected_header"], f"{fiber}: header selections differ")
    require(records[0]["selected_weight"] == records[1]["selected_weight"], f"{fiber}: weight selections differ")
    return {
        "minus": [[gaussian(e) for e in row] for row in records[0]["map"]],
        "plus": [[gaussian(e) for e in row] for row in records[1]["map"]],
        "header": [QUADRUPLES[int(k) - 1] for k in records[0]["selected_header"]],
        "weight": [QUADRUPLES[int(k) - 1] for k in records[0]["selected_weight"]],
    }


def mask(quadruple: tuple[int, ...]) -> int:
    return sum(1 << (k - 1) for k in quadruple)


def ratios(minus: list[list[sympy.Expr]], plus: list[list[sympy.Expr]]) -> dict[tuple[int, int], int] | None:
    """G+[i, j] / G-[i, j] on the common support, each plus or minus 1, or None when the supports or a ratio differ."""
    out: dict[tuple[int, int], int] = {}
    for i, (row_m, row_p) in enumerate(zip(minus, plus, strict=True)):
        for j, (a, b) in enumerate(zip(row_m, row_p, strict=True)):
            if a == 0 and b == 0:
                continue
            if a == 0 or b == 0:
                return None
            q = sympy.simplify(b / a)
            if q not in (1, -1):
                return None
            out[(i, j)] = int(q)
    return out


def conjugation_ratios(minus: list[list[sympy.Expr]]) -> dict[tuple[int, int], int] | None:
    """conj(G-[i, j]) / G-[i, j] on the support, each plus or minus 1 (the entry real or imaginary), or None."""
    out: dict[tuple[int, int], int] = {}
    for i, row in enumerate(minus):
        for j, a in enumerate(row):
            if a == 0:
                continue
            q = sympy.simplify(sympy.conjugate(a) / a)
            if q not in (1, -1):
                return None
            out[(i, j)] = int(q)
    return out


def components(support: list[tuple[int, int]], rows: int) -> int:
    """Connected components of the bipartite support graph; each carries its own sign freedom (r, c) -> (-r, -c)."""
    parent = list(range(rows + 1 + max((j for _i, j in support), default=0)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in support:
        parent[find(i)] = find(rows + j)
    return len({find(i) for i, _j in support} | {find(rows + j) for _i, j in support})


def law_sign(table: dict[tuple[int, int], int], rows: list[int], columns: list[int], s_row: int, s_col: int) -> int:
    """sigma when table[i, j] = sigma p_(s_row)(row i) p_(s_col)(column j) on every entry, else 0."""
    sigma = 0
    for (i, j), value in table.items():
        predicted = (-1) ** (bin(rows[i] & s_row).count("1") + bin(columns[j] & s_col).count("1"))
        if sigma == 0:
            sigma = value * predicted
        elif value * predicted != sigma:
            return 0
    return sigma


def law_pairs(table: dict[tuple[int, int], int], rows: list[int], columns: list[int]) -> list[tuple[int, int]]:
    """Every pair (S_row, S_col) of subsets of {1..9}, as bit masks, that satisfies the law on this table."""
    return [(a, b) for a in range(512) for b in range(512) if law_sign(table, rows, columns, a, b)]


def subset(bits: int) -> list[int]:
    return [k + 1 for k in range(9) if bits >> k & 1]


def analyze(item: tuple[str, dict[str, Any], tuple[int, ...]]) -> dict[str, Any]:
    fiber, data, header_set = item
    rows = [mask(q) for q in data["weight"]]
    columns = [mask(q) for q in data["header"]]
    table = ratios(data["minus"], data["plus"])
    entry: dict[str, Any] = {"generators": len(columns), "Q1": table is not None}
    if table is None:
        return entry
    entry["support"] = len(table)
    entry["sign_blocks"] = components(list(table), len(rows))
    sigma = law_sign(table, rows, columns, mask(WEIGHT_SET), mask(header_set))
    entry["Q2"] = sigma != 0
    entry["Q2_sigma"] = sigma
    entry["transport_pairs"] = law_pairs(table, rows, columns)
    conj = conjugation_ratios(data["minus"])
    entry["Q3_entries_real_or_imaginary"] = conj is not None
    if conj is None:
        entry["Q3"] = False
        return entry
    tau = law_sign(conj, rows, columns, mask(WEIGHT_SET), mask(CONJUGATION_SET))
    entry["Q3"] = tau != 0
    entry["Q3_sigma"] = tau
    entry["conjugation_pairs"] = law_pairs(conj, rows, columns)
    entry["common_conjugation_law"] = law_sign(conj, rows, columns, mask(WEIGHT_SET), mask(COMMON_CONJUGATION_SET)) != 0
    return entry


def build(data: dict[str, dict[str, Any]], header_set: tuple[int, ...] = HEADER_SET) -> dict[str, Any]:
    names = list(FIBERS)
    results = ordered_map(analyze, [(name, data[name], header_set) for name in names], min_items=2)
    fibers = dict(zip(names, results, strict=True))
    common: dict[str, list[list[list[int]]]] = {}
    for kind in ("transport_pairs", "conjugation_pairs"):
        shared = set.intersection(*(set(map(tuple, f.get(kind, []))) for f in fibers.values()))
        common[kind] = [[subset(a), subset(b)] for a, b in sorted(shared)]
    for f in fibers.values():
        for kind in ("transport_pairs", "conjugation_pairs"):
            if kind in f:
                f[kind + "_count"] = len(f.pop(kind))
    return {
        "common_to_all_fibers": common,
        "schema": "a5-slice-map-sign-parity-v1",
        "sets": {
            "header": list(HEADER_SET),
            "weight": list(WEIGHT_SET),
            "conjugation_predicted": list(CONJUGATION_SET),
            "conjugation_common": list(COMMON_CONJUGATION_SET),
        },
        "fibers": fibers,
        "Q1": all(f["Q1"] for f in fibers.values()),
        "Q2": all(f.get("Q2", False) for f in fibers.values()),
        "Q3": all(f.get("Q3", False) for f in fibers.values()),
        "common_conjugation_law": all(f.get("common_conjugation_law", False) for f in fibers.values()),
    }


def render(record: dict[str, Any]) -> str:
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def self_test(data: dict[str, dict[str, Any]]) -> None:
    clean = build(data)
    require(clean["Q1"] and clean["Q2"] and clean["common_conjugation_law"], "the clean records fail Q1, Q2 or the law")
    tampered = {name: dict(value) for name, value in data.items()}
    plus = [list(row) for row in data["Iso"]["plus"]]
    i, j = next((i, j) for i, row in enumerate(plus) for j, v in enumerate(row) if v != 0)
    plus[i][j] = -plus[i][j]
    tampered["Iso"] = {**data["Iso"], "plus": plus}
    require(not build(tampered)["Q2"], "control 1: a negated entry of G at N+ passes Q2")
    require(not build(data, header_set=(1, 2, 4))["Q2"], "control 2: the header set {1, 2, 4} passes Q2")
    minus = [list(row) for row in data["W8"]["minus"]]
    i, j = next((i, j) for i, row in enumerate(minus) for j, v in enumerate(row) if v != 0)
    minus[i][j] = sympy.expand(minus[i][j] * (1 + sympy.I))
    fiber = analyze(("W8", {**data["W8"], "minus": minus}, HEADER_SET))
    require(not fiber["Q1"] and not fiber.get("Q3", False), "control 3: an entry times 1 + i passes Q1 or Q3")
    print("self-test: 3 controls rejected")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = {name: load(name) for name in FIBERS}
    if args.self_test:
        self_test(data)
        return 0
    text = render(build(data))
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
        print(f"wrote {RESULT.name}")
        return 0
    if RESULT.read_text(encoding="utf-8") != text:
        print("result.json differs from the recomputed record", file=sys.stderr)
        return 1
    print("result.json reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
