"""Box-kites of the Cayley-Dickson algebras by strut constant, against a recursion in the binary digits of S.

The algebra of dimension 2^n = 2 G has the assessors (i, G + (i xor S)), 0 < i < G, i != S, at the strut constant S,
0 < S < G. Two assessors i and j are joined when (e_i + s e_(G + (i xor S))) (e_j + t e_(G + (j xor S))) = 0 for some
signs s, t. A plane {0, a, b, a xor b} of F_2^(n - 1) modulo S gives the octahedron on a, b, a xor b and their partners
a xor S, b xor S, a xor b xor S. It is a box-kite when its twelve edges are present. The record counts the box-kites at
every S, by the products themselves, and holds a mutant sign table on which the recursion fails.

Usage:
    "$PYTHON" scripts/cd_box_kite_strut_counts.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / "scripts", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(folder))
from cd_null_operand_kernels import require, sign_table  # noqa: E402

from parallel import ordered_map  # noqa: E402

SCHEMA = "cd-box-kite-strut-counts-v1"
LEVELS = range(4, 9)
MUTANT_LEVEL = 6
MUTANT_DIFFERENCES = 16
Table = list[list[int]]


def joined(signs: Table, strut: int, i: int, j: int) -> bool:
    """Some e_i + s e_(G + (i xor S)) and e_j + t e_(G + (j xor S)) have product 0."""
    half = len(signs) >> 1
    p, q = half + (i ^ strut), half + (j ^ strut)
    return any(
        signs[i][j] + s * t * signs[p][q] == 0 and t * signs[i][q] + s * signs[p][j] == 0 for s, t in ((1, 1), (1, -1))
    )


def octahedra(level: int, strut: int) -> list[tuple[int, int, int]]:
    """One (a, b, a xor b) of least representatives modulo S for each plane of the quotient."""
    lines = [i for i in range(1, 1 << (level - 1)) if i < i ^ strut]
    out = []
    for a, b in combinations(lines, 2):
        c = min(a ^ b, a ^ b ^ strut)
        if c > b:
            out.append((a, b, c))
    return out


def edges(signs: Table, strut: int, kite: tuple[int, int, int]) -> int:
    vertices = [(i, v) for i, v in enumerate(kite)] + [(i, v ^ strut) for i, v in enumerate(kite)]
    return sum(joined(signs, strut, u, v) for (i, u), (j, v) in combinations(vertices, 2) if i != j)


def strut_row(item: tuple[int, int]) -> tuple[int, int, int]:
    """(octahedra, those with twelve edges, those with some edges but not twelve)."""
    level, strut = item
    signs = sign_table(level)
    found = [edges(signs, strut, kite) for kite in octahedra(level, strut)]
    return len(found), found.count(12), sum(0 < e < 12 for e in found)


def rule(level: int, strut: int) -> int:
    """The recursion of the README."""
    if level == 4:
        return 1
    top, planes = 1 << (level - 2), (1 << (level - 3)) - 1
    if strut < top:
        return 4 * rule(level - 1, strut) + planes
    if strut == top:
        return total(level)
    return 4 * (total(level - 1) - rule(level - 1, strut - top)) + planes


def total(level: int) -> int:
    """The planes of F_2^(n - 2)."""
    size = 1 << (level - 2)
    return (size - 1) * (size // 2 - 1) // 3


def intervals(level: int, counts: list[int]) -> list[dict[str, int]]:
    out: list[dict[str, int]] = []
    for strut, count in enumerate(counts, 1):
        if out and out[-1]["box_kites"] == count:
            out[-1]["last"] = strut
        else:
            out.append({"first": strut, "last": strut, "box_kites": count})
    return out


def mutant_differences() -> int:
    """Strut constants at which one flipped pair of signs of the algebra below changes the count of box-kites."""
    level = MUTANT_LEVEL
    lower = sign_table(level - 1)
    lower[1][2], lower[2][1] = -lower[1][2], -lower[2][1]
    half = 1 << (level - 1)

    def sign(i: int, j: int) -> int:
        p, q = i % half, j % half
        if j < half:
            return lower[p][q] if i < half else lower[p][q] * (1 if q == 0 else -1)
        return lower[q][p] if i < half else -lower[q][p] * (1 if q == 0 else -1)

    signs = [[sign(i, j) for j in range(2 * half)] for i in range(2 * half)]
    return sum(
        [edges(signs, strut, kite) for kite in octahedra(level, strut)].count(12) != rule(level, strut)
        for strut in range(1, half)
    )


def record() -> dict[str, Any]:
    items = [(level, strut) for level in LEVELS for strut in range(1, 1 << (level - 1))]
    rows = dict(zip(items, ordered_map(strut_row, items[::-1], min_items=2)[::-1], strict=True))
    levels = []
    for level in LEVELS:
        found = [rows[level, strut] for strut in range(1, 1 << (level - 1))]
        levels.append(
            {
                "level": level,
                "octahedra": sorted({row[0] for row in found}),
                "partial": sum(row[2] for row in found),
                "intervals": intervals(level, [row[1] for row in found]),
            }
        )
    return {"schema": SCHEMA, "levels": levels, "mutant_differences": mutant_differences()}


def verify(data: dict[str, Any]) -> None:
    require(data["schema"] == SCHEMA, "schema")
    require([row["level"] for row in data["levels"]] == list(LEVELS), "the levels")
    for row in data["levels"]:
        level = row["level"]
        require(row["octahedra"] == [total(level)], f"number of octahedra at level {level}")
        require(row["partial"] == 0, f"an octahedron has every edge or none at level {level}")
        expected = intervals(level, [rule(level, strut) for strut in range(1, 1 << (level - 1))])
        require(row["intervals"] == expected, f"the recursion at level {level}")
        require(len({part["box_kites"] for part in expected}) == 1 << (level - 4), f"distinct values at level {level}")
    require(data["mutant_differences"] == MUTANT_DIFFERENCES, "strut constants that the mutant changes")


def self_test() -> None:
    require([strut_row((4, s)) for s in range(1, 8)] == [(1, 1, 0)] * 7, "seven box-kites of the sedenions")
    require([strut_row((5, s))[1] for s in range(1, 16)] == [7] * 8 + [3] * 7, "the algebra of dimension 32")
    require(mutant_differences() > 0, "the mutant")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test: pass")
        return 0
    data = record()
    text = json.dumps(data, indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    verify(data)
    if args.check:
        require(args.check.read_text() == text, f"{args.check} differs from the replay")
    print("record: pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
