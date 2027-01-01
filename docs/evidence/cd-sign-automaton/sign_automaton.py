"""The sign of e_p e_q as a finite automaton, and two statements about zero products at every level; exact arithmetic.

Usage: sign_automaton.py --check | --self-test | --walnut DIR
CD.txt is the automaton in the format of the Walnut prover; DIR holds the matrix files of its run of statements.txt.
"""

import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cd-bracketing-depth"))
from bracketing_depth import odd, require, table  # noqa: E402
from identity_census import flip, interpolate, kernels, power_law, word_moves, word_rows  # noqa: E402

A, B, C, S = 1, 2, 4, 8
# Coefficients of h^4, ..., 1 in (h - 2)(h - 4)(3 h^2 + 18 h - 196)/60.
TRIANGLES = ("1/20", "0", "-14/3", "22", "-392/15")
# Counts that statements.txt asks for: the closed form at h = 2^n, from n = 1 on.
COUNTS = {
    "nonassoc": lambda h: Fraction((h - 2) * (h - 4) * (h + 6), 2),
    "nonmoufang": lambda h: Fraction((h - 2) * (h - 4) * (h - 8), 2),
    "edges": lambda h: Fraction((h - 2) * (h - 4) * (h + 6), 2),
    "triangles": lambda h: Fraction((h - 2) * (h - 4) * (3 * h * h + 18 * h - 196), 10),
}


def automaton():
    """The states of CD.txt: output, and transitions by the pair of bits of p and q."""
    states = {}
    for block in (HERE / "CD.txt").read_text(encoding="utf-8").split("\n\n")[1:]:
        head, *lines = block.strip().splitlines()
        state, output = map(int, head.split())
        moves = {}
        for line in lines:
            bits, target = line.split("->")
            p, q = map(int, bits.split())
            moves[p, q] = int(target)
        states[state] = (output, moves)
    return states


def match(states):
    """Pair each state of the doubling rule with a state of the automaton; False when the two differ."""
    moves = word_moves(2, [[(A, B)]])
    paired, front = {(15, 0): 0}, [(15, 0)]
    for kernel, sign in front:
        output, step = states[paired[kernel, sign]]
        if output != sign:
            return False
        for v, (target, change) in enumerate(moves(kernel)):
            new = (target, sign ^ change)
            state = step[v & 1, v >> 1]
            if paired.setdefault(new, state) != state:
                return False
            if new not in front:
                front.append(new)
    return len(paired) == len(set(paired.values())) == len(states)


def read(states, p, q):
    state = 0
    while p or q:
        state = states[state][1][p & 1, q & 1]
        p, q = p >> 1, q >> 1
    return states[state][0]


def associator(p, q, r):
    """The products whose signs multiply to the relative sign of (e_p e_q) e_r and e_p (e_q e_r)."""
    return [(p, q), (p ^ q, r), (q, r), (p, q ^ r)]


def zero_product_states(order):
    """Reachable states, and those at which the zero product and the associator of the given order disagree."""
    d = A ^ B ^ C
    straight, crossed = [(A, C), (B, d)], [(A, d), (B, C)]
    moves = word_moves(3, [straight, crossed, associator(*order)])
    front = [(255, 0)]
    seen = set(front)
    wrong = 0
    for kernel, bits in front:
        # The last column adds h to the indices b and d alone.
        first, second = (sum(flip(kernel, B, p, q) for p, q in word) & 1 for word in (straight, crossed))
        cancels = (bits & 1) ^ first == (bits >> 1 & 1) ^ second
        wrong += cancels != bool(bits >> 2 & 1)
        for target, change in moves(kernel):
            new = (target, bits ^ change)
            if new not in seen:
                seen.add(new)
                front.append(new)
    return len(front), wrong


def multiply(sign, h):
    """Quadruples below h for which some choice of signs makes (e_a + s e_(h+b))(e_c + t e_(h+d)) vanish."""
    found = set()
    for a in range(h):
        for b in range(h):
            for c in range(h):
                for d in range(h):
                    for s in (1, -1):
                        for t in (1, -1):
                            total = {}
                            for p, x in ((a, 1), (h + b, s)):
                                for q, y in ((c, 1), (h + d, t)):
                                    total[p ^ q] = total.get(p ^ q, 0) + x * y * int(sign[p, q])
                            if not any(total.values()):
                                found.add((a, b, c, d))
    return found


def nonassociating(sign, a, c, b):
    return sign[a, c] * sign[a ^ c, b] != sign[c, b] * sign[a, c ^ b]


