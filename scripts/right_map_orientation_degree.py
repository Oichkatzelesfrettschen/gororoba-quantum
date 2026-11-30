"""Orientation degree of the left and right kernel maps, and a transpiler seed sweep of the right map.

O1 and O2 of docs/evidence/annihilator-geometry/right-map-orientation-predictions.md: for every pair 0 < i < j < 2^n and
t = +-1, n = 4 to 7, the minus-arm orientation diagonal of the right map (right_kernel_map_routing.right_orientation)
differs from the left one (pathion_kernel_map.orientation_signs) at exactly the point x = i XOR j, and the left one has
odd truth-table weight, so its indicator has F_2 degree n and the right one degree at most n - 1. S1: the fused left
and the right map of the six operands of pathion_kernel_map.OPERANDS, compiled on the retained Kingston patch at level
3 under the 20 transpiler seeds 56793 to 56812, as right_kernel_map_routing.report compiles them under one.

--write writes docs/evidence/annihilator-geometry/right-map-orientation.json; --check recomputes it and compares bytes;
--self-test requires a left orientation with one extra flipped point to fail O1 and O2.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import coherent_algebra_routing as routing  # noqa: E402
import right_kernel_map_routing as right  # noqa: E402

from parallel import ordered_map  # noqa: E402
from pathion_kernel_map import OPERANDS, ORIENTATION, orientation_signs  # noqa: E402

RECORD = ROOT / "docs/evidence/annihilator-geometry/right-map-orientation.json"
LEVELS = range(4, 8)
SEEDS = range(56793, 56813)


def pair_facts(left: list[float], plus_right: list[float], m: int) -> tuple[bool, bool, bool]:
    """(the two differ at x = m alone, the left weight is odd, the right weight is even)."""
    differ = [x for x, (a, b) in enumerate(zip(left, plus_right, strict=True)) if a != b]
    left_weight = sum(1 for v in left if v < 0)
    right_weight = sum(1 for v in plus_right if v < 0)
    return differ == [m], left_weight % 2 == 1, right_weight % 2 == 0


def census_item(task: tuple[int, int]) -> list[int]:
    """[pairs, one-point differences, odd left weights, even right weights] over j > i and t = +-1 at level n."""
    n, i = task
    dim = 1 << n
    counts = [0, 0, 0, 0]
    for j in range(i + 1, dim):
        for t in (1, -1):
            operand = (i, j, t)
            facts = pair_facts(orientation_signs(operand, False, dim=dim), right.right_orientation(operand, dim), i ^ j)
            counts[0] += 1
            for k, fact in enumerate(facts, start=1):
                counts[k] += fact
    return counts


def census() -> dict[str, dict[str, int]]:
    tasks = [(n, i) for n in LEVELS for i in range(1, (1 << n) - 1)]
    results = ordered_map(census_item, tasks)
    out: dict[str, dict[str, int]] = {}
    for (n, _i), counts in zip(tasks, results, strict=True):
        entry = out.setdefault(str(n), {"pairs": 0, "one_point": 0, "left_odd": 0, "right_even": 0})
        for key, value in zip(("pairs", "one_point", "left_odd", "right_even"), counts, strict=True):
            entry[key] += value
    return out


def sweep() -> list[dict[str, Any]]:
    case = json.loads(routing.CASE.read_bytes())
    target = json.loads(routing.TARGET.read_bytes())["backends"]["ibm_kingston"]
    patch = case["fusion_placement"]["clusters"][0]["groups"][0]["selected_qubits"][0]
    edges = {tuple(edge) for edge in target["coupling"]["edges"]}
    patch_edges = sorted(
        [i, j] for i, a in enumerate(patch) for j, b in enumerate(patch) if (a, b) in edges or (b, a) in edges
    )
    circuits = {
        (o, side): right.template(o, side).assign_parameters({ORIENTATION: 0})
        for o in OPERANDS
        for side in (False, True)
    }
    tasks = [
        (f"{'right' if side else 'fused'}-{o[0]}-{o[1]}-s{seed}", circuits[(o, side)], patch_edges, seed)
        for o in OPERANDS
        for side in (False, True)
        for seed in SEEDS
    ]
    compiled = iter(ordered_map(routing.compile_row, tasks, min_items=1))
    rows = []
    for operand in OPERANDS:
        left = [next(compiled)["cz"] for _ in SEEDS]
        rcz = [next(compiled)["cz"] for _ in SEEDS]
        rows.append(
            {
                "operand": list(operand),
                "left_cz": left,
                "right_cz": rcz,
                "right_lower_seeds": sum(r < x for r, x in zip(rcz, left, strict=True)),
                "right_higher_seeds": sum(r > x for r, x in zip(rcz, left, strict=True)),
                "left_median_x2": int(2 * statistics.median(left)),
                "right_median_x2": int(2 * statistics.median(rcz)),
            }
        )
    return rows


def report() -> dict[str, Any]:
    levels = census()
    rows = sweep()
    by_operand = {tuple(row["operand"][:2]): row for row in rows}
    seeds = len(SEEDS)
    return {
        "schema": "right-map-orientation-v1",
        "seeds": [SEEDS.start, SEEDS.stop - 1],
        "optimization_level": 3,
        "levels": levels,
        "O1": all(v["one_point"] == v["pairs"] for v in levels.values()),
        "O2": all(v["left_odd"] == v["pairs"] == v["right_even"] for v in levels.values()),
        "sweep": rows,
        "S1": all(by_operand[k]["right_lower_seeds"] == seeds for k in ((1, 17), (1, 10), (1, 18)))
        and by_operand[(2, 27)]["right_lower_seeds"] == 0
        and all(by_operand[k]["right_median_x2"] < by_operand[k]["left_median_x2"] for k in ((1, 26), (1, 24))),
    }


def self_test() -> None:
    operand, dim = (1, 26, 1), 32
    left = orientation_signs(operand, False, dim=dim)
    plus_right = right.right_orientation(operand, dim)
    if pair_facts(left, plus_right, 1 ^ 26) != (True, True, True):
        raise AssertionError("the clean pair fails")
    broken = list(left)
    broken[3] = -broken[3]
    facts = pair_facts(broken, plus_right, 1 ^ 26)
    if facts[0] or facts[1]:
        raise AssertionError("a left orientation with one extra flip passes O1 or O2")
    print("self-test: one extra flipped point fails O1 and O2")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    data = (json.dumps(report(), indent=2) + "\n").encode()
    if args.check:
        if RECORD.read_bytes() != data:
            raise ValueError("the recomputed orientation census or sweep differs from the retained record")
    else:
        RECORD.write_bytes(data)


if __name__ == "__main__":
    main()
