"""Two-data-qubit reflections for the complex A5 kernel triple, with a quadrature ancilla."""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit

from cd_core import cd_sign

PAIRS = ((1, 26), (3, 26), (1, 3))
_FIRST = PAIRS[0][0] ^ PAIRS[0][1]
_SECOND = PAIRS[1][0] ^ PAIRS[1][1]
SHIFTS = (0, _FIRST, _SECOND, _FIRST ^ _SECOND)
COSETS = tuple(k for k in range(32) if k == min(k ^ s for s in SHIFTS))


def kernel_reflection(coset: int, pair: tuple[int, int]) -> np.ndarray:
    """Return 2P-I on the input coset of L_(e_a+i e_b), with P the orthogonal right-kernel projector."""
    if coset not in COSETS or pair not in PAIRS:
        raise ValueError("the coset and ordered basis pair must belong to the trace experiment")
    a, b = pair
    block = np.zeros((4, 4), dtype=complex)
    for col, shift in enumerate(SHIFTS):
        label = coset ^ shift
        block[col, col] = cd_sign(32, a, label)
        block[SHIFTS.index(shift ^ a ^ b), col] = 1j * cd_sign(32, b, label)
    gram = block.conj().T @ block
    identity = np.eye(4)
    projector = (gram - 2 * identity) @ (gram - 4 * identity) / 8
    if not (np.array_equal(gram @ projector, np.zeros((4, 4))) and np.array_equal(projector @ projector, projector)):
        raise ValueError("the three-point Gram filter fails on this block")
    return 2 * projector - identity


def controlled_kernel_reflection(coset: int, pair: tuple[int, int]) -> QuantumCircuit:
    """On each XOR pair the reflection is -I or signed Y; its other data bit selects the pair."""
    matrix = kernel_reflection(coset, pair)
    flip = SHIFTS.index(pair[0] ^ pair[1])
    pivot = (flip & -flip).bit_length() - 1
    spectator = 1 - pivot
    # These original labels have pivot zero and spectator 0 or 1 in the aligned chart.
    branches = []
    for label in (0, 1 << spectator):
        value = matrix[label ^ flip, label]
        if value == 0 and matrix[label, label] == -1:
            branches.append((True, False))
        elif value in (1j, -1j):
            branches.append((value == -1j, True))
        else:
            raise ValueError("the kernel reflection lacks a signed identity or Y block")
    (negative0, y0), (negative1, y1) = branches
    circuit = QuantumCircuit(3)
    if flip == 3:
        circuit.cx(pivot, spectator)
    if negative0:
        circuit.z(2)
    if y0:
        circuit.cy(2, pivot)
    if negative0 != negative1:
        circuit.cz(2, spectator)
    if y0 != y1:
        circuit.sdg(pivot)
        circuit.ccx(2, spectator, pivot)
        circuit.s(pivot)
    if flip == 3:
        circuit.cx(pivot, spectator)
    return circuit


def trace_quadrature(
    coset: int, basis_input: int, *, reverse: bool = False, omit_middle: bool = False, measure: bool = True
) -> QuantumCircuit:
    """Average the ancilla Z contrast over uniform input labels to obtain Im Tr(R1 R2 R3)/32."""
    if type(basis_input) is not int or not 0 <= basis_input < 4:
        raise ValueError("each block has four basis inputs")
    circuit = QuantumCircuit(3, 1 if measure else 0)
    for bit in range(2):
        if basis_input & (1 << bit):
            circuit.x(bit)
    circuit.h(2)
    pairs = PAIRS if reverse else PAIRS[::-1]
    for pair in pairs:
        if omit_middle and pair == PAIRS[1]:
            continue
        circuit.compose(controlled_kernel_reflection(coset, pair), inplace=True)
    circuit.sdg(2)
    circuit.h(2)
    if measure:
        circuit.measure(2, 0)
    return circuit
