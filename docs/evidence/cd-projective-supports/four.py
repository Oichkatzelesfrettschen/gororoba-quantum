"""Four nonzero coordinates, grouped by binary translation rank and signed blocks."""

from itertools import combinations, product
from math import comb

import numpy as np
from replay import rank

from cd_core import cd_sign
from parallel import ordered_map

PRIMES = (3, 5, 7, 11, 13)


def groups(n, dependent):
    s = np.array([[cd_sign(n, i, j) for j in range(n)] for i in range(n)], dtype=np.int8)
    supports = np.array(list(combinations(range(n), 4)), dtype=np.uint8).reshape(-1, 4)
    supports = supports[(np.bitwise_xor.reduce(supports, axis=1) == 0) == dependent]
    if not len(supports):
        raise ValueError(f"dimension {n} has no support of this kind")
    steps = [1, 2, 3 if dependent else 4]
    size = 4 if dependent else 8
    blocks = []
    for start in range(0, len(supports), 4096):
        a = supports[start : start + 4096]
        d = a[:, 1:] ^ a[:, :1]
        offsets = np.zeros((len(a), size), dtype=np.uint8)
        for k in range(1, size):
            offsets[:, k] = offsets[:, k & (k - 1)] ^ d[:, (k & -k).bit_length() - 1]
        # Pick each coset minimum by excluding any smaller translate.
        base = np.arange(n, dtype=np.uint8)
        keep = np.ones((len(a), n), dtype=bool)
        for v in offsets.T[1:]:
            keep &= (base ^ v[:, None]) > base
        j = base[np.nonzero(keep)[1]].reshape(len(a), -1, 1) ^ offsets[:, None, :]
        bits = np.stack(
            [s[a[:, h + 1, None, None], j] != s[a[:, 0, None, None], j ^ d[:, h, None, None]] for h in range(3)],
            axis=2,
        )
        # Diagonal sign conjugation makes a rooted spanning tree positive.
        gauge = np.zeros_like(j, dtype=bool)
        for k in range(1, size):
            parent = k & (k - 1)
            gauge[:, :, k] = gauge[:, :, parent] ^ bits[:, :, (k & -k).bit_length() - 1, parent]
        code = np.zeros(j.shape[:2], dtype=np.uint32)
        for h, step in enumerate(steps):
            edge = bits[:, :, h] ^ gauge ^ gauge[:, :, np.arange(size) ^ step]
            for k in range(size):
                code = 2 * code + edge[:, :, k]
        blocks.append(code)
    keys, idx = np.unique(np.concatenate(blocks), return_inverse=True)
    rows = idx.reshape(len(supports), -1)
    rows.sort(axis=1)
    patterns, first, weights = np.unique(rows, axis=0, return_index=True, return_counts=True)
    signs = 1 - 2 * ((keys[:, None].astype(np.int64) >> np.arange(3 * size - 1, -1, -1)) & 1)
    return steps, size, signs.reshape(-1, 3, size), patterns, weights, supports[first]


def nullities(steps, size, signs, coeff, p):
    # Batched row reduction. Swap a nonzero pivot into the current rank row.
    a = np.tile(np.eye(size, dtype=np.int16), (len(coeff), len(signs), 1, 1))
    j = np.arange(size)
    for h, step in enumerate(steps):
        a[:, :, j, j ^ step] = coeff[:, h, None, None] * signs[None, :, h, :]
    a = a.reshape(-1, size, size) % p
    r = np.zeros(len(a), dtype=np.int32)
    inverse = np.array([0] + [pow(i, -1, p) for i in range(1, p)], dtype=np.int16)
    for col in j:
        pivot = ((a[:, :, col] != 0) & (j >= r[:, None])).argmax(axis=1)
        ids = np.flatnonzero((pivot >= r) & (a[np.arange(len(a)), pivot, col] != 0))
        k = pivot[ids]
        v = a[ids, k]
        a[ids, k] = a[ids, r[ids]]
        a[ids, r[ids]] = v
        v = v * inverse[v[:, col], None] % p
        a[ids] = (a[ids] - a[ids, :, col, None] * v[:, None, :]) % p
        a[ids, r[ids]] = v
        r[ids] += 1
    return (size - r).reshape(len(coeff), -1).astype(np.uint8)


def run(n, dependent, primes=PRIMES):
    """Header and histogram lines for one dimension and translation rank."""
    steps, size, signs, patterns, weights, samples = groups(n, dependent)
    expected = comb(n, 3) // 4
    if weights.sum() != (expected if dependent else comb(n, 4) - expected):
        raise ValueError("support count")
    lines = [f"{n} {size} {len(signs)} {len(patterns)} {int(weights.sum())}"]
    for p in primes:
        # Compare original, unnormalized full matrices for both translation ranks.
        for index in (0, len(samples) // 2, len(samples) - 1):
            support = samples[index]
            tail = (1, 1, 2) if p == 3 else (1, 2, 3)
            matrix = [[0] * n for _ in range(n)]
            for i, t in zip(support, (1, *tail), strict=True):
                for j in range(n):
                    matrix[j ^ int(i)][j] = t * cd_sign(n, int(i), j) % p
            local = nullities(steps, size, signs, np.array([tail]), p)[0]
            if n - rank(matrix, p) != int(local[patterns[index]].sum()):
                raise ValueError((support, tail, p))
        half = range(1, (p + 1) // 2)
        coeff = np.array(list(product(half, half, range(1, p) if dependent else half)))
        counts = np.zeros(n + 1, dtype=np.int64)
        for start in range(0, len(coeff), 16):
            ranks = nullities(steps, size, signs, coeff[start : start + 16], p)
            for row in ranks:
                d = row[patterns].sum(axis=1, dtype=np.int32)
                counts += np.bincount(d, weights=weights, minlength=n + 1).astype(np.int64)
        counts *= size
        if counts.sum() != weights.sum() * (p - 1) ** 3:
            raise ValueError("point count")
        lines.append(f"{n} {size} {p} {[(int(k), int(counts[k])) for k in np.flatnonzero(counts)]}")
    return lines


def case(item):
    return run(*item)


if __name__ == "__main__":
    cases = [(dimension, plane) for dimension in (16, 32, 64) for plane in (True, False)]
    for lines in ordered_map(case, cases, min_items=1):
        print(*lines, sep="\n")
