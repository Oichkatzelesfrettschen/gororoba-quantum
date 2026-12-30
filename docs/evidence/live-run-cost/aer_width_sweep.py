"""Noisy density matrices by circuit width: CPU one circuit at a time, CPU side by side, and one CUDA card.

Run under the card lock with an interpreter whose Aer lists GPU:
  flock ~/.local/state/gororoba/gpu.lock python3 docs/evidence/live-run-cost/aer_width_sweep.py
"""

import json
import time
from typing import Any

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

# The seed is index 60 of docs/evidence/anu_qrng/draw-2026-12-27T032429Z.json.
# qubits, circuits, layers
SIZES = ((6, 78, 100), (7, 40, 60), (8, 24, 40), (9, 12, 24), (10, 12, 12), (11, 6, 8))
OPTIONS: dict[str, dict[str, Any]] = {
    "cpu one at a time": {"device": "CPU", "max_parallel_threads": 6, "max_parallel_experiments": 1},
    "cpu six at a time": {"device": "CPU", "max_parallel_threads": 6, "max_parallel_experiments": 6},
    "gpu": {"device": "GPU"},
    "gpu cuStateVec": {"device": "GPU", "cuStateVec_enable": True},
    "gpu single precision": {"device": "GPU", "precision": "single"},
}


def layered(qubits: int, layers: int) -> QuantumCircuit:
    circuit = QuantumCircuit(qubits)
    for layer in range(layers):
        for q in range(qubits):
            circuit.sx(q)
            # Any angle costs the same; an irrational step keeps the gates distinct.
            circuit.rz(0.618033988749895 * (1 + q + qubits * layer) % 6, q)
        for q in range(layer % 2, qubits - 1, 2):
            circuit.cz(q, q + 1)
    circuit.measure_all()
    return circuit


def main() -> None:
    noise = NoiseModel()
    noise.add_all_qubit_quantum_error(depolarizing_error(0.001, 1), ["sx"])
    noise.add_all_qubit_quantum_error(depolarizing_error(0.005, 2), ["cz"])
    for qubits, count, layers in SIZES:
        circuits = [layered(qubits, layers) for _ in range(count)]
        reference = None
        for label, options in OPTIONS.items():
            times = []
            for _ in range(2):
                simulator = AerSimulator(method="density_matrix", noise_model=noise, **options)
                cpu, wall = time.process_time(), time.perf_counter()
                result = simulator.run(circuits, shots=4096, seed_simulator=26418).result()
                times.append((time.perf_counter() - wall, time.process_time() - cpu))
                if not result.success:
                    raise RuntimeError(f"{qubits} qubits, {label}: {result.status}")
            counts = json.dumps([sorted(result.get_counts(k).items()) for k in range(count)])
            reference = reference or counts
            best = min(times)
            same = "equal" if counts == reference else "different"
            print(
                f"{qubits} qubits, {count} circuits, {label}: wall {best[0]:.2f} s, cpu {best[1]:.2f} s, {same} counts"
            )


if __name__ == "__main__":
    main()
