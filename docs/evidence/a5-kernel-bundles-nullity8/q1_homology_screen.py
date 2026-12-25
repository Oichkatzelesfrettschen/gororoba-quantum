"""Q_1 = Sq^1 Sq^2 + Sq^2 Sq^1 homology over F_2 of seven spaces, compared with their recorded K-groups.

Arithmetic: exact F_2 with int bitmasks; no float and no random draw. The ring bases, degrees, Q_1 on generators,
recorded K-groups and rational Betti sums are inputs typed in from repository records and notes, named per row in
INPUT_SOURCES; the script derives none of them from a space. A row holds when rational <= recorded F_2 dimension
<= dim H(Q_1) in each parity; equality with the upper bound is an observation and not a requirement.

The loops over spaces and over RP^n run serially: build_record and self_test together took a median of 0.6 ms
and at most 0.8 ms over 15 runs (2026-12-25), below the 100 ms limit for parallel.ordered_map.
"""

from __future__ import annotations

import argparse
import itertools
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

Generator = tuple[int, int]  # (degree, height): x**height is 0
Images = dict[int, tuple[int, ...]]  # generator index -> exponent vector of the monomial Q_1 gives
Pair = tuple[int, int]  # (even, odd) dimensions, or (rank, number of 2-primary cyclic summands)

E1: Generator = (1, 2)
E5: Generator = (5, 2)
V: list[Generator] = [E5, (6, 2)]  # degrees 0, 5, 6, 11
MAPPING_TORUS: list[Generator] = [E1, (6, 2)]  # degrees 0, 1, 6, 7

# name: (generators, Q_1 on generators, recorded K^0, recorded K^1, rational (even, odd) Betti sums)
SPACES: dict[str, tuple[list[Generator], Images, Pair, Pair, Pair]] = {
    "G_2": ([(3, 4), E5], {0: (2, 0)}, (2, 0), (2, 0), (2, 2)),
    "V_2(R^7)": (V, {}, (1, 1), (1, 0), (1, 1)),
    "S^1xV": ([E1, *V], {}, (2, 1), (2, 1), (2, 2)),
    "T^2xV": ([E1, E1, *V], {}, (4, 2), (4, 2), (4, 4)),
    "S^6": ([(6, 2)], {}, (2, 0), (0, 0), (2, 0)),
    "M_-": (MAPPING_TORUS, {}, (1, 0), (1, 1), (1, 1)),
    "S^1xM_-": ([E1, *MAPPING_TORUS], {}, (2, 1), (2, 1), (2, 2)),
}

# Paths are relative to docs/.
PRODUCT = "Q_1 vanishes on every generator for degree reasons, and it is a derivation"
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
    },
    "V_2(R^7)": {"degrees_and_sq": f"{STIEFEL_CELLS}; {PRODUCT}", "recorded_K": STIEFEL_K},
    "S^1xV": {
        "degrees_and_sq": f"Kunneth with a circle on {STIEFEL_CELLS}; {PRODUCT}",
        "recorded_K": f"retained record {NULLITY8}, inferred Kunneth product",
    },
    "T^2xV": {
        "degrees_and_sq": f"Kunneth with a torus on {STIEFEL_CELLS}; {PRODUCT} (H^8 of V_2(R^7) is 0)",
        "recorded_K": f"retained record {NULLITY8}, inferred Kunneth product",
    },
    "S^6": {
        "degrees_and_sq": f"retained record {STIEFEL} (sphere_cell_degrees 0, 6); Q_1 vanishes for degree reasons",
        "recorded_K": f"{HATCHER} (Corollary 2.12)",
    },
    "M_-": {
        "degrees_and_sq": f"{TORUS_CELLS}; {PRODUCT}",
        "recorded_K": f"retained record {TORUS}; derivation in {HATCHER}",
    },
    "S^1xM_-": {
        "degrees_and_sq": f"Kunneth with a circle on {TORUS_CELLS}; {PRODUCT}",
        "recorded_K": f"retained record {TORUS} (unit_section_K0, unit_section_K1), inferred there",
    },
}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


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


def build_record() -> dict[str, Any]:
    spaces: dict[str, dict[str, Any]] = {}
    for name, (gens, q1, k0, k1, rational) in SPACES.items():
        by_degree = homology(gens, q1)
        recorded, bound = f2_dims(k0, k1), parity(by_degree)
        spaces[name] = {
            "H_Q1_by_degree": {str(n): v for n, v in by_degree.items()},
            "bound": bound,
            "recorded_F2": recorded,
            "rational": rational,
            "within": at_most(rational, recorded) and at_most(recorded, bound),
            "saturates": recorded == bound,
            "bound_forced_by_rank": bound == rational,
            "degree_open_d_r": open_differentials(by_degree),
            "input_sources": INPUT_SOURCES[name],
        }
    outside = [name for name, row in spaces.items() if not row["within"]]
    _require(not outside, f"recorded K-groups outside the Q_1 bound: {outside}")
    return {"saturates_count": sum(row["saturates"] for row in spaces.values()), "spaces": spaces}


def self_test() -> None:
    """Controls that can fail."""
    for n in range(3, 13):  # RP^n: Sq^1 a = a^2 and Sq^2 a = 0, so Q_1 a = a^4
        computed = parity(homology([(1, n + 1)], {0: (4,)}))
        known = f2_dims((1, 1), (n % 2, 0))  # K^0 = Z + Z/2^floor(n/2), K^1 = Z (n odd) or 0
        _require(computed == known, f"RP^{n}: {computed} is not {known}")
    _require(parity(homology([(3, 2), E5], {})) == (2, 2), "SU(3)")
    gens, q1 = SPACES["G_2"][0], SPACES["G_2"][1]
    _require(parity(homology(gens, {})) == (4, 4), "dropping Q_1 x_3 must change the G_2 bound")
    _require(not at_most(f2_dims((2, 1), (2, 0)), parity(homology(gens, q1))), "G_2 with a Z/2 passes")
    _require(not at_most(f2_dims((1, 2), (1, 0)), parity(homology(V, {}))), "V with (Z/2)^2 passes")
    _require(at_most(f2_dims((1, 0), (1, 0)), parity(homology(V, {}))), "blind spot: a torsion-free V record fails")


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
        arguments.out.write_bytes(_record_bytes(build_record()))
    if arguments.check is not None:
        expected = arguments.check.read_bytes()
        _require(_record_bytes(build_record()) == expected, f"record differs from {arguments.check}")
    if not arguments.self_test and arguments.out is None and arguments.check is None:
        parser.error("select --out, --check, or --self-test")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
