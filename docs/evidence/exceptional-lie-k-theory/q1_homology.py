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
