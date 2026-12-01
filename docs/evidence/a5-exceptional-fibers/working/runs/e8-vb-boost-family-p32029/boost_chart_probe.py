"""Chart probe for E8-bar -> VB along the boost: the retained pivot Pfaffian at the slice origin as a function of w.

Truncates the script of boost_family.emit (the boosted basepoint over F_32029(w), the retained pivot) to its ring setup
and its Schur block, skipping the germ decomposition, and prints the pivot Pfaffian at the slice origin, P(w); then
factors its numerator and denominator over F_32029 with sympy. The same truncation at w = 1 gives the control P(1).
Predictions B1 to B3 are in boost-chart-plan.md.

--write writes boost-chart-probe.json; --check recomputes it and compares bytes.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import sympy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import boost_family as bf  # noqa: E402

RESULT = HERE / "boost-chart-probe.json"
SAMPLED = ("1", "2", "3", "2/3", "5", "7", "11", "-3", "1/4", "1000", "12345", "9115")


def truncated(value: str) -> str:
    lines = bf.emit(value).splitlines()
    head = [line for line in lines[: next(k for k, x in enumerate(lines) if "minAssGTZ" in x)]]
    start = next(k for k, x in enumerate(lines) if x.startswith("proc pfn"))
    stop = next(k for k, x in enumerate(lines) if "pivot_pfaffian_at_origin_nonzero" in x)
    return "\n".join([*head, *lines[start : stop + 1], 'poly p0=jet(pBH,0); "PIVOT "+string(p0);', "quit;"]) + "\n"


def pivot(value: str) -> str:
    with tempfile.TemporaryDirectory() as scratch:
        script = Path(scratch) / "probe.sing"
        script.write_text(truncated(value), encoding="utf-8")
        out = subprocess.run(
            ["Singular", "-q", "--no-warn", "--no-rc", str(script)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        ).stdout
    found = [line.removeprefix("PIVOT ") for line in out.splitlines() if line.startswith("PIVOT ")]
    if len(found) != 1:
        raise RuntimeError(f"no pivot line for w = {value}: {out[-500:]}")
    return found[0]


def factors(expression: str) -> dict[str, Any]:
    w = sympy.Symbol("w")
    value = sympy.sympify(expression.replace("^", "**"), locals={"w": w})
    num, den = sympy.fraction(sympy.together(value))
    out: dict[str, Any] = {}
    for name, part in (("numerator", num), ("denominator", den)):
        poly = sympy.Poly(part, w, modulus=bf.PRIME)
        coeff, items = poly.factor_list()
        out[name] = {
            "degree": poly.degree(),
            "factors": [[str(f.as_expr()), int(e)] for f, e in items],
            "roots": sorted(int(r) % bf.PRIME for r in sympy.Poly(part, w, modulus=bf.PRIME).ground_roots()),
        }
    return out


def at(expression: str, value: str) -> int:
    w = sympy.Symbol("w")
    num, den = sympy.fraction(sympy.together(sympy.sympify(expression.replace("^", "**"), locals={"w": w})))
    v = sympy.Rational(value)
    vn = int(v.p) * pow(int(v.q), -1, bf.PRIME) % bf.PRIME
    n = int(sympy.Poly(num, w, modulus=bf.PRIME).eval(vn)) % bf.PRIME
    d = int(sympy.Poly(den, w, modulus=bf.PRIME).eval(vn)) % bf.PRIME
    return n * pow(d, -1, bf.PRIME) % bf.PRIME if d else -1


def exact_pivot() -> sympy.Expr:
    """The pivot Pfaffian at the slice origin over Q(i)(w), from boost_family's own point, pivot and C basis."""
    import boost_e8_vb_quadrics as bq
    import weight_slice_fiber_relations as ws

    w = sympy.Symbol("w")
    identity = (sympy.Integer(1), sympy.Integer(0))
    task, _data, _candidates, _geometry = bq.moved_inputs((bf.Fraction(1), bf.Fraction(0)))
    del identity
    point = [sympy.Rational(str(entry)) for entry in task.row["boundary_point"]]
    c, s = (w**2 + 1) / (2 * w), (w**2 - 1) / (2 * w)
    left, middle, right = point[0:7], point[7], point[8:15]
    moved = [c * a + s * b for a, b in zip(left, right, strict=True)] + [middle]
    moved += [s * a + c * b for a, b in zip(left, right, strict=True)]
    schur = bq.nakayama.resolved
    boundary = schur.kernel_lemma._c_matrix(
        schur.kernel_lemma._original_z_from_split(tuple(bf.Fraction(str(x)) for x in point))
    )
    rank = schur.kernel_lemma._rank(boundary)
    pivot = tuple(schur._find_principal_pivot(boundary, rank))
    basis = ws._c_basis()
    phases = (1, sympy.I, -1, -sympy.I)
    cz = sympy.zeros(15, 15)
    for index in range(15):
        cz += basis[index] * phases[(index + 1).bit_count() % 4] * moved[index]
    block = cz.extract(list(pivot), list(pivot))

    def pfaffian(a: sympy.Matrix) -> sympy.Expr:
        n = a.shape[0]
        if n == 0:
            return sympy.Integer(1)
        total = sympy.Integer(0)
        for j in range(1, n):
            keep = [k for k in range(1, n) if k != j]
            total += (-1) ** (j - 1) * a[0, j] * pfaffian(a.extract(keep, keep))
        return total

    return sympy.factor(sympy.together(pfaffian(block)), extension=sympy.I)


