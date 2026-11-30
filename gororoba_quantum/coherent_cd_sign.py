"""Coherent Cayley-Dickson basis signs and associator phases in little-endian registers."""

from __future__ import annotations

from qiskit import QuantumCircuit


def sign_oracle(bits: int) -> QuantumCircuit:
    """Multiply |p,q> by cd_sign(2**bits,p,q) and restore both index registers."""
    if type(bits) is not int or bits < 1:
        raise ValueError("the index width must be a positive integer")
    circuit = QuantumCircuit(2 * bits, name="cd_sign")
    for m in reversed(range(bits)):
        circuit.cz(m, bits + m)
        lower = list(range(bits, bits + m))
        if m == 1:
            circuit.cz(m, bits)
        elif m >= 2:
            # Z on p_m and a zero-controlled Z implement p_m times OR(q_low).
            circuit.z(m)
            circuit.x(lower)
            circuit.h(m)
            circuit.mcx(lower, m)
            circuit.h(m)
            circuit.x(lower)
            for bit in range(m):
                circuit.cswap(bits + m, bit, bits + bit)

    # At m=1 the remaining phase is CZ(p_0,q_0), which is symmetric under the missing swap.
    for m in range(2, bits):
        for bit in range(m):
            circuit.cswap(bits + m, bit, bits + bit)
    return circuit


def associator_oracle(bits: int) -> QuantumCircuit:
    """Apply the relative sign of (e_p e_q)e_r and e_p(e_q e_r) on |p,q,r>."""
    sign = sign_oracle(bits)
    p, q, r = (list(range(start, start + bits)) for start in (0, bits, 2 * bits))
    circuit = QuantumCircuit(3 * bits, name="cd_associator")
    circuit.compose(sign, p + q, inplace=True)
    circuit.cx(p, q)
    circuit.compose(sign, q + r, inplace=True)
    circuit.cx(p, q)
    circuit.compose(sign, q + r, inplace=True)
    circuit.cx(r, q)
    circuit.compose(sign, p + q, inplace=True)
    circuit.cx(r, q)
    return circuit


def associator_return(bits: int, *, measure: bool = True) -> QuantumCircuit:
    """The all-zero return probability equals the squared mean of the relative bracket sign."""
    phase = associator_oracle(bits)
    width = phase.num_qubits
    circuit = QuantumCircuit(width, width if measure else 0)
    circuit.h(range(width))
    circuit.compose(phase, inplace=True)
    circuit.h(range(width))
    if measure:
        circuit.measure(range(width), range(width))
    return circuit
