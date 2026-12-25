"""Doubling formulas (a, b)(c, d) = (+-ac..., ...) that differ by order and conjugation: which give one algebra.

A formula is (f1 - f2, g1 + g2) with f1 a product of a, c, f2 of b, d, g1 of a, d and g2 of b, c, each in either
order and with a conjugation on each factor, such that (1, 0) is the unit. The record holds:

- the number of formulas with a multiplicative norm over R, C and H, and their names over H;
- for each of the four that double H to an algebra with a multiplicative norm, a map (a, b) -> (s a, t b), s and t the
  identity or the conjugation, that carries it to the product of cd_core.py by equality of words;
- the composed basis maps, of the form e_k -> +-e_k, for every sequence of the four formulas at dimension 16 and for
  every constant sequence at dimensions 32 and 64;
- the two-term zero products at dimension 8 of the four remaining formulas of Bales (arXiv 1707.07318, p. 8).

Signs come from gororoba_quantum/cd_core.py.

Usage:
    "$PYTHON" scripts/cd_doubling_formulas.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations, product
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / "scripts", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(folder))
from cd_null_operand_kernels import require, sign_table  # noqa: E402

from parallel import ordered_map  # noqa: E402

SCHEMA = "cd-doubling-formulas-v1"
# A word (order, u, v): the product of x and y (order 0) or of y and x (1), conjugating x if u and y if v.
Word = tuple[int, int, int]
Formula = tuple[Word, Word, Word, Word]
STANDARD: Formula = ((0, 0, 0), (1, 0, 1), (1, 0, 0), (0, 0, 1))
# Names and formulas of Bales, p. 8; the words are in (a, c), (b, d), (a, d), (b, c).
DOUBLINGS: dict[str, Formula] = {
    "ac - d*b, da + bc*": STANDARD,
    "ac - db*, a*d + cb": ((0, 0, 0), (1, 1, 0), (0, 1, 0), (1, 0, 0)),
    "ca - bd*, ad + c*b": ((1, 0, 0), (0, 0, 1), (0, 0, 0), (1, 0, 1)),
    "ca - b*d, da* + bc": ((1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 0)),
}
PSEUDO: dict[str, Formula] = {
    "ca - db*, a*d + cb": ((1, 0, 0), (1, 1, 0), (0, 1, 0), (1, 0, 0)),
    "ac - b*d, da* + bc": ((0, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 0)),
    "ca - d*b, da + bc*": ((1, 0, 0), (1, 0, 1), (1, 0, 0), (0, 0, 1)),
    "ac - bd*, ad + c*b": ((0, 0, 0), (0, 0, 1), (0, 0, 0), (1, 0, 1)),
}


def tensor(signs: list[list[int]]) -> np.ndarray:
    size = len(signs)
    out = np.zeros((size, size, size), dtype=np.int64)
    for i, j in product(range(size), repeat=2):
        out[i, j, i ^ j] = signs[i][j]
    return out


def conjugation(size: int) -> np.ndarray:
    return np.array([1] + [-1] * (size - 1), dtype=np.int64)


def bilinear(t: np.ndarray, word: Word) -> np.ndarray:
    order, u, v = word
    out = t.transpose(1, 0, 2) if order else t
    bar = conjugation(len(t))
    if u:
        out = out * bar[:, None, None]
    if v:
        out = out * bar[None, :, None]
    return out


def doubled(t: np.ndarray, formula: Formula) -> np.ndarray:
    h = len(t)
    out = np.zeros((2 * h, 2 * h, 2 * h), dtype=np.int64)
    out[:h, :h, :h] = bilinear(t, formula[0])
    out[h:, h:, :h] = -bilinear(t, formula[1])
    out[:h, h:, h:] = bilinear(t, formula[2])
    out[h:, :h, h:] = bilinear(t, formula[3])
    return out


def multiplicative(t: np.ndarray) -> bool:
    """N(x y) = N(x) N(y) as a polynomial identity, by the symmetrized products of the structure constants."""
    size = len(t)
    gram = np.einsum("ijk,lmk->ijlm", t, t)
    total = gram + gram.transpose(2, 1, 0, 3) + gram.transpose(0, 3, 2, 1) + gram.transpose(2, 3, 0, 1)
    one = np.eye(size, dtype=np.int64)
    return bool((total == 4 * np.einsum("il,jm->ijlm", one, one)).all())


def formulas() -> list[Formula]:
    bit = (0, 1)
    return [((o, 0, 0), (p, x, y), (q, u, 0), (r, 0, v)) for o, p, x, y, q, u, r, v in product(bit, repeat=8)]


def carrying_map(formula: Formula) -> dict[str, Any]:
    """s, t with phi(a, b) = (s a, t b) and phi(x y) = phi(x) phi(y), the right side in the standard product."""
    f1, f2, g1, g2 = STANDARD
    for s, t in product((0, 1), repeat=2):
        # The conjugate of a word reverses its order and conjugates both factors.
        found = [(w[0] ^ e, w[1] ^ e, w[2] ^ e) for w, e in zip(formula, (s, s, t, t), strict=True)]
        wanted = [
            (w[0], w[1] ^ x, w[2] ^ y)
            for w, (x, y) in zip((f1, f2, g1, g2), ((s, s), (t, t), (s, t), (t, s)), strict=True)
        ]
        if found == wanted:
            return {"conjugate_a": bool(s), "conjugate_b": bool(t)}
    raise AssertionError(f"no map for {formula}")


def built(names: tuple[str, ...]) -> tuple[np.ndarray, np.ndarray]:
    """The product of iterated doublings and the diagonal of the map to the standard one."""
    t, signs = tensor(sign_table(0)), np.array([1], dtype=np.int64)
    for name in names:
        move = carrying_map(DOUBLINGS[name])
        bar = conjugation(len(t))
        t = doubled(t, DOUBLINGS[name])
        signs = np.concatenate([signs * (bar if move[key] else 1) for key in ("conjugate_a", "conjugate_b")])
    return t, signs


def carried(names: tuple[str, ...]) -> bool:
    t, s = built(names)
    return bool((t * s[None, None, :] == tensor(sign_table(len(names))) * s[:, None, None] * s[None, :, None]).all())


def zero_products(formula: Formula) -> int:
    """Pairs (e_i + s e_j)(e_k + t e_l) = 0, i < j, k < l, at the third doubling."""
    t = tensor(sign_table(0))
    for _ in range(3):
        t = doubled(t, formula)
    pairs = list(combinations(range(1, 8), 2))
    return sum(
        not (t[i, k] + v * t[i, m] + u * t[j, k] + u * v * t[j, m]).any()
        for (i, j), (k, m), u, v in product(pairs, pairs, (1, -1), (1, -1))
    )


def doubles_well(item: tuple[int, Formula]) -> bool:
    """Whether the formula doubles the algebra of dimension 2^n to one with a multiplicative norm."""
    n, formula = item
    return multiplicative(doubled(tensor(sign_table(n)), formula))


def record() -> dict[str, Any]:
    found = ordered_map(doubles_well, [(n, f) for n in range(3) for f in formulas()], min_items=2)
    size = len(formulas())
    levels = {
        name: [f for f, good in zip(formulas(), found[n * size : (n + 1) * size], strict=True) if good]
        for n, name in enumerate("RCH")
    }
    names = {formula: name for name, formula in DOUBLINGS.items()}
    sequences = list(product(DOUBLINGS, repeat=4))
    every = {**DOUBLINGS, **PSEUDO}
    return {
        "schema": SCHEMA,
        "formulas": len(formulas()),
        "multiplicative_norm": {name: len(found) for name, found in levels.items()},
        "over_H": sorted(names.get(f, "unnamed") for f in levels["H"]),
        "maps": {name: carrying_map(f) for name, f in DOUBLINGS.items()},
        "sequences_at_16": {"checked": len(sequences), "carried": sum(ordered_map(carried, sequences, min_items=2))},
        "constant_sequences": {
            str(2**n): sum(ordered_map(carried, [(name,) * n for name in DOUBLINGS], min_items=2)) for n in (5, 6)
        },
        "zero_products_at_8": dict(
            zip(every, ordered_map(zero_products, list(every.values()), min_items=2), strict=True)
        ),
    }


def verify(data: dict[str, Any]) -> None:
    require(data["schema"] == SCHEMA and data["formulas"] == 256, "schema and number of formulas")
    require(data["multiplicative_norm"] == {"R": 256, "C": 32, "H": 4}, "formulas with a multiplicative norm")
    require(data["over_H"] == sorted(DOUBLINGS), "the four formulas over H")
    conjugated = {name: (row["conjugate_a"], row["conjugate_b"]) for name, row in data["maps"].items()}
    require(
        conjugated == dict(zip(DOUBLINGS, ((False, False), (False, True), (True, True), (True, False)), strict=True)),
        "the maps",
    )
    require(data["sequences_at_16"] == {"checked": 256, "carried": 256}, "every sequence at dimension 16")
    require(data["constant_sequences"] == {"32": 4, "64": 4}, "constant sequences at dimensions 32 and 64")
    expected = {**dict.fromkeys(DOUBLINGS, 0), **dict.fromkeys(PSEUDO, 48)}
    require(data["zero_products_at_8"] == expected, "zero products at dimension 8")


def self_test() -> None:
    for n in range(4):
        require((doubled(tensor(sign_table(n)), STANDARD) == tensor(sign_table(n + 1))).all(), "the standard product")
    require(multiplicative(tensor(sign_table(3))), "octonions")
    require(not multiplicative(tensor(sign_table(4))), "sedenions")
    require(carrying_map(STANDARD) == {"conjugate_a": False, "conjugate_b": False}, "the identity")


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
