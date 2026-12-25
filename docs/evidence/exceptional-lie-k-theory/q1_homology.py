"""Exact Q_1 and d_5 homology of the mod 2 cohomology of the exceptional Lie groups (README.md)."""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORD = HERE / "record.json"

Monomial = tuple[int, ...]
Images = dict[int, dict[int, int]]  # generator degree -> the monomial its differential gives, as {degree: exponent}

# Generators as {degree: height}: x**height is 0. Heights and Q_1 values are those of Hodgkin 1967, part II.
GROUPS: dict[str, tuple[int, dict[int, int], Images]] = {
    "G2": (2, {3: 4, 5: 2}, {3: {3: 2}}),
    "F4": (4, {3: 4, 5: 2, 15: 2, 23: 2}, {3: {3: 2}}),
    "E6": (6, {3: 4, 5: 2, 9: 2, 15: 2, 17: 2, 23: 2}, {3: {3: 2}}),
    "E7": (7, {3: 4, 5: 4, 9: 4, 15: 2, 17: 2, 23: 2, 27: 2}, {3: {3: 2}, 15: {9: 2}}),
    "E8": (
        8,
        {3: 16, 5: 8, 9: 4, 15: 4, 17: 2, 23: 2, 27: 2, 29: 2},
        {3: {3: 2}, 9: {3: 4}, 15: {9: 2}, 17: {5: 4}, 27: {15: 2}},
    ),
}

# Dimension of E_4 printed in Lemmas 3.2 and 3.3 (p. 30), where the class of x5 has height 4 in both groups.
PRINTED_E4 = {"E7": 4 * 2**6, "E8": 4 * 2**7}
X5_HEIGHT = 4


def rank(rows: list[int]) -> int:
    """Rank over F_2 of rows held as bit masks."""
    pivots: dict[int, int] = {}
    for row in rows:
        while row:
            top = row.bit_length()
            if top not in pivots:
                pivots[top] = row
                break
            row ^= pivots[top]
    return len(pivots)


def factors(images: Images) -> list[Images]:
    """The images grouped so that two groups share no generator: the algebra is the tensor product of their factors."""
    groups: list[tuple[set[int], Images]] = []
    for source, image in images.items():
        used, merged = {source, *image}, {source: image}
        apart = []
        for degrees, group in groups:
            if used & degrees:
                used |= degrees
                merged = {**group, **merged}
            else:
                apart.append((degrees, group))
        groups = [*apart, (used, merged)]
    return [group for _, group in groups]


def homology(heights: dict[int, int], images: Images, shift: int) -> tuple[int, int]:
    """Dimensions of the algebra and of its homology, by Kuenneth over the independent factors of the derivation."""
    dimension = remaining = 1
    moving: set[int] = set()
    for group in factors(images):
        degrees = sorted(set(group) | {d for image in group.values() for d in image})
        total, left = factor_homology({d: heights[d] for d in degrees}, group, shift)
        dimension, remaining = dimension * total, remaining * left
        moving.update(degrees)
    inert = math.prod(h for d, h in heights.items() if d not in moving)
    return inert * dimension, inert * remaining


def factor_homology(heights: dict[int, int], images: Images, shift: int) -> tuple[int, int]:
    """Dimensions of one factor and of its homology under the derivation with these generator images."""
    degrees = list(heights)
    for source, image in images.items():
        if sum(d * e for d, e in image.items()) != source + shift:
            raise ValueError(f"the image of x{source} has the wrong degree")
    basis = list(itertools.product(*(range(heights[d]) for d in degrees)))
    index = {m: i for i, m in enumerate(basis)}

    def differential(m: Monomial) -> int:
        out = 0
        for at, degree in enumerate(degrees):
            if degree not in images or m[at] % 2 == 0:
                continue
            term = list(m)
            term[at] -= 1
            for other, power in images[degree].items():
                term[degrees.index(other)] += power
            if all(e < heights[d] for d, e in zip(degrees, term, strict=True)):
                out ^= 1 << index[tuple(term)]
        return out

    rows = [differential(m) for m in basis]
    for row in rows:
        square = 0
        while row:
            low = row & -row
            square ^= rows[low.bit_length() - 1]
            row ^= low
        if square:
            raise ValueError("the derivation does not square to zero")
    return len(basis), len(basis) - 2 * rank(rows)


