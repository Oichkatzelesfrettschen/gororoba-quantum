"""Signs of bracketed products of Cayley-Dickson basis elements, and two censuses that follow; exact arithmetic.

Usage: bracketing_depth.py --check | --self-test | --level-six | --recurrence
A tree is a leaf number or a pair of trees. A form is a mask over the indices (a, b, x, y, z) of the triple identity.
"""

import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

A, B, X, Y, Z = (1 << i for i in range(5))
E = X ^ Y ^ Z
BASES = (32, 16, 8, 4, 2, 1)
# Coefficients of 32^n, 16^n, ..., 1 in the number of basis 5-tuples of each absolute defect, for n >= 1.
DEFECT_LAW = {
    0: ("13807/29760", "989/96", "-2081/24", "1309/3", "-17408/15", "104320/93"),
    1: ("3191/7440", "-287/40", "169/3", "-316", "14504/15", "-158016/155"),
    2: ("29/310", "-8/3", "24", "-236/3", "368/5", "1408/93"),
    3: ("101/7440", "-11/24", "19/3", "-124/3", "1784/15", "-10816/93"),
    4: ("1/29760", "-1/480", "1/24", "-1/3", "16/15", "-512/465"),
}
# The same for the 5-tuples on which two bracketings with equal depth parity disagree.
FROZEN_LAW = ("66/155", "0", "-24", "256", "-5376/5", "40448/31")
TERMS = 12


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(level):
    d = 1 << level
    return np.array([[cd_sign(d, p, q) for q in range(d)] for p in range(d)], dtype=np.int64)


def trees(first, count):
    """Every binary tree on the leaves first, ..., first + count - 1 in this order."""
    if count == 1:
        return [first]
    return [(p, q) for i in range(1, count) for p in trees(first, i) for q in trees(first + i, count - i)]


def depths(tree, depth=0):
    return (depth,) if isinstance(tree, int) else depths(tree[0], depth + 1) + depths(tree[1], depth + 1)


def product(tree, index, sign):
    """Sign and index of the product, and whether every node multiplies two distinct nonzero indices."""
    if isinstance(tree, int):
        return 1, index[tree], True
    s, p, g = product(tree[0], index, sign)
    t, q, h = product(tree[1], index, sign)
    return s * t * sign[p, q], p ^ q, g & h & (p != 0) & (q != 0) & (p != q)


def depth_part(item):
    """Compare the sign at level + 1 with the law, for one tree and every tuple; returns cases and failures."""
    leaves, level, tree, use_depth = item
    low, high = table(level), table(level + 1)
    d = 1 << level
    index = np.indices((d,) * leaves).reshape(leaves, -1)
    cases = failures = 0
    s, _, generic = product(tree, index, low)
    kept, s = index[:, generic], s[generic]
    for top in range(1 << leaves):
        bits = [top >> i & 1 for i in range(leaves)]
        weight = sum(bits)
        change = weight * (weight - 1) // 2
        if use_depth:
            change += sum(e * b for e, b in zip(depths(tree), bits, strict=True))
        t, _, still = product(tree, kept + d * np.array(bits)[:, None], high)
        require(np.all(still), "a doubling that loses genericity")
        cases += s.size
        failures += int(np.count_nonzero(t != s * (-1) ** (change % 2)))
    return cases, failures


def depth_law(leaves, level, use_depth=True):
    parts = ordered_map(depth_part, [(leaves, level, tree, use_depth) for tree in trees(0, leaves)])
    return tuple(map(sum, zip(*parts, strict=True)))


def nonassociating(level):
    s = table(level)
    d = 1 << level
    a, b, c = np.indices((d,) * 3).reshape(3, -1)
    return int(np.count_nonzero(s[a, b] * s[a ^ b, c] != s[b, c] * s[a, b ^ c]))


def triple_words(p, q, r):
    """The two words of {p, q, r} = (p q*) r + (r q*) p, each as its two products of forms."""
    return [((p, q), (p ^ q, r)), ((r, q), (r ^ q, p))]


def defect_words():
    """The 16 words of the triple identity: products of forms, the two conjugated forms, and the sign of the term."""
    out = []
    for outer, inner, conjugated, sign in (
        (triple_words(A, B, E), triple_words(X, Y, Z), (Y, B), 0),
        (triple_words(A ^ B ^ X, Y, Z), triple_words(A, B, X), (B, Y), 1),
        (triple_words(X, A ^ B ^ Y, Z), triple_words(B, A, Y), (A, A ^ B ^ Y), 0),
        (triple_words(X, Y, A ^ B ^ Z), triple_words(A, B, Z), (B, Y), 1),
    ):
        out += [(v + w, conjugated, sign) for v in outer for w in inner]
    return out


