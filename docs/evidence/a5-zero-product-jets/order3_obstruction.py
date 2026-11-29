"""Order of the obstruction of a 1-jet at the class (12, 12) two-term zero pairs of A_5 with rank dmu below 32.

A 1-jet j = (x1, y1) in ker dmu extends to order 2 exactly when Q_lam(j) = 0 for every functional lam on coker dmu,
a closed condition on the vector space ker dmu; one jet that fails it shows that generic jets fail it, and every jet
extends exactly when every Q_lam vanishes. Where every Q_lam vanishes and A_j (below) vanishes identically,
extension to order 3 is the closed condition v(j) = 0, so one obstructed jet again covers generic jets. The record
decides:

- pairs: at each ordered class (12, 12) two-term pair (x0, y0) with rank dmu < 32, with its orbit pair and rank, the
  ranks of the second-order forms, and whether the fixed jet J = sum_k (k + 1) b_k over the rational basis b_k of
  ker dmu extends to order 2 and to order 3 (zero_product_jets.lifts_to_order3);
- p: at p = (e_1 + e_18, e_4 - e_23), which basis jets b_k extend to order 3, and the integers s in [-10, 10] for
  which b_1 + s b_2 extends to order 3;
- cubic: at every VB x VB pair of rank 28, where every form vanishes, write (x2, y2) = (x2p, y2p) + (a, b), with
  (x2p, y2p) a fixed solution of dmu(x2, y2) = -x1 y1 and (a, b) in ker dmu, and let pi be the projection onto
  coker dmu. The section decides whether A_j(a, b) = pi(x1 b + a y1) vanishes for every pair of basis vectors j and
  (a, b) (A_j is linear in each). If it does, the order-3 obstruction is the cubic map v(j) = pi(x1 y2p + x2p y1)
  into coker dmu. The section evaluates v on the basis jets and at 16 distinct fixed combinations, and reports the
  rank of the values, a lower bound on the number of linearly independent coordinate cubics of v. At p it also
  checks, on the basis jets and the 16 combinations, that v(j) = 0 exactly when zero_product_jets.lifts_to_order3
  accepts j.

The jets are fixed combinations; the script draws no random value.

At p the section also builds the four coordinate cubics of v as polynomials in the coordinates of ker dmu, records
their greatest common divisor (a common factor is the only way the common zero set can contain a hypersurface) and
the variables they use, and writes order3-cubics-p.sing, the Singular input that computes the dimension and
multiplicity of the ideal they generate.

Each section passes only when every row matches the README sentence it supports: the pairs table, all 36 basis jets
and the whole line at p, and coker 4, A_zero, v zero on the basis, value rank 4 and 16 of 16 obstructed at all 672
pairs.

--self-test runs three mutants, each of which must change the outcome at p: the order-3 system without the cross
terms x1 y2, x2 y1 (J then extends), the fixed jet replaced by zero (which extends trivially, so the p section
fails), and a solver that accepts every jet (the row test fails).

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/order3_obstruction.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/order3_obstruction.py \
        --out docs/evidence/a5-zero-product-jets/order3-obstruction.json
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/order3_obstruction.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

from sympy.polys.domains import QQ
from sympy.polys.rings import ring

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import zero_product_jets as zpj  # noqa: E402

RESULT = HERE / "order3-obstruction.json"
SINGULAR_INPUT = HERE / "order3-cubics-p.sing"
LINE = range(-10, 11)
Vec = zpj.Vec


def p_point() -> tuple[Vec, Vec]:
    x0: Vec = [0] * 32
    x0[1] = x0[18] = 1
    y0: Vec = [0] * 32
    y0[4], y0[23] = 1, -1
    return x0, y0


def fixed_jet(ker: list[list[Fraction]]) -> Vec:
    return [sum((Fraction(k + 1) * b[i] for k, b in enumerate(ker)), Fraction(0)) for i in range(64)]


def lifts_order2(x0: Vec, y0: Vec, jet: Vec) -> bool:
    dmu = zpj.dmu_matrix(5, x0, y0)
    quad = zpj.mul(5, jet[:32], jet[32:])
    return zpj.rank(dmu) == zpj.rank([row + [-q] for row, q in zip(dmu, quad, strict=True)])


def accept_every_jet(item: tuple[int, Vec, Vec, Vec, Vec, bool]) -> bool:
    """A self-test mutant: a solver that reports extension for every jet."""
    return True


def pair_item(item: tuple[Vec, Vec, str]) -> dict[str, Any]:
    x0, y0, mutant = item
    t = zpj.point_type((5, x0, y0))
    ker = zpj.nullspace(zpj.dmu_matrix(5, x0, y0))
    jet = fixed_jet(ker)
    solvers = {"": zpj.lifts_to_order3, "drop_cross": zpj.lifts_without_cross_terms, "accept_all": accept_every_jet}
    solver = solvers[mutant]
    return {
        "rank_dmu": t["rank_dmu"],
        "form_ranks": t["form_ranks"],
        "jet_order2": lifts_order2(x0, y0, jet),
        "jet_order3": solver((5, x0, y0, jet[:32], jet[32:], False)),
    }


def solve(m: list[list[Any]], rhs: list[Any]) -> list[Fraction]:
    reduced, pivots = zpj.rref([row + [r] for row, r in zip(m, rhs, strict=True)])
    ncols = len(m[0])
    zpj.require(ncols not in pivots, "solve: inconsistent system")
    sol = [Fraction(0)] * ncols
    for i, c in enumerate(pivots):
        sol[c] = reduced[i][-1]
    return sol


def combos(ker: list[list[Fraction]]) -> list[Vec]:
    """16 distinct fixed combinations sum_k c_(m,k) b_k with integer coefficients in [-8, 8]."""
    out: list[Vec] = []
    table = []
    for m in range(16):
        coeffs = [((k + 1) ** 2 * (m + 1) + 3 * m) % 17 - 8 for k in range(len(ker))]
        table.append(tuple(coeffs))
        row: Vec = [sum((c * b[i] for c, b in zip(coeffs, ker, strict=True)), Fraction(0)) for i in range(64)]
        out.append(row)
    zpj.require(len(set(table)) == 16 and all(any(t) for t in table), "combos: coefficient rows not distinct")
    return out


def cubic_item(item: tuple[Vec, Vec, bool]) -> dict[str, Any]:
    x0, y0, at_p = item
    dmu = zpj.dmu_matrix(5, x0, y0)
    ker = zpj.nullspace(dmu)
    coker = zpj.nullspace(zpj.transpose(dmu))

    def pi(v: Vec) -> list[Fraction]:
        return [sum((a * b for a, b in zip(lam, v, strict=True)), Fraction(0)) for lam in coker]

    a_zero = all(
        zpj.is_zero(pi([s + t for s, t in zip(zpj.mul(5, j[:32], k[32:]), zpj.mul(5, k[:32], j[32:]), strict=True)]))
        for j in ker
        for k in ker
    )

    def v(j: Vec) -> list[Fraction]:
        sol = solve(dmu, [-c for c in zpj.mul(5, j[:32], j[32:])])
        x2, y2 = sol[:32], sol[32:]
        return pi([s + t for s, t in zip(zpj.mul(5, j[:32], y2), zpj.mul(5, x2, j[32:]), strict=True)])

    points = combos(ker)
    values = [v(j) for j in points]
    out: dict[str, Any] = {
        "coker_dim": len(coker),
        "A_zero": a_zero,
        "v_zero_on_basis": all(zpj.is_zero(v(list(b))) for b in ker),
        "v_values_rank": zpj.rank(values),
        "combinations_obstructed": sum(not zpj.is_zero(val) for val in values),
    }
    if at_p:
        checked: list[Vec] = []
        for b in ker:
            row: Vec = [c for c in b]
            checked.append(row)
        checked.extend(points)
        vals = [v(j) for j in checked]
        out["v_zero_matches_solver"] = all(
            zpj.is_zero(val) == zpj.lifts_to_order3((5, x0, y0, j[:32], j[32:], False))
            for j, val in zip(checked, vals, strict=True)
        )
        out["v_zero_jets_checked"] = sum(zpj.is_zero(val) for val in vals)
    return out


def lift_item(item: tuple[Vec, Vec, Vec]) -> bool:
    x0, y0, jet = item
    return zpj.lifts_to_order3((5, x0, y0, jet[:32], jet[32:], False))


def class_pairs() -> list[tuple[str, Vec, Vec]]:
    tt = zpj.two_terms(5)
    lnull = zpj.parallel.ordered_map(zpj.left_nullity, [(5, v) for _, v in tt])
    rnull = zpj.parallel.ordered_map(zpj.right_nullity, [(5, v) for _, v in tt])
    partners = zpj.parallel.ordered_map(zpj.zero_partners, [(5, k) for k in range(len(tt))])
    out = []
    for k, ps in enumerate(partners):
        if lnull[k] != 12:
            continue
        for m in ps:
            if rnull[m] == 12:
                x, y = tt[k][1], tt[m][1]
                tag = f"{zpj.orbit_label([int(c) for c in x])} x {zpj.orbit_label([int(c) for c in y])}"
                out.append((tag, x, y))
    return out


def row_ok(tag: str, r: dict[str, Any]) -> bool:
    """The README sentence for one pair: order 3 exactly at the forms-zero VB x VB rank-28 pairs, order 2 elsewhere."""
    if all(f == 0 for f in r["form_ranks"]):
        return tag == "VB x VB" and r["rank_dmu"] == 28 and r["jet_order2"] and not r["jet_order3"]
    return not r["jet_order2"] and not r["jet_order3"]


def pairs_section() -> dict[str, Any]:
    pairs = class_pairs()
    ranks = zpj.parallel.ordered_map(zpj.pair_rank, [(5, x, y) for _, x, y in pairs])
    low = [(tag, x, y) for (tag, x, y), (r, _) in zip(pairs, ranks, strict=True) if r < 32]
    res = zpj.parallel.ordered_map(pair_item, [(x, y, "") for _, x, y in low], min_items=1)
    table: dict[str, Counter[str]] = {}
    for (tag, _, _), r in zip(low, res, strict=True):
        forms = "forms zero" if all(f == 0 for f in r["form_ranks"]) else f"forms {r['form_ranks']}"
        key = f"{tag} rank {r['rank_dmu']}"
        table.setdefault(key, Counter())[f"{forms}, J order2 {r['jet_order2']}, J order3 {r['jet_order3']}"] += 1
    at_order3 = all(all(f == 0 for f in r["form_ranks"]) and r["jet_order2"] and not r["jet_order3"] for r in res)
    return {
        "pairs_rank_below_32": len(low),
        "by_orbit_pair_and_rank": {k: dict(sorted(v.items())) for k, v in sorted(table.items())},
        "obstruction_at_order3_everywhere": at_order3,
        "pass": len(low) == 2352
        and all(row_ok(tag, r) for (tag, _, _), r in zip(low, res, strict=True))
        and sum(all(f == 0 for f in r["form_ranks"]) for r in res) == 672,
    }


def p_section(zero_jet: bool = False) -> dict[str, Any]:
    x0, y0 = p_point()
    ker = zpj.nullspace(zpj.dmu_matrix(5, x0, y0))
    jet: Vec = [Fraction(0)] * 64 if zero_jet else fixed_jet(ker)
    basis = zpj.parallel.ordered_map(lift_item, [(x0, y0, list(b)) for b in ker], min_items=1)
    line_jets = [[a + s * b for a, b in zip(ker[0], ker[1], strict=True)] for s in LINE]
    line = zpj.parallel.ordered_map(lift_item, [(x0, y0, j) for j in line_jets], min_items=1)
    return {
        "ker_dmu_dim": len(ker),
        "fixed_jet_order3": lift_item((x0, y0, jet)),
        "basis_jets_extending": [k for k, ok in enumerate(basis) if ok],
        "line_s_extending": [s for s, ok in zip(LINE, line, strict=True) if ok],
        "pass": all(basis) and all(line) and len(ker) == 36 and not lift_item((x0, y0, jet)),
    }


def cubic_section() -> tuple[dict[str, Any], str]:
    x0p, y0p = p_point()
    vbvb = [(x, y) for tag, x, y in class_pairs() if tag == "VB x VB"]
    ranks = zpj.parallel.ordered_map(zpj.pair_rank, [(5, x, y) for x, y in vbvb], min_items=1)
    items = [(x, y, x == x0p and y == y0p) for (x, y), (r, _) in zip(vbvb, ranks, strict=True) if r == 28]
    res = zpj.parallel.ordered_map(cubic_item, items, min_items=1)
    summary = Counter(
        f"coker {r['coker_dim']}, A_zero {r['A_zero']}, v zero on basis {r['v_zero_on_basis']}, "
        f"value rank {r['v_values_rank']}, obstructed {r['combinations_obstructed']} of 16"
        for r in res
    )
    at_p = [r for r, it in zip(res, items, strict=True) if it[2]]
    polys, sing = cubic_polynomials()
    return {
        "pairs": len(items),
        "summary": dict(sorted(summary.items())),
        "p": at_p[0] if at_p else None,
        "polynomials_at_p": polys,
        "pass": len(items) == 672
        and len(at_p) == 1
        and bool(at_p[0].get("v_zero_matches_solver"))
        and all(
            r["coker_dim"] == 4
            and r["A_zero"]
            and r["v_zero_on_basis"]
            and r["v_values_rank"] == 4
            and r["combinations_obstructed"] == 16
            for r in res
        ),
    }, sing


def cubic_polynomials() -> tuple[dict[str, Any], str]:
    """The four coordinate cubics of v at p in the coordinates t_k of the rational basis b_k of ker dmu.

    The particular solution of dmu(x2, y2) = -x1 y1 is the reduced-row-echelon one, linear in the right side; since
    A_j vanishes at p, v does not depend on that choice. The returned text is the Singular input (SINGULAR_INPUT
    under --out) that asks for the Krull dimension and multiplicity of the ideal they generate in the variables
    they use.
    """
    x0, y0 = p_point()
    dmu = zpj.dmu_matrix(5, x0, y0)
    ker = zpj.nullspace(dmu)
    coker = zpj.nullspace(zpj.transpose(dmu))
    ring_, *t = ring(",".join(f"t{k}" for k in range(len(ker))), QQ)

    def c(f: Any) -> Any:
        q = Fraction(f)
        return ring_(QQ(q.numerator, q.denominator))

    j = [sum((c(b[i]) * t[k] for k, b in enumerate(ker) if b[i]), ring_(0)) for i in range(64)]
    q = zpj.mul(5, j[:32], j[32:])
    reduced, pivots = zpj.rref([list(row) + [Fraction(int(i == r)) for i in range(32)] for r, row in enumerate(dmu)])
    sol = [ring_(0)] * 64
    for i, col in enumerate(pivots):
        if col < 64:
            sol[col] = sum((c(e) * -q[r] for r, e in enumerate(reduced[i][64:]) if e), ring_(0))
    w = [a + b for a, b in zip(zpj.mul(5, j[:32], sol[32:]), zpj.mul(5, sol[:32], j[32:]), strict=True)]
    v = [sum((c(lam[i]) * w[i] for i in range(32) if lam[i]), ring_(0)) for lam in coker]
    used = sorted({i for f in v for m in f.monoms() for i, e in enumerate(m) if e})
    gcd_all = v[0]
    for f in v[1:]:
        gcd_all = gcd_all.gcd(f)
    pairwise = [v[a].gcd(v[b]) == 1 for a in range(4) for b in range(a + 1, 4)]
    names = [f"t{i}" for i in used]
    sing = (
        "\n".join(
            [
                "// generated by order3_obstruction.py --out; Singular -q " + SINGULAR_INPUT.name,
                "ring r = 0, (" + ",".join(names) + "), dp;",
                "ideal I = " + ", ".join(str(f).replace("**", "^") for f in v) + ";",
                "ideal G = std(I);",
                'print("dim " + string(dim(G)) + ", mult " + string(mult(G)));',
                "quit;",
            ]
        )
        + "\n"
    )
    return {
        "homogeneous_cubics": all(sum(m) == 3 for f in v for m in f.monoms()),
        "terms": [len(f.terms()) for f in v],
        "variables_used": len(used),
        "gcd_of_all_four": str(gcd_all),
        "pairwise_coprime": all(pairwise),
        "singular_input_sha256": hashlib.sha256(sing.encode("utf-8")).hexdigest(),
    }, sing


def build() -> tuple[dict[str, Any], str]:
    cubic, sing = cubic_section()
    report: dict[str, Any] = {"pairs": pairs_section(), "p": p_section(), "cubic": cubic}
    report["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report["zero_product_jets_sha256"] = hashlib.sha256((HERE / "zero_product_jets.py").read_bytes()).hexdigest()
    return report, sing


def self_test() -> list[str]:
    failures = []
    x0, y0 = p_point()
    if not pair_item((x0, y0, "drop_cross"))["jet_order3"]:
        failures.append("the order-3 system without cross terms still obstructs the fixed jet at p")
    if p_section(zero_jet=True)["pass"]:
        failures.append("the p section passed with the zero jet in place of the fixed jet")
    if row_ok("VB x VB", pair_item((x0, y0, "accept_all"))):
        failures.append("a solver that accepts every jet passed the order-3 row test at p")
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
        print(f"order3_obstruction self-test: {3 - len(failures)} of 3 mutants changed the outcome")
        return 1 if failures else 0
    report, sing = build()
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    failed = [k for k, v in report.items() if isinstance(v, dict) and v.get("pass") is False]
    if args.check:
        same = RESULT.read_text(encoding="utf-8") == text
        same_sing = SINGULAR_INPUT.exists() and SINGULAR_INPUT.read_text(encoding="utf-8") == sing
        print("check:", "bytes equal" if same else "bytes differ")
        print("check:", SINGULAR_INPUT.name, "bytes equal" if same_sing else "bytes differ")
        return 0 if same and same_sing and not failed else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        SINGULAR_INPUT.write_text(sing, encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("pairs", "cubic")}, indent=1))
    print("failed:", ", ".join(failed) or "none")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
