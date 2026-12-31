"""Which laws fail on Cayley-Dickson basis elements, and how often frozen bracketings disagree; exact arithmetic.

Usage: identity_census.py --check | --self-test | --seven
A combination maps trees (bracketing_depth.py) to integers. On a basis tuple every tree of a law is one basis element
up to sign, so the defect of the law is the absolute value of the signed sum of its coefficients.
"""

import itertools
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bracketing_depth import depths, law, nodes, odd, ordered_map, require, table, trees  # noqa: E402

# Three primes below 2^31. Their product exceeds 2^92, the bound that makes the comparison of limits exact.
PRIMES = (2147483647, 2147483629, 2147483587)
MOUFANG = ("1/2", "-7", "28", "-32")
LINEAR_MOUFANG = ("5/8", "-25/4", "0", "100", "-160")
# Coefficients of (2^k)^n, ..., 1 in the number of failing k-tuples for n >= 1, and the limit fraction of each defect.
CENSUS = {
    "associative": (("1/2", "0", "-14", "24"), {0: "1/2", 2: "1/2"}),
    "flexible": (("0", "0", "0"), {0: "1"}),
    "left Moufang": (MOUFANG, {0: "1/2", 2: "1/2"}),
    "right Moufang": (MOUFANG, {0: "1/2", 2: "1/2"}),
    "middle Moufang": (MOUFANG, {0: "1/2", 2: "1/2"}),
    "left Bol": (MOUFANG, {0: "1/2", 2: "1/2"}),
    "right Bol": (MOUFANG, {0: "1/2", 2: "1/2"}),
    "Malcev": (MOUFANG, {0: "1/2", 16: "1/2"}),
    "linear left alternative": (MOUFANG, {0: "1/2", 2: "1/2"}),
    "linear left Moufang": (LINEAR_MOUFANG, {0: "3/8", 2: "1/2", 4: "1/8"}),
    "linear right Moufang": (LINEAR_MOUFANG, {0: "3/8", 2: "1/2", 4: "1/8"}),
    "linear middle Moufang": (LINEAR_MOUFANG, {0: "3/8", 2: "1/2", 4: "1/8"}),
    "linear left Bol": (LINEAR_MOUFANG, {0: "3/8", 2: "1/2", 4: "1/8"}),
    "linear Malcev": (
        ("77/120", "-25/4", "-7/3", "112", "-2624/15"),
        {0: "43/120", 16: "1/3", 32: "7/30", 48: "1/15", 64: "1/120"},
    ),
}
# The forms that replace the five factors of the first frozen pair to give each of the others.
SUBSTITUTIONS = ((1, 2, 4, 8, 16), (1, 6, 4, 12, 16), (1, 7, 4, 12, 16), (1, 6, 4, 28, 16))
# Number of frozen pairs of k factors at each limit fraction.
FROZEN = {5: {"66/155": 4}, 6: {"66/155": 28}, 7: {"66/155": 144, "13017/27559": 32}}


def add(*parts):
    out = defaultdict(int)
    for part in parts:
        for tree, c in part.items():
            out[tree] += c
    return {tree: c for tree, c in out.items() if c}


def minus(u, v):
    return add(u, {tree: -c for tree, c in v.items()})


def mul(u, v):
    out = defaultdict(int)
    for s, a in u.items():
        for t, b in v.items():
            out[s, t] += a * b
    return dict(out)


def bracket(u, v):
    return minus(mul(u, v), mul(v, u))


def jacobian(u, v, w):
    return add(bracket(bracket(u, v), w), bracket(bracket(v, w), u), bracket(bracket(w, u), v))