def adem(a: int, b: int) -> set[tuple[int, ...]]:
    """Sq^a Sq^b for 0 < a < 2b as admissible words."""
    if not 0 < a < 2 * b:
        raise ValueError(f"Sq^{a} Sq^{b} needs no Adem relation")
    out: set[tuple[int, ...]] = set()
    for j in range(a // 2 + 1):
        if b - j - 1 >= a - 2 * j and math.comb(b - j - 1, a - 2 * j) % 2:
            out ^= {(a + b - j, j) if j else (a + b,)}
    return out


def admissible(word: tuple[int, ...]) -> set[tuple[int, ...]]:
    """A word of Steenrod squares as a sum of admissible words, each entry at least twice the next."""
    for at, (a, b) in enumerate(itertools.pairwise(word)):
        if a < 2 * b:
            out: set[tuple[int, ...]] = set()
            for middle in adem(a, b):
                out ^= admissible(word[:at] + middle + word[at + 2 :])
            return out
    return {word}


def on_x3(word: tuple[int, ...]) -> tuple[int, int] | None:
    """The value of an admissible word on x3 as (generator, power of 2), or None for zero.

    Used are Sq^1 x3 = 0, since no group here has a class of degree 4, x5 = Sq^2 x3, x9 = Sq^4 x5 and x17 = Sq^8 x9
    (Araki and Shikata 1961, Theorem 2), Sq^n y = 0 above the degree of y and Sq^n y = y^2 at it."""
    named = {(): 3, (2,): 5, (4, 2): 9, (8, 4, 2): 17}
    if word in named:
        return named[word], 1
    below = 3 + sum(word[1:])
    if word[-1] == 1 or word[0] > below:
        return None
    if word[0] < below:
        raise ValueError(f"no relation gives the value of {word} on x3")
    rest = on_x3(word[1:])
    return rest and (rest[0], 2 * rest[1])


def derived_images() -> dict[str, dict[int, int]]:
    """Q_1 = Sq^3 + Sq^2 Sq^1 on x3, x5, x9 and x17, and Sq^1 x17, which is Q_1 x15 up to Sq^2 Sq^1 x15 once
    x17 = Sq^2 x15 (Thomas 1964, Theorem 1)."""
    names = {"x3": (), "x5": (2,), "x9": (4, 2), "x17": (8, 4, 2)}
    cases = {f"Q_1 {name}": [(3, *word), (2, 1, *word)] for name, word in names.items()}
    cases["Sq^1 x17"] = [(1, 8, 4, 2)]
    out = {}
    for name, words in cases.items():
        terms: set[tuple[int, ...]] = set()
        for word in words:
            terms ^= admissible(word)
        values = [value for term in sorted(terms) if (value := on_x3(term))]
        if len(values) > 1:
            raise ValueError(f"{name} is no monomial")
        out[name] = dict(values)
    return out


def check_images(derived: dict[str, dict[int, int]]) -> None:
    """The images each group is given must be the derived ones, cut by its own heights."""
    for name, (_, heights, images) in GROUPS.items():
        for source, case in ((3, "Q_1 x3"), (5, "Q_1 x5"), (9, "Q_1 x9"), (15, "Sq^1 x17"), (17, "Q_1 x17")):
            # F_4 has x15 and no x17, so its zero on x15 is an input that the empty cut of x9^2 only repeats
            image = {d: e for d, e in derived[case].items() if e < heights.get(d, 0)}
            if source in heights and images.get(source, {}) != image:
                raise ValueError(f"the image of x{source} in {name} is not the one the Steenrod relations give")


def winding(weights: list[int]) -> int:
    """Winding number on SU(2) = S^3 of a representation with these weights; the standard one, 1 and -1, gives 1."""
    return sum(w * w for w in weights) // 2


def g2_windings() -> dict[str, int]:
    """Windings of the two generators of R(G_2) on the SU(2) of the highest root, a long one."""
    roots = [v for v in itertools.product(range(-2, 3), repeat=3) if sum(v) == 0 and sum(x * x for x in v) in {2, 6}]
    short = [v for v in roots if sum(x * x for x in v) == 2]
    long_root = (2, -1, -1)
    pair = [2 * sum(a * b for a, b in zip(v, long_root, strict=True)) // 6 for v in roots]
    pair_short = [2 * sum(a * b for a, b in zip(v, long_root, strict=True)) // 6 for v in short]
    if len(roots) != 12 or len(short) != 6:
        raise ValueError("the root system of G_2 has 12 roots, 6 of them short")
    return {"rho_7": winding([*pair_short, 0]), "rho_14": winding([*pair, 0, 0])}


def valuation(n: int, p: int) -> int:
    count = 0
    while n % p == 0:
        n, count = n // p, count + 1
    return count


def binomials() -> bool:
    """C(p^r, i) has valuation r - v_p(i): the coefficient of y^i on the scalar circle of U(p^r), Petrie 1967."""
    cases = [(2, 6), (3, 4), (5, 3), (7, 2)]
    return all(
        valuation(math.comb(p**r, i), p) == r - valuation(i, p)
        for p, top in cases
        for r in range(1, top + 1)
        for i in range(1, p**r + 1)
    )


def build() -> dict[str, object]:
    derived = derived_images()
    check_images(derived)
    groups = {}
    for name, (lie_rank, heights, images) in GROUPS.items():
        total, first = homology(heights, images, 3)
        entry = {"rank": lie_rank, "cohomology": total, "q1_homology": first}
        if name in PRINTED_E4:
            if first != PRINTED_E4[name]:
                raise ValueError(f"the Q_1 homology of {name} differs from the printed lemma")
            # E_5 is free over the powers of x5; filtering by the cofactor bounds E_6 by H(powers) times its dimension
            powers, left = homology({5: X5_HEIGHT}, {5: {5: 2}}, 5)
            entry["e6_upper_bound"] = first // powers * left
        groups[name] = entry
    heights, images = GROUPS["E8"][1], GROUPS["E8"][2]
    dropped = {
        f"x{gone}": homology(heights, {s: image for s, image in images.items() if s != gone}, 3)[1] for gone in images
    }
    return {
        "groups": groups,
        "images_from_steenrod_relations": {k: {f"x{d}": e for d, e in v.items()} for k, v in derived.items()},
        "e8_q1_homology_without_one_image": dropped,
        "g2_winding": g2_windings(),
        "su2_square_of_standard": winding([2, 0, 0, -2]),
        "petrie_binomial_valuations": binomials(),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="compare with record.json instead of writing it")
    a = ap.parse_args(argv)
    text = json.dumps(build(), indent=2, sort_keys=True) + "\n"
    if a.check:
        return 0 if RECORD.read_text(encoding="utf-8") == text else 1
    RECORD.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
