"""Germ equality (G0) of Iso -> N-: the Iso closure ideal restricted to the weight slice equals J0 as a scheme.

Every item of predictions.md is checked exactly over Q(i) from retained files, with no Singular run:

- R1: the C block of ../iso-induced-slice-map/map-im-qi.sing is C(z_0 + sum s_k n_k) of the N- weight slice.
- R2: the four closure generators mu', eta(u', u'), eta(v', v'), eta(u', v') at z' = phase^-1 z(s), built here from
  ETA of the independent strata verifier, equal the four polynomials J_raw that the retained script assigns to J.
- R3: the same four generators, as polynomials in z', equal closure_ideals()["Iso"] of the strata record.
- E1: every J_raw generator has normal form 0 modulo J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9).
- E2, E3: the exported cofactors of ../iso-lift-column-certificate/unit.txt give J0 from J_raw and J_raw from J0,
  with witness 1.
- E4: the Gram rank of the quadric of J0. P1: Jacobian ranks of the closure generators at two points.
- Controls M1 to M6 must fail their items.

--check recomputes and compares with result.json; --self-test requires each verdict to reject its mutant.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
ROOT = HERE.parents[5]
ATTACH = ROOT / "docs" / "evidence" / "a5-kernel-attachments"
STRATA = ROOT / "docs" / "evidence" / "a5-strata-regularity"
CERT = RUNS / "iso-lift-column-certificate"
for _extra in (RUNS / "w8-nm-real-limits", CERT, ATTACH, STRATA, ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(_extra))

import check_column as cc  # noqa: E402

RECORD = HERE / "result.json"
SCHEMA = "a5-iso-nm-germ-equality-v1"
PLUS_SCRIPT = cc.SOURCE / "map-ip-qi.sing"
SOURCES = {
    "map_script": cc.SCRIPT,
    "plus_script": PLUS_SCRIPT,
    "unit": cc.UNIT,
    "check_column": CERT / "check_column.py",
    "weight_slice_producer": ATTACH / "weight_slice_fiber_relations.py",
    "strata_producer": STRATA / "strata_regularity.py",
    "strata_verifier": STRATA / "verify_regularity_independent.py",
}
J0_TEXT = ("s4", "s7", "s8", "s5^2+4*s3*s6+4*s1*s9")
SLICE_NAMES = cc.NAMES[:9]
CONTROLS = ("M1", "M2", "M3", "M4", "M5", "M6")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


# ---------------------------------------------------------------------------------------------------------------------
# Polynomials over Q(i) in s1..s9


def var(index: int) -> Any:
    return cc.G(cc.GENS[SLICE_NAMES[index]])


def affine(value: Any, symbols: Any) -> Any:
    """A sympy expression that is affine in the slice symbols, as a polynomial over Q(i)."""
    import sympy as sp

    expr = sp.expand(value)
    out = cc.from_sympy(expr.subs(dict.fromkeys(symbols, 0)))
    rest = expr - expr.subs(dict.fromkeys(symbols, 0))
    for k, symbol in enumerate(symbols):
        coefficient = sp.expand(rest).coeff(symbol)
        rest = sp.expand(rest - coefficient * symbol)
        if coefficient != 0:
            out = out + cc.from_sympy(coefficient) * var(k)
    _require(rest == 0, f"an entry of the slice point is not affine in s: {value}")
    return out


def same(a: Any, b: Any) -> bool:
    return bool((a - b).is_zero())


def slice_point(shift: int | None = None) -> tuple[list[Any], Any]:
    """z(s) = z_0 + sum s_k n_k of the N- weight slice, as 15 polynomials, and the sympy slice."""
    import sympy as sp
    import weight_slice_fiber_relations as weight

    piece = weight.build_slice("N-")
    symbols = sp.symbols("s1:10")
    z = piece.z0 + sum((symbols[k] * piece.normal[k][1] for k in range(9)), sp.zeros(15, 1))
    if shift is not None:
        z = z + piece.normal[shift][1]
    return [affine(z[j], symbols) for j in range(15)], piece


def phase_inverse() -> list[Any]:
    import weight_slice_fiber_relations as weight

    phase = weight._phase_matrix()
    return [cc.from_sympy(1 / phase[j, j]) for j in range(15)]


def closure_generators(zp: list[Any]) -> list[Any]:
    """mu', eta(u', u'), eta(v', v'), eta(u', v') at the split point zp, with ETA of the independent verifier."""
    import weight_slice_fiber_relations as weight

    eta = [cc.constant(Fraction(weight.independent.ETA[j + 1])) for j in range(7)]
    u, mu, v = zp[0:7], zp[7], zp[8:15]

    def form(x: list[Any], y: list[Any]) -> Any:
        total = cc.ZERO
        for j in range(7):
            total = total + eta[j] * x[j] * y[j]
        return total

    return [mu, form(u, u), form(v, v), form(u, v)]


