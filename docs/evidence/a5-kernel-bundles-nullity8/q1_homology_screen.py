"""Q_1 = Sq^1 Sq^2 + Sq^2 Sq^1 homology over F_2 of seven spaces, compared with their recorded K-groups.

Arithmetic: exact F_2 with int bitmasks; no float and no random draw. The ring bases, degrees, Q_1 on generators,
recorded K-groups and rational Betti sums are inputs typed in from repository records and notes, named per row in
INPUT_SOURCES and RATIONAL_SOURCES; the script derives none of them from a space. That Q_1 is the first differential
of a spectral sequence from H^*(X; F_2) to K^*(X; F_2), and that dim H(Q_1) bounds the F_2 dimension, is an
assumption of the screen (Inferred). A row holds when rational <= recorded F_2 dimension <= dim H(Q_1) in each
parity, the two parities fall short of the bound by the same amount, and a shortfall has a pair of degrees for a
later differential. Equality with the upper bound is an observation and not a requirement. validate compares the
K-group inputs with the retained records and the computed rows with a typed table.

The loops over spaces and over RP^n run serially: build_record, validate and self_test together took a median of 15 ms
and at most 20 ms over 15 runs (2026-12-25), below the 100 ms limit for parallel.ordered_map.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
from collections.abc import Callable, Sequence
from functools import partial
from pathlib import Path
from typing import Any

Generator = tuple[int, int]  # (degree, height): x**height is 0
Images = dict[int, tuple[int, ...]]  # generator index -> exponent vector of the monomial Q_1 gives
Pair = tuple[int, int]  # (even, odd) dimensions, or (rank, number of 2-primary cyclic summands)
Monomial = tuple[int, ...]
Squares = dict[int, Monomial]  # generator index -> monomial Sq^k gives; a missing generator maps to 0

ROOT = Path(__file__).resolve().parents[3]
RESULT = Path(__file__).resolve().with_name("q1-homology-screen-result.json")
SCHEMA = "a5-kernel-bundles-nullity8-q1-homology-screen-v1"

E1: Generator = (1, 2)
E5: Generator = (5, 2)
V: list[Generator] = [E5, (6, 2)]  # degrees 0, 5, 6, 11
MAPPING_TORUS: list[Generator] = [E1, (6, 2)]  # degrees 0, 1, 6, 7
G2: list[Generator] = [(3, 4), E5]
G2_SQ1: Squares = {1: (2, 0)}  # Sq^1 x_5 = x_3^2; Sq^1 x_3 lies in H^4 = 0
G2_SQ2: Squares = {0: (0, 1)}  # Sq^2 x_3 = x_5; Sq^2 x_5 lies in H^7 = 0

# name: (generators, Q_1 on generators, recorded K^0, recorded K^1, rational (even, odd) Betti sums)
SPACES: dict[str, tuple[list[Generator], Images, Pair, Pair, Pair]] = {
    "G_2": (G2, {0: (2, 0)}, (2, 0), (2, 0), (2, 2)),
    "V_2(R^7)": (V, {}, (1, 1), (1, 0), (1, 1)),
    "S^1xV": ([E1, *V], {}, (2, 1), (2, 1), (2, 2)),
    "T^2xV": ([E1, E1, *V], {}, (4, 2), (4, 2), (4, 4)),
    "S^6": ([(6, 2)], {}, (2, 0), (0, 0), (2, 0)),
    "M_-": (MAPPING_TORUS, {}, (1, 0), (1, 1), (1, 1)),
    "S^1xM_-": ([E1, *MAPPING_TORUS], {}, (2, 1), (2, 1), (2, 2)),
}

# Paths are relative to docs/.
PRODUCT = "Q_1 vanishes on every generator for degree reasons, and it is a derivation"
TORUS_PRODUCT = (
    "Q_1 vanishes on the circle classes and y_6 by degree; Q_1 y_5 lies in degree 8 and is pulled back from "
    "H^8(V_2(R^7)) = 0; Q_1 is a derivation"
)
NULLITY8 = "evidence/a5-kernel-bundles-nullity8/unit-section-topology-result.json"
STIEFEL = "evidence/a5-kernel-bundles/nullity-sixteen-bundle-result.json"
TORUS = "evidence/a5-kernel-bundles/v-topology-representation-result.json"
STIEFEL_CELLS = f"retained record {STIEFEL}, cells in degrees 0, 5, 6, 11 with d_6 = 2"
STIEFEL_K = f"retained record {STIEFEL}, where the K-groups are inferred"
TORUS_CELLS = (
    f"retained record {TORUS}, integral mapping-torus cohomology by the Wang sequence; "
    "the mod 2 degrees 0, 1, 6, 7 are inferred from it"
)
HATCHER = "notes/papers/hatcher-2017-vector-bundles-k-theory.md, pp. 54-56 read"
INPUT_SOURCES: dict[str, dict[str, str]] = {
    "G_2": {
        "degrees_and_sq": (
            "notes/papers/mimura-toda-1991-topology-of-lie-groups.md, Theorem 6.2 p. 420 read (ring, x_5 = Sq^2 x_3), "
            "and notes/papers/borel-1954-homologie-groupes-de-lie-compacts.md, Theorem 17.3(c) p. 328 read "
            "(Sq^1 x_5 = x_6); Q_1 x_3 = x_3^2 and Q_1 x_5 = 0 are inferred from them"
        ),
        "recorded_K": (
            "notes/papers/hodgkin-1967-k-theory-lie-groups.md, Theorem A p. 1 read; the application to G_2 is inferred"
        ),
        "rational": (
            "notes/papers/mimura-toda-1991-topology-of-lie-groups.md, Theorem 5.10 of Chapter VI p. 347 read "
            "(type (3, 11): classes of degrees 0, 3, 11, 14)"
        ),
    },
    "V_2(R^7)": {"degrees_and_sq": f"{STIEFEL_CELLS}; {PRODUCT}", "recorded_K": STIEFEL_K},
    "S^1xV": {
        "degrees_and_sq": f"Kunneth with a circle on {STIEFEL_CELLS}; {PRODUCT}",
        "recorded_K": f"retained record {NULLITY8}, inferred Kunneth product",
    },
    "T^2xV": {
        "degrees_and_sq": f"Kunneth with a torus on {STIEFEL_CELLS}; {TORUS_PRODUCT}",
        "recorded_K": f"retained record {NULLITY8}, inferred Kunneth product",
    },
    "S^6": {
        "degrees_and_sq": f"retained record {STIEFEL} (sphere_cell_degrees 0, 6); Q_1 vanishes for degree reasons",
        "recorded_K": f"{HATCHER} (Corollary 2.12)",
    },
    "M_-": {
        "degrees_and_sq": f"{TORUS_CELLS}; {PRODUCT}",
        "recorded_K": f"retained record {TORUS}, inferred; derivation in {HATCHER}, marked there as interpretation",
    },
    "S^1xM_-": {
        "degrees_and_sq": f"Kunneth with a circle on {TORUS_CELLS}; {PRODUCT}",
        "recorded_K": f"retained record {TORUS} (unit_section_K0, unit_section_K1), inferred there",
    },
}

# Source of the rational Betti sums for the rows other than G_2, which names it in INPUT_SOURCES.
RATIONAL_SOURCES: dict[str, str] = {
    "V_2(R^7)": f"retained record {STIEFEL}, integral cohomology of rank 1 in degrees 0 and 11",
    "S^1xV": "Kunneth with a circle on the V_2(R^7) ranks in degrees 0 and 11",
    "T^2xV": "Kunneth with a torus on the V_2(R^7) ranks in degrees 0 and 11",
    "S^6": f"retained record {STIEFEL}, cells in degrees 0 and 6",
    "M_-": f"retained record {TORUS}, integral mapping-torus cohomology of rank 1 in degrees 0 and 1",
    "S^1xM_-": "Kunneth with a circle on the M_- ranks in degrees 0 and 1",
}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _multiply(left: set[Monomial], right: set[Monomial], gens: Sequence[Generator]) -> set[Monomial]:
    out: set[Monomial] = set()
    for a in left:
        for b in right:
            product = tuple(x + y for x, y in zip(a, b, strict=True))
            if all(e < height for e, (_degree, height) in zip(product, gens, strict=True)):
                out ^= {product}
    return out


def _squares(monomial: Monomial, gens: Sequence[Generator], sq1: Squares, sq2: Squares) -> list[set[Monomial]]:
    """[Sq^0, Sq^1, Sq^2] of a monomial by the Cartan formula."""
    unit = (0,) * len(gens)
    total: list[set[Monomial]] = [{unit}, set(), set()]
    for g, exponent in enumerate(monomial):
        x = tuple(int(i == g) for i in range(len(gens)))
        factor = [{x}, {sq1[g]} if g in sq1 else set(), {sq2[g]} if g in sq2 else set()]
        for _ in range(exponent):
            step: list[set[Monomial]] = [set(), set(), set()]
            for i in range(3):
                for j in range(3 - i):
                    step[i + j] ^= _multiply(total[i], factor[j], gens)
            total = step
    return total


def q1_from_sq(gens: Sequence[Generator], sq1: Squares, sq2: Squares) -> Images:
    """Q_1 = Sq^1 Sq^2 + Sq^2 Sq^1 on each generator, from Sq^1 and Sq^2 on generators."""
    degree = [d for d, _height in gens]
    for k, table in ((1, sq1), (2, sq2)):
        for g, image in table.items():
            _require(sum(e * d for e, d in zip(image, degree, strict=True)) == degree[g] + k, "Sq^k degree")
    images: Images = {}
    for g in range(len(gens)):
        value: set[Monomial] = set()
        for outer, inner in ((1, sq2), (2, sq1)):
            if g in inner:
                value ^= _squares(inner[g], gens, sq1, sq2)[outer]
        _require(len(value) <= 1, "Q_1 of a generator is not a monomial")
        for image in value:
            images[g] = image
    return images


def q1_matrix(gens: Sequence[Generator], q1: Images) -> tuple[list[int], list[int]]:
    """Degrees of the basis monomials and the Q_1 columns as bitmasks (Q_1 is a derivation)."""
    basis = list(itertools.product(*[range(height) for _degree, height in gens]))
    index = {monomial: i for i, monomial in enumerate(basis)}
    degrees = [sum(e * d for e, (d, _height) in zip(monomial, gens, strict=True)) for monomial in basis]
    columns = []
    for i, monomial in enumerate(basis):
        column = 0
        for g, target in q1.items():
            if monomial[g] % 2 == 0:
                continue
            new = [e + t for e, t in zip(monomial, target, strict=True)]
            new[g] -= 1
            if all(e < height for e, (_degree, height) in zip(new, gens, strict=True)):
                j = index[tuple(new)]
                _require(degrees[j] == degrees[i] + 3, "Q_1 does not raise the degree by 3")
                column ^= 1 << j
        columns.append(column)
    for g, target in q1.items():  # Q_1 respects x**height = 0: height * x**(height-1) * Q_1 x = 0
        height = gens[g][1]
        new = list(target)
        new[g] += height - 1
        vanishes = any(e >= h for e, (_degree, h) in zip(new, gens, strict=True))
        _require(height % 2 == 0 or vanishes, "Q_1 is not defined on the quotient ring")
    return degrees, columns


def rank(vectors: Sequence[int]) -> int:
    pivots: dict[int, int] = {}
    for vector in vectors:
        while vector:
            top = vector.bit_length() - 1
            if top not in pivots:
                pivots[top] = vector
                break
            vector ^= pivots[top]
    return len(pivots)


def homology(gens: Sequence[Generator], q1: Images) -> dict[int, int]:
    """dim H(Q_1) by degree."""
    degrees, columns = q1_matrix(gens, q1)
    for column in columns:
        image = 0
        for i, other in enumerate(columns):
            if column >> i & 1:
                image ^= other
        _require(image == 0, "Q_1^2 is not 0")

    def image_rank(n: int) -> int:
        return rank([c for c, d in zip(columns, degrees, strict=True) if d == n])

    out = {n: degrees.count(n) - image_rank(n) - image_rank(n - 3) for n in sorted(set(degrees))}
    return {n: v for n, v in out.items() if v}


def parity(by_degree: dict[int, int]) -> Pair:
    even, odd = (sum(v for n, v in by_degree.items() if n % 2 == p) for p in (0, 1))
    return even, odd


def f2_dims(even: Pair, odd: Pair) -> Pair:
    """F_2 dimensions of K^0, K^1 by universal coefficients, from (rank, 2-primary cyclic summands) of each."""
    return even[0] + even[1] + odd[1], odd[0] + odd[1] + even[1]


def at_most(lower: Pair, upper: Pair) -> bool:
    """lower <= upper in each parity."""
    return all(a <= b for a, b in zip(lower, upper, strict=True))


def open_differentials(by_degree: dict[int, int]) -> list[tuple[int, int, int]]:
    """(source, target, r) with odd r >= 5 that degrees alone leave possible; the unit in degree 0 is excluded."""
    return [(s, t, t - s) for s in by_degree for t in by_degree if s > 0 and t - s >= 5 and (t - s) % 2 == 1]


def screen_failures(rational: Pair, recorded: Pair, bound: Pair, open_d_r: Sequence[Any]) -> list[str]:
    """Reasons a row fails. Odd differentials lower both parities by the same rank, so the shortfalls agree."""
    failures = []
    if not at_most(rational, recorded):
        failures.append("below the rational Betti sum")
    if not at_most(recorded, bound):
        failures.append("above dim H(Q_1)")
    even, odd = (b - r for b, r in zip(bound, recorded, strict=True))
    if even != odd:
        failures.append("unequal shortfall in the two parities")
    if (even or odd) and not open_d_r:
        failures.append("shortfall with no pair of degrees for a differential")
    return failures


def _mutation_control() -> dict[str, Any]:
    gens, q1 = SPACES["G_2"][0], SPACES["G_2"][1]
    bound, mutant = parity(homology(gens, q1)), parity(homology(gens, {}))
    k0, k1 = (2, 0), (1, 0)  # M_- with the torsion summand of K^1 removed
    by_degree = homology(MAPPING_TORUS, {})
    recorded = f2_dims(k0, k1)
    failures = screen_failures((1, 1), recorded, parity(by_degree), open_differentials(by_degree))
    return {
        "drop_q1_x3": {"bound": mutant, "detected": mutant != bound},
        "unequal_shortfall": {"recorded_F2": recorded, "detected": bool(failures)},
    }


def build_record() -> dict[str, Any]:
    spaces: dict[str, dict[str, Any]] = {}
    for name, (gens, q1, k0, k1, rational) in SPACES.items():
        by_degree = homology(gens, q1)
        recorded, bound = f2_dims(k0, k1), parity(by_degree)
        open_d_r = open_differentials(by_degree)
        failures = screen_failures(rational, recorded, bound, open_d_r)
        _require(not failures, f"{name}: {failures}")
        spaces[name] = {
            "generators": gens,
            "q1_on_generators": {str(g): image for g, image in q1.items()},
            "recorded_K0": k0,
            "recorded_K1": k1,
            "H_Q1_by_degree": {str(n): v for n, v in by_degree.items()},
            "bound": bound,
            "recorded_F2": recorded,
            "rational": rational,
            "shortfall": [b - r for b, r in zip(bound, recorded, strict=True)],
            "within": at_most(rational, recorded) and at_most(recorded, bound),
            "saturates": recorded == bound,
            "bound_forced_by_rank": bound == rational,
            "degree_open_d_r": open_d_r,
            "input_sources": INPUT_SOURCES[name]
            | ({"rational": RATIONAL_SOURCES[name]} if name in RATIONAL_SOURCES else {}),
        }
    spaces["G_2"]["sq_on_generators"] = {
        "sq1": {str(g): image for g, image in G2_SQ1.items()},
        "sq2": {str(g): image for g, image in G2_SQ2.items()},
    }
    control = _mutation_control()
    return {
        "schema": SCHEMA,
        "inputs": {
            f"docs/{path}": hashlib.sha256((ROOT / "docs" / path).read_bytes()).hexdigest()
            for path in (NULLITY8, STIEFEL, TORUS)
        },
        "saturates_count": sum(row["saturates"] for row in spaces.values()),
        "spaces": spaces,
        "mutation_control": control,
        "pass": all(entry["detected"] for entry in control.values()),
    }


def parse_k(text: str) -> Pair:
    """(rank, number of Z/2 summands) of a K-group written as in the retained records, such as "Z^2 + Z/2"."""
    rank_, torsion = 0, 0
    for term in text.replace("(Z/2)", "Z/2").split(" + "):
        if term == "Z/2":
            torsion += 1
        elif term == "Z":
            rank_ += 1
        elif term.startswith("Z^") and term[2:].isdigit():
            rank_ += int(term[2:])
        else:
            raise RuntimeError(f"unknown K-group term {term!r}")
    return rank_, torsion


def retained_k_groups() -> dict[str, tuple[Pair, Pair]]:
    """The K-groups the retained records hold. S^6 has no record string; its pair is typed from Hatcher."""
    load = {path: json.loads((ROOT / "docs" / path).read_text()) for path in (NULLITY8, STIEFEL, TORUS)}
    cores = load[NULLITY8]["topology_inputs"]
    stiefel = load[STIEFEL]["bundle"]["base_topology"]
    torus = load[TORUS]["v_topology_stabilizer_representation"]["topology"]
    _require(stiefel["cell_degrees"] == [0, 5, 6, 11], "V_2(R^7) cell degrees")
    _require(stiefel["sphere_cell_degrees"] == [0, 6], "S^6 cell degrees")
    _require(stiefel["complex_k_ahss"].startswith("K^0=Z+(Z/2), K^1=Z;"), "V_2(R^7) K-groups")

    def pair(row: dict[str, str], prefix: str = "") -> tuple[Pair, Pair]:
        return parse_k(row[f"{prefix}K0"]), parse_k(row[f"{prefix}K1"])

    return {
        "G_2": pair(cores["g2"]),
        "V_2(R^7)": pair(cores["stiefel_factor"]),
        "S^1xV": pair(cores["stiefel_times_circle"]),
        "T^2xV": pair(cores["stiefel_times_torus"]),
        "S^6": ((2, 0), (0, 0)),
        "M_-": pair(torus, "mapping_torus_"),
        "S^1xM_-": pair(torus, "unit_section_"),
    }


# name: (recorded F_2 dimensions, bound, dim H(Q_1) by degree, pairs (s, t, r) left by degrees). Written by hand.
EXPECTED: dict[str, tuple[Pair, Pair, dict[int, int], list[tuple[int, int, int]]]] = {
    "G_2": ((2, 2), (2, 2), {0: 1, 5: 1, 9: 1, 14: 1}, [(5, 14, 9), (9, 14, 5)]),
    "V_2(R^7)": ((2, 2), (2, 2), {0: 1, 5: 1, 6: 1, 11: 1}, [(6, 11, 5)]),
    "S^1xV": (
        (4, 4),
        (4, 4),
        {0: 1, 1: 1, 5: 1, 6: 2, 7: 1, 11: 1, 12: 1},
        [(1, 6, 5), (1, 12, 11), (5, 12, 7), (6, 11, 5), (7, 12, 5)],
    ),
    "T^2xV": (
        (8, 8),
        (8, 8),
        {0: 1, 1: 2, 2: 1, 5: 1, 6: 3, 7: 3, 8: 1, 11: 1, 12: 2, 13: 1},
        [
            (1, 6, 5),
            (1, 8, 7),
            (1, 12, 11),
            (2, 7, 5),
            (2, 11, 9),
            (2, 13, 11),
            (5, 12, 7),
            (6, 11, 5),
            (6, 13, 7),
            (7, 12, 5),
            (8, 13, 5),
        ],
    ),
    "S^6": ((2, 0), (2, 0), {0: 1, 6: 1}, []),
    "M_-": ((2, 2), (2, 2), {0: 1, 1: 1, 6: 1, 7: 1}, [(1, 6, 5)]),
    "S^1xM_-": ((4, 4), (4, 4), {0: 1, 1: 2, 2: 1, 6: 1, 7: 2, 8: 1}, [(1, 6, 5), (1, 8, 7), (2, 7, 5)]),
}


def validate(record: dict[str, Any]) -> None:
    """Compare a record with the retained K-group records and the typed table above."""
    _require(record["schema"] == SCHEMA and record["pass"] is True, "schema or pass")
    _require(all(entry["detected"] for entry in record["mutation_control"].values()), "a mutation survived")
    _require(sorted(record["spaces"]) == sorted(EXPECTED), "space names")
    retained = retained_k_groups()
    for name, (recorded, bound, by_degree, open_d_r) in EXPECTED.items():
        row = record["spaces"][name]
        stored = tuple(row["recorded_K0"]), tuple(row["recorded_K1"])
        _require(stored == retained[name], f"{name}: K-groups {stored} are not the retained {retained[name]}")
        _require(tuple(row["recorded_F2"]) == recorded, f"{name}: recorded F_2 dimensions")
        _require(tuple(row["bound"]) == bound, f"{name}: bound")
        _require(row["H_Q1_by_degree"] == {str(n): v for n, v in by_degree.items()}, f"{name}: H(Q_1) by degree")
        _require([tuple(entry) for entry in row["degree_open_d_r"]] == open_d_r, f"{name}: open differentials")
    g2 = record["spaces"]["G_2"]
    sq = {key: {int(g): tuple(m) for g, m in table.items()} for key, table in g2["sq_on_generators"].items()}
    derived = q1_from_sq([tuple(gen) for gen in g2["generators"]], sq["sq1"], sq["sq2"])
    stored_q1 = {int(g): tuple(image) for g, image in g2["q1_on_generators"].items()}
    _require(derived == stored_q1 == {0: (2, 0)}, "G_2: Q_1 does not follow from the Sq data")


def _rejects(call: Callable[[], object]) -> bool:
    try:
        call()
    except RuntimeError:
        return True
    return False


def self_test() -> None:
    """Controls that can fail."""
    _require(f2_dims((1, 0), (1, 1)) == (2, 2), "Tor from K^1 in the even dimension")
    _require(f2_dims((2, 0), (0, 3)) == (5, 3), "Tor from K^1 alone")
    _require(f2_dims((0, 3), (2, 0)) == (3, 5), "Tor from K^0 alone")
    _require(f2_dims((1, 2), (3, 4)) == (7, 9), "Tor from both")
    _require(parity({0: 1, 3: 2}) == (1, 2), "even and odd swapped")
    for n in range(3, 13):  # RP^n: Sq^1 a = a^2 and Sq^2 a = 0 on a of degree 1
        gens = [(1, n + 1)]
        computed = homology(gens, q1_from_sq(gens, {0: (2,)}, {}))
        by_degree = {0: 1, 2: 1} | {k: 1 for k in (n - 2, n - 1, n) if k % 2}
        _require(computed == by_degree, f"RP^{n}: {computed} is not {by_degree}")
        known = f2_dims((1, 1), (n % 2, 0))  # K^0 = Z + Z/2^floor(n/2), K^1 = Z (n odd) or 0
        _require(parity(computed) == known, f"RP^{n}: parity is not {known}")
    su3: list[Generator] = [(3, 2), E5]  # Sq^2 x_3 = x_5, every other Sq^1 and Sq^2 on generators is 0
    su3_q1 = q1_from_sq(su3, {}, {0: (0, 1)})
    _require(su3_q1 == {} and homology(su3, su3_q1) == {0: 1, 3: 1, 5: 1, 8: 1}, "SU(3)")
    gens, q1 = SPACES["G_2"][0], SPACES["G_2"][1]
    _require(q1_from_sq(G2, G2_SQ1, G2_SQ2) == q1, "G_2: Q_1 from the Sq data")
    _require(q1_from_sq(G2, {}, G2_SQ2) == {}, "G_2: Sq^1 x_5 = 0 leaves Q_1 x_3")
    _require(homology(gens, q1) == {0: 1, 5: 1, 9: 1, 14: 1} and parity(homology(gens, q1)) == (2, 2), "G_2 bound")
    _require(parity(homology(gens, {})) == (4, 4), "dropping Q_1 x_3 must change the G_2 bound")
    _require(not at_most(f2_dims((2, 1), (2, 0)), (2, 2)), "G_2 with a Z/2 passes")
    _require(f2_dims((1, 2), (1, 0)) == (3, 3) and not at_most((3, 3), parity(homology(V, {}))), "V with (Z/2)^2")
    _require(parity(homology([(6, 2)], {})) == (2, 0), "S^6 bound")
    _require(screen_failures((2, 0), f2_dims((0, 0), (2, 0)), (2, 0), []) != [], "S^6 with K^0, K^1 swapped passes")
    _require(
        screen_failures((1, 1), f2_dims((2, 0), (1, 0)), (2, 2), [(1, 6, 5)])
        == ["unequal shortfall in the two parities"],
        "M_- with Z^2, Z passes",
    )
    _require(screen_failures((1, 1), (1, 1), (2, 2), [(1, 6, 5)]) == [], "an equal shortfall with a d_r fails")
    _require(screen_failures((1, 1), (1, 1), (2, 2), []) != [], "a shortfall without a d_r passes")

    validate(json.loads(_record_bytes(build_record())))  # the typed inputs against the records and the table
    record = json.loads(RESULT.read_text())
    validate(record)
    # torsion moved between K^0 and K^1 (the F_2 dimensions stay (2, 2)), and a wrong degree map
    for name, changes in (
        ("M_-", {"recorded_K0": [1, 1], "recorded_K1": [1, 0]}),
        ("V_2(R^7)", {"recorded_K0": [1, 0], "recorded_K1": [1, 1]}),
        ("T^2xV", {"H_Q1_by_degree": {"0": 1}}),
    ):
        mutant = copy.deepcopy(record)
        mutant["spaces"][name].update(changes)
        _require(_rejects(partial(validate, mutant)), f"{name}: wrong {sorted(changes)} passes")


def _record_bytes(record: dict[str, Any]) -> bytes:
    return (json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--out", type=Path)
    output.add_argument("--check", type=Path)
    parser.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
    if arguments.out is not None:
        data = _record_bytes(build_record())
        validate(json.loads(data))
        arguments.out.write_bytes(data)
    if arguments.check is not None:
        expected = arguments.check.read_bytes()
        validate(json.loads(expected))
        _require(_record_bytes(build_record()) == expected, f"record differs from {arguments.check}")
    if not arguments.self_test and arguments.out is None and arguments.check is None:
        parser.error("select --out, --check, or --self-test")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
