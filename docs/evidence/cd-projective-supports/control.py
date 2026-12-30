"""Full matrices for every 16D F3 point."""

from ast import literal_eval
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from replay import rank

from cd_core import cd_sign


def direct(n: int, support: tuple[int, ...], tail: tuple[int, ...], p: int) -> int:
    a = [[0] * n for _ in range(n)]
    for i, t in zip(support, (1, *tail), strict=True):
        for j in range(n):
            a[i ^ j][j] = t * cd_sign(n, i, j) % p
    return n - rank(a, p)


def check() -> None:
    rows = {}
    for line in Path(__file__).with_name("four.txt").read_text().splitlines():
        if "[" in line:
            dimension, block, prime, data = line.split(maxsplit=3)
            rows[int(dimension), int(block), int(prime)] = dict(literal_eval(data))
    counts: dict[int, Counter[int]] = {4: Counter(), 8: Counter()}
    for s in combinations(range(16), 4):
        size = 4 if s[0] ^ s[1] ^ s[2] ^ s[3] == 0 else 8
        for t in product((1, 2), repeat=3):
            counts[size][direct(16, s, t, 3)] += 1
    for size, histogram in counts.items():
        if histogram != rows[16, size, 3]:
            raise ValueError(counts)
    print("All 14560 full matrices agree")


if __name__ == "__main__":
    check()
