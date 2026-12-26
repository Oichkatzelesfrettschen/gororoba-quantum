"""Record of the Walsh-size-2 gadget search on the defect graph of Cayley-Dickson left multiplications.

Claim. docs/evidence/cd-gram-gadget-search/predictions.md states G1 to G4 and the controls K1 to K3, committed before
this producer; predictions-addendum.md records a defect of the exploratory path count, also before it. G1 lists the
Walsh size of every defect operator S_ij = L_i^T L_j + L_j^T L_i at n = 4 to 10. G2 enumerates, in every coset of 16
units, each subset whose defect graph is an induced path or cycle with every edge of Walsh size 2. G3 computes the real
Lie algebra that the i S_e of each such gadget generate: its dimension, whether it is perfect, and its rank.

Arithmetic. Exact throughout: integer sign tables, defect vectors and Walsh transforms; Lie closure in the basis of
Pauli strings with Fraction coefficients. K3 alone uses float matrices, as a second route at n = 4 and 5. No random
value is drawn. Independent items map through parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_gadget_search.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_gadget_search.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_gadget_search.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as chebyshev  # noqa: E402
import cd_gram_moment_levels as moment_levels  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    "scripts/cd_gram_moment_levels.py",
    "scripts/cd_gram_gadget_search.py",
)
LEVELS = (4, 5, 6, 7, 8, 9, 10)
COSET = 16
RANK_PROBES = 5
CLASSES = {(3, 1): "su2", (6, 2): "su2+su2", (14, 2): "g2"}
"""Compact perfect Lie algebras of the measured dimension and rank; each pair names exactly one."""
DIMENSIONS = {name: size for (size, _), name in CLASSES.items()}

Key = tuple[int, int, int]
"""(p, x, z): the operator i^p X^x Z^z, X^x e_u = e_(u xor x), Z^z e_u = (-1)^popcount(z & u) e_u, p in {0, 1}."""
Element = dict[Key, Fraction]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


@functools.cache
def sign_table(n: int) -> np.ndarray:
    """cd_sign(2^n, a, b) in row a and column b, by the doubling rule of the moment-levels producer."""
    table = np.ones((1, 1), dtype=np.int64)
    for _ in range(n):
        table = moment_levels.doubled(table)
    return table


def hadamard(vector: np.ndarray) -> np.ndarray:
    """sum_u v(u) (-1)^popcount(chi & u) at every chi, in natural order."""
    out = vector.astype(np.int64).copy()
    step = 1
    while step < len(out):
        view = out.reshape(-1, 2, step)
        view[:, 0], view[:, 1] = view[:, 0] + view[:, 1], view[:, 0] - view[:, 1]
        step *= 2
    return out


def defect_vector(n: int, i: int, j: int) -> np.ndarray:
    return chebyshev.defect_vector(sign_table(n), i, j)


def pair_item(item: tuple[int, int]) -> tuple[dict[int, int], list[int]]:
    """For unit i: the count of partners j > i per Walsh size, and the partners of Walsh size 2."""
    n, i = item
    sizes: dict[int, int] = {}
    two = []
    for j in range(i + 1, 1 << n):
        vector = defect_vector(n, i, j)
        if not vector.any():
            continue
        size = int(np.count_nonzero(hadamard(vector)))
        sizes[size] = sizes.get(size, 0) + 1
        if size == 2:
            two.append(j)
    return sizes, two


def pauli_form(n: int, i: int, j: int) -> Element:
    """S_ij / 2 as dyadic rational combinations of X^(i xor j) Z^chi: S_ij e_u = w(u) e_(u xor i xor j)."""
    spectrum = hadamard(defect_vector(n, i, j))
    out: Element = {}
    for chi in np.flatnonzero(spectrum):
        coefficient = Fraction(int(spectrum[chi]), 2 << n)
        out[(0, i ^ j, int(chi))] = coefficient
    return out


def times_i(element: Element) -> Element:
    """i times an element: i (i^p M) = i^(p+1) M, with i^2 = -1."""
    out: Element = {}
    for (p, x, z), c in element.items():
        key, value = ((1, x, z), c) if p == 0 else ((0, x, z), -c)
        out[key] = out.get(key, Fraction(0)) + value
    return {k: v for k, v in out.items() if v}


def bracket(a: Element, b: Element, anticommutator: bool = False) -> Element:
    """[a, b] = ab - ba; X^x Z^z X^y Z^w = (-1)^popcount(z & y) X^(x xor y) Z^(z xor w)."""
    out: Element = {}
    for (p, x, z), c in a.items():
        for (q, y, w), d in b.items():
            left = -1 if (z & y).bit_count() & 1 else 1
            right = -1 if (w & x).bit_count() & 1 else 1
            factor = left + right if anticommutator else left - right
            if factor == 0:
                continue
            power, sign = p + q, factor
            if power == 2:
                power, sign = 0, -factor
            key = (power, x ^ y, z ^ w)
            out[key] = out.get(key, Fraction(0)) + sign * c * d
    return {k: v for k, v in out.items() if v}


class Span:
    """A subspace in reduced row echelon form; each row is zero at the pivots of the others."""

    def __init__(self) -> None:
        self.rows: dict[Key, Element] = {}

    def reduce(self, element: Element) -> Element:
        out = dict(element)
        for pivot in [k for k in out if k in self.rows]:
            c = out.get(pivot, Fraction(0))
            if c:
                for k, v in self.rows[pivot].items():
                    out[k] = out.get(k, Fraction(0)) - c * v
        return {k: v for k, v in out.items() if v}

    def add(self, element: Element) -> bool:
        rest = self.reduce(element)
        if not rest:
            return False
        pivot = min(rest)
        row = {k: v / rest[pivot] for k, v in rest.items()}
        for key, other in self.rows.items():
            c = other.get(pivot, Fraction(0))
            if c:
                merged = {k: other.get(k, Fraction(0)) - c * row.get(k, Fraction(0)) for k in set(other) | set(row)}
                self.rows[key] = {k: v for k, v in merged.items() if v}
        self.rows[pivot] = row
        return True


def closure(generators: list[Element], cap: int, anticommutator: bool = False) -> list[Element]:
    """A basis of the real Lie algebra generated by the given elements."""
    span, basis = Span(), []
    for g in generators:
        if span.add(g):
            basis.append(g)
    k = 0
    while k < len(basis):
        for other in basis[:k]:
            c = bracket(basis[k], other, anticommutator)
            if c and span.add(c):
                basis.append(c)
                require(len(basis) <= cap, "the closure stays below its cap")
        k += 1
    return basis


def dimension(elements: list[Element]) -> int:
    span = Span()
    return sum(span.add(e) for e in elements)


def rank(basis: list[Element]) -> int:
    """The least centralizer dimension over RANK_PROBES integer combinations of the basis."""
    least = len(basis)
    for probe in range(RANK_PROBES):
        x: Element = {}
        for k, b in enumerate(basis):
            weight = (k + 1) * (k + 2 + probe) + probe * probe + 1
            for key, v in b.items():
                x[key] = x.get(key, Fraction(0)) + weight * v
        least = min(least, len(basis) - dimension([bracket(x, b) for b in basis]))
    return least


def algebra(generators: list[Element]) -> dict[str, Any]:
    basis = closure([times_i(g) for g in generators], 64)
    derived = dimension([bracket(a, b) for k, a in enumerate(basis) for b in basis[:k]])
    size, r = len(basis), rank(basis)
    return {"dimension": size, "perfect": derived == size, "rank": r, "class": CLASSES.get((size, r), "other")}


def shape(adjacency: dict[int, int], subset: int) -> str | None:
    """'path' or 'cycle' when the induced graph on the subset is one, else None."""
    members = [a for a in range(COSET) if subset >> a & 1]
    degrees = [(adjacency[a] & subset).bit_count() for a in members]
    if any(d == 0 or d > 2 for d in degrees):
        return None
    seen, frontier = 1 << members[0], 1 << members[0]
    while frontier:
        grown = 0
        for a in members:
            if frontier >> a & 1:
                grown |= adjacency[a] & subset
        frontier = grown & ~seen
        seen |= grown
    if seen != subset:
        return None
    ones = degrees.count(1)
    return "cycle" if ones == 0 else ("path" if ones == 2 else None)


def edges_in(shape_name: str, members: list[int], adjacency: dict[int, int]) -> list[tuple[int, int]]:
    return [(a, b) for k, a in enumerate(members) for b in members[k + 1 :] if adjacency[a] >> b & 1]


def coset_item(item: tuple[int, int]) -> dict[str, Any]:
    """Every gadget of one coset and the class of its algebra, by kind and number of units."""
    n, c = item
    base = COSET * c
    sizes = {}
    adjacency = {a: 0 for a in range(COSET)}
    for a in range(COSET):
        for b in range(a + 1, COSET):
            vector = defect_vector(n, base + a, base + b)
            if vector.any():
                adjacency[a] |= 1 << b
                adjacency[b] |= 1 << a
                sizes[(a, b)] = int(np.count_nonzero(hadamard(vector)))
    tally: dict[str, int] = {}
    for subset in range(1, 1 << COSET):
        if subset.bit_count() < 3:
            continue
        kind = shape(adjacency, subset)
        if kind is None:
            continue
        members = [a for a in range(COSET) if subset >> a & 1]
        edges = edges_in(kind, members, adjacency)
        if any(sizes[e] != 2 for e in edges):
            continue
        result = algebra([pauli_form(n, base + a, base + b) for a, b in edges])
        label = f"{kind}:{len(members)}:{result['class']}:{int(result['perfect'])}:{result['dimension']}"
        tally[label] = tally.get(label, 0) + 1
    return {"coset": c, "gadgets": dict(sorted(tally.items()))}


def run_item(item: tuple[str, Any]) -> Any:
    kind, payload = item
    return pair_item(payload) if kind == "pairs" else coset_item(payload)


def level_summary(
    n: int, pairs: list[tuple[dict[int, int], list[int]]], cosets: list[dict[str, Any]]
) -> dict[str, Any]:
    sizes: dict[int, int] = {}
    two = []
    for i, (per, partners) in enumerate(pairs):
        for s, count in per.items():
            sizes[s] = sizes.get(s, 0) + count
        two += [(i, j) for j in partners]
    listing = "\n".join(f"{i} {j}" for i, j in two).encode()
    patterns = sorted({json.dumps(c["gadgets"], sort_keys=True) for c in cosets})
    return {
        "n": n,
        "defect_pairs": sum(sizes.values()),
        "walsh_sizes": {str(s): sizes[s] for s in sorted(sizes)},
        "size_two": {
            "count": len(two),
            "xor_values": sorted({i ^ j for i, j in two}),
            "one_coset": all(i // COSET == j // COSET for i, j in two),
            "sha256": hashlib.sha256(listing).hexdigest(),
        },
        "cosets": len(cosets),
        "coset_patterns": [json.loads(p) for p in patterns],
    }


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def build_result() -> dict[str, Any]:
    pairs = [("pairs", (n, i)) for n in reversed(LEVELS) for i in range(1 << n)]
    cosets = [("coset", (n, c)) for n in reversed(LEVELS) for c in range(1 << (n - 4))]
    done = dict(zip(items := cosets + pairs, parallel.ordered_map(run_item, items, 1), strict=True))
    levels = [
        level_summary(
            n,
            [done["pairs", (n, i)] for i in range(1 << n)],
            [done["coset", (n, c)] for c in range(1 << (n - 4))],
        )
        for n in LEVELS
    ]
    return {"schema": "cd-gram-gadget-search-v1", "sources": sources(), "levels": levels, "controls": controls()}


def pauli(k: int, x: int, z: int) -> Element:
    del k
    return {(0, x, z): Fraction(1)}


def controls() -> dict[str, Any]:
    """K1: known Pauli algebras and a mutant closure."""
    out: dict[str, Any] = {"one_qubit": dimension(closure([times_i(pauli(1, 1, 0)), times_i(pauli(1, 0, 1))], 8))}
    chain, universal = {}, {}
    for k in range(2, 6):
        gens = [pauli(k, 1 << j, 0) for j in range(k)] + [pauli(k, 0, 3 << j) for j in range(k - 1)]
        chain[str(k)] = len(closure([times_i(g) for g in gens], 64))
    for k in (2, 3):
        gens = [pauli(k, 1 << j, 0) for j in range(k)] + [pauli(k, 0, 1 << j) for j in range(k)]
        gens += [pauli(k, 0, 3 << j) for j in range(k - 1)]
        universal[str(k)] = len(closure([times_i(g) for g in gens], 64))
    out["ising_chain"], out["universal"] = chain, universal
    gens = [pauli(2, 1 << j, 0) for j in range(2)] + [pauli(2, 0, 3)]
    out["anticommutator_mutant_chain_2"] = len(closure([times_i(g) for g in gens], 64, anticommutator=True))
    return out


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    """Each prediction of predictions.md, read at every level."""
    expected = {"path:3": 105, "path:4": 105, "path:5": 70, "cycle:4": 210, "cycle:6": 35}
    good_classes = {"path:3": {"su2"}, "path:4": {"su2+su2"}, "path:5": {"su2+su2"}, "cycle:6": {"su2+su2"}}

    def totals(pattern: dict[str, int]) -> dict[str, int]:
        out: dict[str, int] = {}
        for label, count in pattern.items():
            kind, units = label.split(":")[:2]
            out[f"{kind}:{units}"] = out.get(f"{kind}:{units}", 0) + count
        return out

    def g3(pattern: dict[str, int]) -> bool:
        cycles4: dict[str, int] = {}
        for label, count in pattern.items():
            if label.startswith("cycle:4:"):
                cycles4[label.split(":")[2]] = cycles4.get(label.split(":")[2], 0) + count
        consistent = all(
            len(label.split(":")) == 5 and int(label.split(":")[4]) == DIMENSIONS.get(label.split(":")[2], -1)
            for label in pattern
        )
        rest = all(
            label.split(":")[3] == "1"
            and label.split(":")[2] in good_classes.get(":".join(label.split(":")[:2]), set())
            for label in pattern
            if not label.startswith("cycle:4:")
        )
        perfect = all(label.split(":")[3] == "1" for label in pattern)
        return bool(pattern) and consistent and rest and perfect and cycles4 == {"su2+su2": 42, "g2": 168}

    levels = result["levels"]
    k1 = result["controls"]
    return {
        "G1": all(
            lv["size_two"]["count"] == 42 << (lv["n"] - 4)
            and lv["size_two"]["one_coset"]
            and set(lv["size_two"]["xor_values"]) <= set(range(9, 16))
            for lv in levels
        ),
        "G2": all(len(lv["coset_patterns"]) == 1 and totals(lv["coset_patterns"][0]) == expected for lv in levels),
        "G3": all(all(g3(p) for p in lv["coset_patterns"]) for lv in levels),
        "G4": all(all(int(label.split(":")[4]) < 15 for p in lv["coset_patterns"] for label in p) for lv in levels),
        "K1": k1["one_qubit"] == 3
        and k1["ising_chain"] == {"2": 6, "3": 15, "4": 28, "5": 45}
        and k1["universal"] == {"2": 15, "3": 63}
        and k1["anticommutator_mutant_chain_2"] != 6,
    }


def validate(result: dict[str, Any]) -> None:
    """Structure, the sources, the coverage of every level and coset, and the verdicts."""
    require(result["schema"] == "cd-gram-gadget-search-v1", "schema")
    require(result["sources"] == sources(), "sources")
    require([lv["n"] for lv in result["levels"]] == list(LEVELS), "levels")
    for lv in result["levels"]:
        n = lv["n"]
        require(lv["cosets"] == 1 << (n - 4), "every coset is searched")
        require(sum(lv["walsh_sizes"].values()) == lv["defect_pairs"], "the Walsh sizes cover every defect pair")
        require(lv["size_two"]["count"] == lv["walsh_sizes"].get("2", 0), "the size-2 list matches its count")
        require(bool(lv["coset_patterns"]) and all(lv["coset_patterns"]), "every level carries a nonempty pattern")
    require(result["controls"] == controls(), "controls")
    require(result["verdicts"] == verdicts(result), "the verdicts follow from the record")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def dense(n: int, element: Element) -> np.ndarray:
    """The matrix of a real element (p = 0 throughout)."""
    size = 1 << n
    u = np.arange(size)
    out = np.zeros((size, size))
    for (p, x, z), c in element.items():
        require(p == 0, "a defect operator is real")
        parity = np.array([(z & v).bit_count() & 1 for v in range(size)])
        out[u ^ x, u] += float(c) * (1 - 2 * parity)
    return out


def left_matrix(n: int, i: int) -> np.ndarray:
    size = 1 << n
    out = np.zeros((size, size))
    for u in range(size):
        out[i ^ u, u] = cd_core.cd_sign(size, i, u)
    return out


def float_dimension(matrices: list[np.ndarray]) -> int:
    basis: list[np.ndarray] = []
    found: list[np.ndarray] = []

    def add(m: np.ndarray) -> None:
        v = m.reshape(-1).astype(complex)
        for b in basis:
            v = v - np.vdot(b, v) * b
        if np.linalg.norm(v) > 1e-8:
            basis.append(v / np.linalg.norm(v))
            found.append(m / np.linalg.norm(m))

    for m in matrices:
        add(1j * m)
    k = 0
    while k < len(found):
        for other in found[:k]:
            add(found[k] @ other - other @ found[k])
        k += 1
    return len(found)


def self_test_item(item: tuple[str, int]) -> bool:
    """One independent control."""
    kind, n = item
    if kind == "table":
        return bool(np.array_equal(sign_table(n), chebyshev.sign_table(n).astype(np.int64)))
    if kind == "walsh":
        v = np.arange(1 << n) % 7 - 3
        full = np.array([[1 - 2 * ((c & u).bit_count() & 1) for u in range(1 << n)] for c in range(1 << n)])
        return bool(np.array_equal(hadamard(v), full @ v))
    if kind == "dense":
        for i in range(1 << n):
            for j in range(i + 1, 1 << n):
                left = left_matrix(n, i).T @ left_matrix(n, j)
                if not np.array_equal(dense(n, pauli_form(n, i, j)) * 2, left + left.T):
                    return False
        return True
    tally_exact: dict[int, int] = {}
    tally_float: dict[int, int] = {}
    for c in range(1 << (n - 4)):
        base = COSET * c
        adjacency = {a: 0 for a in range(COSET)}
        sizes = {}
        for a in range(COSET):
            for b in range(a + 1, COSET):
                vector = defect_vector(n, base + a, base + b)
                if vector.any():
                    adjacency[a] |= 1 << b
                    adjacency[b] |= 1 << a
                    sizes[(a, b)] = int(np.count_nonzero(hadamard(vector)))
        for subset in range(1, 1 << COSET):
            kind_name = shape(adjacency, subset) if subset.bit_count() >= 3 else None
            if kind_name is None:
                continue
            members = [a for a in range(COSET) if subset >> a & 1]
            edges = edges_in(kind_name, members, adjacency)
            if any(sizes[e] != 2 for e in edges):
                continue
            forms = [pauli_form(n, base + a, base + b) for a, b in edges]
            exact = algebra(forms)["dimension"]
            numeric = float_dimension([dense(n, f) for f in forms])
            if exact != numeric:
                return False
            tally_exact[exact] = tally_exact.get(exact, 0) + 1
            tally_float[numeric] = tally_float.get(numeric, 0) + 1
    return tally_exact == tally_float and bool(tally_exact)


def self_test() -> None:
    items = [("table", 5), ("table", 6), ("walsh", 5), ("dense", 4), ("dense", 5), ("float", 4), ("float", 5)]
    for item, passed in zip(items, parallel.ordered_map(self_test_item, items, 1), strict=True):
        require(passed, f"control {item[0]} at n = {item[1]}")
    k1 = controls()
    require(k1["one_qubit"] == 3, "su(2) from X and Z")
    require(k1["ising_chain"] == {"2": 6, "3": 15, "4": 28, "5": 45}, "so(2k) from the Ising chain")
    require(k1["universal"] == {"2": 15, "3": 63}, "su(2^k) from X_j, Z_j and Z_j Z_(j+1)")
    require(k1["anticommutator_mutant_chain_2"] != 6, "the anticommutator mutant fails the chain")
    square = {a: 0 for a in range(COSET)}
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        square[a] |= 1 << b
        square[b] |= 1 << a
    require(shape(square, 0b1111) == "cycle" and shape(square, 0b0111) == "path", "a square and a path of it")
    require(shape(square, 0b0101) is None, "two units without an edge are no gadget")
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return
    result = build_result()
    result["verdicts"] = verdicts(result)
    validate(result)
    text = serialize(result)
    if arguments.out is not None:
        arguments.out.write_text(text, encoding="utf-8")
        return
    require(arguments.check.read_text(encoding="utf-8") == text, "the recomputed record differs from the file")
    print("record reproduced")


if __name__ == "__main__":
    main()
