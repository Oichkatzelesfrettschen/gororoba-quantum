"""F_5 and F_13 points of the components of the Iso, E8-bar and W8 fiber cones.

Claim. The retained Q(i) quadric ideals of the three fiber cones at the N+ and N- basepoints (ledger row A5-421),
reduced modulo q = 5 and q = 13 at either square root of -1, keep their dimension, degree and minimal primes. The
projective components have these numbers of points over F_q, at both roots and both basepoints:

    Iso, degree 23          q^4 + 3q^3 + 2q^2 + q + 1               1056    35504
    E8-bar, degree 11       q^4 + 3q^3 + 3q^2 + q + 1               1081    35673
    E8-bar, degree 4        q^3 + 2q^2 + 2q + 1                      186     2562
    their intersection      q^2 + q + 1                               31      183
    W8, degree 20           q^5 + q^4 + 2q^3 + 2q^2 + q + 1         4056   404600
    W8, degree 30           q^5 + 3q^4 + 3q^3 + 2q^2 + q + 1        5431   463919
    their intersection      q^4 + 2q^3 + 2q^2 + q + 1                931    33307

The degree-20 formula is (q^2 + 1)^2 (q + 1), the count of the section of the degenerate Segre cone Z that
degree20_identification.py identifies with this component over Q(i). A hyperplane section of the Segre variety
P^3 x P^3 over F_5 has 8711, 5586, 4961 or 4836 points at rank 1, 2, 3 or 4 of its 4 x 4 matrix, its only invariant
under GL_4(F_5) x GL_4(F_5), so the degree-20 component modulo 5 is no such section.

Scope. Two retained values of q support each formula; for the degree-20 component the identification derives it.

Inputs. The six retained ideals qi-g17-*.txt, qi-g21-*.txt and qi-g24-*.txt of
working/runs/quadric-ideals-macaulay2-w8-qi.

Arithmetic. Singular computes the minimal primes over F_q. The count is exact: partial points, normalized to first
nonzero coordinate 1, are extended one coordinate at a time and each generator is tested as soon as its last variable
is set, in 64-bit integers that stay below q^3 times the term count. No random draw enters.

Evidence class. The first five F_5 counts replay unretained runs of November 2026, and their F_13 counts were predicted
in predictions.md, committed before the first run over F_13. The last two formulas carry no committed prediction: their
coefficients are the base-5 digits of the F_5 counts, and the F_13 counts agree. Falsifier: another count in one case,
or a Segre section whose count differs from the rank formula.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/component-points/component_point_counts.py --out PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/component-points/component_point_counts.py --check PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/component-points/component_point_counts.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Sequence
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "a5-rank-strata-equations"))

import rederive_strata_equations as eq  # noqa: E402

import parallel  # noqa: E402

PRIMES = (5, 13)
IDEALS = HERE.parent / "working/runs/quadric-ideals-macaulay2-w8-qi"
BLOCK = 2_000_000  # partial points extended at once; bounds the memory of a count
SEGRE = {1: 8711, 2: 5586, 3: 4961, 4: 4836}

# Fiber: retained ideals, variables, relations, dimension, degree and minimal primes (degree: dimension).
FIBERS: dict[str, dict[str, Any]] = {
    "Iso": {
        "sources": ("qi-g17-563973c450c0.txt", "qi-g17-d3d123ecabde.txt"),
        "shape": (17, 68, 5, 23),
        "primes": {23: 5},
    },
    "Ehat": {
        "sources": ("qi-g21-14293914377d.txt", "qi-g21-f84111039824.txt"),
        "shape": (21, 148, 5, 11),
        "primes": {4: 4, 11: 5},
    },
    "W8": {
        "sources": ("qi-g24-2774e7babc00.txt", "qi-g24-cd34b93859b3.txt"),
        "shape": (24, 144, 6, 50),
        "primes": {20: 6, 30: 6},
    },
}
FORMULAS: dict[tuple[str, str], tuple[int, ...]] = {  # coefficients of 1, q, q^2, ...
    ("Iso", "23"): (1, 1, 2, 3, 1),
    ("Ehat", "11"): (1, 1, 3, 3, 1),
    ("Ehat", "4"): (1, 2, 2, 1),
    ("Ehat", "intersection"): (1, 1, 1),
    ("W8", "20"): (1, 1, 2, 2, 1, 1),
    ("W8", "30"): (1, 1, 2, 3, 3, 1),
    ("W8", "intersection"): (1, 1, 2, 2, 1),
}

Poly = dict[tuple[int, ...], int]  # sorted variable indices of each monomial -> integer coefficient


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def parse(text: str) -> Poly:
    """A Singular polynomial in y(1), y(2), ... with integer coefficients, as monomials on the indices 0, 1, ..."""
    poly: Poly = {}
    for term in re.findall(r"[+-]?[^+-]+", text.replace(" ", "")):
        coefficient = -1 if term[0] == "-" else 1
        monomial: list[int] = []
        for factor in term.lstrip("+-").split("*"):
            match = re.fullmatch(r"y\((\d+)\)(?:\^(\d+))?", factor)
            if match:
                monomial += [int(match[1]) - 1] * int(match[2] or 1)
            else:
                coefficient *= int(factor)
        key = tuple(sorted(monomial))
        poly[key] = poly.get(key, 0) + coefficient
    return {key: value for key, value in poly.items() if value}


def decompose(source: str, shape: tuple[int, ...], prime: int, root: int) -> dict[str, Any]:
    """Dimension, degree and minimal primes of the retained ideal modulo prime with i -> root."""
    variables, relations = shape[:2]
    lines = (IDEALS / source).read_text(encoding="utf-8").splitlines()
    require(lines[0] == f"generators {variables} relations {relations}", f"{source}: header")
    require(len(lines) == relations + 1, f"{source}: one line per relation")
    body = ",\n".join(line.replace("i", str(root)) for line in lines[1:])
    script = f"""LIB "primdec.lib";
