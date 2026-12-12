"""Sum the limiting paired traces by linear sign corrections and adjacent cancellation."""

import json
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402


def reduce_pairs(odd: tuple[int, ...]) -> tuple[int, ...]:
    word = list(range(len(odd) * 2))
    for i, j in enumerate(odd):
        word[2 * i + 1] = 2 * j
    while word:
        for i in range(len(word) - 1):
            if word[i] == word[i + 1]:
                del word[i : i + 2]
                break
        else:
            if word[0] != word[-1]:
                break
            word = word[1:-1]
    return tuple(word.index(x) for x in word)


def character_value(word: tuple[int, ...]) -> Fraction:
    if not word:
        return Fraction(1)
    labels = sorted(set(word))
    n = 2 ** (len(labels) + 1)
    vertex = 1
    edges = []
    forms = set()
    for i, label in enumerate(word):
        step = 2 << labels.index(label)
        other = vertex ^ step
        right = vertex if i % 2 == 0 else other
        forms.update([vertex, other, step])
        edges.append((step, right, step ^ right))
        vertex = other
    if vertex != 1:
        raise ArithmeticError("open walk")
    indices = {form: 1 << i for i, form in enumerate(sorted(forms))}
    moves = [(a, b, indices[b], indices[a] | indices[c]) for a, b, c in edges]
    zeros = [sum(bit for form, bit in indices.items() if (form & r).bit_count() % 2 == 0) for r in range(n)]

    @cache
    def expectation(state: int) -> Fraction:
        if state == 0:
            return Fraction(1)
        linear = 0
        for a, b, right, others in moves:
            if state & right:
                linear ^= a ^ b
            elif state & others:
                linear ^= b
        weights: dict[int, int] = {}
        for r, mask in enumerate(zeros):
            child = mask & state
            weights[child] = weights.get(child, 0) + (-1 if (linear & r).bit_count() % 2 else 1)
        denom = n - weights.pop(state)
        return sum((w * expectation(t) for t, w in weights.items() if w), Fraction()) / denom

    answer = expectation(zeros[0])
    expectation.cache_clear()
    return answer


def check() -> None:
    expected = json.loads(Path(__file__).with_name("record.json").read_text())["moments"]
    for k in range(8):
        counts = Counter(map(reduce_pairs, permutations(range(k))))
        values = parallel.ordered_map(character_value, list(counts))
        result = sum((x * y for x, y in zip(counts.values(), values, strict=True)), Fraction())
        print(k, len(counts), result, flush=True)
        if result != Fraction(expected[k]):
            raise ArithmeticError("character mismatch")


if __name__ == "__main__":
    check()
