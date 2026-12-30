"""Exact projective counts by support size. Run with gororoba_quantum on PYTHONPATH."""

from collections import Counter
from itertools import combinations, product

from cd_core import cd_sign
from parallel import ordered_map

PRIMES = (3, 5, 7, 11, 13)


def rank(rows: list[list[int]], p: int) -> int:
    """Row reduction over a prime field, consuming fresh rows."""
    pivots: dict[int, list[int]] = {}
    for row in rows:
        for j, x in enumerate(row):
            if not x:
                continue
            if j not in pivots:
                inv = pow(x, -1, p)
                pivots[j] = [v * inv % p for v in row]
                break
            for k in range(j, len(row)):
                row[k] = (row[k] - x * pivots[j][k]) % p
    return len(pivots)


def matrix(signs: tuple[int, ...], coeff: tuple[int, ...]) -> list[list[int]]:
    size = 1 << len(coeff)
    rows = [[0] * size for _ in range(size)]
    for j in range(size):
        rows[j][j] = 1
        for h, t in enumerate(coeff):
            rows[j][j ^ (1 << h)] = t * signs[h * size + j]
    return rows


def run(n: int, width: int, primes: tuple[int, ...] = PRIMES) -> list[str]:
    """Histogram lines for one dimension and support size, one line per prime."""
    if width not in (2, 3):
        raise ValueError(f"width {width} is neither 2 nor 3")
    if n <= width:
        raise ValueError(f"dimension {n} is too small for supports of {width} coordinates")
    table = [[cd_sign(n, i, j) for j in range(n)] for i in range(n)]
    size = 1 << (width - 1)
    groups: Counter[tuple[tuple[int, ...], ...]] = Counter()
    samples: dict[tuple[tuple[int, ...], ...], tuple[int, ...]] = {}
    for support in combinations(range(n), width):
        i = support[0]
        offsets = [0]
        for a in support[1:]:
            offsets += [v ^ a ^ i for v in offsets]
        blocks = []
        for base in range(n):
            if any(base ^ v < base for v in offsets[1:]):
                continue
            blocks.append(tuple(table[a][base ^ v] * table[i][base ^ v ^ a ^ i] for a in support[1:] for v in offsets))
        key = tuple(sorted(blocks))
        groups[key] += 1
        samples.setdefault(key, support)
    unique = {b for key in groups for b in key}
    lines = []
    for p in primes:
        counts: Counter[int] = Counter()
        for coeff in product(range(1, p), repeat=width - 1):
            cache = {b: size - rank(matrix(b, coeff), p) for b in unique}
            for key, weight in groups.items():
                d = sum(cache[b] for b in key)
                counts[d] += weight
                if coeff == (1,) * (width - 1) or (p == 5 and coeff in ((2,) * (width - 1), (2, 3))):
                    rows = [[0] * n for _ in range(n)]
                    for a, t in zip(samples[key], (1, *coeff), strict=True):
                        for j in range(n):
                            rows[j][j ^ a] = t * table[a][j]
                    if n - rank(rows, p) != d:
                        raise ValueError((samples[key], coeff, p))
        lines.append(f"{n} {width} {p} {len(groups)} {sorted(counts.items())}")
    return lines


def case(item: tuple[int, int]) -> list[str]:
    return run(*item)


if __name__ == "__main__":
    cases = [(dimension, terms) for dimension in (16, 32, 64) for terms in (2, 3)]
    for lines in ordered_map(case, cases, min_items=1):
        print(*lines, sep="\n")
