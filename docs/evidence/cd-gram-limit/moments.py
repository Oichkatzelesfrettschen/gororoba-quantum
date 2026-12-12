"""Exact limits of Gram moments from paired walks on binary forms."""

import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402


def canonical(word: tuple[int, ...]) -> tuple[int, ...]:
    copies = []
    for seq in (word, word[::-1]):
        for i in range(0, len(seq)):
            labels: dict[int, int] = {}
            copies.append(tuple(labels.setdefault(x, len(labels)) for x in seq[i:] + seq[:i]))
    return min(copies)


@cache
def masks(size: int) -> tuple[int, ...]:
    return tuple(sum(1 << h for h in range(size) if (a & h).bit_count() % 2) for a in range(size))


def limit(word: tuple[int, ...], bits: int | None = None) -> Fraction:
    order = len(word) // 2
    if not 1 <= order <= 7 or sorted(word) != sorted(list(range(order)) * 2):
        raise ValueError("expected a pairing of order one through seven")
    size = 2 << order
    high = masks(size)
    coordinate = 1 << order
    edges = []
    active = 0
    character = 0
    for i in reversed(range(len(word))):
        a = 1 << word[i]
        b = coordinate if i % 2 else coordinate ^ a
        forms = (1 << a) | (1 << b) | (1 << (a ^ b))
        active |= forms
        p, q = high[a], high[b]
        edges.append((forms, 1 << b, p & q, p & ~q, p | q))
        character ^= p | q
        coordinate ^= a
    if bits is not None and bits < 0:
        raise ValueError("negative bit count")
    if character and bits is None:
        if character.bit_count() != size // 2:
            raise ArithmeticError("unbalanced terminal sign")
        return Fraction(0)

    @cache
    def solve(state: int, remaining: int | None) -> Fraction:
        if remaining == 0 or (not state and remaining is None):
            return Fraction(1)
        flips = 0
        for forms, right, both, left, generic in edges:
            flips ^= (both if state & right else left) if state & forms else generic
        groups: dict[int, int] = {}
        for h, nonzero in enumerate(high):
            child = state & ~nonzero
            groups[child] = groups.get(child, 0) + (1 - 2 * ((flips >> h) & 1))
        denominator = size - groups.pop(state) if remaining is None else size
        following = None if remaining is None else remaining - 1
        total = sum((weight * solve(child, following) for child, weight in groups.items() if weight), Fraction())
        return total / denominator

    result = solve(active, bits)
    solve.cache_clear()
    return result


def moment(order: int) -> Fraction:
    if not 1 <= order <= 7:
        raise ValueError("supported orders are one through seven")
    weights = Counter(
        canonical(tuple(x for pair in enumerate(perm) for x in pair)) for perm in permutations(range(order))
    )
    values = parallel.ordered_map(limit, list(weights))
    return sum((weight * value for weight, value in zip(weights.values(), values, strict=True)), Fraction())
