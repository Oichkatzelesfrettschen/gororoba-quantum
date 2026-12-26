"""Exact checks behind the point-table section of docs/notes/topics/chatgpt-archive-verified-results.md.

The conversations of the ChatGPT export map basis elements of the Cayley-Dickson algebras to integer points of R^8 in
tables of 32, 256, 512, 1,024 and 2,048 rows, which gororoba-open keeps: the first under curated/01_theory_frameworks/,
the others under data/csv/cayley_dickson/. TABLE_SHA256 holds the digest of the points of each file, in row order.
Each function decides one class of statements and raises when its statement fails: the order that generates the
tables and their labels, the roots of E_8 they hold, their symmetries, the closure of the integer and half-integer
octonions, a doubling rule beside the one that composes, and the graph of the two-term zero products.

Arithmetic is exact (int); octonions with half-integer coordinates are stored doubled. No value is drawn at random.
Every loop is serial and under 100 ms. Whole functions, measured warm on the build host in several runs of different
load: half_integer_octonions 73 to 97 ms, zero_product_graphs 67 to 71 ms, table_symmetries 40 to 72 ms, every other one
under 26 ms.

Usage:
    "$PYTHON" scripts/chatgpt_archive_lattice_checks.py [--out FILE]
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402

Vector = tuple[int, ...]
TABLE_SHA256 = {
    32: "c85982998a9f5c0c40063726f927895404a37d0098b4e5fbaa86a60a4d5da956",
    256: "8fba45853ced138d460c887c4c0f98bbd21392efd64bf79c2f10987ea1eb4721",
    512: "6bf76247072adedc3e89ee9c9a4329e0bf73f9924b206754ba5c78a1d4cbc0a0",
    1024: "284148dc6726bbc5e92d3773bc6db51170793462151eafe5092aac0f2e935897",
    2048: "2bb33671dd4f322aea656ecfba2bb70e0448877743e368200237a8b2a69b83ec",
}
TABLES = tuple(TABLE_SHA256)
# Digest of the basis labels of the same files. A label is a nested pair; its path lists, from the outermost pair
# inward, 0 when the entry 1 lies in the left member and 1 when it lies in the right one.
LABEL_SHA256 = {
    32: "3f9413c67e71a6efeb15d1d5a28ad15197b4fab2458d1c50253cca476b3fbee3",
    256: "518792488afd5ffc1a25e52319e2f3f1013afb7a449d61d14c3f3128c418a924",
    512: "c6635a55ac1b01b8ecde5bb21c64c0370d4b8c5db81359000f25da5b264e7f56",
    1024: "cda5c498e7a4bce523730f08e0fcfa9910dee4097386ed8cbb13fc7bd9bba2a7",
    2048: "6b3a242409185e0fdcec4e2a3f55253e1fcbbc5eef9d62969aeac576b46b78fe",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def ternary(digits: Sequence[int] = (-1, 0, 1)) -> list[Vector]:
    """The vectors of {-1, 0, 1}^8 in the dictionary order of the given digit order."""
    return list(itertools.product(digits, repeat=8))


def even_sum(vectors: Sequence[Vector]) -> list[Vector]:
    return [v for v in vectors if sum(v) % 2 == 0]


def is_table(points: Sequence[Vector]) -> bool:
    """Whether the points are those of the gororoba-open table of the same length, in the same order."""
    require(len(points) in TABLE_SHA256, f"no table has {len(points)} rows")
    text = json.dumps([list(v) for v in points])
    return hashlib.sha256(text.encode()).hexdigest() == TABLE_SHA256[len(points)]


def generating_rule() -> dict[str, object]:
    """Even sum forces even weight; "first coordinate not +1" cuts the even-sum list after 2,187 vectors."""
    every = ternary()
    rule = even_sum(every)
    require(all(sum(v) % 2 == sum(x != 0 for x in v) % 2 for v in every), "sum and weight have equal parity")
    base = [v for v in rule if v[0] != 1]
    require(base == rule[: len(base)] and rule[len(base)][0] == 1, "the first-coordinate condition is a cut")
    require((len(rule), len(base)) == (3281, 2187), f"{len(rule)} even-sum vectors, {len(base)} before the cut")
    require(all(is_table(rule[:n]) for n in TABLES), "the rule gives the five tables in row order")
    controls = {
        "odd sum": [v for v in every if sum(v) % 2],
        "no condition": every,
        "digits 0, 1, -1": even_sum(ternary((0, 1, -1))),
        "digits 1, 0, -1": even_sum(ternary((1, 0, -1))),
    }
    for name, other in controls.items():
        require(not any(is_table(other[:n]) for n in TABLES), f"control {name} gives a table")
    return {
        "ternary": len(every),
        "even_sum": len(rule),
        "first_coordinate_not_1": len(base),
        "controls": len(controls),
    }


def roots_in_tables() -> dict[str, dict[str, int]]:
    """Squared norms of the first n even-sum vectors; the integer roots of E_8 are the 112 of squared norm 2."""
    rule = even_sum(ternary())
    out = {}
    for n in (*TABLES, len(rule)):
        norms = Counter(sum(x * x for x in v) for v in rule[:n])
        out[str(n)] = {str(k): norms[k] for k in sorted(norms)}
    roots = [out[str(n)].get("2", 0) for n in (*TABLES, len(rule))]
    require(roots == [0, 1, 3, 14, 97, 112], f"integer roots of E_8 among the points: {roots}")
    negatives = set(rule[:2048])
    paired = sum(tuple(-x for x in v) in negatives for v in negatives)
    require(paired == 815, f"{paired} of the first 2,048 points have their negative among them")
    return out


def symmetries(points: Sequence[Vector]) -> int:
    """The number of signed coordinate permutations that map the point set to itself.

    The points lie in {-1, 0, 1}^8. An image is built coordinate by coordinate, its first coordinates read as one
    balanced ternary number, and dropped once these numbers differ from those of the set.
    """
    require(all(len(v) == 8 and set(v) <= {-1, 0, 1} for v in points), "points of {-1, 0, 1}^8")
    require(0 < len(points) == len(set(points)), "a nonempty set of distinct points")
    columns = list(zip(*points, strict=True))
    prefix = [0] * len(points)
    partial: list[tuple[tuple[int, ...], list[int]]] = [((), prefix)]
    for k in range(8):
        prefix = [3 * head + x for head, x in zip(prefix, columns[k], strict=True)]
        target = Counter(prefix)
        grown = []
        for used, images in partial:
            for i in range(8):
                if i in used:
                    continue
                for sign in (1, -1):
                    image = [3 * head + sign * x for head, x in zip(images, columns[i], strict=True)]
                    if Counter(image) == target:
                        grown.append(((*used, i), image))
        partial = grown
    return len(partial)


def table_symmetries() -> dict[str, int]:
    rule = even_sum(ternary())
    out = {str(n): symmetries(rule[:n]) for n in TABLES}
    require(list(out.values()) == [192, 24, 4, 4, 8], f"symmetries {out}")
    return out


def doubled_product(a: Vector, b: Vector) -> Vector:
    """Four times the octonion product of a/2 and b/2, in the basis and signs of cd_core."""
    out = [0] * 8
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i ^ j] += cd_sign(8, i, j) * x * y
    return tuple(out)


def span(generators: Sequence[int]) -> set[int]:
    words = {0}
    for g in generators:
        words |= {w ^ g for w in words}
    return words


def closed(generators: Sequence[int]) -> bool:
    """Whether Z^8 and the halves of the 0/1 words generated, a binary linear code, form a set closed under the product.

    The e_i and the halves of the generators span the set over Z, so by bilinearity their products decide.
    """
    require(all(0 < g < 256 for g in generators), "nonzero words of length 8")
    words = span(generators)
    units = [tuple(2 * int(i == j) for j in range(8)) for i in range(8)]
    spanning = units + [tuple(g >> i & 1 for i in range(8)) for g in generators]
    for a, b in itertools.product(spanning, repeat=2):
        product = doubled_product(a, b)
        if any(x % 2 for x in product):
            return False
        if sum((x // 2 % 2) << i for i, x in enumerate(product)) not in words:
            return False
    return True


def half_integer_octonions() -> dict[str, object]:
    """Z^8 with its shift by h = (1/2, ..., 1/2) is closed, lies in a larger closed set, and holds E_8 as even sums."""
    require(closed([0b11111111]), "Z^8 and its half-integer shift are closed")
    require(not closed([0b00000011]), "control: Z^8 with (e_0 + e_1)/2 is closed")
    larger = [w for w in range(256) if w.bit_count() == 4 and w & 1 and closed([0b11111111, w])]
    require(not closed([1 << i for i in range(8)]), "control: all half-integer vectors are closed")
    lines = [[i for i in range(1, 8) if w >> i & 1] for w in larger]
    require(len(lines) == 7 and all(i ^ j == k for i, j, k in lines), f"the extensions are the Fano lines: {lines}")
    integers = [v for v in itertools.product((-2, 0, 2), repeat=8) if 0 < sum(x * x for x in v) <= 8]
    vectors = integers + list(itertools.product((-1, 1), repeat=8))
    norms = Counter(sum(x * x for x in v) // 4 for v in vectors)
    even = Counter(sum(x * x for x in v) // 4 for v in vectors if sum(v) % 4 == 0)
    require(norms[1] == 16 and even[1] == 0 and even[2] == 240, f"even-sum vectors by norm {dict(even)}")
    return {"norm_1": norms[1], "norm_2": norms[2], "even_sum_norm_2": even[2], "larger_closed_sets": len(lines)}


def conjugate(a: Vector) -> Vector:
    return (a[0], *(-x for x in a[1:]))


def add(a: Vector, b: Vector, sign: int = 1) -> Vector:
    return tuple(x + sign * y for x, y in zip(a, b, strict=True))


def multiply(rule: str, x: Vector, y: Vector) -> Vector:
    """The product of the recursive doubling rule named, with (a, b) (c, d) read from the two halves."""
    require(rule in ("a* d + c b", "a d + b c*"), f"unknown rule {rule}")
    require(len(x) == len(y) and len(x).bit_count() == 1, "two vectors of one length, a power of 2")
    if len(x) == 1:
        return (x[0] * y[0],)
    half = len(x) // 2
    a, b, c, d = x[:half], x[half:], y[:half], y[half:]
    first = add(multiply(rule, a, c), multiply(rule, d, conjugate(b)), -1)
    if rule == "a* d + c b":
        return first + add(multiply(rule, conjugate(a), d), multiply(rule, c, b))
    return first + add(multiply(rule, a, d), multiply(rule, b, conjugate(c)))


def composes(rule: str, dim: int) -> bool:
    """Whether |xy| = |x| |y|: both squares are quadratic in x and in y, so e_i and e_i + e_j in each factor decide."""
    units = [tuple(int(i == j) for j in range(dim)) for i in range(dim)]
    probes = units + [add(p, q) for p, q in itertools.combinations(units, 2)]
    table = {(i, j): multiply(rule, p, q) for i, p in enumerate(units) for j, q in enumerate(units)}
    for x, y in itertools.product(probes, repeat=2):
        product = [0] * dim
        for i, j in itertools.product((i for i in range(dim) if x[i]), (j for j in range(dim) if y[j])):
            for k, value in enumerate(table[i, j]):
                product[k] += value
        if sum(v * v for v in product) != sum(v * v for v in x) * sum(v * v for v in y):
            return False
    return True


def doubling_rules() -> dict[str, dict[str, bool]]:
    """(ac - d b*, a* d + c b) composes through dimension 8; (ac - d b*, a d + b c*) fails at 4 and 8."""
    out = {rule: {str(d): composes(rule, d) for d in (2, 4, 8)} for rule in ("a* d + c b", "a d + b c*")}
    require(all(out["a* d + c b"].values()), "the first rule composes")
    require(out["a d + b c*"] == {"2": True, "4": False, "8": False}, f"the second rule {out['a d + b c*']}")
    return out


def label_path(row: int, bits: int) -> list[int]:
    """The label of a row: index bits 0, 1, ..., bits - 3, then bits - 1, then bits - 2."""
    return [row >> k & 1 for k in (*range(bits - 2), bits - 1, bits - 2)]


def are_labels(paths: Sequence[Sequence[int]]) -> bool:
    """Whether the paths are those of the labels of the gororoba-open table of the same length, in the same order."""
    require(len(paths) in LABEL_SHA256, f"no table has {len(paths)} rows")
    return hashlib.sha256(json.dumps([list(p) for p in paths]).encode()).hexdigest() == LABEL_SHA256[len(paths)]


def label_order() -> dict[str, int]:
    """One rule gives every label. Plain bit reversal, the control, differs and agrees on half of the rows."""
    out = {}
    for n in TABLES:
        bits = n.bit_length() - 1
        rule = [label_path(row, bits) for row in range(n)]
        reversal = [[row >> k & 1 for k in range(bits)] for row in range(n)]
        require(are_labels(rule) and not are_labels(reversal), f"the labels of {n} rows")
        out[str(n)] = sum(a == b for a, b in zip(rule, reversal, strict=True))
    return out


def zero_types(s: Sequence[Sequence[int]], a: int, b: int, c: int, d: int) -> list[int]:
    """The signs t with (e_a + e_(h+b)) (e_c + t e_(h+d)) = 0, a xor b = c xor d, s the sign table of dimension 2h.

    The product has two terms on the unit a xor c and two on h + (a xor d).
    """
    h = len(s) // 2
    return [t for t in (1, -1) if s[a][c] + t * s[h + b][h + d] == 0 == t * s[a][h + d] + s[h + b][c]]


def two_term_graph(dim: int) -> tuple[int, dict[int, int]]:
    """The edges of the zero products (e_a +- e_(h+b)) (e_c +- e_(h+d)) = 0, h = dim / 2, a xor b = c xor d = S.

    By S, it also counts the ordered pairs of distinct vertices, not exchanged with each other, that are no edge.
    An edge must be a cell whose units e_a, e_c, e_b do not associate, and exchanging c and d must reverse its type t.
    A vertex must be adjacent neither to itself nor to its exchange.
    """
    h = dim // 2
    require(h >= 8 and dim & (dim - 1) == 0, "a power of two from 16 on")
    s = [[cd_sign(dim, x, y) for y in range(dim)] for x in range(dim)]
    filled = 0
    empty = dict.fromkeys(range(1, h), 0)
    for strut, a, c in itertools.product(range(1, h), repeat=3):
        b, d = a ^ strut, c ^ strut
        if 0 in {b, d}:
            continue
        types = zero_types(s, a, b, c, d)
        if c in {a, b}:
            require(not types, f"the vertex {(a, b)} meets itself or its exchange at {dim}")
            continue
        lifted = s[h + b][h + d], s[a][h + d], s[h + b][c]
        require(lifted == (s[d][b], s[d][a], -s[b][c]), f"doubling rule at {(dim, a, b, c, d)}")
        associates = s[a][c] * s[a ^ c][b] == s[c][b] * s[a][c ^ b]
        require(len(types) == (not associates), f"edge and associator at {(dim, a, b, c, d)}")
        require(zero_types(s, a, b, d, c) == [-t for t in types], f"exchange at {(dim, a, b, c, d)}")
        filled += len(types)
        empty[strut] += associates
    require(4 * filled == 2 * (h - 2) * (h - 4) * (h + 6), f"{filled} ordered edges at {dim}")
    return filled // 2, empty


def zero_product_graphs() -> dict[str, object]:
    """Edge totals of three dimensions and the empty cells of each strut, fourfold per doubling for a fixed strut."""
    graphs = {dim: two_term_graph(dim) for dim in (16, 32, 64)}
    for low, high in ((16, 32), (32, 64)):
        for strut, count in graphs[low][1].items():
            require(graphs[high][1][strut] == 4 * count, f"empty cells of strut {strut} from {low} to {high}")
    return {
        "edges": {str(dim): edges for dim, (edges, _) in graphs.items()},
        "empty_cells": {str(dim): list(empty.values()) for dim, (_, empty) in graphs.items()},
    }


def all_checks() -> dict[str, object]:
    return {
        "generating_rule": generating_rule(),
        "label_order": label_order(),
        "zero_product_graphs": zero_product_graphs(),
        "roots_in_tables": roots_in_tables(),
        "table_symmetries": table_symmetries(),
        "half_integer_octonions": half_integer_octonions(),
        "doubling_rules": doubling_rules(),
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    text = json.dumps(all_checks(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