def laws():
    """Each law as its number of variables and the difference of its two sides."""
    x, y, z, w = ({i: 1} for i in range(4))

    def left(a, b, c, d):
        return mul(a, mul(b, mul(c, d)))

    def right(a, b, c, d):
        return mul(mul(mul(a, b), c), d)

    def middle(a, b):
        return minus(mul(mul(a, y), mul(z, b)), mul(mul(a, mul(y, z)), b))

    def bol(a, b):
        return minus(left(a, y, b, z), mul(mul(a, mul(y, b)), z))

    def malcev(a, b):
        return minus(jacobian(a, y, bracket(b, z)), bracket(jacobian(a, y, z), b))

    return {
        "associative": (3, minus(mul(mul(x, y), z), mul(x, mul(y, z)))),
        "flexible": (2, minus(mul(mul(x, y), x), mul(x, mul(y, x)))),
        "left Moufang": (3, minus(left(x, y, x, z), right(x, y, x, z))),
        "right Moufang": (3, minus(right(z, x, y, x), left(z, x, y, x))),
        "middle Moufang": (3, middle(x, x)),
        "left Bol": (3, bol(x, x)),
        "right Bol": (3, minus(right(z, x, y, x), mul(z, mul(mul(x, y), x)))),
        "Malcev": (3, malcev(x, x)),
        "linear left alternative": (
            3,
            minus(add(mul(mul(x, z), y), mul(mul(z, x), y)), add(mul(x, mul(z, y)), mul(z, mul(x, y)))),
        ),
        "linear left Moufang": (
            4,
            minus(add(left(x, y, w, z), left(w, y, x, z)), add(right(x, y, w, z), right(w, y, x, z))),
        ),
        "linear right Moufang": (
            4,
            minus(add(right(z, x, y, w), right(z, w, y, x)), add(left(z, x, y, w), left(z, w, y, x))),
        ),
        "linear middle Moufang": (4, add(middle(x, w), middle(w, x))),
        "linear left Bol": (4, add(bol(x, w), bol(w, x))),
        "linear Malcev": (4, add(malcev(x, w), malcev(w, x))),
    }


def flip(kernel, v, p, q):
    """Change of the phase bit of e_p e_q when the factors get the top bits v; kernel holds the vanishing forms."""
    a, b = odd(p & v), odd(q & v)
    p_zero, q_zero, equal = kernel >> p & 1, kernel >> q & 1, kernel >> (p ^ q) & 1
    return (b & (not (p_zero or q_zero or equal))) ^ (a & (not q_zero)) ^ (a & b)


def cut(kernel, v, size):
    return sum(1 << f for f in range(size) if kernel >> f & 1 and not odd(f & v))


def word_moves(k, products):
    """The new kernel and the change of each word sign, for every new column of bits; a word is a list of products."""
    size = 1 << k

    @cache
    def moves(kernel):
        return [
            (
                cut(kernel, v, size),
                sum((sum(flip(kernel, v, p, q) for p, q in word) & 1) << i for i, word in enumerate(products)),
            )
            for v in range(size)
        ]

    return moves


def word_rows(k, products, last):
    """Number of k-tuples of indices with each set of negative words, at levels 0 to last."""
    moves = word_moves(k, products)
    states, rows = {((1 << (1 << k)) - 1, 0): 1}, []
    for level in range(last + 1):
        row = defaultdict(int)
        for (_, bits), count in states.items():
            row[bits] += count
        rows.append(dict(row))
        if level < last:
            new = defaultdict(int)
            for (kernel, bits), count in states.items():
                for target, change in moves(kernel):
                    new[target, bits ^ change] += count
            states = new
    return rows


def defect_rows(k, combination, last):
    """Number of k-tuples of basis elements with each absolute defect, at levels 0 to last."""
    weights = list(combination.values())
    rows = []
    for counts in word_rows(k, [nodes(tree)[0] for tree in combination], last):
        row = defaultdict(int)
        for bits, count in counts.items():
            row[abs(sum(-c if bits >> i & 1 else c for i, c in enumerate(weights)))] += count
        rows.append(dict(row))
    return rows


def direct(k, combination, level):
    """The same counts from the sign table alone."""
    d, s = 1 << level, table(level)
    index = np.indices((d,) * k).reshape(k, -1)

    def value(tree):
        if isinstance(tree, int):
            return 1, index[tree]
        a, p = value(tree[0])
        b, q = value(tree[1])
        return a * b * s[p, q], p ^ q

    total = np.abs(sum(c * value(tree)[0] for tree, c in combination.items()))
    values, counts = np.unique(total, return_counts=True)
    return dict(zip(values.tolist(), counts.tolist(), strict=True))


def interpolate(k, values):
    """The coefficients of (2^k)^n, ..., 1 that give the values at n = k to 2k."""
    rows = [[Fraction(2 ** (j * n)) for j in range(k, -1, -1)] + [Fraction(values[n])] for n in range(k, 2 * k + 1)]
    for i in range(k + 1):
        rows[i] = [a / rows[i][i] for a in rows[i]]
        for r in range(k + 1):
            if r != i:
                rows[r] = [a - rows[r][i] * b for a, b in zip(rows[r], rows[i], strict=True)]
    return tuple(row[-1] for row in rows)


