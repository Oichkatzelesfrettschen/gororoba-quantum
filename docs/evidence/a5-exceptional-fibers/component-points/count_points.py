"""F_5 points of the degree-20 component of the W8 fiber cone, against hyperplane sections of the Segre P^3 x P^3.

Claim. The quadric ideal K of the W8 fiber cone at the N+ and N- basepoints (ledger row A5-421), reduced modulo 5 at
either square root of -1, keeps dimension 6, degree 50 and two minimal primes of degrees 20 and 30. The projective
variety of its degree-20 prime P has 4056 points over F_5. A hyperplane section of the Segre variety P^3 x P^3 has
8711, 5586, 4961 or 4836 points at rank 1, 2, 3 or 4 of its 4 x 4 matrix (rank 4 is the flag variety of points and
planes in P^3, the adjoint variety of SL_4), and that rank is the only invariant of the section over F_5. So P is no
such section modulo 5. The count leaves open the candidate that replaces the lead: the section w = 0 of the flat
limit Z of the Segre cone, the pairs (s, l) of a symmetric matrix s = t a a^T and a 2-form l = a ^ c, with the
decomposable l at s = 0, for a nondegenerate 2-form w. It has (q^2 + 1)^2 (q + 1) points, 4056 at q = 5.

Scope. The count is a statement modulo 5. It excludes a Segre section over Q(i) only for an equivalence that reduces
modulo a prime over 5, and equal counts do not identify the component with the section of Z.

Inputs. The two retained Q(i) ideals qi-g24-*.txt of working/runs/quadric-ideals-macaulay2-w8-qi.

Arithmetic. Singular computes the minimal primes over F_5. The count is exact: partial points are extended one
coordinate at a time and each generator is tested as soon as its last variable is set, modulo 5 in 64-bit integers
that stay below 5^3 times the term count. No random draw enters.

Expected result: 4056 in all four cases, the value of an unretained run of November 2026 that this record replays. The
formula of the section of Z was derived after that value was known, so its agreement is a retrospective check.
Falsifier: any other count in one case, or a Segre section whose count differs from the rank formula.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/w8-degree20-points/count_points.py --out PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/w8-degree20-points/count_points.py --check PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/w8-degree20-points/count_points.py --self-test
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

PRIME = 5
ROOTS = (2, 3)
VARIABLES = 24
IDEALS = HERE.parent / "working/runs/quadric-ideals-macaulay2-w8-qi"
SOURCES = ("qi-g24-2774e7babc00.txt", "qi-g24-cd34b93859b3.txt")
PREDICTED = 4056
SEGRE = {1: 8711, 2: 5586, 3: 4961, 4: 4836}

Poly = dict[tuple[int, ...], int]  # sorted variable indices of each monomial -> coefficient modulo PRIME


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def parse(text: str) -> Poly:
    """A Singular polynomial in y(1..24) with integer coefficients, as monomials on the indices 0..23."""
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
        poly[key] = (poly.get(key, 0) + coefficient) % PRIME
    return {key: value for key, value in poly.items() if value}


def decompose(source: str, root: int) -> dict[str, Any]:
    """Dimension, degree and minimal primes of the retained ideal modulo PRIME with i -> root."""
    lines = (IDEALS / source).read_text(encoding="utf-8").splitlines()
    require(lines[0] == "generators 24 relations 144", f"{source}: header")
    relations = ",\n".join(line.replace("i", str(root)) for line in lines[1:])
    script = f"""LIB "primdec.lib";
ring r = {PRIME}, (y(1..{VARIABLES})), dp;
ideal K = {relations};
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
    primes = {}
    for key, value in out.items():
        if key.startswith("prime"):
            dimension, degree, generators = value.split(" ", 2)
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


