"""Null operands c + y of every Cayley-Dickson algebra: the nullity at c != 0 against the kernel of L_y^2 + N(y).

y is orthogonal to 1 and to the newest unit e_h, c lies in their span and N(c) = -N(y). The record holds:

- the determinant of the map a' ^ b' -> w of cd_null_operand_strata.py, on which the table in odd characteristic rests;
- at n = 4, 5 and 6 and modulo two primes, elements y with coordinates 0, 1, -1, i and -i on two, three or four units,
  and dense null y: the nullity of L_y, the nullity of L_(c + y) at several c != 0, the dimension of the kernel of
  L_y^2 + N(y) and the rank of the bilinear form on the kernel of L_y;
- the nullity of L_x and the rank of the four generators of its kernel at every null operand x of A_4 over the field of
  three elements, up to sign, by case of the table.

Signs come from gororoba_quantum/cd_core.py; ranks modulo a prime from python-flint and, over three elements, numpy.

Usage:
    "$PYTHON" scripts/cd_null_operand_levels.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from itertools import combinations, islice, product
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpz_mat, nmod_mat

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / "scripts", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(folder))
from cd_null_operand_kernels import require, sign_table, square_root  # noqa: E402
from cd_null_operand_strata import CASES, RULE, S16, associator_form  # noqa: E402

from parallel import ordered_map  # noqa: E402

SCHEMA = "cd-null-operand-levels-v1"
PRIMES = (17, 32009)
LEVELS = (4, 5, 6)
# Elements kept per level and kind; every pair of units is kept where the list is shorter.
KEPT = {4: 400, 5: 400, 6: 120}
CHUNK = 3**11
# Null operands of A_4 over three elements, up to sign, in the first four cases of the table; the other two are empty.
CENSUS = (6840288, 314496, 8736, 13120)
Vector = list[int]
Sparse = tuple[tuple[int, int, int], ...]  # (unit, real part, imaginary part)


def left(signs: np.ndarray, x: Vector) -> np.ndarray:
    size = np.arange(len(x))
    rows = size[:, None] ^ size[None, :]
    return np.asarray(x, dtype=np.int64)[rows] * signs[rows, size[None, :]]


def nullity(m: np.ndarray, prime: int) -> int:
    return len(m) - int(nmod_mat([[int(v) for v in row] for row in m % prime], prime).rank())


def form_rank(m: np.ndarray, prime: int) -> int:
    """The rank of the standard bilinear form on the kernel of m."""
    basis, dimension = nmod_mat([[int(v) for v in row] for row in m % prime], prime).nullspace()
    if not dimension:
        return 0
    kernel = np.array([[int(basis[r, c]) for r in range(len(m))] for c in range(dimension)], dtype=np.int64)
    return dimension - nullity(kernel @ kernel.T % prime, prime)


def thinned(items: list[Sparse], keep: int) -> list[Sparse]:
    return items if len(items) <= keep else items[:: len(items) // keep][:keep]


def sparse_elements(n: int) -> dict[str, list[Sparse]]:
    """Elements over Z[i]: null on two and on four units, and of norm 1 on three units."""
    units = [k for k in range(1 << n) if k not in (0, 1 << (n - 1))]
    signs = (1, -1)
    two: list[Sparse] = [((a, 1, 0), (b, 0, s)) for a, b in combinations(units, 2) for s in signs]
    # A stride over the supports keeps the lists short before the signs are attached.
    fours = list(combinations(units, 4))
    four: list[Sparse] = [
        ((a, 1, 0), (b, r, 0), (c, 0, s), (d, 0, t))
        for p, q, u, v in fours[:: max(1, len(fours) // 400)]
        for a, b, c, d in ((p, q, u, v), (p, u, q, v), (p, v, q, u))
        for r, s, t in product(signs, repeat=3)
    ]
    three: list[Sparse] = [
        ((a, 1, 0), (b, r, 0), (c, 0, s))
        for p, q, u in combinations(units, 3)
        for a, b, c in ((p, q, u), (p, u, q), (q, u, p))
        for r, s in product(signs, repeat=2)
    ]
    keep = KEPT[n]
    return {"two units": thinned(two, keep), "four units": thinned(four, keep), "three units": thinned(three, keep)}


def dense(n: int, prime: int, root: int) -> list[Vector]:
    """Null elements with the coordinates of a quadratic sequence, the last pair solving N(y) = 0."""
    size, half = 1 << n, pow(2, -1, prime)
    out = []
    for t in range(1, KEPT[n] // 4 + 1):
        y = [(t * k * k + 3 * k + t) % prime for k in range(size)]
        y[0] = y[size // 2] = 0
        rest = -sum(v * v for v in y[:-2]) % prime
        u = t % (prime - 1) + 1
        w = rest * pow(u, -1, prime) % prime
        # (p + i q)(p - i q) = rest with p + i q = u.
        y[-2], y[-1] = (u + w) * half % prime, (u - w) * half * pow(root, -1, prime) % prime
        out.append(y)
    return out


def compare(signs: np.ndarray, y: Vector, prime: int, root: int) -> tuple[int, int, int, int]:
    """(N(y) != 0, nullity of L_y, nullity at c != 0, rank of the form on ker L_y); raises when the theorem fails."""
    size = len(y)
    value = sum(v * v for v in y) % prime
    m = left(signs, y) % prime
    twice = nullity(m @ m + value * np.eye(size, dtype=np.int64), prime)
    half = pow(2, -1, prime)
    found = set()
    for u in (1, 3, prime - 2):
        w = -value * pow(u, -1, prime) % prime
        for sign in (1, -1):
            x = list(y)
            x[0], x[size // 2] = (u + w) * half % prime, sign * (u - w) * half * pow(root, -1, prime) % prime
            require(sum(v * v for v in x) % prime == 0, "c + y is null")
            found.add(nullity(left(signs, x), prime))
    require(len(found) == 1, f"the nullity depends on y alone at {y}")
    at = found.pop()
    require(2 * at == twice, f"half the kernel of L_y^2 + N(y) at {y}")
    pure, form = nullity(m, prime), form_rank(m, prime)
    if value == 0:
        require(2 * (pure - at) == form, f"the jump at {y}")
    return int(value != 0), pure, at, form


def level_row(item: tuple[int, int]) -> dict[str, Any]:
    n, prime = item
    signs = np.array(sign_table(n), dtype=np.int64)
    root = square_root(-1, prime)
    if root is None:
        raise ValueError(f"no square root of -1 modulo {prime}")
    elements: dict[str, list[Vector]] = {}
    for kind, items in sparse_elements(n).items():
        elements[kind] = []
        for entries in items:
            y = [0] * (1 << n)
            for unit, re, im in entries:
                y[unit] = (re + im * root) % prime
            elements[kind].append(y)
    elements["dense"] = dense(n, prime, root)
    null: Counter[tuple[int, int, int]] = Counter()
    other: Counter[int] = Counter()
    for y in (y for group in elements.values() for y in group):
        nonzero, pure, at, form = compare(signs, y, prime, root)
        if nonzero:
            other[at] += 1
        else:
            null[pure, at, form] += 1
    return {
        "n": n,
        "prime": prime,
        "elements": {kind: len(group) for kind, group in elements.items()},
        "null": [{"pure": p, "real_part": a, "form_rank": f, "elements": null[p, a, f]} for p, a, f in sorted(null)],
        "norm_nonzero": [{"real_part": a, "elements": other[a]} for a in sorted(other)],
    }


def bivector_determinant() -> int:
    """|det| of a' ^ b' -> w from the 21 bivectors to the 21 coordinates of w."""
    form = associator_form()
    pairs = list(combinations(range(1, 8), 2))
    rows = [[form.get((i, j, u, v), 0) - form.get((j, i, u, v), 0) for u, v in pairs] for i, j in pairs]
    # e_i ^ e_j is the pair a' = e_i, b' = e_j; w is alternating in the pair, so each row is twice its value.
    return abs(int(fmpz_mat(rows).det())) >> len(pairs)


def ranks_mod_3(m: np.ndarray) -> np.ndarray:
    """Ranks of a batch of matrices over the field of three elements, entries 0, 1, 2."""
    m = m.copy()
    batch, rows, columns = m.shape
    rank = np.zeros(batch, dtype=np.int64)
    index = np.arange(batch)
    for c in range(columns):
        live = (m[:, :, c] != 0) & (np.arange(rows) >= rank[:, None])
        some = live.any(axis=1)
        at = index[some]
        if not len(at):
            continue
        pivot, top = live[some].argmax(axis=1), rank[some]
        row = m[at, pivot].copy()
        m[at, pivot] = m[at, top]
        row = row * row[:, c : c + 1] % 3
        m[at, top] = row
        below = np.where(np.arange(rows) > top[:, None], m[at, :, c], 0).astype(np.uint8)
        m[at] = (m[at] + (3 - below)[:, :, None] * row[:, None, :]) % 3
        rank[some] += 1
    return rank


def census_chunk(start: int) -> list[list[list[int]]]:
    """Null operands start * CHUNK, ... in base 3 whose first nonzero coordinate is 1, by case, nullity and rank."""
    digits = start * CHUNK + np.arange(CHUNK)
    x = np.stack([(digits // 3**k) % 3 for k in range(16)], axis=1).astype(np.uint8)
    support = (x != 0).sum(axis=1)
    first = x[np.arange(len(x)), (x != 0).argmax(axis=1)]
    x = x[(support % 3 == 0) & (first == 1)]
    size = np.arange(16)
    rows = size[:, None] ^ size[None, :]
    signs = np.array(S16)[rows, size[None, :]] % 3
    nullities = 16 - ranks_mod_3((x[:, rows] * signs % 3).astype(np.uint8))
    # The generators x* y for y = 1, e_8, (a, 0) and (b, 0).
    star = x.astype(np.int64)
    star[:, 1:] *= 2
    seeds = np.zeros((len(x), 4, 16), dtype=np.int64)
    seeds[:, 0, 0] = seeds[:, 1, 8] = 1
    seeds[:, 2, :8], seeds[:, 3, :8] = x[:, :8], x[:, 8:]
    images = np.einsum("mrk,mgk->mgr", star[:, rows] * signs % 3, seeds) % 3
    generated = ranks_mod_3(images.astype(np.uint8))
    a, b = x[:, 1:8].astype(np.int64), x[:, 9:16].astype(np.int64)
    cross = np.zeros_like(a)
    for i, j in product(range(1, 8), repeat=2):
        if i != j:
            cross[:, (i ^ j) - 1] += S16[i][j] * a[:, i - 1] * b[:, j - 1]
    three = ranks_mod_3((np.stack([a, b, cross], axis=1) % 3).astype(np.uint8))
    two = ranks_mod_3((np.stack([a, b], axis=1) % 3).astype(np.uint8))
    pure = (x[:, 0] == 0) & (x[:, 8] == 0)
    isotropic = pure & ((a * a).sum(1) % 3 == 0) & ((b * b).sum(1) % 3 == 0) & ((a * b).sum(1) % 3 == 0)
    isotropic &= ~(cross % 3).any(axis=1)
    # b' = +-i a' with a' != 0 asks for a square root of -1, which three elements do not hold.
    case = np.select([three == 3, (two == 2) & isotropic, two == 2, two == 1], [0, 2, 1, 3], default=4)
    counts = np.zeros((len(CASES), 17, 5), dtype=np.int64)
    np.add.at(counts, (case, nullities, generated), 1)
    listed: list[list[list[int]]] = counts.tolist()
    return listed


def census() -> list[dict[str, Any]]:
    total = np.zeros((len(CASES), 17, 5), dtype=np.int64)
    for part in ordered_map(census_chunk, list(range(3**16 // CHUNK)), min_items=2):
        total += np.array(part)
    return [
        {"case": CASES[c], "nullity": n, "generators": g, "operands": int(total[c, n, g])}
        for c, n, g in product(range(len(CASES)), range(17), range(5))
        if total[c, n, g]
    ]


def record() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "bivector_determinant": bivector_determinant(),
        "levels": ordered_map(level_row, [(n, p) for n in LEVELS for p in PRIMES], min_items=2),
        "census_three_elements": census(),
    }


def verify(data: dict[str, Any]) -> None:
    require(data["schema"] == SCHEMA, "schema")
    require(data["bivector_determinant"] == 2**28, "a' ^ b' -> w has the determinant 2^28 up to sign")
    require([(r["n"], r["prime"]) for r in data["levels"]] == [(n, p) for n in LEVELS for p in PRIMES], "the levels")
    for row in data["levels"]:
        for entry in row["null"]:
            require(2 * (entry["pure"] - entry["real_part"]) == entry["form_rank"], f"the jump at {entry}")
        require(any(entry["form_rank"] for entry in row["null"]), f"a jump is seen at n = {row['n']}")
        require(any(not entry["form_rank"] for entry in row["null"]), f"and an element without one at n = {row['n']}")
        seen = sum(entry["elements"] for part in ("null", "norm_nonzero") for entry in row[part])
        require(seen == sum(row["elements"].values()), f"every element is counted at n = {row['n']}")
        if row["n"] == 4:
            pairs = {(entry["pure"], entry["real_part"]) for entry in row["null"]}
            require(pairs == {(4, 4), (6, 6), (8, 6), (8, 8), (10, 8)}, "the pairs of the table at n = 4")
    rows = data["census_three_elements"]
    require([row["case"] for row in rows] == CASES[:4], "the cases over three elements")
    for row in rows:
        require((row["nullity"], row["generators"]) == RULE[row["case"]], f"the table at {row}")
    # 3^15 + 2 * 3^7 zeros of the split form on sixteen variables, less the zero vector, up to sign.
    require(sum(row["operands"] for row in rows) == (3**15 + 3**8 - 3**7 - 1) // 2, "the number of null operands")
    require(tuple(row["operands"] for row in rows) == CENSUS, "the operands by case")


def self_test() -> None:
    require(bivector_determinant() == 2**28, "the determinant")
    signs = np.array(sign_table(4), dtype=np.int64)
    y = [0, 1, 4, 0, 0, 0, 0, 0, 0, 4, 16, *[0] * 5]  # (e_1 + i e_2)(1 + i e_8) modulo 17, i = 4.
    y[9], y[10] = 4, -1 % 17
    require(compare(signs, y, 17, 4) == (0, 10, 8, 4), "the pure operand of nullity 10")
    batch = np.array([[[1, 2], [2, 1]], [[1, 1], [2, 1]], [[0, 0], [0, 0]], [[0, 1], [1, 0]]], dtype=np.uint8)
    require(list(ranks_mod_3(batch)) == [1, 2, 0, 2], "ranks over three elements")
    require(sum(1 for _ in islice(iter(sparse_elements(4)["two units"]), 200)) == 182, "two units at n = 4")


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