def pullback(with_phase: bool = True, shift: int | None = None) -> list[Any]:
    z, _piece = slice_point(shift)
    if with_phase:
        inverse = phase_inverse()
        z = [inverse[j] * z[j] for j in range(15)]
    return closure_generators(z)


def script_germ(path: Path) -> list[Any]:
    found = re.search(r"ideal J=([^;]*);", path.read_text(encoding="utf-8"))
    if found is None:
        raise SystemExit(f"{path.name} has no germ line")
    return [cc.parse(piece) for _sep, piece in cc.split_top(found.group(1), ",")]


def differ(a: list[Any], b: list[Any]) -> int:
    return abs(len(a) - len(b)) + sum(1 for x, y in zip(a, b, strict=False) if not same(x, y))


# ---------------------------------------------------------------------------------------------------------------------
# Normal forms modulo an ideal (linear forms, optional squares, one quadric with leading term s5^2)


def _reduce_part(poly: Any, zero: tuple[int, ...], square: tuple[int, ...], tail: Any) -> Any:
    """One real part: variables in zero set to 0, x^2 -> 0 for x in square, s5^2 -> tail, until stable."""
    while True:
        out = cc.CTX.from_dict({})
        changed = False
        for exponents, coefficient in poly.to_dict().items():
            exps = list(exponents)
            if any(exps[k] > 0 for k in zero) or any(exps[k] > 1 for k in square):
                changed = True
                continue
            power, exps[4] = divmod(exps[4], 2)
            term = cc.CTX.from_dict({tuple(exps): coefficient})
            if power:
                changed = True
                term = term * tail**power
            out = out + term
        poly = out
        if not changed:
            return poly


def normal_form(poly: Any, zero: tuple[int, ...], square: tuple[int, ...], tail: Any) -> Any:
    return cc.G(_reduce_part(poly.re, zero, square, tail), _reduce_part(poly.im, zero, square, tail))


def tail_of(extra: str = "") -> Any:
    """The real polynomial t with s5^2 = t modulo the quadric s5^2 + 4 s3 s6 + 4 s1 s9 (+ extra)."""
    quadric = cc.parse("4*s3*s6+4*s1*s9" + extra)
    _require(bool(quadric.im.is_zero()), "the quadric tail is not real")
    return -quadric.re


def nonzero_forms(generators: list[Any], zero: tuple[int, ...], square: tuple[int, ...], tail: Any) -> int:
    return sum(1 for g in generators if not normal_form(g, zero, square, tail).is_zero())


# ---------------------------------------------------------------------------------------------------------------------
# The exported cofactors


def unit_checks(raw: list[Any], text: str | None = None) -> dict[str, Any]:
    unit = cc.read_records(cc.UNIT.read_text(encoding="utf-8") if text is None else text, "unit")
    count = unit["NJ"].get(())
    _require(count == 4 and len(raw) == 4, "unit.txt or the script does not hold four germ generators")
    exported = [unit["JG"][(k,)] for k in range(1, 5)]
    witness = unit["W"][()]
    forward = backward = 0
    for a, generator in enumerate(exported, start=1):
        total = cc.ZERO
        for t, source in enumerate(raw, start=1):
            if (a, t) in unit["CW"]:
                total = total + unit["CW"][(a, t)] * source
        if not same(total, witness * generator):
            forward += 1
    for t, source in enumerate(raw, start=1):
        total = cc.ZERO
        for a, generator in enumerate(exported, start=1):
            if (t, a) in unit["CJ"]:
                total = total + unit["CJ"][(t, a)] * generator
        if not same(total, source):
            backward += 1
    target = [cc.parse(piece) for piece in J0_TEXT]
    return {
        "forward_residuals": forward,
        "backward_residuals": backward,
        "witness_is_one": same(witness, cc.constant(Fraction(1))),
        "exported_set_is_J0": all(any(same(g, t) for t in target) for g in exported)
        and all(any(same(g, t) for g in exported) for t in target),
    }


def negate_first_cw(text: str) -> str:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("CW "):
            tag, a, t, body = line.split(" ", 3)
            lines[index] = f"{tag} {a} {t} -1*({body})" if not body.startswith("(") else f"{tag} {a} {t} -1*{body}"
            return "\n".join(lines) + "\n"
    raise SystemExit("unit.txt has no CW record")


# ---------------------------------------------------------------------------------------------------------------------
# E4, P1 and the recorded convention item


