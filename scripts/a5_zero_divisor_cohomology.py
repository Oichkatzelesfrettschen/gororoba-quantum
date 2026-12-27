"""Points over finite fields of the two hypersurfaces of zero divisors of the 32-dimensional Cayley-Dickson algebra.

Q = u.u + mu^2 + v.v and G = Q^2 - 4 ((u.u)(v.v) - (u.v)^2) on (u, mu, v) in K^7 x K x K^7. The record holds:

- the numbers of points of V(Q), V(G) and V(Q) n V(G) over five prime fields, from the exact distribution of
  (u.u, v.v, u.v), and over three elements by a direct count of all 3^15 points;
- the numbers of points of the fibers of {G = 0, mu = 1} over p = u + i v, over five elements with i = 2.

Usage:
    "$PYTHON" scripts/a5_zero_divisor_cohomology.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / "scripts", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(folder))
from cd_null_operand_kernels import require  # noqa: E402

from parallel import ordered_map  # noqa: E402

SCHEMA = "a5-zero-divisor-cohomology-v1"
PRIMES = (3, 5, 7, 11, 13)
CHUNK = 3**12
Triple = tuple[int, int, int]


def distribution(q: int) -> Counter[Triple]:
    """The number of pairs (u, v) in F_q^7 x F_q^7 for each (u.u, v.v, u.v)."""
    atom: Counter[Triple] = Counter((a * a % q, b * b % q, a * b % q) for a, b in product(range(q), repeat=2))
    total: Counter[Triple] = Counter({(0, 0, 0): 1})
    for _ in range(7):
        following: Counter[Triple] = Counter()
        for (a, b, c), n in total.items():
            for (x, y, z), m in atom.items():
                following[(a + x) % q, (b + y) % q, (c + z) % q] += n * m
        total = following
    return total


def points(q: int) -> dict[str, int]:
    found = {"q": q, "Q": 0, "G": 0, "both": 0}
    for (a, b, c), n in distribution(q).items():
        for mu in range(q):
            first = (a + b + mu * mu) % q
            second = (first * first - 4 * (a * b - c * c)) % q
            found["Q"] += n * (first == 0)
            found["G"] += n * (second == 0)
            found["both"] += n * (first == 0 == second)
    return found


def formulas(q: int) -> dict[str, int]:
    e = 1 if q % 4 == 1 else -1
    return {
        "q": q,
        "Q": q**14,
        "G": q**14 + e * (q**13 - q**12 - q**7 + q**6),
        "both": q**13 + q**8 - q**7,
    }


def direct_chunk(start: int) -> list[int]:
    digits = np.arange(start * CHUNK, (start + 1) * CHUNK)
    x = np.stack([(digits // 3**k) % 3 for k in range(15)], axis=1)
    u, v, mu = x[:, :7], x[:, 7:14], x[:, 14]
    a, b, c = (u * u).sum(1), (v * v).sum(1), (u * v).sum(1)
    first = (a + b + mu * mu) % 3
    second = (first * first - 4 * (a * b - c * c)) % 3
    return [int((first == 0).sum()), int((second == 0).sum()), int(((first == 0) & (second == 0)).sum())]


def fiber(head: Triple) -> tuple[str, int]:
    """The kind of the point p = (head, 0, 0, 0, 0) over F_5 and the size of its fiber."""
    q = 5
    grid = np.stack([(np.arange(q**7) // q**k) % q for k in range(7)], axis=1)
    p = np.array([*head, 0, 0, 0, 0])
    value = int(p @ p) % q
    zero = (value * (grid * grid).sum(1) + 2 * (grid @ p) + 1) % q == 0
    shifted = value * grid + p
    if value:
        require(bool((zero == ((shifted * shifted).sum(1) % q == 0)).all()), "the fiber is the shifted null cone")
    return "p = 0" if not p.any() else "p.p != 0" if value else "p.p = 0", int(zero.sum())


def fibers() -> dict[str, list[int]]:
    """Fiber sizes over F_5 at the 5^3 points p on the first three units, by the value of p.p."""
    sizes: dict[str, set[int]] = {"p = 0": set(), "p.p = 0": set(), "p.p != 0": set()}
    for kind, size in ordered_map(fiber, list(product(range(5), repeat=3)), min_items=2):
        sizes[kind].add(size)
    return {name: sorted(found) for name, found in sizes.items()}


def record() -> dict[str, Any]:
    direct = np.array(ordered_map(direct_chunk, list(range(3**15 // CHUNK)), min_items=2)).sum(axis=0)
    return {
        "schema": SCHEMA,
        "points": ordered_map(points, list(PRIMES), min_items=2),
        "direct_three_elements": dict(zip(("Q", "G", "both"), (int(n) for n in direct), strict=True)),
        "fibers_five_elements": fibers(),
    }


def verify(data: dict[str, Any]) -> None:
    require(data["schema"] == SCHEMA, "schema")
    require(data["points"] == [formulas(q) for q in PRIMES], "the numbers of points")
    require({"q": 3, **data["direct_three_elements"]} == formulas(3), "the direct count over three elements")
    expected = {"p = 0": [0], "p.p = 0": [5**6], "p.p != 0": [5**6]}
    require(data["fibers_five_elements"] == expected, "the fibers")


def self_test() -> None:
    require(points(3) == formulas(3), "three elements")
    require(sum(distribution(3).values()) == 3**14, "every pair is counted")
    require(formulas(5)["G"] == 7080015625, "five elements")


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
