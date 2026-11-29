"""Cross-check of arc valuation jumps from zero_product_jets.py against the surreal_algebra_py binding.

An arc x(t) = sum_i x_i t^i, y(t) = sum_j y_j t^j of A_n over Q[t] has product coefficients
c_m = sum_(i + j = m) x_i y_j. This script computes them with zero_product_jets.mul, which is the cd_core sign table.
The valuation jump v(x y) - v(x) - v(y) is the least m with c_m != 0 minus the least orders of x and y, and it is
infinite when every c_m vanishes. The gororoba-open module surreal_algebra_py (a PyO3 binding of the surreal_algebra
crate) holds each coordinate as an exact HahnSeries over Q. It computes the same jump through hahn_cd_multiply and the
coordinate valuation (valuation_jump), and the record compares the two on every arc.

The record decides:

- convention: hahn_cd_multiply on constant basis elements equals zero_product_jets.mul on every basis pair at n = 4
  and 5 (the declared map of the binding onto cd_core);
- points: at the A_4 two-term zero pair, at the five A_5 class representatives of result.json and at two pairs with
  nonzero product, the arc families below, each with its jump tally and its count of disagreements:
  constant (x0, y0); annihilator (x0, y0 + t w) for a basis w of ker L_x0 and (x0 + t u, y0) for a basis u of
  ker R_y0; basis_tangent (x0 + t e_k, y0) and (x0, y0 + t e_k) for every k; kernel_jet (x0 + t a, y0 + t b) for a
  basis (a, b) of ker dmu, and pair_jet for the sums of consecutive basis jets; and at p = (e_1 + e_18, e_4 - e_23)
  derivation_flow, the degree-3 truncation of exp(t D) applied to x0 and y0 for each of the 21 octonion derivations
  D_(e_a, e_b), acting blockwise.

Predictions, written before the first run: every arc agrees; constant and annihilator arcs at a zero pair are
infinite; a basis tangent has jump 1 or infinite; a kernel or pair jet has jump at least 2; a derivation flow has
jump at least 4, since by the Leibniz rule c_m = D^m (x0 y0) / m! = 0 for m <= 3; and a pair with nonzero product
has jump 0.

Every arc is built deterministically; the script draws no random value.

--self-test runs three mutants, each of which must produce a disagreement: a reference sign table with one negated
entry, a reference jump one larger than computed, and binding coordinates truncated at precision 2, which turn an
infinite jump into an "at_least" bound.

The binding is a compiled extension (docs/PYTHON.md, "Rust extension surreal_algebra_py"). SURREAL_ALGEBRA_PY_DIR,
when set, names the directory that holds it. When no module of that name exists, every mode prints a skipped: line
and exits 77; a module that exists but fails to import, or that is not a compiled extension, stops the run with an
error. The record carries the sha256 of the loaded extension, so --check fails against any other build and names the
two digests; a rebuild is accepted by regenerating the record with --out after --self-test passes.

Binding coordinates are exact Hahn series (no precision argument), so an exact-zero product reads as an infinite
jump; any finite precision censors it to an "at_least" bound, which is what the precision-2 mutant exploits.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/valuation_jump_crosscheck.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/valuation_jump_crosscheck.py \
        --out docs/evidence/a5-zero-product-jets/valuation-jump-crosscheck.json
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/valuation_jump_crosscheck.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.machinery
import json
import math
import os
import sys
from fractions import Fraction
from pathlib import Path
from types import ModuleType
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_BINDING_DIR = os.environ.get("SURREAL_ALGEBRA_PY_DIR")
if _BINDING_DIR:
    sys.path.insert(0, _BINDING_DIR)

import zero_product_jets as zpj  # noqa: E402

RESULT = HERE / "valuation-jump-crosscheck.json"
SKIP = 77
Vec = list[Fraction]
Arc = list[Vec]
Jump = tuple[str, ...] | tuple[str, int]
Item = tuple[int, Arc, Arc, tuple[int, int] | None, bool, int | None]

# (name, n, x0 support, y0 support) with support entries (index, sign).
ZERO_POINTS: list[tuple[str, int, list[tuple[int, int]], list[tuple[int, int]]]] = [
    ("A4 (e_1 + e_10, e_4 - e_15)", 4, [(1, 1), (10, 1)], [(4, 1), (15, -1)]),
    ("A5 (4, 4) (e_1 + e_26, e_2 + e_25)", 5, [(1, 1), (26, 1)], [(2, 1), (25, 1)]),
    ("A5 (4, 12) (e_1 + e_26, e_3 + e_24)", 5, [(1, 1), (26, 1)], [(3, 1), (24, 1)]),
    ("A5 (8, 8) (e_1 + e_10, e_4 - e_15)", 5, [(1, 1), (10, 1)], [(4, 1), (15, -1)]),
    ("A5 (12, 4) (e_1 + e_24, e_2 + e_27)", 5, [(1, 1), (24, 1)], [(2, 1), (27, 1)]),
    ("A5 (12, 12) p = (e_1 + e_18, e_4 - e_23)", 5, [(1, 1), (18, 1)], [(4, 1), (23, -1)]),
]
NONZERO_POINTS: list[tuple[str, int, list[tuple[int, int]], list[tuple[int, int]]]] = [
    ("A5 (e_0, e_0)", 5, [(0, 1)], [(0, 1)]),
    ("A5 (e_1 + e_26, e_1 + e_26)", 5, [(1, 1), (26, 1)], [(1, 1), (26, 1)]),
]
P_NAME = ZERO_POINTS[-1][0]
MUTANT_FLIP = (1, 4)


def binding() -> ModuleType | None:
    """The compiled binding, None when it is absent; a present but broken or pure-Python module is an error."""
    try:
        module = importlib.import_module("surreal_algebra_py")
    except ModuleNotFoundError as exc:
        if exc.name == "surreal_algebra_py":
            return None
        raise
    origin = getattr(module, "__file__", None) or ""
    if not origin.endswith(tuple(importlib.machinery.EXTENSION_SUFFIXES)):
        raise SystemExit(f"surreal_algebra_py at {origin!r} is not a compiled extension module")
    return module


def binding_sha256() -> str:
    return hashlib.sha256(Path(need_binding().__file__ or "").read_bytes()).hexdigest()


def need_binding() -> ModuleType:
    sap = binding()
    if sap is None:
        raise SystemExit("surreal_algebra_py is not importable")
    return sap


def vec(dim: int, support: list[tuple[int, int]]) -> Vec:
    v = [Fraction(0)] * dim
    for i, s in support:
        v[i] = Fraction(s)
    return v


def add(u: Vec, v: Vec) -> Vec:
    return [a + b for a, b in zip(u, v, strict=True)]


def scale(c: Fraction, v: Vec) -> Vec:
    return [c * a for a in v]


def order(arc: Arc) -> int | None:
    return next((i for i, c in enumerate(arc) if not zpj.is_zero(c)), None)


def reference_jump(n: int, xs: Arc, ys: Arc, flip: tuple[int, int] | None = None, off_by_one: bool = False) -> Jump:
    """Jump from the product coefficients c_m = sum_(i + j = m) x_i y_j under the cd_core table."""
    dim = 1 << n
    vx, vy = order(xs), order(ys)
    if vx is None or vy is None:
        return ("infinite",)
    for m in range(len(xs) + len(ys) - 1):
        c: list[Any] = [0] * dim
        for i in range(max(0, m - len(ys) + 1), min(m, len(xs) - 1) + 1):
            c = [a + b for a, b in zip(c, zpj.mul(n, xs[i], ys[m - i], flip), strict=True)]
        if not zpj.is_zero(c):
            return ("finite", m - vx - vy + (1 if off_by_one else 0))
    return ("infinite",)


def series(sap: ModuleType, arc: Arc, k: int, precision: int | None) -> Any:
    terms = [(i, c[k]) for i, c in enumerate(arc) if c[k]]
    return sap.HahnSeries(terms, precision) if precision is not None else sap.HahnSeries(terms)


def binding_jump(n: int, xs: Arc, ys: Arc, precision: int | None = None) -> Jump:
    sap = need_binding()
    dim = 1 << n
    out = sap.valuation_jump(
        dim, [series(sap, xs, k, precision) for k in range(dim)], [series(sap, ys, k, precision) for k in range(dim)]
    )
    if out[0] == "infinite":
        return ("infinite",)
    q = Fraction(out[1])
    zpj.require(q.denominator == 1, f"binding_jump: non-integer jump {q} on a polynomial arc")
    return (str(out[0]), int(q))


def compare(item: Item) -> tuple[Jump, Jump]:
    n, xs, ys, flip, off_by_one, precision = item
    return reference_jump(n, xs, ys, flip, off_by_one), binding_jump(n, xs, ys, precision)


def basis_product(item: tuple[int, int, int]) -> bool:
    n, p, q = item
    sap = need_binding()
    dim = 1 << n
    ep, eq = zpj.unit(dim, p), zpj.unit(dim, q)
    one = [sap.HahnSeries([(0, c)]) if c else sap.HahnSeries([]) for c in ep]
    two = [sap.HahnSeries([(0, c)]) if c else sap.HahnSeries([]) for c in eq]
    got = [s.coeff(0) for s in sap.hahn_cd_multiply(dim, one, two)]
    return got == [Fraction(c) for c in zpj.mul(n, ep, eq)]


def convention() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for n in (4, 5):
        dim = 1 << n
        items = [(n, p, q) for p in range(dim) for q in range(dim)]
        results = zpj.parallel.ordered_map(basis_product, items, min_items=1)
        out[f"A{n}"] = {"basis_pairs": len(items), "equal": sum(results)}
    out["pass"] = all(v["equal"] == v["basis_pairs"] for v in out.values() if isinstance(v, dict))
    return out


def derivation_flow(item: tuple[Vec, Vec, int, int]) -> tuple[Arc, Arc]:
    """The degree-3 truncation of exp(t D_(e_a, e_b)) applied blockwise to x0 and y0."""
    x0, y0, a, b = item
    d = zpj.octonion_derivation(zpj.unit(8, a), zpj.unit(8, b))

    def flow(v: Vec) -> Arc:
        terms, power = [v], v
        for k in range(1, 4):
            power = [Fraction(t) for t in zpj.apply_block_derivation(d, power)]
            terms.append(scale(Fraction(1, math.factorial(k)), power))
        return terms

    return flow(x0), flow(y0)


def derivation_flows(x0: Vec, y0: Vec) -> list[tuple[Arc, Arc]]:
    pairs = [(x0, y0, a, b) for a in range(1, 8) for b in range(a + 1, 8)]
    return zpj.parallel.ordered_map(derivation_flow, pairs, min_items=1)


def arc_families(n: int, x0: Vec, y0: Vec) -> dict[str, list[tuple[Arc, Arc]]]:
    dim = 1 << n
    zero = [Fraction(0)] * dim
    fams: dict[str, list[tuple[Arc, Arc]]] = {"constant": [([x0], [y0])]}
    ker_l = [[Fraction(t) for t in w] for w in zpj.nullspace(zpj.left_matrix(n, x0))]
    ker_r = [[Fraction(t) for t in u] for u in zpj.nullspace(zpj.right_matrix(n, y0))]
    fams["annihilator"] = [([x0], [y0, w]) for w in ker_l] + [([x0, u], [y0]) for u in ker_r]
    fams["basis_tangent"] = [([x0, [Fraction(t) for t in zpj.unit(dim, k)]], [y0, zero]) for k in range(dim)] + [
        ([x0, zero], [y0, [Fraction(t) for t in zpj.unit(dim, k)]]) for k in range(dim)
    ]
    jets = [[Fraction(t) for t in j] for j in zpj.nullspace(zpj.dmu_matrix(n, x0, y0))]
    fams["kernel_jet"] = [([x0, j[:dim]], [y0, j[dim:]]) for j in jets]
    fams["pair_jet"] = [
        ([x0, add(j[:dim], k[:dim])], [y0, add(j[dim:], k[dim:])]) for j, k in zip(jets, jets[1:], strict=False)
    ]
    return fams


def key(j: Jump) -> str:
    return "infinite" if j[0] == "infinite" else f"{j[0]} {j[1]}"


def predicted(family: str, j: Jump, zero_pair: bool) -> bool:
    if not zero_pair:
        return j == ("finite", 0)
    if family in ("constant", "annihilator"):
        return j == ("infinite",)
    if family == "basis_tangent":
        return j in (("finite", 1), ("infinite",))
    if family in ("kernel_jet", "pair_jet"):
        return j[0] == "infinite" or (j[0] == "finite" and int(j[1]) >= 2)
    if family == "derivation_flow":
        return j[0] == "infinite" or (j[0] == "finite" and int(j[1]) >= 4)
    return False


def items_for(
    flip: tuple[int, int] | None = None, off_by_one: bool = False, precision: int | None = None
) -> list[tuple[str, str, bool, Item]]:
    listed = [(point, True, flip, off_by_one, precision) for point in ZERO_POINTS] + [
        (point, False, flip, off_by_one, precision) for point in NONZERO_POINTS
    ]
    chunks = zpj.parallel.ordered_map(point_items, listed, min_items=1)
    # The derivation flows at p map from this parent process: a pool worker holds one slot, so a map inside
    # point_items would run serially.
    (name, n, xs, ys) = ZERO_POINTS[[point[0] for point in ZERO_POINTS].index(P_NAME)]
    dim = 1 << n
    flows = derivation_flows(vec(dim, xs), vec(dim, ys))
    at_p = [point[0][0] for point in listed].index(P_NAME)
    chunks[at_p] = chunks[at_p] + [
        (P_NAME, "derivation_flow", True, (n, ax, ay, flip, off_by_one, precision)) for ax, ay in flows
    ]
    return [entry for chunk in chunks for entry in chunk]


def point_items(item: tuple[Any, bool, tuple[int, int] | None, bool, int | None]) -> list[tuple[str, str, bool, Item]]:
    """The comparison items of one point: its arc families, each arc carrying the mutant settings."""
    (name, n, xs, ys), listed_zero, flip, off_by_one, precision = item
    dim = 1 << n
    x0, y0 = vec(dim, xs), vec(dim, ys)
    zero_pair = zpj.is_zero(zpj.mul(n, x0, y0))
    zpj.require(zero_pair == listed_zero, f"{name}: product disagrees with its list")
    fams = arc_families(n, x0, y0) if zero_pair else {"constant": [([x0], [y0])]}
    return [
        (name, family, zero_pair, (n, ax, ay, flip, off_by_one, precision))
        for family, arcs in fams.items()
        for ax, ay in arcs
    ]


def points(
    flip: tuple[int, int] | None = None, off_by_one: bool = False, precision: int | None = None
) -> dict[str, Any]:
    items = items_for(flip, off_by_one, precision)
    results = zpj.parallel.ordered_map(compare, [it[3] for it in items], min_items=1)
    table: dict[str, dict[str, Any]] = {}
    for (name, family, zero_pair, _), (ref, got) in zip(items, results, strict=True):
        fam = table.setdefault(name, {}).setdefault(
            family, {"arcs": 0, "jumps": {}, "disagreements": 0, "unpredicted": 0}
        )
        fam["arcs"] += 1
        fam["jumps"][key(got)] = fam["jumps"].get(key(got), 0) + 1
        fam["disagreements"] += int(ref != got)
        fam["unpredicted"] += int(not predicted(family, got, zero_pair))
    arcs = sum(f["arcs"] for p in table.values() for f in p.values())
    disagreements = sum(f["disagreements"] for p in table.values() for f in p.values())
    unpredicted = sum(f["unpredicted"] for p in table.values() for f in p.values())
    return {
        "by_point": table,
        "arcs": arcs,
        "disagreements": disagreements,
        "unpredicted": unpredicted,
        "pass": disagreements == 0 and unpredicted == 0,
    }


def build() -> dict[str, Any]:
    report: dict[str, Any] = {"convention": convention(), "points": points()}
    report["binding_sha256"] = binding_sha256()
    report["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report["zero_product_jets_sha256"] = hashlib.sha256((HERE / "zero_product_jets.py").read_bytes()).hexdigest()
    return report


def self_test() -> list[str]:
    failures = []
    if points(flip=MUTANT_FLIP)["disagreements"] == 0:
        failures.append("a reference sign table with one negated entry agreed with the binding on every arc")
    if points(off_by_one=True)["disagreements"] == 0:
        failures.append("a reference jump one larger than computed agreed with the binding on every arc")
    if points(precision=2)["disagreements"] == 0:
        failures.append("binding coordinates truncated at precision 2 agreed with the exact reference on every arc")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if binding() is None:
        print("skipped: surreal_algebra_py is not importable; docs/PYTHON.md names its build and install route")
        return SKIP
    if args.self_test:
        failures = self_test()
        for line in failures:
            print("FAIL", line)
        print(f"valuation_jump_crosscheck self-test: {3 - len(failures)} of 3 mutants were rejected")
        return 1 if failures else 0
    report = build()
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    failed = [k for k, v in report.items() if isinstance(v, dict) and v.get("pass") is False]
    if args.check:
        retained = RESULT.read_text(encoding="utf-8")
        same = retained == text
        print("check:", "bytes equal" if same else "bytes differ")
        recorded = json.loads(retained).get("binding_sha256")
        if recorded != report["binding_sha256"]:
            print(
                f"check: the loaded binding (sha256 {report['binding_sha256']}) is not the recorded build ({recorded})"
            )
        return 0 if same and not failed else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(f"arcs {report['points']['arcs']}, disagreements {report['points']['disagreements']}")
    print("failed:", ", ".join(failed) or "none")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