def gram_rank() -> int:
    import sympy as sp

    quadric = cc.parse(J0_TEXT[3])
    order = (0, 2, 4, 5, 8)
    gram = sp.zeros(5, 5)
    for exponents, coefficient in quadric.re.to_dict().items():
        support = [k for k in range(9) for _ in range(exponents[k])]
        _require(len(support) == 2 and all(k in order for k in support), "the quadric is not a form in s1 s3 s5 s6 s9")
        a, b = order.index(support[0]), order.index(support[1])
        value = sp.Rational(int(coefficient.p), int(coefficient.q))
        if a == b:
            gram[a, a] += value
        else:
            gram[a, b] += value / 2
            gram[b, a] += value / 2
    return int(gram.rank())


def jacobian_ranks() -> dict[str, int]:
    import strata_regularity as strata
    import sympy as sp
    import weight_slice_fiber_relations as weight

    zp = sp.symbols("zp1:16")
    eta = [sp.Integer(weight.independent.ETA[j + 1]) for j in range(7)]
    u, mu, v = zp[0:7], zp[7], zp[8:15]
    generators = [
        mu,
        sum(eta[j] * u[j] * u[j] for j in range(7)),
        sum(eta[j] * v[j] * v[j] for j in range(7)),
        sum(eta[j] * u[j] * v[j] for j in range(7)),
    ]
    jacobian = sp.Matrix(generators).jacobian(sp.Matrix(zp))
    piece = weight.build_slice("N-")
    base = weight._phase_matrix().inv() * piece.z0
    points = {
        "iso_representative": [sp.Rational(x) for x in strata.REPS["Iso"]],
        "z0_minus": [sp.nsimplify(sp.expand(x)) for x in base],
    }
    out: dict[str, int] = {}
    for name, point in points.items():
        values = dict(zip(zp, point, strict=True))
        _require(all(sp.expand(g.subs(values)) == 0 for g in generators), f"{name} is not on the Iso closure")
        out[name] = int(jacobian.subs(values).rank())
    return out


def strata_differ() -> int:
    """The four generators built from the independent ETA against closure_ideals()["Iso"], as polynomials in z'."""
    import strata_regularity as strata
    import weight_slice_fiber_relations as weight

    ctx = strata.eq.global_ctx()
    z = list(ctx.gens())
    u, mu, v = z[0:7], z[7], z[8:15]
    eta = [int(weight.independent.ETA[j + 1]) for j in range(7)]
    mine = [
        mu,
        sum((eta[j] * u[j] * u[j] for j in range(7)), mu * 0),
        sum((eta[j] * v[j] * v[j] for j in range(7)), mu * 0),
        sum((eta[j] * u[j] * v[j] for j in range(7)), mu * 0),
    ]
    theirs = strata.closure_ideals()["Iso"]
    return abs(len(mine) - len(theirs)) + sum(1 for a, b in zip(mine, theirs, strict=False) if a != b)


def left_multiplication_differ(z: list[Any]) -> int:
    """Recorded: the C block against the left-multiplication matrix cz_matrix of the independent verifier at z(s)."""
    import weight_slice_fiber_relations as weight

    sign = weight.independent.SIGN16
    block = cc.read_script()["C"]
    full = [cc.ZERO, *z]
    count = 0
    for a in range(1, 16):
        for b in range(1, 16):
            if a == b:
                continue
            expected = full[a ^ b] * cc.constant(Fraction(sign[a ^ b][b]))
            if not same(block[(a - 1, b - 1)], expected):
                count += 1
    return count


def binding() -> dict[str, int]:
    import w8_nm_real_limits as w8r

    c_text = "\n".join(line for line in cc.SCRIPT.read_text(encoding="utf-8").splitlines() if line.startswith("C["))
    found = w8r.slice_binding(c_text)
    return {"c_entries": int(found["c_entries"]), "c_entries_differ": int(found["c_entries_differ"])}


# ---------------------------------------------------------------------------------------------------------------------
# The record


def build() -> dict[str, Any]:
    raw = script_germ(cc.SCRIPT)
    mine = pullback()
    z, _piece = slice_point()
    tail = tail_of()
    j0 = (3, 6, 7)
    unit_text = cc.UNIT.read_text(encoding="utf-8")
    shifted = pullback(shift=7)
    record: dict[str, Any] = {
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            **{f"{key}_sha256": hashlib.sha256(path.read_bytes()).hexdigest() for key, path in sorted(SOURCES.items())},
        },
        "binding": binding(),
        "pullback": {"generators": len(mine), "differ": differ(mine, raw), "strata_differ": strata_differ()},
        "inclusion": {"raw_generators": len(raw), "nonzero_normal_forms": nonzero_forms(raw, j0, (), tail)},
        "cofactors": unit_checks(raw),
        "gram_rank": gram_rank(),
        "jacobian_rank": jacobian_ranks(),
        "recorded": {"left_multiplication_differ": left_multiplication_differ(z)},
        "controls": {
            "M1": nonzero_forms(raw, (3, 6), (7,), tail),
            "M2": nonzero_forms(raw, (3, 6), (), tail_of("+4*s2*s8")),
            "M3": nonzero_forms(script_germ(PLUS_SCRIPT), j0, (), tail),
            "M4": differ(pullback(with_phase=False), raw),
            "M5": unit_checks(raw, negate_first_cw(unit_text))["forward_residuals"],
            "M6": {"differ": differ(shifted, raw), "nonzero_normal_forms": nonzero_forms(shifted, j0, (), tail)},
        },
    }
    return record


