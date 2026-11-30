"""Fuse the orientation and SELECT diagonals of a real pathion kernel-map template."""

from __future__ import annotations

from qiskit import QuantumCircuit
from qiskit.circuit.library import DiagonalGate

from pathion_kernel_map import DIM, kernel_map_template


def fused_kernel_map_template(
    operand: tuple[int, int, int],
    *,
    cocycle_free: bool = False,
    flip_input: int | None = None,
    skeleton: bool = False,
    measure: bool = True,
    dim: int = DIM,
) -> QuantumCircuit:
    """Preserve the historical arms, classical outputs and unbound orientation parameter."""
    original = kernel_map_template(
        operand, cocycle_free=cocycle_free, flip_input=flip_input, skeleton=skeleton, measure=measure, dim=dim
    )
    if cocycle_free or skeleton:
        return original
    first, second = (i for i, inst in enumerate(original.data) if isinstance(inst.operation, DiagonalGate))
    orient, select = original.data[first], original.data[second]
    if orient.qubits != tuple(original.qubits[:-1]) or select.qubits != tuple(original.qubits):
        raise ValueError("kernel-map diagonal register order changed")
    for inst in original.data[first + 1 : second]:
        if any(q in orient.qubits for q in inst.qubits) and inst.operation.name != "p":
            raise ValueError("operation between kernel-map diagonals changes a data label")
    signs = [v * orient.operation.params[z % dim] for z, v in enumerate(select.operation.params)]
    fused = original.copy_empty_like()
    for i, inst in enumerate(original.data):
        if i == second:
            fused.append(DiagonalGate(signs), inst.qubits)
        elif i != first:
            fused.append(inst)
    return fused
