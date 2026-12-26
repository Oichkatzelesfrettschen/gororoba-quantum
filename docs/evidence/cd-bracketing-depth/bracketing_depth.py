"""Signs of bracketed products of Cayley-Dickson basis elements, and two censuses that follow; exact arithmetic.

Usage: bracketing_depth.py --check | --self-test | --level-six
A tree is a leaf number or a pair of trees. A form is a mask over the indices (a, b, x, y, z) of the triple identity.
"""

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
TERMS = 24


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
        t, _, _ = product(tree, kept + d * np.array(bits)[:, None], high)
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
PAIRS = sorted({(min(p), max(p)) for word, _, _ in WORDS for p in word})
FULL = (1 << 32) - 1


def odd(mask):
    return mask.bit_count() & 1


def phase(kernel, signs, p, q):
    """Phase bit of the product of the forms p and q; signs holds the bit of each ordered pair p < q."""
    if kernel >> p & 1 or kernel >> q & 1:
        return 0
    if kernel >> (p ^ q) & 1:
        return 1
    return signs[p, q] if p < q else signs[q, p] ^ 1


def word_bits(kernel, signs):
    out = 0
    for i, (word, conjugated, sign) in enumerate(WORDS):
        bit = sign
        for p, q in word:
            bit ^= phase(kernel, signs, p, q)
        for p in conjugated:
            bit ^= not kernel >> p & 1
        out |= bit << i
    return out


def step(item):
    """New kernel and the constant added to the 16 word bits when the five top bits v are appended."""
    kernel, v = item
    zero = dict.fromkeys(PAIRS, 0)
    new = sum(1 << p for p in range(32) if kernel >> p & 1 and not odd(p & v))
    signs = {}
    for p, q in PAIRS:
        alpha, beta = odd(p & v), odd(q & v)
        low = phase(kernel, zero, q, p) if beta else phase(kernel, zero, p, q)
        signs[p, q] = low ^ (alpha & ((not kernel >> q & 1) ^ beta))
    return new, word_bits(new, signs) ^ word_bits(kernel, zero)


def steps():
    """The step of every kernel reachable from the empty tuple."""
    found, front = {}, {FULL}
    while front:
        items = [(kernel, v) for kernel in sorted(front) for v in range(32)]
        found.update(zip(items, ordered_map(step, items), strict=True))
        front = {found[item][0] for item in items} - {kernel for kernel, _ in found}
    return found


def defect_counts(found, last):
    """Number of basis 5-tuples of each absolute defect at every level up to last."""
    states = {(FULL, word_bits(FULL, dict.fromkeys(PAIRS, 0))): 1}
    out = []
    for level in range(last + 1):
        counts = dict.fromkeys(DEFECT_LAW, 0)
        for (_, bits), c in states.items():
            total = 16 - 2 * bits.bit_count()
            require(total % 4 == 0, "a defect that is no multiple of 4")
            counts[abs(total) // 4] += c
        out.append(counts)
        if level < last:
            following = defaultdict(int)
            for (kernel, bits), c in states.items():
                for v in range(32):
                    new, change = found[kernel, v]
                    following[new, bits ^ change] += c
            states = following
    return out


def spectrum(found):
    """Eigenvalues of the steps that keep a kernel, by the number of those steps."""
    out = defaultdict(set)
    for kernel in {k for k, _ in found}:
        kept = [found[kernel, v][1] for v in range(32) if found[kernel, v][0] == kernel]
        line = np.bincount(kept, minlength=1 << 16)
        for i in range(16):
            line = line.reshape(-1, 2, 1 << i)
            line = np.stack((line[:, 0] + line[:, 1], line[:, 0] - line[:, 1]), axis=1).reshape(-1)
        out[len(kept)] |= set(np.unique(line).tolist())
    return out


def law(value, level):
    return sum(Fraction(c) * base**level for c, base in zip(DEFECT_LAW[value], BASES, strict=True))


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
    found = steps()
    eigenvalues = spectrum(found)
    nonzero = sum(len(v - {0}) for v in eigenvalues.values())
    transient = sum(0 in v for v in eigenvalues.values())
    require(nonzero + transient < TERMS, "too few terms for the recurrence")
    require(set(BASES) <= set().union(*eigenvalues.values()), "a base of the law is no eigenvalue")
    counts = defect_counts(found, TERMS)
    for level in range(1, TERMS + 1):
        require(counts[level] == {v: law(v, level) for v in DEFECT_LAW}, f"defect law at level {level}")
    for level in (3, 4, 5):
        require(direct(level) == counts[level], f"direct count at level {level}")
    print(f"bracketing depth: pass, {cases} cases, recurrence order {nonzero} after {transient} terms")


def self_test():
    n, failures = depth_law(3, 3, use_depth=False)
    require(0 < failures < n, "the law without its depth term must fail")
    found = steps()
    item = next(k for k in found if k[0] == 1 and k[1] == 1)
    broken = {**found, item: (found[item][0], found[item][1] ^ 15)}
    require(defect_counts(broken, 6) != defect_counts(found, 6), "a wrong step must change the census")
    print("self-test: 2 controls pass")


def level_six():
    require(direct(6) == {v: law(v, 6) for v in DEFECT_LAW}, "direct count at level 6")
    print("level six: 1073741824 tuples agree")


if __name__ == "__main__":
    commands = {"--check": check, "--self-test": self_test, "--level-six": level_six}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit(__doc__)
    commands[sys.argv[1]]()
