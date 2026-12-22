"""Every 2^k x 2^k sign block of the Cayley-Dickson twist on parallel flats, k >= 2, has an even number of minus signs.

The exact checks behind README.md; the statement for every n rests on the proof there.
  closed_form: the bit formula of twist() equals cd_core.cd_sign on all pairs of A_1 to A_8.
  parity: the sum of the twist over o + H and c + H, for every rank-2 subgroup H and every pair of cosets, A_2 to A_7.
  classes: the classes of 4 x 4 sign matrices under row and column permutation and negation, split by the product of
    the 16 entries, beside the classes that four-term flat operands reach at A_5.
  control: the same sum over o + H and c + K for two subgroups H != K of A_4, where the law fails.

Usage: python3 docs/evidence/cd-block-sign-parity/sign_parity.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402

RECORD = Path(__file__).with_name("result.json")
Class = tuple[tuple[int, ...], ...]


def twist(bits: int, a: int, b: int) -> int:
    """The exponent of cd_sign(2**bits, a, b): one term for each doubling, read from the bits below it."""
    total = 0
    for i in range(bits):
        low = (1 << i) - 1
        x, y, p, q = a >> i & 1, b >> i & 1, a & low, b & low
        total ^= (y & (p != 0 and q != 0 and p != q)) ^ (x & (q != 0)) ^ (x & y)
    return total


def table(bits: int) -> np.ndarray:
    size = 1 << bits
    return np.array([[twist(bits, a, b) for b in range(size)] for a in range(size)], dtype=np.int64)


def planes(size: int) -> Iterator[tuple[int, int, int, int]]:
    for p in range(1, size):
        for q in range(p + 1, size):
            if p ^ q > q:
                yield 0, p, q, p ^ q


def odd_flats(signs: np.ndarray, rows: tuple[int, ...], columns: tuple[int, ...]) -> int:
    """The pairs (o, c) whose sum of twists over (o + rows) x (c + columns) is odd."""
    index = np.arange(len(signs))
    by_row = sum(signs[index ^ h] for h in rows)
    return int((sum(by_row[:, index ^ h] for h in columns) % 2).sum())


def canonical(block: np.ndarray) -> Class:
    best: Class | None = None
    for order in itertools.permutations(range(4)):
        for r in range(4):
            m = block[:, order] * block[r, order]
            key = tuple(sorted(tuple(int(v) for v in row) for row in m * m[:, :1]))
            best = key if best is None or key < best else best
    if best is None:
        raise ValueError("no class")
    return best


def reached(bits: int) -> set[Class]:
    signs = 1 - 2 * table(bits)
    size = len(signs)
    found: dict[bytes, Class] = {}
    for h in planes(size):
        starts = [x for x in range(size) if x == min(x ^ k for k in h)]
        for o, c, flips in itertools.product(starts, starts, itertools.product((1, -1), repeat=3)):
            weight = (1, *flips)
            block = np.array([[weight[i ^ j] * signs[o ^ h[i ^ j], c ^ h[j]] for j in range(4)] for i in range(4)])
            found.setdefault(block.tobytes(), ())
            if not found[block.tobytes()]:
                found[block.tobytes()] = canonical(block)
    return set(found.values())


def record() -> dict[str, Any]:
    closed = all(
        1 - 2 * twist(n, a, b) == cd_core.cd_sign(1 << n, a, b)
        for n in range(1, 9)
        for a in range(1 << n)
        for b in range(1 << n)
    )
    parity = {}
    for n in range(2, 8):
        signs = table(n)
        subgroups = list(planes(1 << n))
        parity[f"A_{n}"] = {"subgroups": len(subgroups), "odd": sum(odd_flats(signs, h, h) for h in subgroups)}
    every = {canonical(np.array(v).reshape(4, 4)) for v in itertools.product((1, -1), repeat=16) if v[0] == 1}
    at_a5 = reached(5)
    rows = [
        {
            "gram_trace_powers": [
                int(np.trace(np.linalg.matrix_power(np.array(c) @ np.array(c).T, k))) for k in (2, 3, 4)
            ],
            "rank": int(np.linalg.matrix_rank(np.array(c))),
            "product": int(np.prod(np.array(c))),
            "reached_at_A_5": c in at_a5,
        }
        for c in sorted(every)
    ]
    small = table(4)
    pairs = [(h, k) for h in planes(16) for k in planes(16) if h != k]
    return {
        "schema": "cd-block-sign-parity-v1",
        "closed_form_equals_cd_sign_through_A_8": closed,
        "parallel_flats": parity,
        "classes": rows,
        "reached_exactly_when_product_is_one": all((r["product"] == 1) == r["reached_at_A_5"] for r in rows),
        "control_two_subgroups_of_A_4": {
            "pairs": len(pairs),
            "with_an_odd_block": sum(odd_flats(small, h, k) > 0 for h, k in pairs),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    elif text != RECORD.read_text(encoding="utf-8"):
        raise SystemExit("sign_parity: the record differs from the recomputation")


if __name__ == "__main__":
    main()
