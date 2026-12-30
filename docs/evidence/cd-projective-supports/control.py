"""Full 16D matrices from an independent sign recursion and elimination.

No module of the reduction is imported: the basis signs come from the doubling
(a, b)(c, d) = (ac - conj(d) b, da + b conj(c)) applied to basis units.
"""

from ast import literal_eval
from collections import Counter
from functools import cache
from itertools import combinations, product
from pathlib import Path

from parallel import ordered_map


@cache
def sign(n: int, i: int, j: int) -> int:
    """Sign of e_i e_j, whose index is i XOR j."""
    if n == 1:
        return 1
    h = n // 2
    if i < h and j < h:
        return sign(h, i, j)
    if i < h:
        return sign(h, j - h, i)
    if j < h:
        return sign(h, i - h, j) * (1 if j == 0 else -1)
    return sign(h, j - h, i - h) * (-1 if j == h else 1)


def nullity(n: int, support: tuple[int, ...], coeff: tuple[int, ...], p: int) -> int:
    """Kernel dimension of left multiplication over F_p, by elimination from the last column."""
    a = [[0] * n for _ in range(n)]
    for i, t in zip(support, coeff, strict=True):
        for j in range(n):
            a[i ^ j][j] = t * sign(n, i, j) % p
    free = n
    for column in reversed(range(n)):
        k = next((k for k, row in enumerate(a) if row[column]), None)
        if k is None:
            continue
        pivot = a.pop(k)
        scale = pow(pivot[column], p - 2, p)
        a = [[(x - row[column] * scale * y) % p for x, y in zip(row, pivot, strict=True)] for row in a]
        free -= 1
    return free


def size_of(support: tuple[int, ...]) -> int:
    return 4 if support[0] ^ support[1] ^ support[2] ^ support[3] == 0 else 8


def point_nullities(item: tuple[tuple[int, ...], int]) -> Counter[int]:
    """Nullity histogram of one support, first coefficient one."""
    support, p = item
    return Counter(nullity(16, support, (1, *tail), p) for tail in product(range(1, p), repeat=3))


def check() -> None:
    rows = {}
    for line in Path(__file__).with_name("four.txt").read_text().splitlines():
        if "[" in line:
            dimension, block, prime, data = line.split(maxsplit=3)
            rows[int(dimension), int(block), int(prime)] = dict(literal_eval(data))
    supports = list(combinations(range(16), 4))
    items = [(s, 3) for s in supports] + [(s, 5) for s in supports if size_of(s) == 4]
    counts: dict[tuple[int, int], Counter[int]] = {}
    for (support, p), histogram in zip(items, ordered_map(point_nullities, items), strict=True):
        counts.setdefault((size_of(support), p), Counter()).update(histogram)
    for (width, p), total in counts.items():
        if total != rows[16, width, p]:
            raise ValueError((16, width, p, sorted(total.items())))
    if nullity(16, (0, 1, 10), (1, 1, 1), 5) != 2:
        raise ValueError("rank of 1 + e_1 + e_10 over F_5")
    points = sum(total.total() for total in counts.values())
    print(f"All {points} full matrices agree")


if __name__ == "__main__":
    check()