WORDS = defect_words()
FULL = (1 << 32) - 1


def nodes(tree):
    """The products of forms of a tree on the five indices, and the form of the tree."""
    if isinstance(tree, int):
        return [], 1 << tree
    left, p = nodes(tree[0])
    right, q = nodes(tree[1])
    return [*left, *right, (p, q)], p ^ q


def frozen_pairs():
    """The pairs of bracketings of five factors whose leaf depths agree mod 2."""
    classes = defaultdict(list)
    for tree in trees(0, 5):
        classes[tuple(e % 2 for e in depths(tree))].append(tree)
    return [tuple(c) for c in classes.values() if len(c) > 1]


def pairs_of(words):
    return sorted({(min(p), max(p)) for word, _, _ in words for p in word})


def odd(mask):
    return mask.bit_count() & 1


def phase(kernel, signs, p, q):
    """Phase bit of the product of the forms p and q; signs holds the bit of each ordered pair p < q."""
    if kernel >> p & 1 or kernel >> q & 1:
        return 0
    if kernel >> (p ^ q) & 1:
        return 1
    return signs[p, q] if p < q else signs[q, p] ^ 1


def word_bits(words, kernel, signs):
    out = 0
    for i, (word, conjugated, sign) in enumerate(words):
        bit = sign
        for p, q in word:
            bit ^= phase(kernel, signs, p, q)
        for p in conjugated:
            bit ^= not kernel >> p & 1
        out |= bit << i
    return out


def step(item):
    """New kernel and the constant added to the word bits when the five top bits v are appended."""
    words, kernel, v = item
    pairs = pairs_of(words)
    zero = dict.fromkeys(pairs, 0)
    new = sum(1 << p for p in range(32) if kernel >> p & 1 and not odd(p & v))
    signs = {}
    for p, q in pairs:
        alpha, beta = odd(p & v), odd(q & v)
        low = phase(kernel, zero, q, p) if beta else phase(kernel, zero, p, q)
        signs[p, q] = low ^ (alpha & ((not kernel >> q & 1) ^ beta))
    return new, word_bits(words, new, signs) ^ word_bits(words, kernel, zero)


def steps(words):
    """The step of every kernel reachable from the empty tuple."""
    found, front = {}, {FULL}
    while front:
        items = [(kernel, v) for kernel in sorted(front) for v in range(32)]
        found.update(zip(items, ordered_map(step, [(words, *item) for item in items]), strict=True))
        front = {found[item][0] for item in items} - {kernel for kernel, _ in found}
    return found


def advance(item):
    """Counts of the next level that the states of one kernel give; moves holds its 32 steps."""
    moves, states = item
    out = defaultdict(int)
    for new, change in moves:
        for bits, c in states:
            out[new, bits ^ change] += c
    return dict(out)


def census(words, found, value, last):
    """Number of basis 5-tuples of each value, a function of the word bits, at every level up to last."""
    states = {(FULL, word_bits(words, FULL, dict.fromkeys(pairs_of(words), 0))): 1}
    out = []
    for level in range(last + 1):
        counts = defaultdict(int)
        for (_, bits), c in states.items():
            counts[value(bits)] += c
        out.append(dict(counts))
        if level < last:
            groups = defaultdict(list)
            for (kernel, bits), c in states.items():
                groups[kernel].append((bits, c))
            items = [([found[kernel, v] for v in range(32)], group) for kernel, group in groups.items()]
            states = defaultdict(int)
            for part in ordered_map(advance, items):
                for state, c in part.items():
                    states[state] += c
    return out


def absolute_defect(bits):
    total = 16 - 2 * bits.bit_count()
    require(total % 4 == 0, "a defect that is no multiple of 4")
    return abs(total) // 4


def defect_counts(found, last):
    return [{v: c.get(v, 0) for v in DEFECT_LAW} for c in census(WORDS, found, absolute_defect, last)]


