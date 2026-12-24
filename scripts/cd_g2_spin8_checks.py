"""Nilpotent types of six G_2 derivations, the index of g_2 in so(2^n - 1), and the triality sum behind t_8.

- The six nilpotent derivations of the A5-751 chart, classified by the ranks of X and X^2 on the 15 imaginary sedenion
  coordinates, two copies of the 7-dimensional representation and one trivial line.
- The ratio tr(X^2) / tr_7(X^2) of the diagonal action on the imaginary part of A_n, n = 3 to 7.
- For so(8): the triality triple (L_a, L_a + R_a, -L_a) of octonion multiplications, and the sum over the vector and the
  two half-spin weights of 24 tr F^4 - 6 (tr F^2)^2, as a polynomial in the four Cartan parameters.

Usage:
    "$PYTHON" scripts/cd_g2_spin8_checks.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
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

# Ranks of (X, X^2) on two copies of the 7-dimensional representation, for the nonzero nilpotent orbits of G_2
# (Collingwood and McGovern, Nilpotent Orbits in Semisimple Lie Algebras, Section 8.4).
ORBITS = {(4, 0): "A1", (8, 2): "short A1", (8, 4): "G2(a1)", (12, 10): "G2"}
JORDAN = {"A1": [2, 2, 1, 1, 1], "short A1": [3, 2, 2], "G2(a1)": [3, 3, 1], "G2": [7]}
EXPECTED = ["A1", "A1", "G2(a1)", "G2(a1)", "G2(a1)", "G2(a1)"]
X = sp.symbols("x1:5")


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


def orbit_rows() -> list[dict[str, Any]]:
    rows = []
    for terms in chart.MOTIONS:
        x = chart.split_matrix(terms)
        ranks = (int(x.rank()), int((x * x).rank()))
        orbit = ORBITS[ranks]
        rows.append(
            {"derivation": [list(t) for t in terms], "ranks": list(ranks), "orbit": orbit, "jordan": JORDAN[orbit]}
        )
    return rows


def octonion_derivation() -> sp.Matrix:
    """D_(a, b) = [L_a, L_b] + [L_a, R_b] + [R_a, R_b] at a = e_1, b = e_2."""
    la, lb, ra, rb = left(8, 1), left(8, 2), right(8, 1), right(8, 2)
    return la * lb - lb * la + la * rb - rb * la + ra * rb - rb * ra


def index_row(level: int) -> dict[str, int]:
    """The derivation acts on each octonion block of A_n; the index is the ratio of the two trace forms."""
    dim = 1 << level
    seven = octonion_derivation()
    big = sp.diag(*([seven] * (dim // 8)))
    failures = 0
    for i, j in product(range(dim), repeat=2):
        image = cd_sign(dim, i, j) * big[:, i ^ j]
        leibniz = sp.zeros(dim, 1)
        for k in range(dim):
            if big[k, i]:
                leibniz[k ^ j] += big[k, i] * cd_sign(dim, k, j)
            if big[k, j]:
                leibniz[i ^ k] += big[k, j] * cd_sign(dim, i, k)
        failures += image != leibniz
    small = sum(seven[r, c] * seven[c, r] for r in range(8) for c in range(8))
    large = sum(big[r, c] * big[c, r] for r in range(dim) for c in range(dim) if big[r, c])
    require(small != 0 and large % small == 0, "the ratio of the trace forms is an integer")
    return {"level": level, "leibniz_failures": failures, "index": int(large // small)}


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


def quartic(spectrum: list[sp.Expr], square: int) -> sp.Expr:
    """24 tr F^4 - square (tr F^2)^2 on the Cartan subalgebra."""
    return sp.expand(24 * sum(w**4 for w in spectrum) - square * sum(w**2 for w in spectrum) ** 2)


def triality_sum(square: int) -> str:
    return str(sp.expand(sum(quartic(spectrum, square) for spectrum in weights().values())))


def record() -> dict[str, Any]:
    spectra = weights()
    pfaffian = sp.expand(X[0] * X[1] * X[2] * X[3])
    half = sp.Rational(1, 2)
    halves = {
        name: str(sp.expand((quartic(spectra[name], 6) + half * quartic(spectra["vector"], 6)) / pfaffian))
        for name in ("even", "odd")
    }
    return {
        "schema": "cd-g2-spin8-checks-v1",
        "derivations": orbit_rows(),
        "index": [index_row(level) for level in range(3, 8)],
        "triality_failures": triality_failures(),
        "triality_sum": triality_sum(6),
        "triality_sum_with_square_5": triality_sum(5),
        "half_spin_pfaffian_coefficient": halves,
    }


def verify(data: dict[str, Any]) -> None:
    require([row["orbit"] for row in data["derivations"]] == EXPECTED, "orbits of the six derivations")
    for row in data["index"]:
        require(row["leibniz_failures"] == 0, f"derivation at level {row['level']}")
        require(row["index"] == 1 << (row["level"] - 3), f"index at level {row['level']}")
    require(data["triality_failures"] == 0, "the triality triple")
    require(data["triality_sum"] == "0", "the triality sum of 24 tr F^4 - 6 (tr F^2)^2")
    require(data["triality_sum_with_square_5"] != "0", "another square coefficient passes")
    require(data["half_spin_pfaffian_coefficient"] == {"even": "288", "odd": "-288"}, "Pfaffian parts")


def self_test() -> None:
    require(octonion_derivation()[:, 0] == sp.zeros(8, 1), "a derivation annihilates 1")
    require(octonion_derivation() != sp.zeros(8, 8), "the derivation is nonzero")
    require(triality_sum(6) == "0" and triality_sum(5) != "0", "the triality sum and its control")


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
