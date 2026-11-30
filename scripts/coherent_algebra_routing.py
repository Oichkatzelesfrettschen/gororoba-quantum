"""Replay the gate-count comparison on the first retained Kingston replica and a four-qubit path."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import qiskit
from qiskit import QuantumCircuit, transpile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from coherent_cd_sign import sign_oracle  # noqa: E402
from parallel import ordered_map  # noqa: E402
from pathion_attachment_probe import E8_TERMS, W8_TERMS, weighted_block  # noqa: E402
from pathion_four_term_block import FourBlock, input_label  # noqa: E402
from pathion_kernel_map import OPERANDS, ORIENTATION, kernel_map_template  # noqa: E402
from pathion_kernel_map_fusion import fused_kernel_map_template  # noqa: E402
from pathion_projector_trace import COSETS, trace_quadrature  # noqa: E402

CASE = ROOT / "results/live/2026-11-30T012150.797374Z/record.json"
TARGET = ROOT / "docs/evidence/heron_platform/targets-v2.json"
RECORD = ROOT / "docs/evidence/annihilator-geometry/routing.json"
BASIS = ["cz", "rz", "sx", "x"]


def compile_row(task: tuple[str, QuantumCircuit, list[list[int]], int | None]) -> dict[str, Any]:
    name, circuit, edges, seed = task
    if seed is None:
        routed = transpile(
            circuit,
            basis_gates=BASIS,
            coupling_map=edges,
            initial_layout=list(range(circuit.num_qubits)),
            routing_method="basic",
            translation_method="translator",
            optimization_level=0,
            num_processes=1,
        )
    else:
        routed = transpile(
            circuit, basis_gates=BASIS, coupling_map=edges, seed_transpiler=seed, optimization_level=3, num_processes=1
        )
    return {
        "circuit": name,
        "routing": "fixed layout and basic swaps" if seed is None else "retained seed level 3",
        "qubits": circuit.num_qubits,
        "cz": int(routed.count_ops().get("cz", 0)),
        "depth": routed.depth(),
    }


def report() -> dict[str, Any]:
    case = json.loads(CASE.read_bytes())
    target = json.loads(TARGET.read_bytes())["backends"]["ibm_kingston"]
    patch = case["fusion_placement"]["clusters"][0]["groups"][0]["selected_qubits"][0]
    seed = case["groups"][0]["seed_transpiler"]
    edges = {tuple(edge) for edge in target["coupling"]["edges"]}
    patch_edges = sorted(
        [i, j] for i, a in enumerate(patch) for j, b in enumerate(patch) if (a, b) in edges or (b, a) in edges
    )
    tasks: list[tuple[str, QuantumCircuit, list[list[int]], int | None]] = [
        ("sign-A3", sign_oracle(3), patch_edges, None)
    ]
    for operand in OPERANDS:
        for strategy, template in (("retained", kernel_map_template), ("fused", fused_kernel_map_template)):
            unbound = template(operand, measure=False)
            name = f"{strategy}-{operand[0]}-{operand[1]}"
            tasks.append((name, unbound.assign_parameters({ORIENTATION: 0}), patch_edges, seed))
            tasks.append((name + "-unbound", unbound, patch_edges, seed))
    line = [[i, j] for i in range(4) for j in range(4) if abs(i - j) == 1]
    for name, terms, signs in (("w8", W8_TERMS, (1, 1, 1, -1)), ("e8", E8_TERMS, (1, 1, 1, 1))):
        for k in range(32):
            block = FourBlock(name, terms, k)
            if min(input_label(block, i) for i in range(4)) == k:
                tasks.append((f"{name}-c{k}", weighted_block(block, 0.5, signs), line, None))
    trace_edges = [[i, j] for i, j in line if i < 3 and j < 3]
    for coset in COSETS:
        for arm, reverse, omit in (("forward", False, False), ("reverse", True, False), ("null", False, True)):
            tasks.append(
                (
                    f"trace-{arm}-c{coset}",
                    trace_quadrature(coset, 0, reverse=reverse, omit_middle=omit, measure=False),
                    trace_edges,
                    None,
                )
            )
    return {
        "qiskit": qiskit.__version__,
        "seeded_optimization_level": 3,
        "fixed_layout_optimization_level": 0,
        "trace_input": 0,
        "trace_edges": trace_edges,
        "basis": BASIS,
        "seed": seed,
        "seed_source": case["policy"]["seed_transpiler"],
        "patch": patch,
        "patch_edges": patch_edges,
        "weighted_block_edges": line,
        "weighted_block_b": "1/2",
        "inputs": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (CASE, TARGET)},
        "rows": ordered_map(compile_row, tasks, min_items=1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = (json.dumps(report(), indent=2) + "\n").encode()
    if args.check:
        if RECORD.read_bytes() != data:
            raise ValueError("compiled circuits differ from the retained routing comparison")
    else:
        RECORD.write_bytes(data)


if __name__ == "__main__":
    main()
