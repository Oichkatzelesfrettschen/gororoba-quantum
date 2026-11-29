"""Sheets of the VB factors decide rank dmu on the non-proportional VB x VB zero pairs of A_5.

In the split coordinates of zero_product_jets (u in C^7, mu, v in C^7), a point of VB = V n B9 has mu = 0 and
(u, v) = (alpha w, beta w) with w a null vector, so it carries the boost ratio alpha : beta. A two-term element of VB
lies on one sheet, u = 0 or v = 0. The record decides:

- annihilators: ker L_y = ker R_y at every VB two-term y, so dim (ker L_x n ker L_y) at a pair restates
  32 - rank dmu (result 7 of the README) and is no separate invariant;
- pairs: at the 1344 non-proportional VB x VB two-term zero pairs, the sheet of each factor is bit 3 of its low
  index, and rank dmu is 28 exactly when the two sheets agree and 26 when they differ;
- boosted: for each VB two-term x on the u sheet and its twin x~ (the VB two-term on the v sheet with a
  proportional null direction, split(x~) on v equal to b split(x) on u for a Gaussian unit b), each (a, c) of BOOSTS
  and each VB two-term y with x y = x~ y = 0 and a null direction not proportional to that of x, the point
  a x + c x~ lies in VB off both sheets with ratio beta / alpha = c b / a. Each boosted point is kept once, as a
  primitive integer vector, and each (point, partner) pair once. The section tallies rank dmu by the ratio and by
  the left nullity of the boosted point, and states the outcome of predictions P-S1 (b) (rank 26 at every boosted
  pair; refuted) and P-S2 (rank 26 exactly at ratio +-1) of PREDICTIONS.md. Ratio +-1 is alpha^2 = beta^2, the
  closure stratum N_+ or N_- of nullity 16 (the strata-regularity table); the section passes when ratio +-1 is
  exactly nullity 16 with rank 26 and every boosted point of nullity 12, in the open VB orbit, gives rank 28;
- off_sheet: three zero pairs with both factors off their sheets and of nullity 12 (the open VB orbit). Two have
  rank 26 with non-proportional null directions, against the rule "rank 26 exactly on opposite sheets" of ledger
  A5-716; the third has proportional null directions and rank 24;
- controls: the sign product s t of the two factors mixes the ranks under the same separation test (known-bad).

--self-test runs three mutants of the separation test, each of which must report a mixed label: a constant label,
the sheet label with one pair's sheet flipped, and bit 2 in place of bit 3.

Every arc of the record is exhaustive over the two-term elements; the script draws no random value.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_sheet_rank.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_sheet_rank.py \
        --out docs/evidence/a5-zero-product-jets/vb-sheet-rank.json
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_sheet_rank.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from collections.abc import Hashable, Sequence
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import zero_product_jets as zpj  # noqa: E402

RESULT = HERE / "vb-sheet-rank.json"
# (a, c): the boosted point a x + c x~.
BOOSTS = ((1, 1), (1, -1), (1, 2), (1, -2), (1, 3), (1, -3), (2, 1), (2, -1), (3, 1), (3, -1))
Key = tuple[int, int, int]
Elem = tuple[Key, list[int]]


def ints(v: Sequence[Any]) -> list[int]:
    return [int(c) for c in v]


def as_vec(v: Sequence[int]) -> zpj.Vec:
    out: zpj.Vec = [c for c in v]
    return out


def sheet(v: Sequence[int]) -> str:
    """'u' or 'v' for a point of VB on one sheet, 'boosted' when both halves of the split coordinates are nonzero."""
    z = zpj.split_coordinates(v)
    u_zero = all(c == (0, 0) for c in z[:7])
    v_zero = all(c == (0, 0) for c in z[8:])
    zpj.require(not (u_zero and v_zero), "sheet: zero point")
    return "v" if u_zero else ("u" if v_zero else "boosted")


def proportional(x: Sequence[int], y: Sequence[int]) -> bool:
    return zpj.vb_pair_invariants(x, y).startswith("proportional=True")


def vb_two_terms() -> list[Elem]:
    terms = [(key, ints(v)) for key, v in zpj.two_terms(5)]
    nullities = zpj.parallel.ordered_map(zpj.left_nullity, [(5, as_vec(v)) for _, v in terms], min_items=1)
    return [(key, v) for (key, v), n in zip(terms, nullities, strict=True) if n == 12 and zpj.orbit_label(v) == "VB"]


def primitive(v: Sequence[int]) -> tuple[int, ...]:
    """v divided by the gcd of its entries, signed so that its first nonzero entry is positive."""
    g = math.gcd(*v)
    lead = next(c for c in v if c)
    s = g if lead > 0 else -g
    return tuple(c // s for c in v)


def kernels_equal(item: tuple[int, list[int]]) -> bool:
    n, v = item
    a, b = zpj.nullspace(zpj.left_matrix(n, v)), zpj.nullspace(zpj.right_matrix(n, v))
    return zpj.rank(a) == zpj.rank(b) == zpj.rank(a + b)


def rank_at(item: tuple[list[int], list[int]]) -> int:
    x, y = item
    zpj.require(zpj.is_zero(zpj.mul(5, x, y)), "rank_at: not a zero pair")
    return zpj.pair_rank((5, as_vec(x), as_vec(y)))[0]


def separates(labels: Sequence[Hashable], ranks: Sequence[int]) -> bool:
    by: dict[Hashable, set[int]] = {}
    for lab, r in zip(labels, ranks, strict=True):
        by.setdefault(lab, set()).add(r)
    return all(len(v) == 1 for v in by.values())


def tally(labels: Sequence[Hashable], ranks: Sequence[int]) -> dict[str, dict[str, int]]:
    out: dict[str, Counter[int]] = {}
    for lab, r in zip(labels, ranks, strict=True):
        out.setdefault(str(lab), Counter())[r] += 1
    return {k: {str(r): c for r, c in sorted(v.items())} for k, v in sorted(out.items())}


def zero_partners(item: tuple[int, list[Elem]]) -> list[int]:
    """Indices j of vb with vb[i] vb[j] = 0 and null directions not proportional, for one i."""
    i, vb = item
    x = vb[i][1]
    return [j for j, (_, y) in enumerate(vb) if zpj.is_zero(zpj.mul(5, x, y)) and not proportional(x, y)]


def pair_data() -> tuple[list[tuple[Elem, Elem]], list[int]]:
    vb = vb_two_terms()
    found = zpj.parallel.ordered_map(zero_partners, [(i, vb) for i in range(len(vb))], min_items=1)
    pairs = [(vb[i], vb[j]) for i, js in enumerate(found) for j in js]
    ranks = zpj.parallel.ordered_map(rank_at, [(a[1], b[1]) for a, b in pairs], min_items=1)
    return pairs, ranks


def pairs_section(pairs: list[tuple[Elem, Elem]], ranks: list[int]) -> dict[str, Any]:
    same = ["same" if sheet(a[1]) == sheet(b[1]) else "opposite" for a, b in pairs]
    bit3 = {(sheet(e[1]), bool(e[0][0] & 8)) for p in pairs for e in p}
    signs = [a[0][2] * b[0][2] for a, b in pairs]
    sheet_is_bit3 = bit3 == {("u", False), ("v", True)}
    sep = separates(same, ranks)
    expected = tally(same, ranks) == {"opposite": {"26": 672}, "same": {"28": 672}}
    return {
        "pairs": len(pairs),
        "rank_by_sheets": tally(same, ranks),
        "sheet_bit3_pairs": sorted([s, b] for s, b in bit3),
        "sheet_is_bit3_of_low_index": sheet_is_bit3,
        "sheets_separate": sep,
        "sign_product_rank": tally(signs, ranks),
        "sign_product_separates": separates(signs, ranks),
        "pass": len(pairs) == 1344 and sep and expected and sheet_is_bit3 and not separates(signs, ranks),
    }


def twin_unit(x: Sequence[int], xt: Sequence[int]) -> zpj.Gauss:
    """The Gaussian unit b with split(x~) on the v sheet equal to b times split(x) on the u sheet."""
    zpj.require(sheet(x) == "u" and sheet(xt) == "v", "twin_unit: x must lie on the u sheet and x~ on the v sheet")
    zx, zt = zpj.split_coordinates(x), zpj.split_coordinates(xt)
    ax, at = zx[:7], zt[8:]
    p = next(i for i in range(7) if ax[i] != (0, 0))
    units = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    found = [b for b in units if all(zpj.gmul(b, ax[i]) == at[i] for i in range(7))]
    zpj.require(len(found) == 1 and ax[p] != (0, 0), "twin_unit: twin is not a unit multiple")
    return found[0]


def ratio_label(a: int, c: int, b: zpj.Gauss) -> str:
    """The ratio beta / alpha = c b / a of the boosted point a x + c x~ (x on the u sheet), as a Gaussian rational."""
    re, im = Fraction(c * b[0], a), Fraction(c * b[1], a)
    return f"{re}" if im == 0 else (f"{im}i" if re == 0 else f"{re}+{im}i")


Boost = tuple[tuple[int, ...], str, list[list[int]]]


def boosts_of(item: tuple[list[int], list[Elem]]) -> tuple[int, list[Boost]]:
    """For one VB two-term x on the u sheet: its twin count and each (boosted point, ratio, partners) of BOOSTS."""
    x, vb = item
    twins, out = 0, []
    for _, xt in vb:
        if sheet(xt) != "v" or not proportional(x, xt):
            continue
        twins += 1
        b = twin_unit(x, xt)
        partners = [
            y
            for _, y in vb
            if zpj.is_zero(zpj.mul(5, x, y)) and zpj.is_zero(zpj.mul(5, xt, y)) and not proportional(x, y)
        ]
        for a, c in BOOSTS:
            xb = primitive([a * p + c * q for p, q in zip(x, xt, strict=True)])
            zpj.require(zpj.orbit_label(list(xb)) == "VB" and sheet(xb) == "boosted", "boosted point left VB")
            out.append((xb, ratio_label(a, c, b), partners))
    return twins, out


def boosted_section() -> dict[str, Any]:
    """Distinct (boosted point, partner) pairs, each boosted point written once with x on the u sheet."""
    vb = vb_two_terms()
    ratio_of: dict[tuple[int, ...], str] = {}
    partners_of: dict[tuple[int, ...], list[list[int]]] = {}
    found = zpj.parallel.ordered_map(boosts_of, [(x, vb) for _, x in vb if sheet(x) == "u"], min_items=1)
    twins = sum(t for t, _ in found)
    for _, boosts in found:
        for xb, label, partners in boosts:
            zpj.require(ratio_of.setdefault(xb, label) == label, "boosted point with two ratios")
            known = partners_of.setdefault(xb, [])
            known.extend(y for y in partners if y not in known)
    points = sorted(ratio_of)
    nullity = dict(
        zip(
            points,
            zpj.parallel.ordered_map(zpj.left_nullity, [(5, as_vec(list(p))) for p in points], min_items=1),
            strict=True,
        )
    )
    items = [(list(p), y) for p in points for y in partners_of[p]]
    labels = [f"{ratio_of[tuple(p)]} nullity {nullity[tuple(p)]}" for p, _ in items]
    ranks = zpj.parallel.ordered_map(rank_at, items, min_items=1)
    unit = [ratio_of[tuple(p)] in ("1", "-1") for p, _ in items]
    nul = [nullity[tuple(p)] for p, _ in items]
    p_m1b = all(r == 26 for r in ranks)
    p_m2 = all((r == 26) == u for r, u in zip(ranks, unit, strict=True))
    unit_is_16 = all((n == 16) == u and n in (12, 16) for n, u in zip(nul, unit, strict=True))
    open_28 = all(r == 28 for r, n in zip(ranks, nul, strict=True) if n == 12)
    unit_26 = all(r == 26 for r, u in zip(ranks, unit, strict=True) if u)
    return {
        "twin_pairs": twins,
        "boosted_points": len(points),
        "boosted_pairs": len(items),
        "rank_by_ratio": tally(labels, ranks),
        "prediction_P_S1b_rank_26_everywhere": p_m1b,
        "prediction_P_S2_rank_26_iff_ratio_plus_minus_1": p_m2,
        "ratio_plus_minus_1_is_nullity_16": unit_is_16,
        "open_orbit_rank_28": open_28,
        "pass": bool(items) and unit_is_16 and open_28 and unit_26 and any(unit) and not all(unit),
    }


# Pairs with both factors off their sheets, in the open VB orbit (ledger A5-716, refuted by the first two).
OFF_SHEET = (
    ((1, 1, 9, 1, 18, 1, 26, 1), (4, 1, 12, -1, 23, -1, 31, 1)),
    ((1, 1, 9, 1, 18, 1, 26, 1), (5, 1, 13, -1, 22, 1, 30, -1)),
    ((1, 1, 9, 1, 18, 1, 26, 1), (1, 1, 9, -1, 18, 1, 26, -1)),
)


def from_terms(terms: Sequence[int]) -> list[int]:
    v = [0] * 32
    for k in range(0, len(terms), 2):
        v[terms[k]] = terms[k + 1]
    return v


def off_sheet_row(item: tuple[Sequence[int], Sequence[int]]) -> dict[str, Any]:
    xt, yt = item
    x, y = from_terms(xt), from_terms(yt)
    zpj.require(zpj.is_zero(zpj.mul(5, x, y)), "off_sheet: not a zero pair")
    return {
        "x": list(xt),
        "y": list(yt),
        "sheets": [sheet(x), sheet(y)],
        "orbit_labels": [zpj.orbit_label(x), zpj.orbit_label(y)],
        "left_nullities": [zpj.left_nullity((5, as_vec(x))), zpj.left_nullity((5, as_vec(y)))],
        "proportional": proportional(x, y),
        "rank_dmu": rank_at((x, y)),
    }


def off_sheet_section() -> dict[str, Any]:
    rows = zpj.parallel.ordered_map(off_sheet_row, list(OFF_SHEET), min_items=1)
    open_pairs = all(r["sheets"] == ["boosted", "boosted"] and r["left_nullities"] == [12, 12] for r in rows)
    return {
        "rows": rows,
        "opposite_sheet_rule_refuted": any(r["rank_dmu"] == 26 and not r["proportional"] for r in rows),
        "pass": open_pairs and [r["rank_dmu"] for r in rows] == [26, 26, 24],
    }


def build() -> dict[str, Any]:
    vb = vb_two_terms()
    eq = zpj.parallel.ordered_map(kernels_equal, [(5, v) for _, v in vb], min_items=1)
    report: dict[str, Any] = {
        "annihilators": {"vb_two_terms": len(vb), "ker_L_equals_ker_R": sum(eq), "pass": all(eq) and len(vb) == 168}
    }
    pairs, ranks = pair_data()
    report["pairs"] = pairs_section(pairs, ranks)
    report["boosted"] = boosted_section()
    report["off_sheet"] = off_sheet_section()
    report["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report["zero_product_jets_sha256"] = hashlib.sha256((HERE / "zero_product_jets.py").read_bytes()).hexdigest()
    return report


def self_test() -> list[str]:
    pairs, ranks = pair_data()
    failures = []
    if separates(["one"] * len(ranks), ranks):
        failures.append("a constant label separated the ranks")
    flipped = ["same" if sheet(a[1]) == sheet(b[1]) else "opposite" for a, b in pairs]
    flipped[0] = "opposite" if flipped[0] == "same" else "same"
    if separates(flipped, ranks):
        failures.append("the sheet label with one pair flipped still separated the ranks")
    bit2 = [bool((a[0][0] ^ b[0][0]) & 4) for a, b in pairs]
    if separates(bit2, ranks):
        failures.append("bit 2 of i xor k separated the ranks")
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
        print(f"vb_sheet_rank self-test: {3 - len(failures)} of 3 mutants were rejected")
        return 1 if failures else 0
    report = build()
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    failed = [k for k, v in report.items() if isinstance(v, dict) and v.get("pass") is False]
    if args.check:
        same = RESULT.read_text(encoding="utf-8") == text
        print("check:", "bytes equal" if same else "bytes differ")
        return 0 if same and not failed else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps({k: v for k, v in report["boosted"].items()}, indent=1))
    print("failed:", ", ".join(failed) or "none")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