TRIANGLE_WORDS = [associator(p, q, p ^ S) for p, q in ((A, B), (B, C), (A, C))]


def triangle_counts(last):
    """Ordered triangles at h = 2^n for n = 0 to last, from the strut s and the first ends a, b, c."""
    return [row.get(7, 0) for row in word_rows(4, TRIANGLE_WORDS, last)]


def graph_triangles(level):
    """Triangles of the zero-product graph at h = 2^level, counted from the sign table."""
    h = 1 << level
    sign = table(level + 1)
    a, b = np.array([(a, b) for a in range(1, h) for b in range(1, h) if a != b]).T
    a, b, c, d = a[:, None], b[:, None], a[None], b[None]
    joined = (a ^ b == c ^ d) & (sign[a, c] * sign[h + b, h + d] == sign[a, h + d] * sign[h + b, c])
    edges = joined.astype(np.int64)
    return int(np.sum(edges @ edges * edges)) // 6


def simple_roots():
    """Whether, at every kernel, each character of the three signs sums over the kept columns to their number or 0."""
    moves = word_moves(4, TRIANGLE_WORDS)
    for kernel in kernels(4)[0]:
        kept = [change for target, change in moves(kernel) if target == kernel]
        sums = {sum(-1 if odd(change & character) else 1 for change in kept) for character in range(8)}
        if not sums <= {0, len(kept)}:
            return False
    return True


def check():
    states = automaton()
    require(match(states), "CD.txt and the doubling rule")
    sign = table(7)
    require(all((sign[p, q] < 0) == read(states, p, q) for p in range(128) for q in range(128)), "signs at level 7")
    count, wrong = zero_product_states((A, C, B))
    require(wrong == 0, "zero products and the associator of a, c, b")
    for h in (2, 4, 8):
        sign = table(h.bit_length())
        expected = {
            (a, b, c, a ^ b ^ c) for a in range(h) for b in range(h) for c in range(h) if nonassociating(sign, a, c, b)
        }
        require(multiply(sign, h) == expected, f"direct products at h = {h}")
    require(simple_roots(), "the roots of the triangle counts")
    require([graph_triangles(level) for level in (2, 3, 4)] == [0, 56, 2408], "triangles of the graph at h = 4, 8, 16")
    ordered = triangle_counts(10)
    fitted = interpolate(4, ordered)
    require(fitted == tuple(6 * Fraction(c) for c in TRIANGLES), "closed form of the triangles")
    require(all(ordered[n] == 6 * power_law(TRIANGLES, n) for n in range(1, 11)), "triangles at n = 1 to 10")
    print(f"sign automaton: pass, {len(states)} states, {count} zero-product states, T(256) = {ordered[8] // 6}")


def self_test():
    states = automaton()
    output, moves = states[4]
    broken = {**states, 4: (output, {**moves, (0, 1): 4})}
    require(not match(broken), "a changed transition must be found")
    require(not match({**states, 3: (0, states[3][1])}), "a changed output must be found")
    require(zero_product_states((A, B, A))[1] > 0, "a triple that always associates cannot decide zero products")
    require(triangle_counts(4)[4] // 6 == 2408, "triangles at h = 16")
    print("sign automaton self-test: pass")


def walnut(directory):
    """Compare each count of a Walnut run with its closed form over more levels than the order of its recurrence."""
    for name, law in COUNTS.items():
        text = (Path(directory) / f"{name}.m").read_text(encoding="utf-8")
        parts = {
            key: [[int(x) for x in row.split()] for row in body.split(";")]
            for key, body in re.findall(r"^(\w+) = \[([^\]]*)\];", text, re.M)
        }
        order = len(parts["w"])
        zero, one = ([[(j, x) for j, x in enumerate(row) if x] for row in parts[key]] for key in ("M_n_0", "M_n_1"))
        last = [sum(x * parts["w"][j][0] for j, x in row) for row in one]
        row = {i: x for i, x in enumerate(parts["v"][0]) if x}
        # Two sequences whose recurrences have orders order and at most 5 agree once order + 5 terms do.
        for level in range(order + 6):
            value = sum(x * last[i] for i, x in row.items())
            require(level == 0 or value == law(2**level), f"{name} at level {level}")
            new = Counter()
            for i, x in row.items():
                for j, y in zero[i]:
                    new[j] += x * y
            row = new
        print(f"{name}: matrix of order {order}, closed form holds at n = 1 to {order + 5}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 3 and sys.argv[1] == "--walnut":
        walnut(sys.argv[2])
    else:
        raise SystemExit(__doc__)