def census_part(name):
    """Compare one law with its closed form, its limits and the direct counts; returns the failing triples at 32D."""
    k, combination = laws()[name]
    coefficients, limits = CENSUS[name]
    last = 2 * k + 2
    rows = defect_rows(k, combination, last)
    # The counts obey a recurrence with the roots 2^k, ..., 1 and at most k roots 0, so k + 1 values from n = k decide.
    for defect in {defect for row in rows for defect in row} | set(limits):
        fitted = interpolate(k, [row.get(defect, 0) for row in rows])
        require(fitted[0] == Fraction(limits.get(defect, 0)), f"{name}: limit of defect {defect}")
        for level in range(1, last + 1):
            value = sum(c * 2 ** (j * level) for c, j in zip(fitted, range(k, -1, -1), strict=True))
            require(value == rows[level].get(defect, 0), f"{name}: defect {defect} at level {level}")
    for level in range(1, last + 1):
        require(power_law(coefficients, level) == 2 ** (k * level) - rows[level].get(0, 0), f"{name} at level {level}")
    for level in (3, 4, 5):
        counted = {defect: count for defect, count in rows[level].items() if count}
        require(direct(k, combination, level) == counted, f"{name}: direct count at level {level}")
    return name


def power_law(coefficients, level):
    k = len(coefficients) - 1
    return sum(Fraction(c) * 2 ** (j * level) for c, j in zip(coefficients, range(k, -1, -1), strict=True))


def frozen(k):
    """Pairs of different bracketings of k factors whose leaf depths agree mod 2."""
    classes = defaultdict(list)
    for tree in trees(0, k):
        classes[tuple(e % 2 for e in depths(tree))].append(tree)
    return [pair for members in classes.values() for pair in itertools.combinations(members, 2)]


@cache
def kernels(k):
    """The subspaces of the space of forms, from the whole space down."""
    size = 1 << k
    found = [(1 << size) - 1]
    seen = set(found)
    annihilated = [cut(found[0], v, size) for v in range(size)]
    for kernel in found:
        for mask in annihilated:
            if kernel & mask not in seen:
                seen.add(kernel & mask)
                found.append(kernel & mask)
    return found, annihilated


def substitute(images, form):
    out = 0
    for i, image in enumerate(images):
        if form >> i & 1:
            out ^= image
    return out


def same_flips(first, second, images):
    """Whether the substitution carries every sign change of the first pair, at every kernel and row, to the second."""
    size = 1 << len(images)
    moved = [substitute(images, form) for form in range(size)]
    require(len(set(moved)) == size, "the substitution must be invertible")
    words = [[node for tree in pair for node in nodes(tree)[0]] for pair in (first, second)]
    for kernel in kernels(len(images))[0]:
        target = sum(1 << moved[form] for form in range(size) if kernel >> form & 1)
        for v in range(size):
            back = sum(odd(image & v) << i for i, image in enumerate(images))
            a = sum(flip(kernel, back, p, q) for p, q in words[0]) & 1
            if a != sum(flip(target, v, p, q) for p, q in words[1]) & 1:
                return False
    return True


def ends(tree, k):
    """The splits that the inner edges of a tree make in its k leaves and its root, the end k."""
    out = set()

    def visit(node):
        if isinstance(node, int):
            return frozenset((node,))
        side = visit(node[0]) | visit(node[1])
        if 1 < len(side) < k:
            out.add(frozenset((side, frozenset(range(k + 1)) - side)))
        return side

    visit(tree)
    return frozenset(out)


def relabelings(first, second, k):
    """Number of permutations of the k + 1 ends that carry one unordered pair of trees to the other."""
    start, goal = [ends(t, k) for t in first], {ends(t, k) for t in second}
    return sum(
        {frozenset(frozenset(frozenset(g[i] for i in side) for side in split) for split in tree) for tree in start}
        == goal
        for g in itertools.permutations(range(k + 1))
    )


