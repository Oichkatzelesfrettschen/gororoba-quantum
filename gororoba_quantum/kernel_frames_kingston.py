"""Frame circuits of the A_5 complex kernel and of one-iteration Grover search for ibm_kingston.

Each circuit acts on four local wires with the star center at wire 0. A PRX becomes rz, sx, rz for a quarter turn and
two sx for any other angle. A barrier stands between two sx of one wire that no cz separates, so that no pass merges
them and the frames of one source hold the same pulses.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import pauli_frame_plan as plan  # noqa: E402
import pauli_frames as frames  # noqa: E402

import grover4_depth as grover  # noqa: E402

KERNEL_FRAME_SEED = 974  # index 57 of docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json
GROVER_FRAME_SEED = 53704  # index 58 of the same draw
COPIES, KERNEL_FRAMES, GROVER_FRAMES = 2, 10, 8


def circuit(source: frames.Instructions, patch: tuple[str, ...], name: str) -> QuantumCircuit:
    """The prx, cz and measure list as rz, sx, cz; classical bit n reads the n-th measured qubit."""
    order = [patch[model.CENTER], *(patch[leaf] for leaf in model.LEAVES)]
    wire = {qubit: n for n, qubit in enumerate(order)}
    width = sum(len(step["locus"]) for step in source if step["name"] == "measure")
    bits = ClassicalRegister(width, "m")
    out = QuantumCircuit(QuantumRegister(len(order), "q"), bits, name=name)
    pulsed: set[int] = set()

    def sx(qubit: int) -> None:
        if qubit in pulsed:
            out.barrier(qubit)
        out.sx(qubit)
        pulsed.add(qubit)

    for step in source:
        qubits = [wire[q] for q in step["locus"]]
        if step["name"] == "cz":
            out.cz(*qubits)
            pulsed.difference_update(qubits)
        elif step["name"] == "measure":
            out.measure(qubits, list(bits))
        elif step["name"] == "prx":
            angle, phase = math.remainder(step["args"]["angle"], 2 * math.pi), step["args"]["phase"]
            if angle < 0:
                angle, phase = -angle, phase + math.pi
            qubit = qubits[0]
            if math.isclose(angle, 0, abs_tol=1e-8):
                continue
            if math.isclose(angle, math.pi / 2, abs_tol=1e-8):
                out.rz(-phase, qubit)
                sx(qubit)
                out.rz(phase, qubit)
            else:
                out.rz(-phase - math.pi / 2, qubit)
                sx(qubit)
                out.rz(math.pi - angle, qubit)
                sx(qubit)
                out.rz(phase - math.pi / 2, qubit)
        else:
            raise ValueError(f"instruction {step['name']} has no circuit")
    return out


def pattern(built: QuantumCircuit) -> list[tuple[str, tuple[int, ...]]]:
    """Every instruction but rz with its wires."""
    return [
        (step.operation.name, tuple(built.find_bit(q).index for q in step.qubits))
        for step in built.data
        if step.operation.name != "rz"
    ]


def same_pattern(circuits: Sequence[QuantumCircuit]) -> None:
    """Refuse frames of one source that differ in anything but their rz."""
    for other in circuits[1:]:
        if pattern(other) != pattern(circuits[0]):
            raise ValueError(f"{other.name} and {circuits[0].name} hold different pulse patterns")


def sources() -> tuple[tuple[str, ...], dict[str, frames.Instructions], dict[str, frames.Instructions]]:
    """The patch, the eight compiled A_5 circuits of s124 and s808, and the two Grover circuits."""
    device = model.Device(plan.FIRST_STAR)
    kernel = {"-".join(k): device.circuits[k] for k in sorted(device.circuits) if k[0] in plan.EXACT}
    search = {f"grover-{mark}": plan.star_circuit(mark) for mark in grover.MARKS}
    return device.patch, kernel, search


def kernel_circuits() -> list[QuantumCircuit]:
    """Two copies of each compiled circuit and ten frames of each."""
    patch, kernel, _ = sources()
    draws = np.random.default_rng(KERNEL_FRAME_SEED)
    out = []
    for name, source in kernel.items():
        out += [circuit(source, patch, f"{name}-compiled-{n}") for n in range(COPIES)]
        framed = [circuit(frames.frame(source, patch, draws), patch, f"{name}-frame-{n}") for n in range(KERNEL_FRAMES)]
        same_pattern(framed)
        out += framed
    return out


def grover_circuits() -> list[QuantumCircuit]:
    """Eight frames of each marked string, two copies of each frame."""
    patch, _, search = sources()
    draws = np.random.default_rng(GROVER_FRAME_SEED)
    out = []
    for name, source in search.items():
        framed = []
        for n in range(GROVER_FRAMES):
            built = circuit(frames.frame(source, patch, draws), patch, f"{name}-frame-{n}-0")
            framed += [built, *(built.copy(f"{name}-frame-{n}-{c}") for c in range(1, COPIES))]
        same_pattern(framed)
        out += framed
    return out
