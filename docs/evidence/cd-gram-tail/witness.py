"""Sum the unnormalized quartic of recursive integer operands by binary transfer."""

import argparse
import json
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np
from walsh import require

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cd-gram-majorization"))
import edge  # noqa: E402

State = tuple[int, int]


def step(state: State, row: tuple[int, ...]) -> tuple[State, int]:
    parity, seen = state
    a, b, c, u = row
    d = a ^ b ^ c
    v = u ^ a ^ b
    flip = 0
    for left, right, i, j in ((a, u, 0, 2), (b, v, 1, 2), (c, v, 1, 3), (d, u, 0, 3)):
        if not seen & (1 << i):
            flip ^= left & right
        elif not seen & (1 << j):
            flip ^= left & (1 - right)
        else:
            flip ^= left | right
    labels = a + 2 * b + 4 * c + 8 * d
    flip ^= (parity & labels).bit_count() % 2
    vertices = u + 2 * v + 4 * (u ^ a) + 8 * (u ^ d)
    return (parity ^ labels, seen | vertices), 1 - 2 * flip


def advance(weights: dict[State, int]) -> dict[State, int]:
    result: dict[State, int] = defaultdict(int)
    for state, weight in weights.items():
        for row in product(range(2), repeat=4):
            child, sign = step(state, row)
            result[child] += weight * sign
    return dict(result)


def direct(dim: int) -> int:
    x = np.eye(8, dtype=np.int64)[1]
    while len(x) < dim:
        h = len(x)
        i = np.eye(h, dtype=np.int64)[h // 2]
        x = np.concatenate((x, edge.base.left_matrix(edge.base.table_for(h), i) @ x))
    words = np.arange(dim) // 4
    w = np.bitwise_count(words).astype(np.int64)
    values = np.where((np.arange(dim) % 4 == 1) & (w % 2 == 0), 1 - 2 * ((w // 2) % 2), 0)
    require(np.array_equal(values, x), "operand")
    matrix = edge.base.left_matrix(edge.base.table_for(dim), x)
    return int(np.sum((matrix.T @ matrix) ** 2))


def trace_table() -> list[dict[str, int]]:
    # Low two bits of all four labels are 01. The four initial signs cancel.
    weights: dict[State, int] = {(0, 12): 1, (0, 3): 1, (0, 15): 2}
    table = []
    for level in range(3, 21):
        weights = advance(weights)
        dim = 1 << level
        raw = sum(w for (parity, _), w in weights.items() if parity == 0)
        value, rem = divmod(raw, (dim // 8) ** 2)
        require(rem == 0 and 12 * value == dim**2 + 32, "quartic")
        table.append(dict(dimension=dim, norm_squared=dim // 8, raw=raw, quartic=value))
    return table


def self_test() -> None:
    table = trace_table()
    actual = edge.base.parallel.ordered_map(direct, [8, 16, 32, 64, 128, 256, 512], min_items=1)
    require(actual == [r["raw"] for r in table[:7]], "dense trace")
    require(step((0, 15), (1, 0, 0, 0))[1] != step((3, 15), (1, 0, 0, 0))[1], "parity mutant")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    self_test()
    raw = (json.dumps(trace_table(), indent=1, sort_keys=True) + "\n").encode()
    if args.check:
        require(raw == args.check.read_bytes(), "replay")
    elif args.out:
        args.out.write_bytes(raw)
