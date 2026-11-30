"""Continuous four-term A5 blocks and normalized states on two attachment arcs."""

from __future__ import annotations

import math
from typing import Literal

from qiskit import QuantumCircuit
from qiskit.circuit.library import DiagonalGate

from pathion_four_term_block import FourBlock, sign_table

Arc = Literal["w8-n-minus", "e8-vb"]
W8_TERMS = (1, 10, 18, 25)
E8_TERMS = (1, 18, 8, 27)


def weighted_block(block: FourBlock, weight: float, signs: tuple[int, int, int, int]) -> QuantumCircuit:
    """Encode coefficients signs * (1,1,b,b), divided by 2(1+b), on selector outcome 00."""
    if not math.isfinite(weight) or weight < 0:
        raise ValueError("the pair weight must be finite and nonnegative")
    if len(signs) != 4 or any(s not in (-1, 1) for s in signs):
        raise ValueError("the block needs four coefficient signs")
    theta = 2 * math.atan(math.sqrt(weight))
    diagonal = sign_table(block)
    circuit = QuantumCircuit(4, name="weighted_four_term_block")
    circuit.h(2)
    circuit.ry(theta, 3)
    circuit.append(DiagonalGate([signs[k] * diagonal[k, n] for k in range(4) for n in range(4)]), range(4))
    circuit.cx(2, 0)
    circuit.cx(3, 1)
    circuit.ry(-theta, 3)
    circuit.h(2)
    return circuit


def contact_probe(arc: Arc, epsilon: float, *, corrected: bool, measure: bool = True) -> QuantumCircuit:
    """Measure the selector-zero probability over all attempts for the specified boundary input."""
    if not 0 <= epsilon <= 1:
        raise ValueError("epsilon must lie on the unit attachment interval")
    circuit = QuantumCircuit(4, 4 if measure else 0)
    if arc == "w8-n-minus":
        block = FourBlock(arc, W8_TERMS, 0)
        weight = 1 - epsilon
        signs = (1, 1, 1, -1)
        circuit.h(1)
        circuit.x(0)
        circuit.cx(1, 0)
        circuit.z(0)
    elif arc == "e8-vb":
        block = FourBlock(arc, E8_TERMS, 4)
        weight = epsilon
        signs = (1, 1, 1, 1)
        circuit.h(0)
        circuit.ry(2 * math.atan2(1, -epsilon if corrected else 0), 1)
    else:
        raise ValueError(f"unknown attachment arc {arc!r}")
    circuit.compose(weighted_block(block, weight, signs), inplace=True)
    if measure:
        circuit.measure(range(4), range(4))
    return circuit
