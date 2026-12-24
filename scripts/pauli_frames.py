"""Pauli frames of star circuits in which every one-qubit slot is two quarter turns.

A circuit is a list of prx, cz and measure instructions on a star of four qubits (center at index CENTER of the patch).
frame() inserts a random Pauli pair before each CZ and its image after it, merges both into the neighboring one-qubit
gates, and writes every slot as PRX(pi/2, a) PRX(pi/2, b) followed by a Z rotation carried into later phases. All
frames of a circuit, the identity frame included, hold the same quarter turns and CZ gates at the same times and
differ in the phases of the quarter turns alone. A Pauli channel after a CZ commutes with a frame up to a sign, so it
gives every frame the same outcome law; a coherent error does not.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
from iqm_a5_pulse_model import CENTER, PAULIS, Array, rx, rz  # noqa: E402

GROUP = [np.eye(2, dtype=complex), *PAULIS]
FLIPS = (1, 2)  # X and Y anticommute with Z, so each sends a Z through the CZ onto the other qubit
Instructions = list[dict[str, Any]]


def slot_angles(gate: Array) -> tuple[float, float, float]:
    """(a, b, c) with gate = Rz(a) SX Rz(b) SX Rz(c) up to a phase."""
    if abs(gate[0, 0]) < 1e-9:
        return float(np.angle(-gate[1, 0] / gate[0, 1])) + math.pi, 2 * math.pi, 0.0
    if abs(gate[1, 0]) < 1e-9:
        return float(np.angle(gate[1, 1] / gate[0, 0])) + math.pi, math.pi, 0.0
    polar = 2 * math.atan2(abs(gate[1, 0]), abs(gate[0, 0]))
    return (
        float(np.angle(gate[1, 0] / gate[0, 0])) + math.pi,
        polar + math.pi,
        float(np.angle(-gate[0, 1] / gate[0, 0])),
    )


def frame(circuit: Instructions, patch: tuple[str, ...], draws: np.random.Generator | None) -> Instructions:
    """One frame of the circuit; draws None gives the identity frame."""
    pending = [GROUP[0]] * 4
    turned = [0.0] * 4
    out: Instructions = []

    def play(qubit: int) -> None:
        a, b, c = slot_angles(pending[qubit])
        for turn in (c, b + c):
            phase = math.remainder(-(turn + turned[qubit]), 2 * math.pi)
            out.append({"name": "prx", "locus": [patch[qubit]], "args": {"angle": math.pi / 2, "phase": phase}})
        turned[qubit] += a + b + c

    for step in circuit:
        qubits = [patch.index(q) for q in step["locus"]]
        if step["name"] == "prx":
            angle, phase = step["args"]["angle"], step["args"]["phase"]
            pending[qubits[0]] = rz(phase) @ rx(angle) @ rz(-phase) @ pending[qubits[0]]
        elif step["name"] == "cz":
            leaf = qubits[0] if qubits[1] == CENTER else qubits[1]
            pauli = {q: int(draws.integers(4)) if draws is not None else 0 for q in (CENTER, leaf)}
            for q in (CENTER, leaf):
                pending[q] = GROUP[pauli[q]] @ pending[q]
                play(q)
            out.append({"name": "cz", "locus": [patch[CENTER], patch[leaf]], "args": {}})
            for q, other in ((CENTER, leaf), (leaf, CENTER)):
                image = GROUP[pauli[q]] @ (GROUP[3] if pauli[other] in FLIPS else GROUP[0])
                pending[q] = image.conj().T
        elif step["name"] == "measure":
            for q in qubits:
                play(q)
            out.append(step)
        else:
            raise ValueError(f"instruction {step['name']} has no frame")
    return out


def pulses(circuit: Instructions) -> list[tuple[str, tuple[str, ...]]]:
    """The pulse pattern: every instruction with its qubits, phases left out."""
    return [(step["name"], tuple(step["locus"])) for step in circuit]
