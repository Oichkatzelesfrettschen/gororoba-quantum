"""Sum fourth-moment Wick words by the kernels of their binary index maps."""

from __future__ import annotations

import json
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "gororoba_quantum"), str(ROOT / "scripts")]
import cd_left_gram_spectrum as gram  # noqa: E402

import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402

BITS = 32
ALL = (1 << 32) - 1
# Bit h is set when the form has high bit 1 on row h.
HIGH = tuple(sum(1 << h for h in range(32) if (form & h).bit_count() % 2) for form in range(32))


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


@cache
def subspaces() -> tuple[tuple[int, tuple[int, ...]], ...]:
    """Each outgoing row h cuts K by the hyperplane h-perp."""
    kernels = [ALL]
    index = {ALL: 0}
    graph = []
    for kernel in kernels:
        targets = []
        for high in HIGH:
            child = kernel & ~high
            if child not in index:
                index[child] = len(kernels)
                kernels.append(child)
            targets.append(index[child])
        graph.append((kernel, tuple(targets)))
    require(len(graph) == 374, "subspace count in dimension five")
    return tuple(graph)


def negative_rows(kernel: int, a: int, b: int) -> int:
    """Bit h records whether the doubling step flips the sign of e_a e_b."""
    b_zero = bool(kernel & (1 << b))
    independent = not (kernel & ((1 << a) | (1 << b) | (1 << (a ^ b))))
    p, q = HIGH[a], HIGH[b]
    # 01 swaps the low operands. 10 conjugates the low right operand.
    negative = (q & ~p) if independent else 0
    if not b_zero:
        negative |= p & ~q
    # 11 gives minus for the real low right operand, and swaps otherwise.
    if b_zero or independent:
        negative |= p & q
    return negative


def check_sign_doublings() -> dict[str, int]:
    checked = 0
    mutant_mismatches = 0
    for d in (1, 2, 4, 8, 16, 32):
        for a in range(d):
            for b in range(d):
                low_values = (0, a, b, a ^ b)
                kernel = sum(1 << k for k, value in enumerate(low_values) if value == 0)
                flips = negative_rows(kernel, 1, 2)
                # The mutant omits the swap sign for the 01 branch.
                mutant = flips & ~(HIGH[2] & ~HIGH[1])
                low_sign = cd_sign(d, a, b)
                for h in range(4):
                    expected = cd_sign(2 * d, a + d * (h & 1), b + d * (h >> 1))
                    predicted = -low_sign if flips & (1 << h) else low_sign
                    bad = -low_sign if mutant & (1 << h) else low_sign
                    require(predicted == expected, f"sign mismatch at {d}, {a}, {b}, {h}")
                    mutant_mismatches += bad != expected
                    checked += 1
    require(mutant_mismatches > 0, "the swapped-operands mutant escaped")
    return {"entries": checked, "swap_sign_mutant_mismatches": mutant_mismatches}


def word_forms(pairing: tuple[int, ...]) -> tuple[tuple[int, int], ...]:
    coordinate = 1 << 4
    factors = []
    for position in reversed(range(8)):
        left = 1 << pairing[position]
        right = coordinate ^ left if position % 2 == 0 else coordinate
        factors.append((left, right))
        coordinate ^= left
    require(coordinate == 1 << 4, "the word changes the trace index")
    return tuple(factors)


def annihilator() -> tuple[int, ...]:
    """Ascending coefficients of X^3 times the six distinct exponential factors."""
    coefficients = [1]
    for root in (0, 0, 0, 1, 2, 4, 8, 16, 32):
        new = [0] * (len(coefficients) + 1)
        for k, coefficient in enumerate(coefficients):
            new[k] -= root * coefficient
            new[k + 1] += coefficient
        coefficients = new
    return tuple(coefficients)


def gaussian_polynomial(dim: int) -> Fraction:
    return Fraction(
        8 * (277 * dim**5 - 4030 * dim**4 + 25730 * dim**3 - 70060 * dim**2 + 113088 * dim - 81280),
        155,
    )


