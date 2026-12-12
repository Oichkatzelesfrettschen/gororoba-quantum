"""Real zero tensors at dimensions 16, 32 and 64. Integer products, modular minors, deterministic inputs."""

import argparse
import json
import sys
from collections.abc import Iterator
from itertools import combinations
from pathlib import Path

from flint import nmod_mat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import parallel  # noqa: E402
from cd_core import cd_multiply_exact, cd_sign  # noqa: E402

Vector = dict[int, int]
Table = list[list[int]]
PRIME = 32009


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def signs(d: int) -> Table:
    return [[cd_sign(d, i, j) for j in range(d)] for i in range(d)]


def check_pair(s: Table, x: Vector, y: Vector) -> None:
    d = len(s)
    product = [0] * d
    for v in (x, y):
        require(bool(v) and all(0 < i < d and i != d // 2 and c for i, c in v.items()), "outside pure halves")
    for i, a in x.items():
        for j, b in y.items():
            product[i ^ j] += a * b * s[i][j]
    require(not any(product), "nonzero product")


def axis(s: Table, t: int, i: int, j: int) -> tuple[Vector, Vector] | None:
    k, other = i ^ t, j ^ t
    sign = -s[i][k] * s[j][other]
    if s[j][k] + sign * s[i][other]:
        return None
    return {i: 1, j: 1}, {k: 1, other: sign}


def tree(s: Table, t: int, vertices: list[int]) -> Iterator[tuple[Vector, Vector]]:
    # Every retained edge joins different connected components.
    label = {i: i for i in vertices}
    for i, j in combinations(vertices, 2):
        if label[i] == label[j]:
            continue
        pair = axis(s, t, i, j)
        if pair:
            yield pair
            old = label[j]
            for v in vertices:
                if label[v] == old:
                    label[v] = label[i]


def diagonal(s: Table, bridge: bool) -> Iterator[tuple[Vector, Vector]]:
    h = len(s) // 2
    for j in range(2, h):
        t = 1 ^ j
        for b in range(h + 1, 2 * h):
            c = b ^ t
            if c == h:
                continue
            edges = [axis(s, t, u, v) for u, v in ((1, b), (1, c), (1 + h, b - h), (1 + h, c - h))]
            if any(pair is None for pair in edges):
                continue
            for pair in edges:
                if pair is None:
                    raise ValueError("missing rotation")
                x, y = pair
                check_pair(s, x, y)
                require(x.keys().isdisjoint(y), "overlapping axes")
                yield x | y, x | {i: -a for i, a in y.items()}
            break
        else:
            raise ValueError("missing octonion copy")
    if bridge and h >= 16:
        lower = signs(h)
        x, y = next(tree(lower, 1, [i for i in range(2, h) if i not in (h // 2, h // 2 + 1)]))
        check_pair(lower, x, y)
        yield x | {i + h: a for i, a in y.items()}, x | {i + h: -a for i, a in y.items()}


def block(s: Table, t: int, bridge: bool = True) -> int:
    d = len(s)
    h = d // 2
    vertices = [i for i in range(d) if i not in (0, h) and i ^ t not in (0, h)]
    pairs = diagonal(s, bridge) if t in (0, h) else tree(s, t, vertices)
    rows = []
    for x, y in pairs:
        if t == h:
            y = {j ^ h: a if j < h else -a for j, a in y.items()}
        check_pair(s, x, y)
        row = [x.get(i, 0) * y.get(i ^ t, 0) for i in vertices]
        require(sum(a * s[i][i ^ t] for i, a in zip(vertices, row, strict=True)) == 0, "projection")
        if d == 16 and t in (0, h):
            require(sum(row[: h - 1]) == sum(row[h - 1 :]) == 0, "separate half sums")
        rows.append(row)
    return int(nmod_mat(rows, PRIME).rank()) if rows else 0


def ranks(d: int) -> list[int]:
    s = signs(d)
    return [block(s, t) for t in range(d)]


def validate(result: dict[str, list[int]]) -> None:
    require(set(result) == {"16", "32", "64"}, "dimensions")
    for name, values in result.items():
        d = int(name)
        exceptional = d - 3 - int(d == 16)
        require(values == [exceptional if t in (0, d // 2) else d - 5 for t in range(d)], "block rank")


def self_test() -> None:
    s = signs(32)
    x, y = next(diagonal(s, False))
    check_pair(s, x, y)
    bad = y.copy()
    bad[next(iter(y))] *= -1
    try:
        check_pair(s, x, bad)
    except ValueError as error:
        require(str(error) == "nonzero product", "wrong rejection")
    else:
        raise ValueError("accepted sign flip")
    for t in (0, 16):
        require(block(s, t, False) + 1 == block(s, t) == 29, "bridge")
    require(block(signs(8), 1) == 0, "division algebra")
    small = signs(16)
    require(block(small, 0) == block(small, 8) == 12, "sedenion split")
    x, y = next(tree(small, 1, [i for i in range(2, 16) if i not in (8, 9)]))
    left, right = ([v.get(i, 0) for i in range(16)] for v in (x, y))
    require(not any(cd_multiply_exact(16, left, right)), "exact product")
    try:
        check_pair(small, x | {8: 1}, y)
    except ValueError as error:
        require(str(error) == "outside pure halves", "wrong support rejection")
    else:
        raise ValueError("accepted doubling axis")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", type=Path)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("zero tensor controls pass")
        return
    dims = [16, 32, 64]
    result = {str(d): v for d, v in zip(dims, parallel.ordered_map(ranks, dims, min_items=2), strict=True)}
    validate(result)
    raw = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        require(args.check.read_bytes() == raw, "record differs")
    else:
        with args.out.open("xb") as stream:
            stream.write(raw)
    print({name: sum(values) for name, values in result.items()})


if __name__ == "__main__":
    main()