def _count(value: object, least: int) -> bool:
    """A recorded count: an int, not a bool, at least the stated minimum."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= least


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    out: list[str] = []
    if record["binding"] != {"c_entries": 105, "c_entries_differ": 0}:
        out.append(f"R1: {record['binding']}")
    pb = record["pullback"]
    if pb["generators"] != 4 or pb["differ"] != 0:
        out.append(f"R2: {pb['differ']} of {pb['generators']} generators differ")
    if pb["strata_differ"] != 0:
        out.append(f"R3: {pb['strata_differ']} generators differ from the strata record")
    inc = record["inclusion"]
    if inc["raw_generators"] != 4 or inc["nonzero_normal_forms"] != 0:
        out.append(f"E1: {inc}")
    cf = record["cofactors"]
    if cf["forward_residuals"] != 0 or cf["witness_is_one"] is not True or cf["exported_set_is_J0"] is not True:
        out.append(f"E2: {cf}")
    if cf["backward_residuals"] != 0:
        out.append(f"E3: {cf['backward_residuals']} residuals")
    if record["gram_rank"] != 5:
        out.append(f"E4: Gram rank {record['gram_rank']}")
    jr = record["jacobian_rank"]
    if jr["iso_representative"] != 4 or not _count(jr["z0_minus"], 0) or jr["z0_minus"] >= 4:
        out.append(f"P1: {jr}")
    controls = record["controls"]
    for name in CONTROLS:
        value = controls.get(name)
        if name == "M6":
            if not isinstance(value, dict) or not all(
                _count(value.get(k), 1) for k in ("differ", "nonzero_normal_forms")
            ):
                out.append(f"M6: the control passes ({value})")
        elif not _count(value, 1):
            out.append(f"{name}: the control passes ({value})")
    return out


def self_test() -> list[str]:
    """Each verdict rejects its mutant: the retained record passes, and each mutated record fails."""
    problems: list[str] = []
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    if verdicts(record):
        problems.append(f"the retained record fails: {verdicts(record)}")
    mutants: list[tuple[str, Any]] = [
        ("binding.c_entries_differ", 1),
        ("binding.c_entries", 104),
        ("pullback.differ", 1),
        ("pullback.generators", 3),
        ("pullback.strata_differ", 1),
        ("inclusion.nonzero_normal_forms", 1),
        ("cofactors.forward_residuals", 1),
        ("cofactors.backward_residuals", 1),
        ("cofactors.witness_is_one", False),
        ("cofactors.exported_set_is_J0", False),
        ("gram_rank", 2),
        ("jacobian_rank.iso_representative", 3),
        ("jacobian_rank.z0_minus", 4),
        ("controls.M1", 0),
        ("controls.M2", 0),
        ("controls.M3", 0),
        ("controls.M4", 0),
        ("controls.M5", 0),
        ("controls.M1", True),
        ("controls.M6.differ", 0),
        ("controls.M6.nonzero_normal_forms", 0),
    ]
    for path, value in mutants:
        mutant = json.loads(json.dumps(record))
        node: Any = mutant
        keys = path.split(".")
        for key in keys[:-1]:
            node = node[key]
        node[keys[-1]] = value
        if not verdicts(mutant):
            problems.append(f"mutant {path} = {value!r} passes")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each verdict rejects its mutant")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("iso_nm_germ_equality self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = verdicts(record)
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same_text = RECORD.read_text(encoding="utf-8") == text
        print(
            "iso_nm_germ_equality:",
            "record reproduced" if same_text else "record differs",
            "; predictions held" if not failed else f"; failed {failed}",
        )
        return 0 if same_text and not failed else 1
    if failed:
        (HERE / "result-failed.json").write_text(text, encoding="utf-8")
        print("iso_nm_germ_equality: predictions failed, wrote result-failed.json:", failed)
        return 1
    RECORD.write_text(text, encoding="utf-8")
    print("iso_nm_germ_equality: wrote result.json ; predictions held")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
