"""Rank dmu by boost-ratio pair at the off-sheet VB x VB zero pairs of A_5 (ledger A5-719, pool row MATH-298).

A point of VB off both sheets is a x + c x~ for a VB two-term x on the u sheet and its twin x~ on the v sheet, with
boost ratio beta / alpha = c b / a (vb_sheet_rank.py, the boosted section). This record takes every such point of
nullity 12 (the open VB orbit; ratio +-1 gives nullity 16 and is excluded), for the ratios of vb_sheet_rank.BOOSTS,
each point once as a primitive integer vector, and every pair (P, Q) of them with P Q = 0 and null directions not
proportional, each ordered pair once. It tallies rank dmu against the ratio pair (r_P, r_Q).

Predictions, written before the first run:

- P-R1: rank dmu is a function of the ordered ratio pair: no pair (r_P, r_Q) carries two ranks.
- P-R2: rank dmu is 26 exactly when the Gaussian product r_P r_Q is a real unit (+1 or -1), and 28 otherwise.
- P-R4 (written 2026-11-29 after the first run and after the agy red-team spot check at r_P = 1 + i, before the run
  of this family): at the off-axis points a x + c1 x~1 + c2 x~2 of OFF_AXIS, built from both twins x~1, x~2 of x
  (Gaussian units b1, b2, ratio (c1 b1 + c2 b2) / a), and over all pairs of the combined point set, rank dmu is 26
  exactly when r_P r_Q = 1 and 28 otherwise.
- P-R3 (control): the two rank-26 off-sheet witnesses of vb_sheet_rank.OFF_SHEET (rows 0 and 1), which refuted
  A5-716, appear among the enumerated pairs with rank 26.

Falsifiers: P-R1 fails on one ratio pair with two ranks; P-R2 fails on a rank-26 pair whose product is not +-1 or a
rank-28 pair whose product is +-1; P-R3 fails when a witness is missing or carries another rank.

Outcome of the first run (2026-11-29): P-R1 and P-R3 hold, and P-R2 is refuted, since every pair of product -1 has
rank 28. The record states the rule found after the run, finding_rank_26_iff_product_one: rank dmu is 26 exactly
when r_P r_Q = 1, so r_Q = 1 / r_P, and 28 at every other pair. On the sheets the u ratio is 0 and the v ratio
infinite, so the opposite-sheet rule of A5-715 agrees with this rule only heuristically: along r_Q = c / r_P every c
reaches the same (0, infinity) limit, and only c = 1 gives rank 26. The section passes when the axis counts (1512
points, 108864 distinct pairs, as in the first run), P-R1, P-R3 and the rule on the axis hold and P-R2 fails;
pass_off_axis records P-R4.

--self-test runs three mutants of the separation test, each of which must report a mixed label: a constant label,
the ratio-pair label with one pair's label replaced by another pair's, and the label of r_P alone.

Every enumeration is exhaustive over the listed boosts; the script draws no random value.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_offsheet_ratio_rank.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_offsheet_ratio_rank.py \\
        --out docs/evidence/a5-zero-product-jets/vb-offsheet-ratio-rank.json
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_offsheet_ratio_rank.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import vb_sheet_rank as vsr  # noqa: E402
import zero_product_jets as zpj  # noqa: E402

RESULT = HERE / "vb-offsheet-ratio-rank.json"
# (a, c1, c2): the off-axis point (a x + c1 x~1 + c2 x~2), x on the u sheet and x~1, x~2 its two twins on the v sheet.
OFF_AXIS = ((1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (2, 1, 1), (2, 1, -1), (2, -1, 1), (2, -1, -1))
Point = tuple[int, ...]
Ratio = tuple[Fraction, Fraction]


def ratio_value(a: int, c: int, b: zpj.Gauss) -> Ratio:
    """beta / alpha = c b / a as an exact Gaussian rational (real part, imaginary part)."""
    return Fraction(c * b[0], a), Fraction(c * b[1], a)


def label(r: Ratio) -> str:
    re, im = r
    return f"{re}" if im == 0 else (f"{im}i" if re == 0 else f"{re}+{im}i")


def gauss_product(r: Ratio, s: Ratio) -> Ratio:
    return r[0] * s[0] - r[1] * s[1], r[0] * s[1] + r[1] * s[0]


def boosted_of(item: tuple[list[int], list[vsr.Elem]]) -> list[tuple[Point, Ratio]]:
    """The boosted points a x + c x~ of one u-sheet x over BOOSTS, with their exact ratios."""
    x, vb = item
    out = []
    for _, xt in vb:
        if vsr.sheet(xt) != "v" or not vsr.proportional(x, xt):
            continue
        b = vsr.twin_unit(x, xt)
        for a, c in vsr.BOOSTS:
            p = vsr.primitive([a * u + c * v for u, v in zip(x, xt, strict=True)])
            out.append((p, ratio_value(a, c, b)))
    return out


def off_axis_of(item: tuple[list[int], list[vsr.Elem]]) -> list[tuple[Point, Ratio]]:
    """The off-axis points a x + c1 x~1 + c2 x~2 of one u-sheet x over OFF_AXIS, with their exact ratios."""
    x, vb = item
    twins = [xt for _, xt in vb if vsr.sheet(xt) == "v" and vsr.proportional(x, xt)]
    zpj.require(len(twins) == 2, "off_axis_of: x does not have exactly two twins")
    (t1, t2), (b1, b2) = twins, [vsr.twin_unit(x, t) for t in twins]
    out = []
    for a, c1, c2 in OFF_AXIS:
        p = vsr.primitive([a * u + c1 * v + c2 * w for u, v, w in zip(x, t1, t2, strict=True)])
        r1, r2 = ratio_value(a, c1, b1), ratio_value(a, c2, b2)
        out.append((p, (r1[0] + r2[0], r1[1] + r2[1])))
    return out


def nullity_of(p: Point) -> int:
    return zpj.left_nullity((5, vsr.as_vec(list(p))))


def partners(item: tuple[int, list[Point]]) -> list[int]:
    """Indices j with P_i P_j = 0 and null directions not proportional, for one i."""
    i, pts = item
    x = list(pts[i])
    return [j for j, q in enumerate(pts) if zpj.is_zero(zpj.mul(5, x, list(q))) and not vsr.proportional(x, list(q))]


def points() -> tuple[list[Point], dict[Point, Ratio]]:
    vb = vsr.vb_two_terms()
    us = [(x, vb) for _, x in vb if vsr.sheet(x) == "u"]
    found = zpj.parallel.ordered_map(boosted_of, us, min_items=1) + zpj.parallel.ordered_map(
        off_axis_of, us, min_items=1
    )
    ratio_of: dict[Point, Ratio] = {}
    for chunk in found:
        for p, r in chunk:
            zpj.require(ratio_of.setdefault(p, r) == r, "boosted point with two ratios")
    pts = sorted(ratio_of)
    nul = zpj.parallel.ordered_map(nullity_of, pts, min_items=1)
    open_pts = [p for p, n in zip(pts, nul, strict=True) if n == 12]
    zpj.require(all(n in (12, 16) for n in nul), "boosted point of nullity other than 12 or 16")
    zpj.require(
        all(
            (n == 16) == (ratio_of[p] in ((Fraction(1), Fraction(0)), (Fraction(-1), Fraction(0))))
            for p, n in zip(pts, nul, strict=True)
        ),
        "nullity 16 is not exactly ratio +-1",
    )
    return open_pts, ratio_of


def pair_data() -> tuple[list[tuple[Point, Point]], list[int], dict[Point, Ratio]]:
    pts, ratio_of = points()
    found = zpj.parallel.ordered_map(partners, [(i, pts) for i in range(len(pts))], min_items=1)
    pairs = [(pts[i], pts[j]) for i, js in enumerate(found) for j in js]
    ranks = zpj.parallel.ordered_map(vsr.rank_at, [(list(p), list(q)) for p, q in pairs], min_items=1)
    zpj.require({p for pq in pairs for p in pq} == set(pts), "an open boosted point has no partner")
    return pairs, ranks, ratio_of


def build() -> dict[str, Any]:
    pairs, ranks, ratio_of = pair_data()
    pair_labels = [f"({label(ratio_of[p])}, {label(ratio_of[q])})" for p, q in pairs]
    products = [gauss_product(ratio_of[p], ratio_of[q]) for p, q in pairs]
    unit = [pr in ((Fraction(1), Fraction(0)), (Fraction(-1), Fraction(0))) for pr in products]
    product_labels = [label(pr) for pr in products]
    p_r1 = vsr.separates(pair_labels, ranks)
    p_r2 = all((r == 26) == u for r, u in zip(ranks, unit, strict=True))
    index = {pq: k for k, pq in enumerate(pairs)}
    controls = []
    for xt, yt in vsr.OFF_SHEET[:2]:
        x, y = vsr.primitive(vsr.from_terms(xt)), vsr.primitive(vsr.from_terms(yt))
        k = index.get((x, y))
        controls.append(
            {"x": list(xt), "y": list(yt), "found": k is not None, "rank_dmu": None if k is None else ranks[k]}
        )
    p_r3 = all(c["found"] and c["rank_dmu"] == 26 for c in controls)
    # Found after the run, not predicted: the reciprocal rule r_Q = 1 / r_P.
    reciprocal = [pr == (Fraction(1), Fraction(0)) for pr in products]

    def on_axis(p: Point) -> bool:
        return ratio_of[p][0] == 0 or ratio_of[p][1] == 0

    open_pts = {p for pq in pairs for p in pq}
    axis = [on_axis(p) and on_axis(q) for p, q in pairs]
    rule = [r == (26 if u else 28) for r, u in zip(ranks, reciprocal, strict=True)]
    reciprocal_rule = all(ok for ok, a in zip(rule, axis, strict=True) if a)
    p_r4 = all(ok for ok, a in zip(rule, axis, strict=True) if not a)
    counts = (
        len({p for p in open_pts if on_axis(p)}) == 1512
        and sum(axis) == 108864
        and len(open_pts) == len([p for p in ratio_of if p in open_pts])
        and len(set(pairs)) == len(pairs)
    )
    return {
        "open_boosted_points": len(open_pts),
        "open_axis_points": len({p for p in open_pts if on_axis(p)}),
        "off_axis_pairs": len(pairs) - sum(axis),
        "off_axis_rank_tally": vsr.tally(
            ["off-axis"] * (len(pairs) - sum(axis)), [r for r, a in zip(ranks, axis, strict=True) if not a]
        ),
        "counts_as_stated": counts,
        "pairs": len(pairs),
        "rank_tally": vsr.tally(["all"] * len(ranks), ranks),
        "rank_by_ratio_pair": vsr.tally(pair_labels, ranks),
        "rank_by_ratio_product": vsr.tally(product_labels, ranks),
        "ratio_pair_separates": p_r1,
        "ratio_product_separates": vsr.separates(product_labels, ranks),
        "prediction_P_R1_function_of_ratio_pair": p_r1,
        "prediction_P_R2_rank_26_iff_product_real_unit": p_r2,
        "prediction_P_R3_off_sheet_witnesses": p_r3,
        "finding_rank_26_iff_product_one": reciprocal_rule,
        "prediction_P_R4_off_axis_reciprocal_rule": p_r4,
        "controls": controls,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "vb_sheet_rank_sha256": hashlib.sha256((HERE / "vb_sheet_rank.py").read_bytes()).hexdigest(),
        "zero_product_jets_sha256": hashlib.sha256((HERE / "zero_product_jets.py").read_bytes()).hexdigest(),
        "pass": bool(pairs) and counts and p_r1 and p_r3 and reciprocal_rule and not p_r2,
        "pass_off_axis": p_r4,
    }


def self_test() -> list[str]:
    pairs, ranks, ratio_of = pair_data()
    failures = []
    zpj.require(len(set(ranks)) > 1, "self-test: one rank only, so no mutant can mix")
    if vsr.separates(["one"] * len(ranks), ranks):
        failures.append("a constant label separated the ranks")
    labels = [f"({label(ratio_of[p])}, {label(ratio_of[q])})" for p, q in pairs]
    other = next(k for k, r in enumerate(ranks) if r != ranks[0])
    swapped = list(labels)
    swapped[0] = labels[other]
    if vsr.separates(swapped, ranks) and labels[0] != labels[other]:
        failures.append("the ratio-pair label with one pair's label replaced still separated the ranks")
    if vsr.separates([label(ratio_of[p]) for p, _ in pairs], ranks):
        failures.append("the ratio of the first factor alone separated the ranks")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        failures = self_test()
        for line in failures:
            print("FAIL", line)
        print(f"vb_offsheet_ratio_rank self-test: {3 - len(failures)} of 3 mutants were rejected")
        return 1 if failures else 0
    report = build()
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    if args.check:
        same = RESULT.read_text(encoding="utf-8") == text
        print("check:", "bytes equal" if same else "bytes differ")
        return 0 if same and report["pass"] else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if not k.startswith("rank_by_ratio_pair")}, indent=1))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