def spectrum(found, parity):
    """Eigenvalues of the steps that keep a kernel, on the characters of one weight parity, by the number of steps."""
    weight = np.array([bits.bit_count() for bits in range(1 << 16)]) & 1
    out = defaultdict(set)
    for kernel in {k for k, _ in found}:
        kept = [found[kernel, v][1] for v in range(32) if found[kernel, v][0] == kernel]
        line = np.bincount(kept, minlength=1 << 16)
        for i in range(16):
            line = line.reshape(-1, 2, 1 << i)
            line = np.stack((line[:, 0] + line[:, 1], line[:, 0] - line[:, 1]), axis=1).reshape(-1)
        require(len(kept) * kernel.bit_count() == 32, "the kept steps must be the orthogonal complement")
        out[len(kept)] |= set(np.unique(line[weight == parity]).tolist())
    return out


def law(coefficients, level):
    return sum(Fraction(c) * base**level for c, base in zip(coefficients, BASES, strict=True))


def observable_modes(samples, roots, shift):
    """Extract persistent modes with Lagrange filters in the shift operator."""
    modes = {}
    for root in roots:
        others = tuple(other for other in roots if other != root)
        filtered = list(samples[shift : shift + len(roots)])
        for other in others:
            filtered = [after - other * before for before, after in zip(filtered[:-1], filtered[1:], strict=True)]
        normalization = root**shift * math.prod(root - other for other in others)
        coefficient = Fraction(filtered[0], normalization)
        if coefficient:
            modes[root] = coefficient
    residual = [
        sample - sum(coefficient * root**level for root, coefficient in modes.items())
        for level, sample in enumerate(samples)
    ]
    require(not any(residual[shift:]), "sequence disagrees with the persistent modes after the transient bound")
    transient_order = max((level + 1 for level, value in enumerate(residual[:shift]) if value), default=0)
    return {
        "persistent": {str(root): str(value) for root, value in modes.items()},
        "zero_multiplicity": transient_order,
        "transient": [str(value) for value in residual[:transient_order]],
        "minimal_order": len(modes) + transient_order,
    }


def recurrence_record(found, counts):
    """Each even Walsh block decreases kernel dimension or stays on its diagonal."""
    require(
        all(new == kernel or 2 * new.bit_count() == kernel.bit_count() for (kernel, _), (new, _) in found.items()),
        "kernel transitions must halve or stay in their block",
    )
    even = spectrum(found, 0)
    require(set(even) == set(BASES), "unexpected kernel dimensions")
    require(
        all(values <= {0, size} for size, values in even.items()),
        "an even diagonal block has an unexpected eigenvalue",
    )
    # Distinct kernel dimensions give distinct nonzero roots. Each of the six
    # dimension layers can contribute at most one power of the zero root.
    shift = len(even)
    require(len(counts) > shift + len(BASES), "a withheld census level is required")
    return {
        "zero_multiplicity_bound": shift,
        "withheld_levels": list(range(shift + len(BASES), len(counts))),
        "bins": {defect: observable_modes([row[defect] for row in counts], BASES, shift) for defect in DEFECT_LAW},
    }


def recurrence():
    found = steps(WORDS)
    record = recurrence_record(found, defect_counts(found, TERMS))
    print(json.dumps(record, indent=2, sort_keys=True, allow_nan=False))