def projective_points(polys: Sequence[Poly], variables: int, reverse: bool = False) -> int:
    """Number of F_PRIME points of the projective zero set of homogeneous polynomials."""
    order = variable_order(polys, variables, reverse)
    position = {v: n for n, v in enumerate(order)}
    ready: dict[int, list[Poly]] = {}
    for poly in polys:
        ready.setdefault(max(position[v] for monomial in poly for v in monomial), []).append(poly)
    points = np.zeros((1, variables), dtype=np.int64)
    for step, variable in enumerate(order):
        points = np.repeat(points, PRIME, axis=0)
        points[:, variable] = np.tile(np.arange(PRIME), len(points) // PRIME)
        for poly in ready.get(step, []):
            total = np.zeros(len(points), dtype=np.int64)
            for monomial, coefficient in poly.items():
                value = np.full(len(points), coefficient, dtype=np.int64)
                for v in monomial:
                    value *= points[:, v]
                total += value
            points = points[total % PRIME == 0]
    require((len(points) - 1) % (PRIME - 1) == 0, "the affine zero set is a cone")
    return (len(points) - 1) // (PRIME - 1)


def segre_section(rank: int) -> list[Poly]:
    """2 x 2 minors of a generic 4 x 4 matrix and the linear form x_11 + ... + x_rr."""
    polys: list[Poly] = [{(5 * k,): 1 for k in range(rank)}]
    for (i, j), (k, m) in ((a, b) for a in combinations(range(4), 2) for b in combinations(range(4), 2)):
        polys.append({(4 * i + k, 4 * j + m): 1, tuple(sorted((4 * i + m, 4 * j + k))): PRIME - 1})
    return polys


def segre_formula(rank: int) -> int:
    """Pairs ([a], [b]) in P^3 x P^3 with a_1 b_1 + ... + a_r b_r = 0: every b when a_1..a_r vanish, a plane else."""
    q = PRIME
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
        poly[key] = (poly.get(key, 0) + sign) % PRIME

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


def component_item(item: tuple[str, int]) -> dict[str, Any]:
    source, root = item
    ideal = decompose(source, root)
    dimension, generators = ideal["primes"][20]
    return {
        "source": source,
        "root_of_minus_one": root,
        "ideal_dimension": ideal["dimension"],
        "ideal_degree": ideal["degree"],
        "prime_degrees": sorted(ideal["primes"]),
        "degree20_dimension": dimension,
        "degree20_generator_degrees": [sum(1 for g in generators if len(next(iter(g))) == degree) for degree in (1, 2)],
        "degree20_generators": len(generators),
        "degree20_points": projective_points(generators, VARIABLES),
        "degree20_points_second_order": projective_points(generators, VARIABLES, reverse=True),
    }


def validate(result: dict[str, Any]) -> None:
    require(len(result["components"]) == len(SOURCES) * len(ROOTS), "two basepoints at two roots")
    for row in result["components"]:
        require((row["ideal_dimension"], row["ideal_degree"]) == (6, 50), "K modulo 5 keeps dimension 6, degree 50")
        require(row["prime_degrees"] == [20, 30] and row["degree20_dimension"] == 6, "primes of degrees 20 and 30")
        require(
            row["degree20_generator_degrees"] == [9, 36] and row["degree20_generators"] == 45, "9 forms, 36 quadrics"
        )
        require(row["degree20_points"] == row["degree20_points_second_order"] == PREDICTED, "4056 points")
    for row in result["segre_sections"]:
        expected = SEGRE[row["rank"]]
        require(row["points"] == row["formula"] == expected, f"rank {row['rank']}: {expected} points")
        require(expected != PREDICTED, "no section has the count of the component")
    limit = result["degenerate_section"]
    require(limit["points"] == limit["formula"] == PREDICTED, "the section of Z has the count of the component")
    require([row["rank"] for row in result["segre_sections"]] == [1, 2, 3, 4], "every rank of a nonzero 4 x 4 matrix")


def build_result() -> dict[str, Any]:
    """Serial: four Singular runs near one second each and counts under 0.1 s."""
    result: dict[str, Any] = {
        "schema": "a5-w8-degree20-points/1",
        "prime": PRIME,
        "components": [component_item((source, root)) for source in SOURCES for root in ROOTS],
        "segre_sections": [
            {"rank": r, "points": projective_points(segre_section(r), 16), "formula": segre_formula(r)} for r in SEGRE
        ],
        "degenerate_section": {
            "points": projective_points(degenerate_section(), 16),
            "formula": (PRIME**2 + 1) ** 2 * (PRIME + 1),
        },
        "inputs": {name: hashlib.sha256((IDEALS / name).read_bytes()).hexdigest() for name in SOURCES},
    }
    validate(result)
    return result


def self_test() -> None:
    """Each control holds on the input of the record and fails on a mutant."""
    _, generators = decompose(SOURCES[0], ROOTS[0])["primes"][20]
    require(projective_points(generators, VARIABLES) == PREDICTED, "the component has 4056 points")
    require(projective_points(generators[:-1], VARIABLES) != PREDICTED, "a dropped quadric changes the count")
    section = segre_section(3)
    require(projective_points(section, 16) == segre_formula(3), "rank 3 meets its formula")
    require(projective_points(section, 16) != segre_formula(4), "rank 3 fails the formula of rank 4")
    signs = [dict(section[0]), *({k: 1 for k in poly} for poly in section[1:])]
    require(projective_points(signs, 16) != segre_formula(3), "permanents in place of minors change the count")
    limit = degenerate_section()
    require(projective_points(limit, 16) == PREDICTED, "the section of Z has 4056 points")
    degenerate_form: list[Poly] = [{(10,): 1}, *limit[1:]]
    require(projective_points(degenerate_form, 16) != PREDICTED, "a 2-form w of rank 2 changes the count")
    print("self-test passed: 4 controls")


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
