"""Exact phase reversal, independent statevectors and fair disjoint batches."""

import itertools

import numpy as np
import pytest
from qiskit.quantum_info import Pauli, Statevector

import gram_phase as phase
import pathion_gram_moment_tower as tower
from gram_decoder import decode, require


def amplitudes(block: tower.Block) -> np.ndarray:
    """Scale by 4 sqrt(2). Every real and imaginary component is an integer of magnitude at most two."""
    a, b, c, d = (complex(v) for v in tower.block_matrix(block).ravel())
    u = np.array([[0, a * b], [d * c, 0]], dtype=complex)
    return np.concatenate(
        [((1 + r * s) * np.eye(2) + s * u + r * u.conj().T).T.ravel() for r, s in itertools.product((1, -1), repeat=2)]
    )


def test_phase_witness() -> None:
    blocks = tower.basis_blocks()
    by_name = {b.name + "_p2": b for b in blocks}
    for plus, minus, label in phase.partners(blocks):
        x, y = by_name[plus], by_name[minus]
        require(tower.aligned(x) == tower.aligned(y) == label, "determinant")
        v, w = amplitudes(x), amplitudes(y)
        require(np.vdot(v, v) == np.vdot(w, w) == 32 and np.vdot(v, w) == 0, "orthogonality")
        require(np.array_equal(v[np.arange(16) ^ 12], w) and np.array_equal(abs(v), abs(w)), "selector flip")
        selector, data, sign = phase.witness(x)
        require(phase.witness(y) == (selector, data, -sign), "axis drift")
        for block, vec, target in ((x, v, sign), (y, w, -sign)):
            op = Pauli("I" + selector + "I" + data).to_matrix()
            require(np.array_equal(op @ vec, target * vec), "phase eigenstate")
            for wire, axis in itertools.product(range(4), "XYZ"):
                local = Pauli("I" * (3 - wire) + axis + "I" * wire).to_matrix()
                require(np.vdot(vec, local @ vec) == 0, "single-wire witness")
            control = Pauli("I" + selector + "IZ").to_matrix()
            require(np.vdot(vec, control @ vec) == 0, "Z control")
            raw = tower.moment_circuit(block, 2).remove_final_measurements(inplace=False)
            np.testing.assert_allclose(Statevector(raw).data, vec / np.sqrt(32), atol=1e-12, rtol=0)
            law = tower.law(phase.witness_circuit(block))
            expectation = sum(p * (-1) ** (k & 5).bit_count() for k, p in enumerate(law))
            require(abs(expectation - target) < 1e-12, "rotated measurement")


def test_reflection() -> None:
    def scores(k: int) -> tuple[int, int, int]:
        return decode([int(j == k) for j in range(16)]).scores

    for k in range(16):
        original, agreement, vote = scores(k)
        require(scores(k ^ 12) == (2 * agreement - original, agreement, vote), "midpoint")
        require(scores(k ^ 4)[1] != agreement, "single flip")


def test_batches() -> None:
    x = np.array([[1, 1, 1, 1], [5, 5, 5, 5]], dtype=np.uint8)
    require(phase.compare(x, x[::-1], 4, True) == [4, 2, 4], "paired ties")
    y = np.array([[1, 1, 5, 5]], dtype=np.uint8)
    require(phase.compare(y, y, 4, True) == [2, 2, 1], "paired strict win")
    with pytest.raises(ValueError, match="batch width"):
        phase.compare(x, x, 3, True)
    with pytest.raises(ValueError, match="word domain"):
        phase.compare(x, x + 16, 4, True)
    blocks = tower.basis_blocks()
    with pytest.raises(ValueError, match="duplicate"):
        phase.partners(blocks[:-1] + blocks[:1])