def direct_part(item):
    """Counts of the absolute defect over all (b, x, y, z) for one index a, from the sign table alone."""
    level, a = item
    s = table(level)
    d = 1 << level
    x, y, z = np.indices((d,) * 3).reshape(3, -1)

    def triple(p, q, r):
        return np.where(q == 0, 1, -1) * (s[p, q] * s[p ^ q, r] + s[r, q] * s[r ^ q, p])

    counts = np.zeros(5, dtype=np.int64)
    inner = triple(x, y, z)
    for b in range(d):
        total = (
            inner * triple(a, b, x ^ y ^ z)
            - triple(a, b, x) * triple(a ^ b ^ x, y, z)
            + triple(b, a, y) * triple(x, a ^ b ^ y, z)
            - triple(a, b, z) * triple(x, y, a ^ b ^ z)
        )
        counts += np.bincount(np.abs(total) // 4, minlength=5)
    return counts


def direct(level):
    parts = ordered_map(direct_part, [(level, a) for a in range(1 << level)])
    return dict(enumerate(np.sum(parts, axis=0).tolist()))


def disagreements(pair, level):
    """Tuples on which the two bracketings differ, from the sign table alone."""
    d = 1 << level
    index = np.indices((d,) * 5).reshape(5, -1)
    first, second = (product(tree, index, table(level))[0] for tree in pair)
    return int(np.count_nonzero(first != second))


def check():
    cases = 0
    for leaves, level in ((3, 3), (3, 4), (4, 3), (5, 3)):
        n, failures = depth_law(leaves, level)
        require(n > 0 and failures == 0, f"depth law at {leaves} leaves, level {level}")
        cases += n
    classes = [len({tuple(e % 2 for e in depths(t)) for t in trees(0, k)}) for k in range(1, 11)]
    require(classes == [1, 1, 2, 5, 10, 21, 42, 85, 170, 341], f"classes {classes}")
    for level in range(1, 8):
        require(nonassociating(level) == 8**level // 2 - 14 * 2**level + 24, f"triples at level {level}")
    found = steps(WORDS)
    require(
        all(values <= {0, size} for size, values in spectrum(found, 0).items()),
        "an eigenvalue on the even characters that is neither 0 nor the number of steps",
    )
    negative = {value for values in spectrum(found, 1).values() for value in values if value < 0}
    require(negative == {-8, -4, -2}, "the negative sums of odd characters")
    counts = defect_counts(found, TERMS)
    modes = recurrence_record(found, counts)
    for defect, coefficients in DEFECT_LAW.items():
        expected = {str(root): str(Fraction(value)) for root, value in zip(BASES, coefficients, strict=True)}
        require(modes["bins"][defect]["persistent"] == expected, f"observable roots of defect {defect}")
        startup = str(counts[0][defect] - law(coefficients, 0))
        require(modes["bins"][defect]["transient"] == [startup], f"observable startup of defect {defect}")
    for level in range(1, TERMS + 1):
        require(counts[level] == {v: law(c, level) for v, c in DEFECT_LAW.items()}, f"defect law at level {level}")
    for level in (3, 4, 5):
        require(direct(level) == counts[level], f"direct count at level {level}")
    pairs = frozen_pairs()
    require(len(pairs) == 4, "four pairs of equal depth parity")
    for pair in pairs:
        words = [(nodes(tree)[0], (), 0) for tree in pair]
        disagree = census(words, steps(words), odd, TERMS)
        for level in range(1, TERMS + 1):
            require(disagree[level].get(1, 0) == law(FROZEN_LAW, level), f"frozen pair {pair} at level {level}")
        for level in (3, 4):
            require(disagreements(pair, level) == law(FROZEN_LAW, level), f"direct count of {pair} at level {level}")
    print(f"bracketing depth: pass, {cases} cases, {len(pairs)} frozen pairs, {TERMS} levels")


def self_test():
    n, failures = depth_law(3, 3, use_depth=False)
    require(0 < failures < n, "the law without its depth term must fail")
    found = steps(WORDS)
    item = next(k for k in found if k[0] == 1 and k[1] == 1)
    broken = {**found, item: (found[item][0], found[item][1] ^ 15)}
    require(defect_counts(broken, 6) != defect_counts(found, 6), "a wrong step must change the census")
    transient = observable_modes([1, 2, 4, 8, 16, 32], (2,), 2)
    require(transient["zero_multiplicity"] == 0, "a pure mode cannot have an observable transient")
    transient = observable_modes([1, 3, 4, 8, 16, 32], (2,), 2)
    require(transient["zero_multiplicity"] == 2, "an observed impulse at level 1 requires two zero factors")
    try:
        observable_modes([level * 2**level for level in range(6)], (2,), 2)
    except ValueError as error:
        require(
            str(error) == "sequence disagrees with the persistent modes after the transient bound",
            "the repeated-root control must fail the residual check",
        )
    else:
        raise ValueError("a repeated-root mode must fail the simple-root extractor")
    signed_values = tuple(16 - 2 * bits.bit_count() for bits in (0, 65535))
    require(signed_values[0] == -signed_values[1], "the signed terminal function sees the complement pair")
    require(absolute_defect(0) == absolute_defect(65535), "the absolute terminal function hides that pair")
    print("self-test: depth, transition, transient and parity controls pass")


def level_six():
    require(direct(6) == {v: law(c, 6) for v, c in DEFECT_LAW.items()}, "direct count at level 6")
    print("level six: 1073741824 tuples agree")


if __name__ == "__main__":
    commands = {"--check": check, "--self-test": self_test, "--level-six": level_six, "--recurrence": recurrence}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit(__doc__)
    commands[sys.argv[1]]()
