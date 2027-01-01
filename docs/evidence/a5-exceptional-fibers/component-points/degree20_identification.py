"""The degree-20 component of the W8 fiber cone is a section of a degenerate Segre cone, over Q(i).

Claim. Let Z be the set of pairs (s, l) of a symmetric 4 x 4 matrix s of rank at most 1 and a 2-form l on a
4-dimensional space with a ^ l = 0 for every row a of s and l ^ l = 0. Z is the flat limit of the Segre cone {a (x) b}
as b tends to a. At the N+ and at the N- basepoint the zero set of the degree-20 minimal prime of the W8 quadric ideal
K over Q(i) (ledger row A5-421) is the section of Z by w = 0 for a nondegenerate 2-form w, through the linear map PHI
below. No hyperplane section of the Segre variety P^3 x P^3 is projectively equivalent to it over any extension of
Q(i), and so the component is not the adjoint variety of SL_4.

Relation to A5-456. That row proves with Singular elimination that the degree-20 prime is the ideal of a section
w12 + w34 = 0 of the closure of {(a a^T, a ^ c)}. This script reaches the same section by linear algebra on the
quadrics, and adds the equations of Z, the singular locus and the comparison with the sections of P^3 x P^3.

Proof. The script checks the steps marked (*) in exact arithmetic.
1. (*) PHI sends the 24 coordinates onto a 15-dimensional space of linear forms, a complement of w in the 16
   coordinates of (s, l); so it embeds {w = 0} in the 24-space.
2. (*) PHI(K) and the multiples of w span the quadrics of the equations of Z and the multiples of w. So the image of
   the section of Z is the zero set of K on the 15-dimensional space.
3. The section is irreducible of dimension 6. Over an algebraic closure its points with s != 0 are (a a^T, a ^ c) with
   w(a, c) = 0, the image of an irreducible quadric of dimension 7 under a map whose fibers are c + k a up to the sign
   of (a, c). A point (0, a ^ c) is the limit of (t^2 a a^T, a ^ c), the image of (t a, c / t), as t tends to 0.
4. K has dimension 6 and two minimal primes of dimension 6, which contain 9 and 4 independent linear forms (A5-421 and
   the retained record quadric-ideals-macaulay2-w8-qi). An irreducible closed subset of dimension 6 is a component, and
   one that spans 15 = 24 - 9 dimensions is the degree-20 one.
   (*) The section spans {w = 0}: points of it have rank 15.
5. (*) At (0, e_0 ^ e_2) the equations have Jacobian rank 9, below the codimension 10, so the section is singular
   there. The symplectic group of w acts on the section and carries that point to every (0, l) with l != 0, which
   form a quadric threefold; so the singular locus has projective dimension at least 3. A hyperplane section of    P^3
   x P^3 by a matrix of rank r is singular exactly at the pairs ([a], [b]) with a and b in the kernels, of dimension 2
   (3 - r) for r < 4    and empty for r = 4. That is at most 2 for r >= 2, and at r = 1 the section is reducible.

Inputs. The two retained ideals qi-g24-*.txt.

Arithmetic. Gaussian rationals as pairs of Fraction; a rank over Q(i) is half the rank of the realified matrix over Q,
computed by python-flint. No float and no random draw enters.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/component-points/degree20_identification.py --out PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/component-points/degree20_identification.py --check PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/component-points/degree20_identification.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections.abc import Sequence
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Any

import flint

HERE = Path(__file__).resolve().parent
IDEALS = HERE.parent / "working/runs/quadric-ideals-macaulay2-w8-qi"

Gauss = tuple[Fraction, Fraction]
Poly = dict[tuple[int, ...], Gauss]  # sorted variable indices -> coefficient
ZERO: Gauss = (Fraction(0), Fraction(0))
ONE: Gauss = (Fraction(1), Fraction(0))

S = {pair: n for n, pair in enumerate((i, j) for i in range(4) for j in range(i, 4))}
L = {pair: 10 + n for n, pair in enumerate(combinations(range(4), 2))}
FORMS = 16

# Ideal file -> e, a square root of -1. PHI sends y_k to the listed terms (coefficient, power of e, coordinate).
SOURCES = {"qi-g24-2774e7babc00.txt": 1, "qi-g24-cd34b93859b3.txt": -1}
HALF = Fraction(1, 2)
# The five coordinates y_1, y_2, y_3, y_23 and y_24 are absent and map to 0.
PHI: dict[int, list[tuple[Fraction | int, int, int]]] = {
    4: [(1, 0, S[0, 0])],
    5: [(1, 0, S[0, 1])],
    6: [(1, 0, S[0, 2])],
    7: [(HALF, 1, S[1, 1])],
    8: [(1, 0, S[0, 3]), (HALF, 1, S[1, 2])],
    9: [(1, 0, S[1, 3])],
    10: [(1, 0, L[0, 1])],
    11: [(1, 0, L[0, 2])],
    12: [(1, 0, L[1, 2])],
    13: [(-1, 1, L[1, 2])],
    14: [(1, 0, L[1, 3])],
    15: [(-1, 1, L[1, 3])],
    16: [(-1, 1, L[0, 2])],
    17: [(-1, 0, S[0, 3]), (HALF, 1, S[1, 2])],
    18: [(HALF, 1, S[2, 2])],
    19: [(1, 0, S[2, 3])],
    20: [(1, 0, S[3, 3])],
    21: [(-1, 0, L[2, 3])],
    22: [(1, 1, L[2, 3])],
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def times(x: Gauss, y: Gauss) -> Gauss:
    return x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0]


def accumulate(poly: Poly, key: Sequence[int], value: Gauss) -> None:
    name = tuple(sorted(key))
    old = poly.get(name, ZERO)
    poly[name] = (old[0] + value[0], old[1] + value[1])


def parse(line: str) -> Poly:
    """A line of a retained ideal: terms (c)*y(j)*y(k) joined by +, c = n, i, n*i or -n in nested parentheses."""
    poly: Poly = {}
    matches = list(re.finditer(r"\(([^y]*?)\)\*y\((\d+)\)\*y\((\d+)\)(?:\+|$)", line))
    require("".join(m[0] for m in matches) == line, f"unread part of {line}")
    for m in matches:
        text = m[1].replace("(", "").replace(")", "").replace("*", "")
        imaginary = text.endswith("i")
        digits = text.removesuffix("i")
        number = Fraction({"": "1", "-": "-1"}.get(digits, digits))
        value = (Fraction(0), number) if imaginary else (number, Fraction(0))
        accumulate(poly, (int(m[2]) - 1, int(m[3]) - 1), value)
    return poly


def phi(root: int) -> dict[int, dict[int, Gauss]]:
    """The image of each y_(k+1), as a linear form in the coordinates of (s, l)."""
    out: dict[int, dict[int, Gauss]] = {k: {} for k in range(24)}
    for k, terms in PHI.items():
        for coefficient, power, form in terms:
            c = Fraction(coefficient)
            out[k - 1][form] = (Fraction(0), c * root) if power else (c, Fraction(0))
    return out


def substitute(poly: Poly, images: dict[int, dict[int, Gauss]]) -> Poly:
    out: Poly = {}
    for (j, k), value in poly.items():
        for a, x in images[j].items():
            for b, y in images[k].items():
                accumulate(out, (a, b), times(value, times(x, y)))
    return out


def equations_of_z() -> list[Poly]:
    """2 x 2 minors of s, the 3-forms (row of s) ^ l, and the Pfaffian of l."""
    minus: Gauss = (Fraction(-1), Fraction(0))

    def s(i: int, j: int) -> int:
        return S[min(i, j), max(i, j)]

    polys = []
    pairs = list(combinations(range(4), 2))
    for (i, j), (k, m) in ((a, b) for a in pairs for b in pairs if a <= b):
        poly: Poly = {}
        accumulate(poly, (s(i, k), s(j, m)), ONE)
        accumulate(poly, (s(i, m), s(j, k)), minus)
        polys.append(poly)
    for row in range(4):
        for i, j, k in combinations(range(4), 3):
            poly = {}
            accumulate(poly, (s(row, i), L[j, k]), ONE)
            accumulate(poly, (s(row, j), L[i, k]), minus)
            accumulate(poly, (s(row, k), L[i, j]), ONE)
            polys.append(poly)
    poly = {}
    accumulate(poly, (L[0, 1], L[2, 3]), ONE)
    accumulate(poly, (L[0, 2], L[1, 3]), minus)
    accumulate(poly, (L[0, 3], L[1, 2]), ONE)
    return [*polys, poly]


def form_w(root: int) -> dict[int, Gauss]:
    """w = l_12 + 2 e l_03, nondegenerate: each index of 0..3 occurs in exactly one term."""
    return {L[1, 2]: ONE, L[0, 3]: (Fraction(0), Fraction(2 * root))}


def rank(rows: Sequence[dict[Any, Gauss]]) -> int:
    """Rank over Q(i): half the rank over Q of the matrix with a + b i -> [[a, -b], [b, a]]."""
    columns = {key: n for n, key in enumerate(sorted({key for row in rows for key in row}))}
    width = len(columns)
    table: list[list[flint.fmpq]] = []
    for row in rows:
        upper = [flint.fmpq(0)] * (2 * width)
        lower = [flint.fmpq(0)] * (2 * width)
        for key, (a, b) in row.items():
            n = columns[key]
            upper[n] = lower[width + n] = flint.fmpq(a.numerator, a.denominator)
            lower[n] = flint.fmpq(b.numerator, b.denominator)
            upper[width + n] = -lower[n]
        table += [upper, lower]
    value = int(flint.fmpq_mat(table).rank())
    require(value % 2 == 0, "a realified matrix has even rank")
    return value // 2


def multiples(form: dict[int, Gauss]) -> list[Poly]:
    """The products of a linear form with the 16 coordinates."""
    out = []
    for variable in range(FORMS):
        poly: Poly = {}
        for other, value in form.items():
            accumulate(poly, (variable, other), value)
        out.append(poly)
    return out


def wedge(a: Sequence[int], c: Sequence[int]) -> dict[int, Gauss]:
    return {L[i, j]: (Fraction(a[i] * c[j] - a[j] * c[i]), Fraction(0)) for i, j in L}


def section_point(a: Sequence[int], c: Sequence[int], root: int) -> dict[int, Gauss]:
    """(a a^T, a ^ c') with c' = f(h) c - f(c) h, f = w(a, .) and h a unit vector with f(h) != 0: a point of w = 0."""
    w = form_w(root)

    def value(x: dict[int, Gauss]) -> Gauss:
        total = ZERO
        for key, coefficient in w.items():
            term = times(coefficient, x.get(key, ZERO))
            total = (total[0] + term[0], total[1] + term[1])
        return total

    units = [[int(i == j) for j in range(4)] for i in range(4)]
    h = next(u for u in units if value(wedge(a, u)) != ZERO)
    along, across = wedge(a, c), wedge(a, h)
    fh, fc = value(across), value(along)
    point: dict[int, Gauss] = {n: (Fraction(a[i] * a[j]), Fraction(0)) for (i, j), n in S.items()}
    for key in along:
        x, y = times(fh, along[key]), times(fc, across[key])
        point[key] = (x[0] - y[0], x[1] - y[1])
    require(value(point) == ZERO, "the point lies on w = 0")
    return point


def evaluate(poly: Poly, point: dict[int, Gauss]) -> Gauss:
    total = ZERO
    for (j, k), value in poly.items():
        term = times(value, times(point.get(j, ZERO), point.get(k, ZERO)))
        total = (total[0] + term[0], total[1] + term[1])
    return total


def jacobian_rank(polys: Sequence[Poly], form: dict[int, Gauss], point: dict[int, Gauss]) -> int:
    rows: list[dict[int, Gauss]] = [dict(form)]
    for poly in polys:
        row: dict[int, Gauss] = {}
        for (j, k), value in poly.items():
            for variable, other in ((j, k), (k, j)):
                x, old = times(value, point.get(other, ZERO)), row.get(variable, ZERO)
                row[variable] = (old[0] + x[0], old[1] + x[1])
        rows.append(row)
    return rank(rows)


def identification(source: str, root: int, images: dict[int, dict[int, Gauss]]) -> dict[str, Any]:
    lines = (IDEALS / source).read_text(encoding="utf-8").splitlines()
    require(lines[0] == "generators 24 relations 144" and len(lines) == 145, f"{source}: header")
    relations = [parse(line) for line in lines[1:]]
    w, equations = form_w(root), equations_of_z()
    from_k = [substitute(poly, images) for poly in relations] + multiples(w)
    from_z = equations + multiples(w)
    vectors = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    vectors += [[x + y for x, y in zip(a, b, strict=True)] for a, b in combinations(vectors, 2)]
    points = [
        section_point(a, c, root) for a in vectors for c in vectors if any(v != ZERO for v in wedge(a, c).values())
    ]
    require(all(evaluate(poly, point) == ZERO for poly in equations for point in points), "the points lie on Z")
    singular = {L[0, 2]: ONE}
    smooth = section_point([1, 0, 0, 0], [0, 1, 0, 0], root)
    forms = list(images.values())
    return {
        "source": source,
        "root": root,
        "rank_of_images": rank(forms),
        "rank_of_images_with_w": rank([*forms, w]),
        "quadrics_from_ideal": rank(from_k),
        "quadrics_from_section": rank(from_z),
        "quadrics_joint": rank(from_k + from_z),
        "quadrics_modulo_w": rank(from_z) - rank(multiples(w)),
        "span_of_section_points": rank(points),
        "jacobian_rank_at_singular_point": jacobian_rank(equations, w, singular),
        "jacobian_rank_at_rank_one_point": jacobian_rank(equations, w, smooth),
    }


def validate(result: dict[str, Any]) -> None:
    require([row["source"] for row in result["identifications"]] == list(SOURCES), "both basepoints")
    for row in result["identifications"]:
        require(row["rank_of_images"] == 15 and row["rank_of_images_with_w"] == 16, "step 1")
        joint = row["quadrics_joint"]
        require(row["quadrics_from_ideal"] == row["quadrics_from_section"] == joint, "step 2")
        require(row["quadrics_modulo_w"] == 36, "36 quadrics modulo w")
        require(row["span_of_section_points"] == 15, "step 4")
        require(row["jacobian_rank_at_singular_point"] == 9, "step 5: singular at (0, e_0 ^ e_2)")
        require(row["jacobian_rank_at_rank_one_point"] == 10, "codimension 10 at a point with s != 0")


def build_result() -> dict[str, Any]:
    result: dict[str, Any] = {
        "schema": "a5-w8-degree20-identification/1",
        "identifications": [identification(source, root, phi(root)) for source, root in SOURCES.items()],
        "inputs": {name: hashlib.sha256((IDEALS / name).read_bytes()).hexdigest() for name in SOURCES},
    }
    validate(result)
    return result


def self_test() -> None:
    """Each control holds on the input of the record and fails on a mutant."""
    source, root = next(iter(SOURCES.items()))

    def carried(images: dict[int, dict[int, Gauss]], used_root: int = root) -> bool:
        row = identification(source, used_root, images)
        return bool(row["quadrics_from_ideal"] == row["quadrics_from_section"] == row["quadrics_joint"])

    require(carried(phi(root)), "PHI carries the ideal to the section")
    require(not carried(phi(-root), -root), "the other square root of -1 in PHI and w does not")
    require(not carried(phi(-root)), "the other square root of -1 in PHI alone does not")
    require(not carried(phi(root), -root), "the other square root of -1 in w alone does not")
    changed = phi(root)
    changed[20] = {L[2, 3]: ONE}
    require(not carried(changed), "one changed sign of PHI does not")
    w, equations = form_w(root), equations_of_z()
    point = {L[0, 2]: ONE}
    require(jacobian_rank(equations, w, point) == 9, "the section is singular at (0, e_0 ^ e_2)")
    generic = section_point([1, 1, 0, 0], [0, 0, 1, 1], root)
    require(jacobian_rank(equations, w, generic) == 10, "the section is smooth at a point with s != 0")
    print("self-test passed: 3 controls")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, help="recompute and compare with a written record")
    mode.add_argument("--self-test", action="store_true", help="run the paired controls")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return 0
    text = json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n"
    if arguments.out:
        arguments.out.write_text(text, encoding="utf-8")
        return 0
    require(arguments.check.read_text(encoding="utf-8") == text, "the record differs from its recomputation")
    print("record matches its recomputation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
