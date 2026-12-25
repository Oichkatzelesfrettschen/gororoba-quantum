"""Nilpotent types of six G_2 derivations, the index of g_2 in so(2^n - 1), and the triality sum behind t_8.

- The six nilpotent derivations of the A5-751 chart, classified by the ranks of their powers on the 15 imaginary
  sedenion coordinates, two copies of the 7-dimensional representation and one trivial line.
- The ratio tr(X^2) / tr_7(X^2) of the diagonal action on the imaginary part of A_n, n = 3 to 7.
- For so(8): the triality triple (L_a, L_a + R_a, -L_a) of octonion multiplications, and the sum over the vector and the
  two half-spin weights of 24 tr F^4 - c (tr F^2)^2, as a polynomial in c and the four Cartan parameters.

Usage:
    "$PYTHON" scripts/cd_g2_spin8_checks.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import cache
from itertools import product
from pathlib import Path
from typing import Any

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart"
for folder in (CHART, ROOT / "scripts", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(folder))
import iso_nm_polynomial_chart as chart  # noqa: E402

from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

# Jordan types on the 7-dimensional representation of the nonzero nilpotent orbits of G_2
# (Collingwood and McGovern, Nilpotent Orbits in Semisimple Lie Algebras, Section 8.4).
ORBITS = {(2, 2, 1, 1, 1): "A1", (3, 2, 2): "short A1", (3, 3, 1): "G2(a1)", (7,): "G2"}
EXPECTED = [[2, 2, 1, 1, 1]] * 2 + [[3, 3, 1]] * 4
X = sp.symbols("x1:5")
SCHEMA = "cd-g2-spin8-checks-v1"
LEVELS = range(3, 8)
SQUARE = sp.Symbol("c")
TRIALITY_SUM = "-12*(c - 6)*(x1**2 + x2**2 + x3**2 + x4**2)**2"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def left(dim: int, i: int) -> sp.Matrix:
    out = sp.zeros(dim, dim)
    for k in range(dim):
        out[i ^ k, k] = cd_sign(dim, i, k)
    return out


def right(dim: int, i: int) -> sp.Matrix:
    out = sp.zeros(dim, dim)
    for k in range(dim):
        out[i ^ k, k] = cd_sign(dim, k, i)
    return out


def jordan_type(ranks: list[int], dim: int) -> list[int]:
    """Block sizes of a nilpotent matrix from the ranks of its powers X, X^2, ..., the last one 0."""
    longer = [r - s for r, s in zip([dim, *ranks], [*ranks, 0], strict=True)]
    return [sum(count > k for count in longer) for k in range(longer[0])]


def seven_type(blocks: list[int]) -> list[int]:
    """The type on the 7-dimensional representation, from two copies of it and one trivial line."""
    require(blocks[-1] == 1 and blocks[:-1:2] == blocks[1:-1:2], "two copies and a trivial line")
    return blocks[:-1:2]


def orbit_row(motion: int) -> dict[str, Any]:
    terms = chart.MOTIONS[motion]
    x = chart.split_matrix(terms)
    ranks: list[int] = []
    power = x
    while not ranks or ranks[-1]:
        ranks.append(int(power.rank()))
        power = power * x
    jordan = seven_type(jordan_type(ranks, 15))
    return {"derivation": [list(t) for t in terms], "ranks": ranks, "jordan": jordan, "orbit": ORBITS[tuple(jordan)]}


@cache
def octonion_derivation() -> sp.Matrix:
    """D_(a, b) = [L_a, L_b] + [L_a, R_b] + [R_a, R_b] at a = e_1, b = e_2."""
    la, lb, ra, rb = left(8, 1), left(8, 2), right(8, 1), right(8, 2)
    return la * lb - lb * la + la * rb - rb * la + ra * rb - rb * ra


@cache
def tower_derivation(level: int) -> sp.Matrix:
    """The octonion derivation on each octonion block of A_n."""
    return sp.diag(*([octonion_derivation()] * (1 << (level - 3))))


def leibniz_failures(item: tuple[int, int]) -> int:
    """Failures of the Leibniz rule on the products e_i e_j, i fixed."""
    level, i = item
    dim = 1 << level
    big = tower_derivation(level)
    failures = 0
    for j in range(dim):
        image = cd_sign(dim, i, j) * big[:, i ^ j]
        leibniz = sp.zeros(dim, 1)
        for k in range(dim):
            if big[k, i]:
                leibniz[k ^ j] += big[k, i] * cd_sign(dim, k, j)
            if big[k, j]:
                leibniz[i ^ k] += big[k, j] * cd_sign(dim, i, k)
        failures += image != leibniz
    return failures


def index_ratio(level: int) -> int:
    """The index is the ratio of the two trace forms."""
    seven, big = octonion_derivation(), tower_derivation(level)
    small = sum(seven[r, c] * seven[c, r] for r in range(8) for c in range(8))
    large = sum(value * big[c, r] for (r, c), value in big.todok().items())
    require(small != 0 and large % small == 0, "the ratio of the trace forms is an integer")
    return int(large // small)


def triality_failures() -> int:
    """Failures of a (x y) = ((a x + x a) y) - x (a y) over the octonion basis, a imaginary."""
    failures = 0
    for a in range(1, 8):
        la = left(8, a)
        both = la + right(8, a)
        for x in range(8):
            difference = la * left(8, x) - left(8, x) * (-la)
            for k in range(8):
                if both[k, x]:
                    difference -= both[k, x] * left(8, k)
            failures += difference != sp.zeros(8, 8)
    return failures


def weights() -> dict[str, list[sp.Expr]]:
    half = [
        sp.Rational(1, 2) * sum(s * v for s, v in zip(signs, X, strict=True)) for signs in product((1, -1), repeat=4)
    ]
    even = [w for signs, w in zip(product((1, -1), repeat=4), half, strict=True) if signs.count(-1) % 2 == 0]
    odd = [w for signs, w in zip(product((1, -1), repeat=4), half, strict=True) if signs.count(-1) % 2 == 1]
    return {"vector": [s * v for v in X for s in (1, -1)], "even": even, "odd": odd}


def quartic(spectrum: list[sp.Expr], square: int | sp.Symbol) -> sp.Expr:
    """24 tr F^4 - square (tr F^2)^2 on the Cartan subalgebra."""
    return sp.expand(24 * sum(w**4 for w in spectrum) - square * sum(w**2 for w in spectrum) ** 2)


def triality_sum() -> str:
    """The sum over the three representations, factored, with the coefficient of (tr F^2)^2 as the symbol c."""
    return str(sp.factor(sum(quartic(spectrum, SQUARE) for spectrum in weights().values())))


def record() -> dict[str, Any]:
    spectra = weights()
    pfaffian = sp.expand(X[0] * X[1] * X[2] * X[3])
    half = sp.Rational(1, 2)
    halves = {
        name: str(sp.expand((quartic(spectra[name], 6) + half * quartic(spectra["vector"], 6)) / pfaffian))
        for name in ("even", "odd")
    }
    items = [(level, i) for level in LEVELS for i in range(1 << level)]
    failures = dict.fromkeys(LEVELS, 0)
    for (level, _), count in zip(items, ordered_map(leibniz_failures, items, min_items=2), strict=True):
        failures[level] += count
    return {
        "schema": SCHEMA,
        "derivations": ordered_map(orbit_row, list(range(len(chart.MOTIONS))), min_items=2),
        "index": [
            {"level": level, "leibniz_failures": failures[level], "index": ratio}
            for level, ratio in zip(LEVELS, ordered_map(index_ratio, list(LEVELS), min_items=2), strict=True)
        ],
        "triality_failures": triality_failures(),
        "triality_sum": triality_sum(),
        "half_spin_pfaffian_coefficient": halves,
    }


def verify(data: dict[str, Any]) -> None:
    require(data["schema"] == SCHEMA, "schema")
    require([row["jordan"] for row in data["derivations"]] == EXPECTED, "Jordan types of the six derivations")
    for row in data["derivations"]:
        require(seven_type(jordan_type(row["ranks"], 15)) == row["jordan"], "ranks and Jordan type")
        require(ORBITS[tuple(row["jordan"])] == row["orbit"], "orbit of the Jordan type")
    require([row["level"] for row in data["index"]] == list(LEVELS), "the levels of the index")
    for row in data["index"]:
        require(row["leibniz_failures"] == 0, f"derivation at level {row['level']}")
        require(row["index"] == 1 << (row["level"] - 3), f"index at level {row['level']}")
    require(data["triality_failures"] == 0, "the triality triple")
    require(data["triality_sum"] == TRIALITY_SUM, "the triality sum of 24 tr F^4 - c (tr F^2)^2")
    require(data["half_spin_pfaffian_coefficient"] == {"even": "288", "odd": "-288"}, "Pfaffian parts")


def self_test() -> None:
    require(octonion_derivation()[:, 0] == sp.zeros(8, 1), "a derivation annihilates 1")
    require(octonion_derivation() != sp.zeros(8, 8), "the derivation is nonzero")
    require(triality_sum() == TRIALITY_SUM, "the triality sum")
    for blocks in ORBITS:
        x = sp.diag(*[sp.Matrix(b, b, lambda i, j: int(j == i + 1)) for b in (*blocks, *blocks, 1)])
        ranks = [int((x**k).rank()) for k in range(1, blocks[0] + 1)]
        require(tuple(seven_type(jordan_type(ranks, 15))) == blocks, f"Jordan type {blocks}")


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
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text)
    verify(data)
    if args.check:
        require(args.check.read_text() == text, f"{args.check} differs from the replay")
    print("record: pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