@cache
def transfer(k):
    size = 1 << k
    found, annihilated = kernels(k)
    position = {kernel: i for i, kernel in enumerate(found)}
    child = np.array([[position[kernel & mask] for mask in annihilated] for kernel in found], dtype=np.int32)
    live = np.array([[not kernel >> form & 1 for form in range(size)] for kernel in found])
    value = np.array([[odd(form & v) for v in range(size)] for form in range(size)], dtype=bool)
    ranks = np.array([k + 1 - kernel.bit_count().bit_length() for kernel in found])
    return child, live, value, [np.flatnonzero(ranks == r) for r in range(k + 1)]


def limit_part(pair):
    """The limit fraction of disagreement of a frozen pair, by the kernel recursion modulo three primes."""
    k = len(depths(pair[0]))
    size = 1 << k
    child, live, value, layers = transfer(k)
    flips = np.zeros(child.shape, dtype=bool)
    words = [Counter(nodes(tree)[0]) for tree in pair]
    for (p, q), count in ((words[0] - words[1]) + (words[1] - words[0])).items():
        if count & 1:
            generic = live[:, p] & live[:, q] & live[:, p ^ q]
            flips ^= (generic[:, None] & value[q]) ^ (live[:, q, None] & value[p]) ^ (value[p] & value[q])
    signs = np.where(flips, -1, 1).astype(np.int64)
    stays = child == np.arange(len(child))[:, None]
    bottom = layers[k]
    require(len(bottom) == 1 and signs[bottom[0]].sum() == size, "the sign of a generic tuple must be frozen")
    residues = []
    for prime in PRIMES:
        mean = np.zeros(len(child), dtype=np.int64)
        mean[bottom] = 1
        for rank in range(k - 1, -1, -1):
            rows = layers[rank]
            total = np.where(stays[rows], 0, signs[rows] * mean[child[rows]]).sum(axis=1) % prime
            rest = size - np.where(stays[rows], signs[rows], 0).sum(axis=1)
            inverse = {r: pow(r, -1, prime) for r in set(rest.tolist())}
            mean[rows] = total * np.array([inverse[r] for r in rest.tolist()]) % prime
        residues.append((1 - int(mean[0])) * pow(2, -1, prime) % prime)
    for name in FROZEN[k]:
        f = Fraction(name)
        if all((f.numerator - f.denominator * r) % p == 0 for r, p in zip(residues, PRIMES, strict=True)):
            return name
    raise ValueError(f"unlisted limit of {pair}")


def limits(k):
    pairs = frozen(k)
    require(Counter(ordered_map(limit_part, pairs)) == FROZEN[k], f"limits of the frozen pairs of {k} factors")
    return len(pairs)


def check():
    names = ordered_map(census_part, list(CENSUS))
    first, *others = frozen(5)
    for other, images in zip([first, *others], SUBSTITUTIONS, strict=True):
        require(same_flips(first, other, images), f"substitution {images}")
    require([relabelings(first, other, 5) > 0 for other in others] == [False, True, True], "orbits under relabeling")
    frozen_law = ("66/155", "0", "-24", "256", "-5376/5", "40448/31")
    rows = defect_rows(5, {first[0]: 1, first[1]: -1}, 12)
    require(all(rows[n].get(2, 0) == law(frozen_law, n) for n in range(1, 13)), "law of the first frozen pair")
    counted = {k: limits(k) for k in (5, 6)}
    print(f"identity census: pass, {len(names)} laws, 3 substitutions, frozen pairs {counted}")


def self_test():
    first, second, *_ = frozen(5)
    require(not same_flips(first, second, SUBSTITUTIONS[0]), "the identity must not carry one pair to the other")
    k, combination = laws()["left Moufang"]
    require(direct(k, combination, 3) == {0: 512}, "the octonions satisfy the Moufang law")
    broken = {tree: abs(c) for tree, c in combination.items()}
    require(direct(k, broken, 3) != {0: 512}, "a law with a wrong sign must fail")
    require(limit_part(first) == "66/155", "limit of the first pair")
    try:
        limit_part(((0, (1, 2)), ((0, 1), 2)))
    except ValueError as error:
        require(str(error) == "the sign of a generic tuple must be frozen", "the associator must be refused")
    else:
        raise ValueError("an unfrozen pair passed")
    print("identity census self-test: pass")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--self-test"]:
        self_test()
    elif sys.argv[1:] == ["--seven"]:
        print(f"frozen pairs of seven factors: pass, {limits(7)} pairs {FROZEN[7]}")
    else:
        raise SystemExit(__doc__)
