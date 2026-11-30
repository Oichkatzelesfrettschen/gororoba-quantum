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


def shape_problems(fiber: str, record: dict[str, Any]) -> None:
    """Rows match the weight selection and columns the header selection; selections are distinct indices 1..126."""
    weight, header = [int(k) for k in record["selected_weight"]], [int(k) for k in record["selected_header"]]
    for name, selection in (("weight", weight), ("header", header)):
        require(len(set(selection)) == len(selection), f"{fiber}: a repeated {name} selection")
        require(all(1 <= k <= len(QUADRUPLES) for k in selection), f"{fiber}: a {name} selection outside 1..126")
    require(len(record["map"]) == len(weight), f"{fiber}: the map has {len(record['map'])} rows for {len(weight)}")
    require(all(len(row) == len(header) for row in record["map"]), f"{fiber}: a map row of another width")


def load(fiber: str) -> dict[str, Any]:
    directory, minus, plus = FIBERS[fiber]
    records = [json.loads((RUNS / directory / name).read_text(encoding="utf-8")) for name in (minus, plus)]
    require(records[0]["selected_header"] == records[1]["selected_header"], f"{fiber}: header selections differ")
    require(records[0]["selected_weight"] == records[1]["selected_weight"], f"{fiber}: weight selections differ")
    for record in records:
        shape_problems(fiber, record)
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


def factorization(table: dict[tuple[int, int], int], rows: int) -> bool:
    """Whether signs r, c exist with table[i, j] = r_i c_j on every entry: solved block by block from one seed each."""
    r: dict[int, int] = {}
    c: dict[int, int] = {}
    pending = sorted(table)
    while pending:
        i0, _j0 = pending[0]
        r[i0] = 1
        changed = True
        while changed:
            changed = False
            for i, j in pending:
                if i in r and j not in c:
                    c[j], changed = table[(i, j)] * r[i], True
                elif j in c and i not in r:
                    r[i], changed = table[(i, j)] * c[j], True
        pending = [(i, j) for i, j in pending if i not in r]
    return all(r[i] * c[j] == value for (i, j), value in table.items())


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


def affine_dimension(pairs: list[tuple[int, int]]) -> int:
    """GF(2) dimension of the affine span of the pairs, each read as an 18-bit vector (S_row, S_col)."""
    if not pairs:
        return -1
    base = pairs[0][0] | pairs[0][1] << 9
    basis: list[int] = []
    for a, b in pairs[1:]:
        vector = (a | b << 9) ^ base
        for element in basis:
            vector = min(vector, vector ^ element)
        if vector:
            basis.append(vector)
    return len(basis)


def subset(bits: int) -> list[int]:
    return [k + 1 for k in range(9) if bits >> k & 1]


def analyze(item: tuple[str, dict[str, Any], tuple[int, ...]]) -> dict[str, Any]:
    fiber, data, header_set = item
    rows = [mask(q) for q in data["weight"]]
    columns = [mask(q) for q in data["header"]]
    table = ratios(data["minus"], data["plus"])
    entry: dict[str, Any] = {"generators": len(columns), "Q1": table is not None and factorization(table, len(rows))}
    if table is None:
        return entry
    entry["support"] = len(table)
    entry["sign_blocks"] = components(list(table), len(rows))
    sigma = law_sign(table, rows, columns, mask(WEIGHT_SET), mask(header_set))
    entry["Q2"] = sigma == 1
    entry["Q2_sigma"] = sigma
    entry["transport_pairs"] = law_pairs(table, rows, columns)
    conj = conjugation_ratios(data["minus"])
    entry["Q3_entries_real_or_imaginary"] = conj is not None
    if conj is None:
        entry["Q3"] = False
        entry["common_conjugation_law"] = False
        return entry
    tau = law_sign(conj, rows, columns, mask(WEIGHT_SET), mask(CONJUGATION_SET))
    entry["Q3"] = tau != 0
    entry["Q3_sigma"] = tau
    entry["conjugation_pairs"] = law_pairs(conj, rows, columns)
    common_sigma = law_sign(conj, rows, columns, mask(WEIGHT_SET), mask(COMMON_CONJUGATION_SET))
    entry["common_conjugation_sigma"] = common_sigma
    entry["common_conjugation_law"] = common_sigma == 1
    return entry


