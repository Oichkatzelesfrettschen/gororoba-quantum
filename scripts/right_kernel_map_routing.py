"""Route the right-multiplication pathion kernel map beside the fused left map on the retained Kingston patch.

The right map takes the fused left template of pathion_kernel_map_fusion.py and replaces its one diagonal by the right
tables: SELECT signs s(x, unit) in place of s(unit, x), and the orientation diagonal from K_R = R_i^T t R_j. The XOR
layer is unchanged. R_a = -C L_a C (docs/evidence/cd-sign-pauli-structure/README.md, S4) gives both maps one nullity;
prediction R1 checks it on the ideal law and R2 compares routed CZ counts under the routing of
coherent_algebra_routing.py (docs/evidence/annihilator-geometry/right-map-predictions.md).

--write writes docs/evidence/annihilator-geometry/right-map-routing.json; --check recomputes it and compares bytes; both
refuse a record whose right tables depart from S4 (kernel identity, K_R = C K_L C, the template diagonal derived from
the left tables). --self-test runs the left-orientation mutant, which R1 cannot see and the diagonal check must reject.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import qiskit
import sympy
from qiskit import QuantumCircuit
from qiskit.circuit.library import DiagonalGate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import coherent_algebra_routing as routing  # noqa: E402

import cd_core  # noqa: E402
from parallel import ordered_map  # noqa: E402
from pathion_kernel_map import (  # noqa: E402
    DIM,
    OPERANDS,
    ORIENTATION,
    ZERO,
    ideal_law,
    nullity,
    orientation_signs,
    output_contrast,
)
from pathion_kernel_map_fusion import fused_kernel_map_template  # noqa: E402

RECORD = ROOT / "docs/evidence/annihilator-geometry/right-map-routing.json"


def right_matrix(unit: int, dim: int = DIM) -> np.ndarray:
    """R_(e_unit): column x holds s(x, unit) at row x XOR unit."""
    matrix = np.zeros((dim, dim))
    for x in range(dim):
        matrix[x ^ unit, x] = cd_core.cd_sign(dim, x, unit)
    return matrix


def left_matrix(unit: int, dim: int = DIM) -> np.ndarray:
    """L_(e_unit): column x holds s(unit, x) at row x XOR unit."""
    matrix = np.zeros((dim, dim))
    for x in range(dim):
        matrix[x ^ unit, x] = cd_core.cd_sign(dim, unit, x)
    return matrix


def kernel_facts(operand: tuple[int, int, int], dim: int = DIM) -> dict[str, bool]:
    """Exact checks of the right tables against the left ones for a = e_i + t e_j: ker R_a = ker L_a (a real pure
    imaginary a forces v_0 = 0 on ker L_a, where C acts as -1), and K_R = C K_L C, the orientation identity that
    R_a = -C L_a C gives."""
    i, j, t = operand
    left = sympy.Matrix(left_matrix(i, dim) + t * left_matrix(j, dim)).applyfunc(int)
    right = sympy.Matrix(right_matrix(i, dim) + t * right_matrix(j, dim)).applyfunc(int)
    rank = left.rank()
    conj = np.diag([1.0] + [-1.0] * (dim - 1))
    k_left = left_matrix(i, dim).T @ (t * left_matrix(j, dim))
    k_right = right_matrix(i, dim).T @ (t * right_matrix(j, dim))
    return {
        "kernels_equal": right.rank() == rank and left.col_join(right).rank() == rank,
        "orientation_conjugate": bool(np.array_equal(k_right, conj @ k_left @ conj)),
    }


def right_orientation(operand: tuple[int, int, int], dim: int = DIM) -> list[float]:
    """The minus-arm orientation diagonal of orientation_signs with K_R = R_i^T t R_j in place of K_L."""
    i, j, t = operand
    k_matrix = right_matrix(i, dim).T @ (t * right_matrix(j, dim))
    m = i ^ j
    signs = [1.0] * dim
    for k in range(dim):
        if k < k ^ m:
            signs[k ^ m] = -float(k_matrix[k ^ m, k])
    return signs


def fused_signs(operand: tuple[int, int, int], right: bool, dim: int = DIM) -> list[float]:
    """The one diagonal of the fused template: SELECT sign of the selected unit times the orientation sign."""
    i, j, _t = operand
    orient = right_orientation(operand, dim) if right else orientation_signs(operand, False, dim=dim)
    out = []
    for z in range(2 * dim):
        unit, x = (j if z >= dim else i), z % dim
        out.append(float(cd_core.cd_sign(dim, x, unit) if right else cd_core.cd_sign(dim, unit, x)) * orient[x])
    return out


def template(operand: tuple[int, int, int], right: bool) -> QuantumCircuit:
    """The fused left template, or the same circuit with the right-table diagonal; refuses a template whose diagonal
    the left formula does not reproduce."""
    fused = fused_kernel_map_template(operand, measure=False)
    diagonals = [k for k, inst in enumerate(fused.data) if isinstance(inst.operation, DiagonalGate)]
    if len(diagonals) != 1:
        raise ValueError("the fused template holds other than one diagonal")
    index = diagonals[0]
    params = [complex(v) for v in fused.data[index].operation.params]
    if not np.allclose(params, fused_signs(operand, False)):
        raise ValueError("the left formula does not reproduce the fused diagonal")
    if not right:
        return fused
    out = fused.copy_empty_like()
    for k, inst in enumerate(fused.data):
        out.append(DiagonalGate(fused_signs(operand, True)) if k == index else inst.operation, inst.qubits, inst.clbits)
    return out


def derived_right_signs(operand: tuple[int, int, int], dim: int = DIM) -> list[float]:
    """The right diagonal built from the left tables alone: s(x, u) = -c(x) c(x XOR u) s(u, x) for the SELECT signs and
    the orientation read from C K_L C, with c(0) = 1 and c(x) = -1 otherwise (S4)."""
    i, j, t = operand
    conj = np.diag([1.0] + [-1.0] * (dim - 1))
    k_matrix = conj @ (left_matrix(i, dim).T @ (t * left_matrix(j, dim))) @ conj
    m = i ^ j
    orient = [1.0] * dim
    for k in range(dim):
        if k < k ^ m:
            orient[k ^ m] = -float(k_matrix[k ^ m, k])
    out = []
    for z in range(2 * dim):
        unit, x = (j if z >= dim else i), z % dim
        sign = -conj[x, x] * conj[x ^ unit, x ^ unit] * cd_core.cd_sign(dim, unit, x)
        out.append(float(sign) * orient[x])
    return out


def diagonal_matches_left_derivation(operand: tuple[int, int, int]) -> bool:
    """Whether the one diagonal of the right template equals derived_right_signs; reads the circuit, not the tables."""
    circuit = template(operand, True)
    diagonals = [inst.operation for inst in circuit.data if isinstance(inst.operation, DiagonalGate)]
    if len(diagonals) != 1:
        return False
    return bool(np.allclose([complex(v) for v in diagonals[0].params], derived_right_signs(operand)))


def half_sum(operand: tuple[int, int, int], right: bool) -> float:
    circuit = template(operand, right)
    circuit.measure_all()
    laws = [ideal_law(circuit.assign_parameters({ORIENTATION: phase})) for phase in (np.pi, 0.0)]
    return float(output_contrast(laws[0], laws[1]).sum() / 2.0)


def ideal_item(task: tuple[tuple[int, int, int], bool]) -> int:
    """The half-sum as an integer; the replay gate admits float-free records only, so a non-integral half-sum is
    refused rather than rounded."""
    value = half_sum(*task)
    whole = round(value)
    if abs(value - whole) >= ZERO * 1e3:
        raise ValueError(f"the half-sum {value!r} of {task} is not an integer")
    return whole


def report() -> dict[str, Any]:
    case = json.loads(routing.CASE.read_bytes())
    target = json.loads(routing.TARGET.read_bytes())["backends"]["ibm_kingston"]
    patch = case["fusion_placement"]["clusters"][0]["groups"][0]["selected_qubits"][0]
    seed = case["groups"][0]["seed_transpiler"]
    edges = {tuple(edge) for edge in target["coupling"]["edges"]}
    patch_edges = sorted(
        [i, j] for i, a in enumerate(patch) for j, b in enumerate(patch) if (a, b) in edges or (b, a) in edges
    )
    tasks = [
        (
            f"{'right' if right else 'fused'}-{o[0]}-{o[1]}",
            template(o, right).assign_parameters({ORIENTATION: 0}),
            patch_edges,
            seed,
        )
        for o in OPERANDS
        for right in (False, True)
    ]
    compiled = ordered_map(routing.compile_row, tasks, min_items=1)
    ideal = ordered_map(ideal_item, [(o, right) for o in OPERANDS for right in (False, True)], min_items=1)
    rows = []
    for k, operand in enumerate(OPERANDS):
        left_row, right_row = compiled[2 * k], compiled[2 * k + 1]
        left_null, right_null = ideal[2 * k], ideal[2 * k + 1]
        rows.append(
            {
                "operand": list(operand),
                "nullity": nullity(operand),
                "left_half_sum": left_null,
                "right_half_sum": right_null,
                "left_cz": left_row["cz"],
                "left_depth": left_row["depth"],
                "right_cz": right_row["cz"],
                "right_depth": right_row["depth"],
                **kernel_facts(operand),
                "diagonal_from_left_tables": diagonal_matches_left_derivation(operand),
            }
        )
    retained = {row["circuit"]: row["cz"] for row in json.loads(routing.RECORD.read_bytes())["rows"]}
    return {
        "qiskit": qiskit.__version__,
        "optimization_level": 3,
        "basis": routing.BASIS,
        "seed": seed,
        "seed_source": f"{routing.CASE.relative_to(routing.ROOT)}: groups[0].seed_transpiler",
        "inputs": {
            str(path.relative_to(routing.ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (routing.CASE, routing.TARGET, routing.RECORD)
        },
        "patch": patch,
        "patch_edges": patch_edges,
        "rows": rows,
        "R1_holds": all(r["right_half_sum"] == r["nullity"] for r in rows),
        "left_matches_routing_json": all(
            retained[f"fused-{r['operand'][0]}-{r['operand'][1]}"] == r["left_cz"] for r in rows
        ),
        "R2_holds": all(r["right_cz"] < r["left_cz"] for r in rows),
    }


def self_test() -> None:
    """The left orientation inside the right diagonal keeps every half-sum of R1 and must fail the diagonal check."""
    global right_orientation
    clean = right_orientation
    try:
        right_orientation = lambda operand, dim=DIM: orientation_signs(operand, False, dim=dim)  # noqa: E731
        if any(diagonal_matches_left_derivation(operand) for operand in OPERANDS):
            raise AssertionError("the left orientation passes the right diagonal check")
        if [round(half_sum(operand, True)) for operand in OPERANDS] != [nullity(operand) for operand in OPERANDS]:
            raise AssertionError("the left orientation changed a half-sum; R1 was expected to be blind to it")
    finally:
        right_orientation = clean
    if not all(diagonal_matches_left_derivation(operand) for operand in OPERANDS):
        raise AssertionError("the clean right diagonal fails its check")
    print("self-test: the left-orientation mutant keeps R1 and fails the diagonal check")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    record = report()
    failed = [
        row["operand"]
        for row in record["rows"]
        if not (row["kernels_equal"] and row["orientation_conjugate"] and row["diagonal_from_left_tables"])
    ]
    if failed or not record["R1_holds"] or not record["left_matches_routing_json"]:
        raise ValueError(f"the right tables depart from S4 or R1 on {failed}")
    data = (json.dumps(record, indent=2) + "\n").encode()
    if args.check:
        if RECORD.read_bytes() != data:
            raise ValueError("compiled circuits differ from the retained right-map comparison")
    else:
        RECORD.write_bytes(data)


if __name__ == "__main__":
    main()
