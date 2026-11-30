"""MATH-304: per-shot resolution of r, fractional-rzz witness against Protocol B, ideal and under entangler noise.

W prepares |+>_s |0>_d, applies rzz(2 arctan r) and reads <X_s>. B is Protocol B of the outside analysis
(selector s, data d, flag f, fixed C = 2): H on s, a flag rotation multiplexed by s to amplitudes 1/C and r/C,
controlled-Y from s to d with d in a Y eigenstate of sign eta, H on s, success on s = 0 and f = 0,
p_eta = (1 + eta r)^2 / (4 C^2). Every number is an exact density-matrix expectation; nothing is sampled, so no
seed enters.

Usage: "$PYTHON" rzz_witness_compare.py --out FILE | --check FILE
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import DensityMatrix
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

C = 2.0
R_GRID = (0.5, 1.0, 2.0)
NOISE = (0.0, 0.002, 0.005, 0.01)
STEP = 1e-4
BASIS = ["cz", "rz", "sx", "x"]


def witness(r: float, mutated: bool = False) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    if not mutated:
        qc.rzz(2 * math.atan(r), 0, 1)
    qc.h(0)  # X_s read as Z after H
    return qc


def protocol_b(r: float, eta: int) -> QuantumCircuit:
    s, d, f = 0, 1, 2
    qc = QuantumCircuit(3)
    qc.h(s)
    # data in the Y eigenstate of sign eta
    qc.h(d)
    qc.s(d) if eta > 0 else qc.sdg(d)
    a0 = 2 * math.acos(1 / C)
    a1 = 2 * math.acos(r / C)
    # multiplexed RY on f: amplitude of |0>_f is 1/C on s = 0 and r/C on s = 1 (two CZ)
    qc.ry((a0 + a1) / 2, f)
    qc.cz(s, f)
    qc.ry((a0 - a1) / 2, f)
    qc.cz(s, f)
    qc.cy(s, d)
    qc.h(s)
    return qc


def probabilities(qc: QuantumCircuit, p2: float) -> list[float]:
    native = transpile(qc, basis_gates=[*BASIS, "rzz"] if "rzz" in qc.count_ops() else BASIS, optimization_level=0)
    native.save_density_matrix()
    model = NoiseModel()
    if p2 > 0:
        model.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ["cz", "rzz"])
    sim = AerSimulator(method="density_matrix", noise_model=model)
    rho = sim.run(native, shots=1).result().data()["density_matrix"]
    return [float(x) for x in DensityMatrix(rho).probabilities()]


def entanglers(qc: QuantumCircuit) -> int:
    native = transpile(qc, basis_gates=[*BASIS, "rzz"] if "rzz" in qc.count_ops() else BASIS, optimization_level=0)
    ops = native.count_ops()
    return int(ops.get("cz", 0) + ops.get("rzz", 0))


def x_witness(r: float, p2: float, mutated: bool = False) -> float:
    p = probabilities(witness(r, mutated), p2)
    return (p[0] + p[2]) - (p[1] + p[3])  # qubit 0 is the selector (little-endian)


def p_success(r: float, eta: int, p2: float) -> float:
    p = probabilities(protocol_b(r, eta), p2)
    # s = bit 0, f = bit 2 both zero: indices 0 (d=0) and 2 (d=1)
    return p[0] + p[2]


def resolution(p2: float) -> dict[str, float]:
    x = x_witness(1.0, p2)
    slope_w = (x_witness(1.0 + STEP, p2) - x_witness(1.0 - STEP, p2)) / (2 * STEP)
    se_w = math.sqrt(max(1 - x * x, 0.0)) / abs(slope_w)
    pp, pm = p_success(1.0, 1, p2), p_success(1.0, -1, p2)
    dp = (p_success(1.0 + STEP, 1, p2) - p_success(1.0 + STEP, -1, p2)) - (
        p_success(1.0 - STEP, 1, p2) - p_success(1.0 - STEP, -1, p2)
    )
    slope_b = dp / (2 * STEP)
    se_b = math.sqrt(2 * (pp * (1 - pp) + pm * (1 - pm))) / abs(slope_b)
    return {"p2": p2, "se_w": round(se_w, 6), "se_b": round(se_b, 6), "shot_ratio": round((se_b / se_w) ** 2, 4)}


def build() -> dict[str, object]:
    laws = []
    for r in R_GRID:
        laws.append(
            {
                "r": r,
                "w_x": round(x_witness(r, 0.0), 12),
                "w_x_law": round((1 - r * r) / (1 + r * r), 12),
                "b_p_plus": round(p_success(r, 1, 0.0), 12),
                "b_p_minus": round(p_success(r, -1, 0.0), 12),
                "b_law_plus": round((1 + r) ** 2 / (4 * C * C), 12),
                "b_law_minus": round((1 - r) ** 2 / (4 * C * C), 12),
            }
        )
    mutated = {str(r): round(x_witness(r, 0.0, mutated=True), 12) for r in R_GRID}
    return {
        "schema": "math-304-rzz-witness-v1",
        "laws": laws,
        "entanglers": {"w": entanglers(witness(1.0)), "b": entanglers(protocol_b(1.0, 1))},
        "mutation_x_by_r": mutated,
        "resolution_at_r1": [resolution(p2) for p2 in NOISE],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(build(), indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(text)
        return 0
    if args.check.read_text(encoding="utf-8") != text:
        print("rzz_witness_compare: the record differs from a fresh build", file=sys.stderr)
        return 1
    print("rzz_witness_compare: the record matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