def build(data: dict[str, dict[str, Any]], header_set: tuple[int, ...] = HEADER_SET) -> dict[str, Any]:
    names = list(FIBERS)
    results = ordered_map(analyze, [(name, data[name], header_set) for name in names], min_items=2)
    fibers = dict(zip(names, results, strict=True))
    common: dict[str, list[list[list[int]]]] = {}
    for kind in ("transport_pairs", "conjugation_pairs"):
        shared = set.intersection(*(set(map(tuple, f.get(kind, []))) for f in fibers.values()))
        common[kind] = [[subset(a), subset(b)] for a, b in sorted(shared)]
        common[kind + "_affine_dimension"] = affine_dimension(sorted(shared))  # type: ignore[assignment]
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


def tampered(data: dict[str, dict[str, Any]], fiber: str, **cells: Any) -> dict[str, dict[str, Any]]:
    return {**data, fiber: {**data[fiber], **cells}}


def self_test(data: dict[str, dict[str, Any]]) -> None:
    clean = build(data)
    require(clean["Q1"] and clean["Q2"] and clean["common_conjugation_law"], "the clean records fail Q1, Q2 or the law")
    iso = data["Iso"]
    plus = [list(row) for row in iso["plus"]]
    i, j = next((i, j) for i, row in enumerate(plus) for j, v in enumerate(row) if v != 0)
    plus[i][j] = -plus[i][j]
    require(not build(tampered(data, "Iso", plus=plus))["Q2"], "control 1: a negated entry of G at N+ passes Q2")
    require(not build(data, header_set=(1, 2, 4))["Q2"], "control 2: the header set {1, 2, 4} passes Q2")
    minus = [list(row) for row in data["W8"]["minus"]]
    plus = [list(row) for row in data["W8"]["plus"]]
    i, j = next((i, j) for i, row in enumerate(minus) for j, v in enumerate(row) if v != 0)
    minus[i][j] = sympy.expand(minus[i][j] * (1 + sympy.I))
    plus[i][j] = sympy.expand(plus[i][j] * (1 + sympy.I))
    fiber = analyze(("W8", {**data["W8"], "minus": minus, "plus": plus}, HEADER_SET))
    require(fiber["Q1"] and fiber["Q2"], "control 3: scaling one entry of both lifts breaks Q1 or Q2")
    require(
        fiber["Q3_entries_real_or_imaginary"] is False and fiber["common_conjugation_law"] is False,
        "control 3: an entry times 1 + i passes the conjugation law",
    )
    negated = [[-v for v in row] for row in iso["plus"]]
    require(not build(tampered(data, "Iso", plus=negated))["Q2"], "control 4: G+ -> -G+ passes Q2")
    rotated = {"minus": [[sympy.I * v for v in row] for row in iso["minus"]],
               "plus": [[sympy.I * v for v in row] for row in iso["plus"]]}  # fmt: skip
    require(not build(tampered(data, "Iso", **rotated))["common_conjugation_law"], "control 5: i G passes the law")
    e8 = data["E8-bar"]["plus"]
    nonzero = [(i, j) for i, row in enumerate(e8) for j, v in enumerate(row) if v != 0]
    square = next(
        (i, j, k, c) for i, j in nonzero for k, c in nonzero if k > i and c > j and e8[i][c] != 0 and e8[k][j] != 0
    )
    broken = [list(row) for row in e8]
    broken[square[0]][square[1]] = -broken[square[0]][square[1]]
    require(not build(tampered(data, "E8-bar", plus=broken))["Q1"], "control 6: a non-factorizable sign passes Q1")
    record = json.loads((RUNS / FIBERS["Iso"][0] / FIBERS["Iso"][1]).read_text(encoding="utf-8"))
    record["selected_weight"] = [*record["selected_weight"], 1]
    try:
        shape_problems("Iso", record)
    except AssertionError:
        pass
    else:
        raise AssertionError("control 7: an extra weight selection passes the shape check")
    print("self-test: 7 controls rejected")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    names = list(FIBERS)
    data = dict(zip(names, ordered_map(load, names, min_items=2), strict=True))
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
