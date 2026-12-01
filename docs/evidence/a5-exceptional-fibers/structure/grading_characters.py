"""Grading characters of A_5 and the transport of the N- basepoint to the N+ basepoint.

For m in F_2^5, chi_m(e_k) = (-1)^popcount(k & m) e_k. G1: each chi_m is an automorphism of A_5
(cd_core.cd_multiply_exact on all 1024 basis products). On the complex coordinates z_k = y_k + i y_(16+k), k =
1..15, of A_5 = A_4 + A_4, chi_m with bit 16 clear acts linearly as z_k -> chi_m(k) z_k, and chi_16 (A5-013's phi(a,
b) = (a, -b)) acts as complex conjugation, so chi_(m + 16) is z -> chi_m(z) conjugated. G3: for each of the 32 maps
this program tests whether it sends the retained basepoint z0(N-) of weight_slice_fiber_relations.build_slice
exactly to z0(N+), and whether up to a nonzero scalar; for the linear ones that do, whether chi_m C(z0(N-)) chi_m =
C(z0(N+)) on build_slice's C basis.

--write writes grading-characters.json; --check recomputes it and compares bytes; --self-test requires a map that is
not a character (one sign of chi_8 flipped) to fail G1.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import sympy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(HERE.parent.parent / "a5-kernel-attachments"))

import weight_slice_fiber_relations as ws  # noqa: E402

import cd_core  # noqa: E402
from parallel import ordered_map  # noqa: E402

RESULT = HERE / "grading-characters.json"
DIM = 32


def sign(mask: int, k: int) -> int:
    return -1 if bin(k & mask).count("1") % 2 else 1


def unit(k: int, value: int = 1) -> list[int]:
    out = [0] * DIM
    out[k] = value
    return out


def automorphism_failures(signs: list[int]) -> int:
    """Basis pairs (p, q) where D(e_p e_q) != D(e_p) D(e_q) for D = diag(signs), both products by
    cd_core.cd_multiply_exact."""
    failures = 0
    for p in range(DIM):
        for q in range(DIM):
            product = cd_core.cd_multiply_exact(DIM, unit(p), unit(q))
            image = [signs[k] * x for k, x in enumerate(product)]
            if image != list(cd_core.cd_multiply_exact(DIM, unit(p, signs[p]), unit(q, signs[q]))):
                failures += 1
    return failures


def mask_item(mask: int) -> int:
    return automorphism_failures([sign(mask, k) for k in range(DIM)])


def transport_item(task: tuple[int, bool]) -> dict[str, Any]:
    """Whether z -> chi_m z, or its conjugate, sends z0(N-) exactly to z0(N+), or up to a nonzero scalar."""
    mask, anti = task
    z_minus, z_plus = ws.build_slice("N-").z0, ws.build_slice("N+").z0
    image = sympy.Matrix([sign(mask, k + 1) * (sympy.conjugate(x) if anti else x) for k, x in enumerate(z_minus)])
    exact = bool(sympy.simplify(image - z_plus).is_zero_matrix)
    pivot = next(k for k in range(len(z_plus)) if z_plus[k] != 0)
    ratio = sympy.simplify(image[pivot] / z_plus[pivot]) if image[pivot] != 0 else None
    scaled = ratio is not None and bool(sympy.simplify(image - ratio * z_plus).is_zero_matrix)
    return {
        "mask": mask + (16 if anti else 0),
        "anti_linear": anti,
        "exact": exact,
        "up_to_scalar": scaled,
        "scalar": str(ratio) if scaled else None,
    }


def transport() -> list[dict[str, Any]]:
    return ordered_map(transport_item, [(mask, anti) for anti in (False, True) for mask in range(16)], min_items=2)


def conjugates_c(mask: int, z_minus: sympy.Matrix, z_plus: sympy.Matrix) -> bool:
    """chi_m C(z0(N-)) chi_m = C(z0(N+)) on the 15 x 15 matrices C(z) = sum_k z_k C_k of build_slice's basis."""
    basis = ws._c_basis()
    c_minus = sum((z_minus[k] * basis[k] for k in range(len(basis))), sympy.zeros(len(basis)))
    c_plus = sum((z_plus[k] * basis[k] for k in range(len(basis))), sympy.zeros(len(basis)))
    d = sympy.diag(*[sign(mask, k + 1) for k in range(len(basis))])
    return bool(sympy.simplify(d * c_minus * d - c_plus).is_zero_matrix)


def build() -> dict[str, Any]:
    failures = ordered_map(mask_item, list(range(32)), min_items=2)
    z_minus, z_plus = ws.build_slice("N-").z0, ws.build_slice("N+").z0
    rows = transport()
    linear_exact = [r["mask"] for r in rows if r["exact"] and not r["anti_linear"]]
    return {
        "conjugating_C": [m for m in linear_exact if conjugates_c(m, z_minus, z_plus)],
        "schema": "a5-grading-characters-v1",
        "automorphism_failures": {str(m): f for m, f in enumerate(failures)},
        "G1": all(f == 0 for f in failures),
        "transport": rows,
        "exact_maps": [r["mask"] for r in rows if r["exact"]],
        "projective_maps": [r["mask"] for r in rows if r["up_to_scalar"]],
    }


def self_test() -> None:
    clean = [sign(8, k) for k in range(DIM)]
    if automorphism_failures(clean):
        raise AssertionError("chi_8 fails to be an automorphism")
    broken = list(clean)
    broken[3] = -broken[3]
    if not automorphism_failures(broken):
        raise AssertionError("control: a non-character diagonal passes as an automorphism")
    print("self-test: a non-character diagonal is refused")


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
    text = json.dumps(build(), indent=1, sort_keys=True) + "\n"
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
        print(f"wrote {RESULT.name}")
        return 0
    if RESULT.read_text(encoding="utf-8") != text:
        print("grading-characters.json differs from the recomputed record", file=sys.stderr)
        return 1
    print("grading-characters.json reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
