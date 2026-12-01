"""Grading characters of A_5 and the transport of the N- basepoint to the N+ basepoint.

For m in F_2^5, chi_m(e_k) = (-1)^popcount(k & m) e_k. G1: each chi_m is an automorphism of A_5 (cd_core, all 1024
basis products). On the complex coordinates z_k = y_k + i y_(16+k), k = 1..15, of A_5 = A_4 + A_4, chi_m with bit 16
clear acts linearly as z_k -> chi_m(k) z_k, and chi_16 (A5-013's phi(a, b) = (a, -b)) acts as complex conjugation, so
chi_(m + 16) is z -> chi_m(z) conjugated. G3: for each of the 32 maps this program tests whether it sends the retained
basepoint z0(N-) of weight_slice_fiber_relations.build_slice exactly to z0(N+), and whether up to a nonzero scalar.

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


def automorphism_failures(signs: list[int]) -> int:
    """Basis pairs (p, q) where D(e_p e_q) != D(e_p) D(e_q) for the diagonal D = diag(signs)."""
    return sum(
        signs[p ^ q] * cd_core.cd_sign(DIM, p, q) != signs[p] * signs[q] * cd_core.cd_sign(DIM, p, q)
        for p in range(DIM)
        for q in range(DIM)
    )


def mask_item(mask: int) -> int:
    return automorphism_failures([sign(mask, k) for k in range(DIM)])


def transport(z_minus: sympy.Matrix, z_plus: sympy.Matrix) -> list[dict[str, Any]]:
    rows = []
    for anti in (False, True):
        for mask in range(16):
            image = sympy.Matrix(
                [sign(mask, k + 1) * (sympy.conjugate(x) if anti else x) for k, x in enumerate(z_minus)]
            )
            exact = bool(sympy.simplify(image - z_plus).is_zero_matrix)
            pivot = next(k for k in range(len(z_plus)) if z_plus[k] != 0)
            ratio = sympy.simplify(image[pivot] / z_plus[pivot]) if image[pivot] != 0 else None
            scaled = ratio is not None and bool(sympy.simplify(image - ratio * z_plus).is_zero_matrix)
            rows.append({"mask": mask + (16 if anti else 0), "anti_linear": anti, "exact": exact,
                         "up_to_scalar": scaled, "scalar": str(ratio) if scaled else None})  # fmt: skip
    return rows


def build() -> dict[str, Any]:
    failures = ordered_map(mask_item, list(range(32)), min_items=2)
    z_minus, z_plus = ws.build_slice("N-").z0, ws.build_slice("N+").z0
    rows = transport(z_minus, z_plus)
    return {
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