def reduced(expression: sympy.Expr) -> str:
    """The expression with i = 9115 modulo 32029, as numerator and denominator coefficient lists."""
    w = sympy.Symbol("w")
    num, den = sympy.fraction(sympy.together(expression))
    out = []
    for part in (num, den):
        poly = sympy.Poly(sympy.expand(part).subs(sympy.I, bf.ROOT), w)
        out.append(
            [
                int(sympy.Rational(c).p) * pow(int(sympy.Rational(c).q), -1, bf.PRIME) % bf.PRIME
                for c in poly.all_coeffs()
            ]
        )
    return json.dumps(out)


def build() -> dict[str, Any]:
    generic = pivot("generic")
    analysis = factors(generic)
    roots = set(analysis["numerator"]["roots"])
    sampled = {}
    for value in SAMPLED:
        v = sympy.Rational(value)
        vn = int(v.p) * pow(int(v.q), -1, bf.PRIME) % bf.PRIME
        sampled[value] = {"is_root": vn in roots, "P": at(generic, value)}
    at_one = int(sympy.Integer(pivot("1")) % bf.PRIME) if pivot("1").lstrip("-").isdigit() else pivot("1")
    w = sympy.Symbol("w")
    value = sympy.sympify(generic.replace("^", "**"), locals={"w": w})
    exact = exact_pivot()
    num, den = sympy.fraction(sympy.together(exact))
    exact_mod = json.loads(reduced(exact))
    modular = json.loads(reduced(sympy.sympify(generic.replace("^", "**"), locals={"w": w})))

    def monic(coeffs: list[int]) -> list[int]:
        lead = next(c for c in coeffs if c)
        inv = pow(lead, -1, bf.PRIME)
        return [c * inv % bf.PRIME for c in coeffs]

    ratio_num = [monic(exact_mod[0]), monic(modular[0])]
    ratio_den = [monic(exact_mod[1]), monic(modular[1])]
    return {
        "exact_P": str(exact),
        "exact_numerator_factors": [str(f) for f, _e in sympy.factor_list(num, extension=sympy.I)[1]],
        "exact_denominator": str(den),
        "B4_reduction_matches": ratio_num[0] == ratio_num[1] and ratio_den[0] == ratio_den[1],
        "schema": "a5-e8-vb-boost-chart-v2",
        "prime": bf.PRIME,
        "P_generic": generic,
        "analysis": analysis,
        "sampled": sampled,
        "P_at_1_point_script": at_one,
        "B2_control": sampled["1"]["P"] == at_one and not any(s["is_root"] for s in sampled.values()),
        "even_in_w": bool(sympy.simplify(value - value.subs(w, -w)) == 0),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(), indent=1, sort_keys=True) + "\n"
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
        print(text)
        return 0
    if RESULT.read_text(encoding="utf-8") != text:
        print("boost-chart-probe.json differs from the recomputed record", file=sys.stderr)
        return 1
    print("boost-chart-probe.json reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
