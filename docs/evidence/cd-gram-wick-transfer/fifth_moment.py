"""Compute limiting sphere Gram moments by exact signed first-exit equations."""

from __future__ import annotations

import argparse
import json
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


@cache
def limit(word: tuple[int, ...]) -> Fraction:
    order = len(word) // 2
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
            p, q = high[a], high[b]
            if not kernel & ((1 << a) | (1 << b) | (1 << (a ^ b))):
                flips ^= p | q
            elif kernel & (1 << b):
                flips ^= p & q
            else:
                flips ^= p & ~q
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


def moment(order: int) -> Fraction:
    words = wick.gram.pairings(order)
    wick.require(len(words) == {4: 105, 5: 945}[order], "pairing count")
    return sum((limit(representative(word)) for word in words), Fraction(0))


def hankel_cap(fourth: Fraction) -> Fraction:
    """Schur complement of the top two rows for (4 - x) times the law."""
    cross = 20 - fourth
    return 4 * fourth - (27 - 12 * cross + 3 * cross**2) / 5


def build_result() -> dict[str, str]:
    fourth = moment(4)
    wick.require(fourth == Fraction(2216, 155), "fourth moment control")
    fifth = moment(5)
    cap = hankel_cap(fourth)
    wick.require(cap == Fraction(5520797, 120125), "Hankel cap")
    wick.require(fifth < cap, "fifth moment reaches the cap")
    return {"fourth": str(fourth), "fifth": str(fifth), "cap": str(cap), "difference": str(fifth - cap)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        wick.check_sign_doublings()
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
