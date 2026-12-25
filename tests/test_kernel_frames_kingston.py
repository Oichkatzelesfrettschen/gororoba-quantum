"""The Kingston frame circuits keep each source law and one pulse pattern a source."""

from __future__ import annotations

import numpy as np
import pytest
from gororoba_quantum import kernel_frames_kingston as kingston
from qiskit import QuantumCircuit
from qiskit.circuit.library import RGate

PATTERN_SEED = 46769  # index 59 of docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json
REMOVAL_SEED = 4449  # index 60 of the same draw


def source_law(source: list, patch: tuple[str, ...]) -> np.ndarray:
    """Noiseless outcome law of a prx, cz and measure list, simulated on the patch wires."""
    built, measured = QuantumCircuit(4), []
    for step in source:
        qubits = [patch.index(q) for q in step["locus"]]
        if step["name"] == "prx":
            built.append(RGate(step["args"]["angle"], step["args"]["phase"]), qubits)
        elif step["name"] == "cz":
            built.cz(*qubits)
        else:
            measured = qubits
    return law(built, measured)


def law(built: QuantumCircuit, measured: list[int]) -> np.ndarray:
    """Law of the measured wires, the first as the lowest bit; numpy products keep 128 circuits inside the budget."""
    state = np.zeros((2,) * 4, dtype=complex)
    state[0, 0, 0, 0] = 1
    for step in built.data:
        if step.operation.name in ("barrier", "measure"):
            continue
        axes = [3 - built.find_bit(q).index for q in step.qubits][::-1]
        count = len(axes)
        gate = step.operation.to_matrix().reshape((2,) * 2 * count)
        state = np.moveaxis(np.tensordot(gate, state, (range(count, 2 * count), axes)), range(count), axes)
    index = np.arange(16)
    out = np.zeros(2 ** len(measured))
    np.add.at(out, sum(((index >> wire) & 1) << n for n, wire in enumerate(measured)), np.abs(state.ravel()) ** 2)
    return out


def circuit_law(built: QuantumCircuit) -> np.ndarray:
    measured = {
        built.find_bit(step.clbits[0]).index: built.find_bit(step.qubits[0]).index
        for step in built.data
        if step.operation.name == "measure"
    }
    return law(built, [measured[n] for n in range(len(measured))])


def test_every_circuit_has_the_law_of_its_source() -> None:
    patch, kernel, search = kingston.sources()
    compiled, grover = kingston.kernel_circuits(), kingston.grover_circuits()
    if (len(compiled), len(grover), len(kernel), len(search)) != (96, 32, 8, 2):
        raise AssertionError((len(compiled), len(grover), len(kernel), len(search)))
    laws = {name: source_law(source, patch) for name, source in (kernel | search).items()}
    for built in compiled + grover:
        (name,) = [n for n in laws if built.name.startswith(n + "-")]
        if not np.allclose(circuit_law(built), laws[name], rtol=0, atol=1e-9):
            raise AssertionError(f"{built.name} differs from the law of its source")
        if not set(built.count_ops()) <= {"rz", "sx", "cz", "barrier", "measure"}:
            raise AssertionError(f"{built.name} holds {set(built.count_ops())}")


@pytest.mark.parametrize("seed", [PATTERN_SEED, REMOVAL_SEED])
def test_pattern_check_passes_on_frames_and_fails_without_one_sx(seed: int) -> None:
    patch, kernel, search = kingston.sources()
    draws = np.random.default_rng(seed)
    for name, source in (kernel | search).items():
        framed = [kingston.circuit(kingston.frames.frame(source, patch, draws), patch, f"{name}-{n}") for n in range(4)]
        kingston.same_pattern(framed)
        sx = [i for i, step in enumerate(framed[-1].data) if step.operation.name == "sx"]
        del framed[-1].data[sx[int(draws.integers(len(sx)))]]
        with pytest.raises(ValueError, match="pulse patterns"):
            kingston.same_pattern(framed)
