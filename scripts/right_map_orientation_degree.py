"""Orientation degree of the left and right kernel maps, a selection-orientation ablation and a QRNG-seeded sweep.

O1 and O2 of docs/evidence/annihilator-geometry/right-map-orientation-predictions.md, for every pair
0 < i < j < 2^n and t = +-1, n = 2 to 7: the minus-arm orientation diagonal of the right map
(right_kernel_map_routing.right_orientation) differs from the left one (pathion_kernel_map.orientation_signs) at
exactly the point x = i XOR j (O1, all n), and for n >= 3 the left one has odd truth-table weight, so its indicator has
F_2 degree n and the right one degree at most n - 1 (O2; the record keeps n = 2, where the half-cube parity argument
fails, as its counterexample).

S1 and the ablation: the six operands of pathion_kernel_map.OPERANDS, compiled on the retained Kingston patch at level 3
under the retained seed (read from the case record) and the 20 QRNG seeds of SWEEP_SEEDS, in four variants of the one
fused diagonal: left or right SELECT signs times left or right orientation. The left-left variant is the fused left
map and the right-right variant the right map of right_kernel_map_routing.py.

--write writes docs/evidence/annihilator-geometry/right-map-orientation.json; --check recomputes it and compares bytes;
both refuse a record in which O1, O2 or S1 fails. --self-test requires a left orientation with one extra flipped
point, a right orientation with one extra flipped point, a tie on e2 + e27 and a false verdict each to fail.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
from pathlib import Path
from typing import Any

import qiskit
from qiskit import QuantumCircuit
from qiskit.circuit.library import DiagonalGate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import coherent_algebra_routing as routing  # noqa: E402
import right_kernel_map_routing as right  # noqa: E402

import cd_core  # noqa: E402
from parallel import ordered_map  # noqa: E402
from pathion_kernel_map import DIM, OPERANDS, ORIENTATION, orientation_signs  # noqa: E402

RECORD = ROOT / "docs/evidence/annihilator-geometry/right-map-orientation.json"
LEVELS = range(2, 8)
# docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json, indices 0 to 19 in order.
SWEEP_SEEDS = (
    40682, 40656, 44817, 14180, 44661, 48026, 32040, 11159, 4702, 12265,
    39691, 27535, 60467, 41509, 60608, 54324, 31783, 1013, 52600, 16239,
)  # fmt: skip
SEED_DRAW = "docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json"
VARIANTS = ((False, False), (False, True), (True, False), (True, True))
LOWER = ((1, 17), (1, 26), (1, 10), (1, 18), (1, 24))
HIGHER = ((2, 27),)


def pair_facts(left: list[float], right_orientation: list[float], m: int) -> tuple[bool, bool, bool]:
    """(the two differ at x = m alone, the left weight is odd, the right weight is even)."""
    differ = [x for x, (a, b) in enumerate(zip(left, right_orientation, strict=True)) if a != b]
    left_weight = sum(1 for v in left if v < 0)
    right_weight = sum(1 for v in right_orientation if v < 0)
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


def variant_signs(operand: tuple[int, int, int], right_select: bool, right_orient: bool) -> list[float]:
    """The fused diagonal with SELECT signs and orientation chosen independently from the left or right tables."""
    i, j, _t = operand
    orient = right.right_orientation(operand, DIM) if right_orient else orientation_signs(operand, False, dim=DIM)
    out = []
    for z in range(2 * DIM):
        unit, x = (j if z >= DIM else i), z % DIM
        sign = cd_core.cd_sign(DIM, x, unit) if right_select else cd_core.cd_sign(DIM, unit, x)
        out.append(float(sign) * orient[x])
    return out


def variant_template(operand: tuple[int, int, int], right_select: bool, right_orient: bool) -> QuantumCircuit:
    fused = right.template(operand, False)
    index = next(k for k, inst in enumerate(fused.data) if isinstance(inst.operation, DiagonalGate))
    out = fused.copy_empty_like()
    for k, inst in enumerate(fused.data):
        operation = DiagonalGate(variant_signs(operand, right_select, right_orient)) if k == index else inst.operation
        out.append(operation, inst.qubits, inst.clbits)
    return out.assign_parameters({ORIENTATION: 0})


def sweep() -> dict[str, Any]:
    case = json.loads(routing.CASE.read_bytes())
    target = json.loads(routing.TARGET.read_bytes())["backends"]["ibm_kingston"]
    patch = case["fusion_placement"]["clusters"][0]["groups"][0]["selected_qubits"][0]
    retained_seed = case["groups"][0]["seed_transpiler"]
    seeds = [retained_seed, *SWEEP_SEEDS]
    edges = {tuple(edge) for edge in target["coupling"]["edges"]}
    patch_edges = sorted(
        [i, j] for i, a in enumerate(patch) for j, b in enumerate(patch) if (a, b) in edges or (b, a) in edges
    )
    if not all(variant_signs(o, False, False) == right.fused_signs(o, False) for o in OPERANDS) or not all(
        variant_signs(o, True, True) == right.fused_signs(o, True) for o in OPERANDS
    ):
        raise ValueError("the left-left or right-right variant departs from right_kernel_map_routing")
    circuits = {(o, v): variant_template(o, *v) for o in OPERANDS for v in VARIANTS}
    tasks = [
        (f"{o[0]}-{o[1]}-sel{int(v[0])}-ori{int(v[1])}-s{seed}", circuits[(o, v)], patch_edges, seed)
        for o in OPERANDS
        for v in VARIANTS
        for seed in seeds
    ]
    compiled = iter(ordered_map(routing.compile_row, tasks, min_items=1))
    rows = []
    for operand in OPERANDS:
        counts = {v: [next(compiled)["cz"] for _ in seeds] for v in VARIANTS}
        left, rcz = counts[(False, False)], counts[(True, True)]
        rows.append(
            {
                "operand": list(operand),
                "left_cz": left,
                "right_cz": rcz,
                "right_lower_seeds": sum(r < x for r, x in zip(rcz, left, strict=True)),
                "right_higher_seeds": sum(r > x for r, x in zip(rcz, left, strict=True)),
                "median_x2": {
                    f"sel_{'R' if v[0] else 'L'}_ori_{'R' if v[1] else 'L'}": int(2 * statistics.median(c))
                    for v, c in counts.items()
                },
            }
        )
    return {
        "qiskit": qiskit.__version__,
        "optimization_level": 3,
        "basis": routing.BASIS,
        "arm": "minus (ORIENTATION = 0), bound",
        "seeds": seeds,
        "seed_source": {
            "retained": f"{routing.CASE.relative_to(ROOT)}: groups[0].seed_transpiler",
            "sweep": f"{SEED_DRAW}, indices 0 to 19",
        },
        "patch": patch,
        "patch_edges": patch_edges,
        "inputs": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (routing.CASE, routing.TARGET)
        },
        "rows": rows,
    }


def verdicts(levels: dict[str, dict[str, int]], rows: list[dict[str, Any]]) -> dict[str, bool]:
    seeds = len(rows[0]["left_cz"]) if rows else 0
    by_operand = {tuple(row["operand"][:2]): row for row in rows}
    return {
        "O1": all(v["one_point"] == v["pairs"] for v in levels.values()),
        "O2": all(v["left_odd"] == v["pairs"] == v["right_even"] for n, v in levels.items() if int(n) >= 3),
        "S1": seeds > 0
        and all(k in by_operand and by_operand[k]["right_lower_seeds"] == seeds for k in LOWER)
        and all(k in by_operand and by_operand[k]["right_higher_seeds"] == seeds for k in HIGHER),
    }


def report() -> dict[str, Any]:
    levels = census()
    swept = sweep()
    return {"schema": "right-map-orientation-v2", "levels": levels, **swept, **verdicts(levels, swept["rows"])}


def self_test() -> None:
    operand, dim = (1, 26, 1), 32
    left = orientation_signs(operand, False, dim=dim)
    right_orientation = right.right_orientation(operand, dim)
    if pair_facts(left, right_orientation, 1 ^ 26) != (True, True, True):
        raise AssertionError("the clean pair fails")
    broken = list(left)
    broken[3] = -broken[3]
    facts = pair_facts(broken, right_orientation, 1 ^ 26)
    if facts[0] or facts[1]:
        raise AssertionError("a left orientation with one extra flip passes O1 or O2")
    broken_right = list(right_orientation)
    broken_right[3] = -broken_right[3]
    if pair_facts(left, broken_right, 1 ^ 26)[2]:
        raise AssertionError("a right orientation with one extra flip keeps even weight")
    levels = {"3": {"pairs": 2, "one_point": 2, "left_odd": 2, "right_even": 2}}
    rows = [
        {"operand": [i, j, 1], "right_lower_seeds": 2, "right_higher_seeds": 0, "left_cz": [1, 1]} for i, j in LOWER
    ]
    rows.append({"operand": [2, 27, 1], "right_lower_seeds": 0, "right_higher_seeds": 2, "left_cz": [1, 1]})
    if not all(verdicts(levels, rows).values()):
        raise AssertionError("the clean verdict fixture fails")
    rows[-1] = {**rows[-1], "right_higher_seeds": 1}
    if verdicts(levels, rows)["S1"]:
        raise AssertionError("a tie on e2 + e27 passes S1")
    if verdicts({"3": {**levels["3"], "left_odd": 1}}, rows)["O2"]:
        raise AssertionError("an even left weight passes O2")
    print("self-test: 4 controls rejected")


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
    record = report()
    failed = [name for name in ("O1", "O2", "S1") if not record[name]]
    if failed:
        raise ValueError(f"the recomputed record fails {failed}")
    data = (json.dumps(record, indent=2) + "\n").encode()
    if args.check:
        if RECORD.read_bytes() != data:
            raise ValueError("the recomputed orientation census or sweep differs from the retained record")
    else:
        RECORD.write_bytes(data)


if __name__ == "__main__":
    main()
