"""Norms of nested products of unit sedenions, and the factorization of the Laplacian by dimension.

The record holds:

- the 84 elements e_a + s e_b, a < 8 < b, that divide zero, with their negatives, and for each such p an element q of
  the same set with p q / 2 in the set, so that a left-nested product of n of them, each scaled to norm 1, has the
  norm sqrt(2)^(n - 1);
- one such chain of twelve factors with the squared norm of every partial product;
- for dimensions 1 to 32 the number of basis cases (i, j, f) where e_i* (e_j f) + e_j* (e_i f) = 2 delta_ij f fails, the
  identity behind D* (D F) = Laplacian F for D = sum e_i d_i.

Signs come from gororoba_quantum/cd_core.py. The whole record takes 76 ms in one process on the build host, so it runs
serially.

Usage:
    "$PYTHON" scripts/sedenion_product_norm.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
from itertools import product
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from cd_null_operand_kernels import require, sign_table  # noqa: E402

SCHEMA = "sedenion-product-norm-v1"
FACTORS = 12
S16 = sign_table(4)
Vector = tuple[int, ...]


def multiply(x: Vector, y: Vector) -> Vector:
    out = [0] * 16
    for i, u in enumerate(x):
        if u:
            for k, v in enumerate(y):
                out[i ^ k] += S16[i][k] * u * v
    return tuple(out)


def pair(a: int, b: int, sign: int, scale: int = 1) -> Vector:
    return tuple(scale if k == a else scale * sign if k == b else 0 for k in range(16))


def divisors() -> list[Vector]:
    """The two-term elements across the halves that kill another one, with both signs."""
    all_pairs = [pair(a, b, s) for a in range(1, 8) for b in range(9, 16) for s in (1, -1)]
    found = [x for x in all_pairs if any(not any(multiply(x, y)) for y in all_pairs)]
    return found + [tuple(-v for v in x) for x in found]


def partners(elements: list[Vector]) -> dict[Vector, Vector]:
    """p -> the first q with p q = 2 r, r in the set; the unit multiples of p and q have a product of norm sqrt(2)."""
    known = set(elements)
    out = {}
    for p in elements:
        for q in elements:
            value = multiply(p, q)
            if all(v % 2 == 0 for v in value) and tuple(v // 2 for v in value) in known:
                out[p] = q
                break
    return out


def chain(following: dict[Vector, Vector], start: Vector) -> list[int]:
    """Squared norms of the partial products of unit elements: (p_1 p_2 ...) with factors q / sqrt(2)."""
    norms, current, power = [1], start, 0
    # The partial product of k + 1 unit factors is sqrt(2)^power * current / sqrt(2).
    for _ in range(FACTORS - 1):
        value = multiply(current, following[current])
        current, power = tuple(v // 2 for v in value), power + 1
        norms.append(2**power * sum(v * v for v in current) // 2)
    return norms


def laplacian_failures(n: int) -> dict[str, int]:
    signs, size = sign_table(n), 1 << n
    failures = 0
    for i, j, f in product(range(size), repeat=3):
        value: dict[int, int] = {}
        for a, b in ((i, j), (j, i)):
            unit = a ^ b ^ f
            value[unit] = value.get(unit, 0) + (1 if a == 0 else -1) * signs[b][f] * signs[a][b ^ f]
        failures += {k: v for k, v in value.items() if v} != ({f: 2} if i == j else {})
    return {"dimension": size, "cases": size**3, "failures": failures}


def record() -> dict[str, Any]:
    elements = divisors()
    following = partners(elements)
    return {
        "schema": SCHEMA,
        "divisors": len(elements),
        "with_partner": len(following),
        "chain_squared_norms": chain(following, elements[0]),
        "laplacian": [laplacian_failures(n) for n in range(6)],
    }


def verify(data: dict[str, Any]) -> None:
    require(data["schema"] == SCHEMA, "schema")
    require((data["divisors"], data["with_partner"]) == (168, 168), "every divisor has a partner")
    require(data["chain_squared_norms"] == [2**k for k in range(FACTORS)], "the chain")
    rows = data["laplacian"]
    require([row["dimension"] for row in rows] == [1, 2, 4, 8, 16, 32], "the dimensions")
    for row in rows:
        require(row["cases"] == row["dimension"] ** 3, f"cases at {row}")
    require([row["failures"] for row in rows] == [0, 0, 0, 0, 672, 10080], "the factorization by dimension")


def self_test() -> None:
    require(not any(multiply(pair(1, 10, 1), pair(4, 15, -1))), "(e_1 + e_10)(e_4 - e_15) = 0")
    require(laplacian_failures(3)["failures"] == 0, "octonions")
    require(laplacian_failures(4)["failures"] > 0, "sedenions")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test: pass")
        return 0
    data = record()
    text = json.dumps(data, indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    verify(data)
    if args.check:
        require(args.check.read_text() == text, f"{args.check} differs from the replay")
    print("record: pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