def transfer(word_index: int) -> tuple[tuple[int, ...], tuple[tuple[int, ...], ...]]:
    word = gram.PAIRINGS[4][word_index]
    forms = word_forms(word)
    transitions = []
    diagonals: list[set[int]] = [set() for _ in range(6)]
    for state, (kernel, targets) in enumerate(subspaces()):
        flips = 0
        for a, b in forms:
            flips ^= negative_rows(kernel, a, b)
        counts: Counter[int] = Counter()
        for row, target in enumerate(targets):
            counts[target] += -1 if flips & (1 << row) else 1
        dimension = kernel.bit_count().bit_length() - 1
        diagonals[dimension].add(counts[state])
        transitions.append(tuple((target, count) for target, count in counts.items() if count))
    weights = [0] * len(transitions)
    weights[0] = 1
    totals = [1]
    coefficients = annihilator()
    residual = [coefficient * coefficients[0] for coefficient in weights]
    for n in range(1, BITS + 1):
        next_weights = [0] * len(weights)
        for weight, edges in zip(weights, transitions, strict=True):
            if weight:
                for target, count in edges:
                    next_weights[target] += weight * count
        weights = next_weights
        totals.append(sum(weights))
        if n < len(coefficients):
            for state, weight in enumerate(weights):
                residual[state] += coefficients[n] * weight
    require(not any(residual), f"annihilator leaves a nonzero vector for {word}")
    direct = sum(gram.pairing_item((4, True, 4, word_index, i)) for i in range(4))
    require(totals[2] == direct, f"direct dimension-four trace differs for {word}")
    if not gram.crossing(word):
        require(all(total == 2 ** (5 * n) for n, total in enumerate(totals)), f"noncrossing trace differs for {word}")
    return tuple(totals), tuple(tuple(sorted(values)) for values in diagonals)


def main() -> None:
    controls = check_sign_doublings()
    results = parallel.ordered_map(transfer, list(range(len(gram.PAIRINGS[4]))))
    traces = [result[0] for result in results]
    diagonals = {str(k): sorted({value for _, groups in results for value in groups[k]}) for k in range(6)}
    require(diagonals == {"0": [0, 32], "1": [0, 16], "2": [0, 8], "3": [4], "4": [2], "5": [1]}, "diagonal factors")
    old = json.loads(gram.RECORD.read_text(encoding="utf-8"))["fourth_moment_exact"]
    old_by_dim = {row["dim"]: row for row in old}
    crossing = [gram.crossing(word) for word in gram.PAIRINGS[4]]
    require(len(traces) == 105 and sum(crossing) == 91, "pairing split")
    records = []
    for n in range(BITS + 1):
        dim = 2**n
        gaussian = sum(word[n] for word in traces)
        correction = 945 if n == 0 else 0
        require(gaussian == gaussian_polynomial(dim) + correction, f"polynomial differs at dimension {dim}")
        crossed = sum(word[n] for word, flag in zip(traces, crossing, strict=True) if flag)
        denominator = dim * gram.rising(dim, 4)
        row = {
            "dim": dim,
            "gaussian_moment": gaussian,
            "moment": str(Fraction(gaussian, denominator)),
            "crossing_part": str(Fraction(crossed, denominator)),
            "noncrossing_part": str(Fraction(gaussian - crossed, denominator)),
        }
        if dim in old_by_dim:
            require(all(old_by_dim[dim][key] == value for key, value in row.items()), f"retained row differs at {dim}")
        records.append(row)
    print(
        json.dumps(
            {
                "subspaces": len(subspaces()),
                "diagonal_sums_by_kernel_dimension": diagonals,
                "annihilator_coefficients_ascending": annihilator(),
                "annihilator_zero_initial_vectors": len(traces),
                "gaussian_polynomial_correction_at_dim_1": 945,
                "limit_fourth_moment": "2216/155",
                "sign_doublings": controls,
                "direct_words_at_dim_4": len(traces),
                "fourth_moment": records,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
