"""Independence of the 17 selected Iso -> N- weight Pfaffian classes in I/mI (ledger row A5-733).

In A_K = Q(i)[s1..s9] / (J0 + (s2^K)), with J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9) the retained germ, every raw
4-Pfaffian of the weight-slice Schur form W is homogeneous for the torus weights (1, 0, 3, 2, 2, 1, 4, 4, 3), so the
image of J0 + m I is graded with finite-dimensional pieces (s2 has weight 0 and the truncation bounds its powers).
In each weight d this program spans the image of J0 + m I by the products mu PF_q (mu a monomial in m) and mu Q (Q
the quadric) of weight d, and counts the selected Pfaffians of weight d that stay independent modulo that span, by
exact ranks over Q(i) (python-flint fmpq_mat on the real form [[Re, -Im], [Im, Re]], whose rank is twice the Q(i)
rank).

A constant relation among the 17 classes in I/mI of the local ring at the origin is a relation in Q(i)[s1..s9]
modulo J0 + m I (clear the unit U = u + U1 with U1 in m, since U1 f lies in m I), and its image in A_K still lies in
the image of J0 + m I; so 17 independent images at one K prove the 17 classes independent (predictions I1 to I3).

The germ is read from the certified J_g of unit.txt (A5-731) and must equal s4, s7, s8 and the quadric up to
scalars.

--write writes independence.json; --check recomputes it and compares bytes; --self-test requires three controls to
fail: one selected Pfaffian replaced by the sum of two others, or by (1 + s2) times another (congruent to it modulo
m I, so the J0 + m I rows decide), each losing exactly one class at K = 3; and a changed quadric coefficient refused
by the germ check.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Any

import flint

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check_column as cc  # noqa: E402

RESULT = HERE / "independence.json"
LEVELS = (1, 2, 3, 4)
VARIABLES = ("s1", "s2", "s3", "s5", "s6", "s9")
WEIGHTS = {"s1": 1, "s2": 0, "s3": 3, "s5": 2, "s6": 1, "s9": 3}
ZEROED = ("s4", "s7", "s8", "v")
INDEX = {name: k for k, name in enumerate(cc.NAMES)}
Poly = dict[tuple[int, ...], tuple[Fraction, Fraction]]
QUADRIC: Poly = {
    (0, 0, 0, 2, 0, 0): (Fraction(1), Fraction(0)),
    (0, 0, 1, 0, 1, 0): (Fraction(4), Fraction(0)),
    (1, 0, 0, 0, 0, 1): (Fraction(4), Fraction(0)),
}


def reduce(g: Any, level: int) -> Poly:
    """The image in A_K: s4 = s7 = s8 = 0, powers of s2 below K."""
    out: dict[tuple[int, ...], tuple[Fraction, Fraction]] = {}
    for part, imaginary in ((g.re, False), (g.im, True)):
        for exponents, coefficient in part.to_dict().items():
            if any(int(exponents[INDEX[name]]) for name in ZEROED):
                continue
            mono = tuple(int(exponents[INDEX[name]]) for name in VARIABLES)
            if mono[1] >= level:
                continue
            re, im = out.get(mono, (Fraction(0), Fraction(0)))
            value = Fraction(int(coefficient.p), int(coefficient.q))
            out[mono] = (re, im + value) if imaginary else (re + value, im)
    return {m: c for m, c in out.items() if c != (Fraction(0), Fraction(0))}


def weight(mono: tuple[int, ...]) -> int:
    return sum(e * WEIGHTS[name] for e, name in zip(mono, VARIABLES, strict=True))


def times(p: Poly, mono: tuple[int, ...], level: int) -> Poly:
    out: Poly = {}
    for m, c in p.items():
        n = tuple(a + b for a, b in zip(m, mono, strict=True))
        if n[1] < level:
            out[n] = c
    return out


def monomials(d: int, level: int) -> list[tuple[int, ...]]:
    if d < 0:
        return []
    ranges = (range(d + 1), range(level), range(d // 3 + 1), range(d // 2 + 1), range(d + 1), range(d // 3 + 1))
    return [e for e in product(*ranges) if weight(e) == d]


def rank(rows: list[Poly], basis: list[tuple[int, ...]]) -> int:
    if not rows:
        return 0
    column = {m: j for j, m in enumerate(basis)}
    n, w = len(rows), len(basis)
    matrix = flint.fmpq_mat(2 * n, 2 * w)
    for i, row in enumerate(rows):
        for mono, (re, im) in row.items():
            j = column[mono]
            fr, fi = flint.fmpq(re.numerator, re.denominator), flint.fmpq(im.numerator, im.denominator)
            matrix[i, j] = fr
            matrix[i, w + j] = -fi
            matrix[n + i, j] = fi
            matrix[n + i, w + j] = fr
    return int(matrix.rank()) // 2


def images(level: int) -> tuple[dict[int, tuple[Poly, int]], list[int]]:
    """The nonzero images of the 126 Pfaffians with their weights, and the selected indices; refuses an
    inhomogeneous image."""
    data = cc.read_script()
    forms = cc.schur_forms(data)
    selected = [int(q) for q in json.loads(cc.RECORD.read_text(encoding="utf-8"))["selected_weight"]]
    out: dict[int, tuple[Poly, int]] = {}
    for a in range(1, 127):
        p = reduce(cc.pf4(forms["W"], cc.QUADRUPLES[a - 1]), level)
        if p:
            weights = {weight(m) for m in p}
            if len(weights) != 1:
                raise ValueError(f"PF_{a} is inhomogeneous in A_{level}: weights {sorted(weights)}")
            out[a] = (p, weights.pop())
    return out, selected


def piece(item: tuple[int, int, list[Poly], dict[int, tuple[Poly, int]]]) -> dict[str, int]:
    """Independent selected classes of weight d modulo the weight-d span of the image of J0 + m I."""
    level, d, chosen, raw = item
    rows: list[Poly] = []
    for p, w in raw.values():
        rows += [times(p, mono, level) for mono in monomials(d - w, level) if any(mono)]
    rows += [times(QUADRIC, mono, level) for mono in monomials(d - 4, level)]
    rows = [r for r in rows if r]
    basis = sorted({m for r in rows + chosen for m in r})
    span = rank(rows, basis)
    return {"weight": d, "selected": len(chosen), "independent": rank(rows + chosen, basis) - span, "basis": len(basis)}


def germ_problems(quadric: Poly) -> list[str]:
    """The germ this program uses must be the certified J_g of unit.txt (A5-731 proves J_g = J0 both ways): three
    generators that are s4, s7, s8 up to a scalar and one that is the quadric up to a scalar."""
    unit = cc.read_records(cc.UNIT.read_text(encoding="utf-8"), "unit")
    generators = list(unit["JG"].values())
    linear, quadratic = [], []
    for g in generators:
        terms = {**{e: c for e, c in g.re.to_dict().items()}, **{}}
        imag = g.im.to_dict()
        monos = set(terms) | set(imag)
        if len(monos) == 1:
            (e,) = monos
            names = [cc.NAMES[i] for i, x in enumerate(e) if int(x)]
            if sum(int(x) for x in e) == 1:
                linear.append(names[0])
                continue
        quadratic.append(g)
    problems = []
    if sorted(linear) != ["s4", "s7", "s8"] or len(quadratic) != 1:
        return [f"the certified germ has linear generators {sorted(linear)} and {len(quadratic)} others"]
    image = reduce(quadratic[0], 10**6)
    ratios = {image[m][0] / quadric[m][0] if m in quadric and quadric[m][0] else None for m in image}
    if set(image) != set(quadric) or len(ratios) != 1 or None in ratios or any(c[1] for c in image.values()):
        problems.append("the certified quadric differs from the one this program uses")
    return problems


def level_record(
    level: int, replace: tuple[int, int, int] | None = None, lift: tuple[int, int] | None = None
) -> dict[str, Any]:
    """replace = (k, a, b): the k-th selected Pfaffian is replaced by the sum of the a-th and b-th; lift = (k, j): the
    k-th is replaced by (1 + s2) times the j-th, congruent to the j-th modulo m I (the two controls)."""
    raw, selected = images(level)
    chosen = {a: raw[a] for a in selected if a in raw}
    if lift is not None:
        k, j = (selected[i] for i in lift)
        pj = raw[j][0]
        shifted = times(pj, (0, 1, 0, 0, 0, 0), level)
        total = dict(pj)
        for m, c in shifted.items():
            re, im = total.get(m, (Fraction(0), Fraction(0)))
            total[m] = (re + c[0], im + c[1])
        chosen[k] = ({m: c for m, c in total.items() if c != (Fraction(0), Fraction(0))}, raw[j][1])
    if replace is not None:
        k, a, b = (selected[i] for i in replace)
        pa, pb = raw[a][0], raw[b][0]
        total = {m: (pa.get(m, (Fraction(0), Fraction(0)))[0] + pb.get(m, (Fraction(0), Fraction(0)))[0],
                     pa.get(m, (Fraction(0), Fraction(0)))[1] + pb.get(m, (Fraction(0), Fraction(0)))[1])
                 for m in set(pa) | set(pb)}  # fmt: skip
        chosen[k] = ({m: c for m, c in total.items() if c != (Fraction(0), Fraction(0))}, raw[a][1])
    by_weight: dict[int, list[Poly]] = {}
    for p, w in chosen.values():
        by_weight.setdefault(w, []).append(p)
    pieces = cc.ordered_map(piece, [(level, d, ps, raw) for d, ps in sorted(by_weight.items())], min_items=2)
    return {
        "K": level,
        "vanishing_selected": [a for a in selected if a not in raw],
        "pieces": pieces,
        "independent": sum(p["independent"] for p in pieces),
    }


def build() -> dict[str, Any]:
    levels = cc.ordered_map(level_record, list(LEVELS), min_items=2)
    return {
        "schema": "a5-iso-class-independence-v1",
        "selected": 17,
        "levels": levels,
        "proved_at": [r["K"] for r in levels if r["independent"] == 17],
    }


def self_test() -> None:
    clean = level_record(3)
    if clean["independent"] != 17:
        raise AssertionError("the clean count at K = 3 is not 17")
    # Three selected Pfaffians of one weight; the first is replaced by the sum of the other two.
    raw, selected = images(3)
    same: dict[int, list[int]] = {}
    for i, a in enumerate(selected):
        if a in raw:
            same.setdefault(raw[a][1], []).append(i)
    group = next(ids for ids in same.values() if len(ids) >= 3)
    tampered = level_record(3, replace=(group[0], group[1], group[2]))
    if tampered["independent"] != 16:
        raise AssertionError(f"control 1: a dependent replacement left {tampered['independent']} independent")
    lifted = level_record(3, lift=(group[0], group[1]))
    if lifted["independent"] != 16:
        raise AssertionError(f"control 2: (1 + s2) PF_j in place of PF_k left {lifted['independent']} independent")
    if germ_problems(QUADRIC):
        raise AssertionError(f"the certified germ differs: {germ_problems(QUADRIC)}")
    changed = {**QUADRIC, (1, 0, 0, 0, 0, 1): (Fraction(3), Fraction(0))}
    if not germ_problems(changed):
        raise AssertionError("control 3: a changed quadric coefficient passes the germ check")
    print("self-test: 3 controls rejected (dependent sum, congruence modulo m I, changed quadric)")


def render(record: dict[str, Any]) -> str:
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    germ = germ_problems(QUADRIC)
    if germ:
        print("PROBLEM", *germ, file=sys.stderr)
        return 1
    record = build()
    if 3 not in record["proved_at"]:
        print("independence fails at K = 3", file=sys.stderr)
        return 1
    text = render(record)
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
        print(f"wrote {RESULT.name}")
        return 0
    if RESULT.read_text(encoding="utf-8") != text:
        print("independence.json differs from the recomputed record", file=sys.stderr)
        return 1
    print("independence.json reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