ring r = {prime}, (y(1..{variables})), dp;
ideal K = {body};
ideal G = std(K); "RESULT ideal", dim(G), mult(G);
list L = minAssGTZ(K); int j, k; string t;
for (j = 1; j <= size(L); j++) {{
  ideal S = interred(L[j]); ideal T = std(S); t = "";
  for (k = 1; k <= size(S); k++) {{ t = t + ";" + string(S[k]); }}
  "RESULT prime" + string(j), dim(T), mult(T), t;
  kill S, T;
}}
quit;
"""
    out = eq.run_singular(script)
    require("singular_error" not in out, f"Singular: {out.get('singular_error')}")
    primes: dict[int, tuple[int, list[Poly]]] = {}
    for key, value in out.items():
        if key.startswith("prime"):
            dimension, degree, generators = value.split(" ", 2)
            require(int(degree) not in primes, "the minimal primes have distinct degrees")
            primes[int(degree)] = (int(dimension), [parse(g) for g in generators.strip("; ").split(";")])
    dimension, degree = out["ideal"].split()
    return {"dimension": int(dimension), "degree": int(degree), "primes": primes}


def variable_order(polys: Sequence[Poly], variables: int, reverse: bool) -> list[int]:
    """Greedy order: the next variable completes the most generators, ties by index (or by index reversed)."""
    supports = [{v for monomial in poly for v in monomial} for poly in polys]
    order: list[int] = []
    left = list(range(variables))[:: -1 if reverse else 1]
    while left:
        done = set(order)
        scores = [sum(1 for s in supports if v in s and s <= done | {v}) for v in left]
        order.append(left.pop(scores.index(max(scores))))
    return order


def survivors(points: np.ndarray, polys: Sequence[Poly], prime: int) -> np.ndarray:
    """The rows on which every polynomial vanishes modulo prime."""
    for poly in polys:
        values = np.zeros(len(points), dtype=np.int64)
        for monomial, coefficient in poly.items():
            term = np.full(len(points), coefficient % prime, dtype=np.int64)
            for v in monomial:
                term *= points[:, v]
            values += term
        points = points[values % prime == 0]
    return points


def projective_points(polys: Sequence[Poly], variables: int, prime: int, reverse: bool = False) -> int:
    """Number of F_prime points of the projective zero set; the first nonzero coordinate of a point is 1."""
    for poly in polys:
        degrees = {len(monomial) for monomial in poly}
        require(len(degrees) == 1 and 0 not in degrees, "every generator is homogeneous of positive degree")
    order = variable_order(polys, variables, reverse)
    position = {v: n for n, v in enumerate(order)}
    ready: dict[int, list[Poly]] = {}
    for poly in polys:
        ready.setdefault(max(position[v] for monomial in poly for v in monomial), []).append(poly)
    stack = []
    for step, variable in enumerate(order):  # zero before this step, 1 at it
        start = np.zeros((1, variables), dtype=np.int64)
        start[0, variable] = 1
        stack.append((step + 1, survivors(start, ready.get(step, []), prime)))
    total = 0
    while stack:
        step, points = stack.pop()
        if step == variables:
            total += len(points)
        elif len(points) * prime > BLOCK:
            half = len(points) // 2
            stack += [(step, points[:half]), (step, points[half:])]
        elif len(points):
            points = np.repeat(points, prime, axis=0)
            points[:, order[step]] = np.tile(np.arange(prime), len(points) // prime)
            stack.append((step + 1, survivors(points, ready.get(step, []), prime)))
    return total


def segre_section(rank: int) -> list[Poly]:
    """2 x 2 minors of a generic 4 x 4 matrix and the linear form x_11 + ... + x_rr."""
    polys: list[Poly] = [{(5 * k,): 1 for k in range(rank)}]
    for (i, j), (k, m) in ((a, b) for a in combinations(range(4), 2) for b in combinations(range(4), 2)):
        polys.append({(4 * i + k, 4 * j + m): 1, tuple(sorted((4 * i + m, 4 * j + k))): -1})
    return polys


def segre_formula(rank: int, q: int) -> int:
    """Pairs ([a], [b]) in P^3 x P^3 with a_1 b_1 + ... + a_r b_r = 0: every b when a_1..a_r vanish, a plane else."""
    solid, plane = q**3 + q**2 + q + 1, q**2 + q + 1
    vanishing = (q ** (4 - rank) - 1) // (q - 1)
    return vanishing * solid + (solid - vanishing) * plane


def degenerate_section() -> list[Poly]:
    """Equations of Z cut by w = l_01 + l_23 in s_ij (i <= j, 10 variables) and l_ij (i < j, 6 variables)."""
    s_index = {pair: n for n, pair in enumerate((i, j) for i in range(4) for j in range(i, 4))}
    l_index = {pair: 10 + n for n, pair in enumerate(combinations(range(4), 2))}

    def s(i: int, j: int) -> int:
        return s_index[min(i, j), max(i, j)]

    def add(poly: Poly, left: int, right: int, sign: int) -> None:
        key = (min(left, right), max(left, right))
        poly[key] = poly.get(key, 0) + sign

    polys: list[Poly] = [{(l_index[0, 1],): 1, (l_index[2, 3],): 1}]
    for (i, j), (k, m) in ((a, b) for a in combinations(range(4), 2) for b in combinations(range(4), 2)):
        poly: Poly = {}
        add(poly, s(i, k), s(j, m), 1)
        add(poly, s(i, m), s(j, k), -1)
        polys.append(poly)
    for row in range(4):  # a ^ l = 0 for a the row of s
        for i, j, k in combinations(range(4), 3):
            poly = {}
            add(poly, s(row, i), l_index[j, k], 1)
            add(poly, s(row, j), l_index[i, k], -1)
            add(poly, s(row, k), l_index[i, j], 1)
            polys.append(poly)
    pfaffian: Poly = {}
    for left, right, sign in (((0, 1), (2, 3), 1), ((0, 2), (1, 3), -1), ((0, 3), (1, 2), 1)):
        add(pfaffian, l_index[left], l_index[right], sign)
    polys.append(pfaffian)
    return [nonzero for poly in polys if (nonzero := {key: value for key, value in poly.items() if value})]


def formula(name: tuple[str, str], q: int) -> int:
    return sum(c * q**k for k, c in enumerate(FORMULAS[name]))


def component_item(item: tuple[str, str, int, int]) -> dict[str, Any]:
    """Counts of one ideal at one prime and one root of -1."""
    fiber, source, prime, root = item
    shape = FIBERS[fiber]["shape"]
    ideal = decompose(source, shape, prime, root)
    generators = {str(degree): polys for degree, (_, polys) in ideal["primes"].items()}
    counts = {degree: projective_points(polys, shape[0], prime) for degree, polys in generators.items()}
    if len(generators) == 2:
        both = [poly for polys in generators.values() for poly in polys]
        counts["intersection"] = projective_points(both, shape[0], prime)
        generators["intersection"] = both
    second = {}
    if prime == PRIMES[0]:
        for name, polys in generators.items():
            orders = [variable_order(polys, shape[0], reverse) for reverse in (False, True)]
            require(orders[0] != orders[1], f"{fiber} {name}: the two variable orders differ")
        second = {name: projective_points(polys, shape[0], prime, reverse=True) for name, polys in generators.items()}
    return {
        "fiber": fiber,
        "source": source,
        "prime": prime,
        "root_of_minus_one": root,
        "dimension": ideal["dimension"],
        "degree": ideal["degree"],
        "prime_dimensions": {str(degree): dimension for degree, (dimension, _) in ideal["primes"].items()},
        "points": counts,
        "points_second_order": second,
    }


def segre_item(rank: int) -> dict[str, int]:
    """The count over F_5 of the hyperplane section of one rank, beside its formula."""
    return {"rank": rank, "points": projective_points(segre_section(rank), 16, 5), "formula": segre_formula(rank, 5)}


def degenerate_item(prime: int) -> dict[str, int]:
    """The count of the section w = 0 of Z over one prime field."""
    return {"prime": prime, "points": projective_points(degenerate_section(), 16, prime)}


def items() -> list[tuple[str, str, int, int]]:
    return [
        (fiber, source, prime, root)
        for fiber, data in FIBERS.items()
        for source in data["sources"]
        for prime in PRIMES
        for root in range(prime)
        if (root * root + 1) % prime == 0
    ]


def validate(result: dict[str, Any]) -> None:
    rows = result["components"]
    require(len(rows) == 24, "three fibers, two basepoints, two primes, two roots")
    for row in rows:
        fiber, prime = row["fiber"], row["prime"]
        data = FIBERS[fiber]
        require((row["dimension"], row["degree"]) == data["shape"][2:], f"{fiber} modulo {prime}: dimension, degree")
        expected = {str(degree): dimension for degree, dimension in data["primes"].items()}
        require(row["prime_dimensions"] == expected, f"{fiber} modulo {prime}: minimal primes")
        names = {name for other, name in FORMULAS if other == fiber}
        require(set(row["points"]) == names, f"{fiber} modulo {prime}: components")
        if prime == PRIMES[0]:
            require(row["points"] == row["points_second_order"], f"{fiber} modulo {prime}: two variable orders")
        for name, points in row["points"].items():
            value = formula((fiber, name), prime)
            require(points == value, f"{fiber} {name} modulo {prime}: {points} points against {value}")
    component = formula(("W8", "20"), 5)
    require([row["rank"] for row in result["segre_sections"]] == [1, 2, 3, 4], "every rank of a nonzero 4 x 4 matrix")
    for row in result["segre_sections"]:
        value = SEGRE[row["rank"]]
        require(row["points"] == row["formula"] == value, f"rank {row['rank']}: {value} points")
        require(value != component, "no section has the count of the component")
    for row in result["degenerate_section"]:
        require(row["points"] == formula(("W8", "20"), row["prime"]), "the section of Z meets its formula")


def build_result() -> dict[str, Any]:
    result: dict[str, Any] = {
        "schema": "a5-component-points/1",
        "components": parallel.ordered_map(component_item, items(), min_items=1),
        "segre_sections": parallel.ordered_map(segre_item, list(SEGRE), min_items=1),
        "degenerate_section": parallel.ordered_map(degenerate_item, [3, 5, 7], min_items=1),
        "inputs": {
            name: hashlib.sha256((IDEALS / name).read_bytes()).hexdigest()
            for data in FIBERS.values()
            for name in data["sources"]
        },
    }
    validate(result)
    return result


def self_test() -> None:
    """Each control holds on the input of the record and fails on a mutant."""
    value = formula(("W8", "20"), 5)
    data = FIBERS["W8"]
    _, generators = decompose(data["sources"][0], data["shape"], 5, 2)["primes"][20]
    require(projective_points(generators, 24, 5) == value, "the degree-20 component meets its formula")
    require(projective_points(generators[:-1], 24, 5) != value, "a dropped quadric changes the count")
    section = segre_section(3)
    require(projective_points(section, 16, 5) == segre_formula(3, 5), "rank 3 meets its formula")
    orders = [variable_order(section, 16, reverse) for reverse in (False, True)]
    require(orders[0] != orders[1], "the second variable order is another order")
    shorter: list[Poly] = [{(0,): 1, (5,): 1}, *section[1:]]
    require(projective_points(shorter, 16, 5) != segre_formula(3, 5), "a linear form of rank 2 does not")
    permanents: list[Poly] = [dict(section[0]), *(dict.fromkeys(poly, 1) for poly in section[1:])]
    require(projective_points(permanents, 16, 5) != segre_formula(3, 5), "permanents change the count")
    limit = degenerate_section()
    require(projective_points(limit, 16, 5) == value, "the section of Z meets its formula")
    degenerate_form: list[Poly] = [{(10,): 1}, *limit[1:]]
    require(projective_points(degenerate_form, 16, 5) != value, "a 2-form w of rank 2 changes the count")
    print("self-test passed: 5 controls")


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
