"""Compute limiting sphere Gram moments by exact signed first-exit equations."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path

import wick_transfer as wick


@cache
def graph(size: int) -> tuple[tuple[int, tuple[tuple[int, int], ...]], ...]:
    """Group rows by the kernel they leave. Children precede parents."""
    high = tuple(sum(1 << h for h in range(size) if (a & h).bit_count() % 2) for a in range(size))
    kernels = [(1 << size) - 1]
    seen = set(kernels)
    edges = []
    for kernel in kernels:
        groups: dict[int, int] = {}
        for h, mask in enumerate(high):
            child = kernel & ~mask
            groups[child] = groups.get(child, 0) | (1 << h)
            if child not in seen:
                kernels.append(child)
                seen.add(child)
        edges.append((kernel, tuple(groups.items())))
    return tuple(reversed(edges))


def representative(word: tuple[int, ...]) -> tuple[int, ...]:
    """Even cyclic shifts and transposition preserve the alternating trace."""
    copies = []
    for seq in (word, word[::-1]):
        for i in range(0, len(seq), 2):
            labels: dict[int, int] = {}
            copies.append(tuple(labels.setdefault(x, len(labels)) for x in seq[i:] + seq[:i]))
    return min(copies)


def sign_mask(kernel: int, a: int, b: int, high: list[int]) -> int:
    """Rows negating the product after one Cayley-Dickson doubling."""
    p, q = high[a], high[b]
    if not kernel & ((1 << a) | (1 << b) | (1 << (a ^ b))):
        return p | q
    return p & q if kernel & (1 << b) else p & ~q


def limit(word: tuple[int, ...]) -> Fraction:
    order = len(word) // 2
    wick.require(
        1 <= order <= 5 and len(word) == 2 * order and all(word.count(i) == 2 for i in range(order)), "invalid pairing"
    )
    size = 2 << order
    coordinate = 1 << order
    factors = []
    for i in reversed(range(len(word))):
        a = 1 << word[i]
        factors.append((a, coordinate if i % 2 else coordinate ^ a))
        coordinate ^= a
    wick.require(coordinate == 1 << order, "trace did not close")
    high = [sum(1 << h for h in range(size) if (a & h).bit_count() % 2) for a in range(size)]
    values: dict[int, Fraction] = {}
    for kernel, groups in graph(size):
        flips = 0
        for a, b in factors:
            flips ^= sign_mask(kernel, a, b, high)
        if kernel == 1:
            wick.require(flips.bit_count() in (0, size // 2), "unexpected terminal character")
            values[kernel] = Fraction(int(flips == 0))
            continue
        total = Fraction(0)
        denominator = size
        for child, rows in groups:
            weight = rows.bit_count() - 2 * (rows & flips).bit_count()
            if child == kernel:
                denominator -= weight
            elif weight:
                total += weight * values[child]
        wick.require(denominator > 0, "noncontractive transient kernel")
        values[kernel] = total / denominator
    return values[(1 << size) - 1]


def matchings(order: int) -> list[tuple[int, ...]]:
    """Removing both zeros gives a unique smaller matching after relabeling."""
    words: list[tuple[int, ...]] = [()]
    for _ in range(order):
        expanded = []
        for word in words:
            tail = tuple(label + 1 for label in word)
            for i in range(len(tail) + 1):
                expanded.append((0, *tail[:i], 0, *tail[i:]))
        words = expanded
    return words


def moment(order: int) -> Fraction:
    counts = {1: 1, 2: 3, 3: 15, 4: 105, 5: 945}
    wick.require(order in counts, "unsupported moment")
    words = matchings(order)
    wick.require(len(words) == counts[order], "pairing count")
    wick.require(len(set(words)) == counts[order], "expected distinct pairings")
    weights = Counter(representative(word) for word in words)
    values = wick.parallel.ordered_map(limit, list(weights))
    return sum((n * value for n, value in zip(weights.values(), values, strict=True)), Fraction(0))


def hankel_cap(fourth: Fraction) -> Fraction:
    """Schur complement of the top two rows for (4 - x) times the law."""
    cross = 20 - fourth
    return 4 * fourth - (27 - 12 * cross + 3 * cross**2) / 5


def build_result() -> dict[str, str]:
    wick.require([moment(i) for i in (1, 2, 3)] == [1, 2, 5], "lower moments")
    fourth = moment(4)
    wick.require(fourth == Fraction(2216, 155), "fourth moment control")
    fifth = moment(5)
    cap = hankel_cap(fourth)
    wick.require(cap == Fraction(5520797, 120125), "Hankel cap")
    wick.require(fifth < cap, "fifth moment reaches the cap")
    return {"fourth": str(fourth), "fifth": str(fifth), "cap": str(cap), "difference": str(fifth - cap)}


def check_signs() -> None:
    high = [0, 10, 12, 6]
    mutant_errors = 0
    for a in range(8):
        for b in range(8):
            kernel = sum(1 << k for k, value in enumerate((0, a, b, a ^ b)) if value == 0)
            flips = sign_mask(kernel, 1, 2, high)
            for h in range(4):
                sign = wick.cd_sign(16, a + 8 * (h & 1), b + 8 * (h >> 1))
                changes = sign != wick.cd_sign(8, a, b)
                wick.require(bool(flips & (1 << h)) == changes, "doubling sign")
                mutant_errors += changes and h == 2
    wick.require(mutant_errors > 0, "missing swap sign escaped")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        check_signs()
        wick.require(moment(4) == Fraction(2216, 155), "fourth moment")
        wick.require(hankel_cap(Fraction(14)) != Fraction(5520797, 120125), "cap mutant")
        return
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        wick.require(args.check.read_bytes() == data, "fifth moment record mismatch")
    else:
        args.out.write_bytes(data)


if __name__ == "__main__":
    main()
