"""Exact phase reversal, independent statevectors and fair disjoint batches."""

import itertools

import numpy as np
import pytest
from qiskit.quantum_info import Pauli, Statevector

import gram_phase as phase
import parallel
import pathion_gram_moment_tower as tower
from gram_decoder import decode, require


def amplitudes(block: tower.Block) -> np.ndarray:
    """Scale by 4 sqrt(2). Every real and imaginary component is an integer of magnitude at most two."""
    a, b, c, d = (complex(v) for v in tower.block_matrix(block).ravel())
    u = np.array([[0, a * b], [d * c, 0]], dtype=complex)
    return np.concatenate(
        [((1 + r * s) * np.eye(2) + s * u + r * u.conj().T).T.ravel() for r, s in itertools.product((1, -1), repeat=2)]
    )


def check_pair(pair: tuple[tower.Block, tower.Block, bool]) -> None:
    x, y, label = pair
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


def test_phase_witness() -> None:
    blocks = tower.basis_blocks()
    by_name = {b.name + "_p2": b for b in blocks}
    pairs = [(by_name[x], by_name[y], label) for x, y, label in phase.partners(blocks)]
    parallel.ordered_map(check_pair, pairs, min_items=2)


def test_reflection() -> None:
    def scores(k: int) -> tuple[int, int, int]:
        return decode([int(j == k) for j in range(16)]).scores

    for k in range(16):
        original, agreement, vote = scores(k)
        require(scores(k ^ 12) == (2 * agreement - original, agreement, vote), "midpoint")
        require(scores(k ^ 4)[1] != agreement, "single flip")


def test_batches() -> None:
    x = np.array([[1, 1, 1, 1], [5, 5, 5, 5]], dtype=np.uint8)
    require(phase.compare(x, x[::-1], 4, True) == [4, 2, 4, 8], "paired ties")
    y = np.array([[1, 1, 5, 5]], dtype=np.uint8)
    require(phase.compare(y, y, 4, True) == [2, 2, 1, 3], "paired strict win")
    require(phase.compare(y, y[:, ::-1], 4, True) == [2, 2, 2, 3], "shift invariance")
    with pytest.raises(ValueError, match="batch width"):
        phase.compare(x, x, 3, True)
    with pytest.raises(ValueError, match="word domain"):
        phase.compare(x, x + 16, 4, True)
    blocks = tower.basis_blocks()
    with pytest.raises(ValueError, match="duplicate"):
        phase.partners(blocks[:-1] + blocks[:1])


def test_factorization_and_discrimination() -> None:
    """Check exact Gram isometry and primal and dual certificates at integer scales."""
    states = []
    coords = []
    axes = list(itertools.product("ZY", "XY"))
    basis = np.eye(5, dtype=np.int64)
    one = basis[0]
    for block in tower.basis_blocks():
        selector, data, sign = phase.witness(block)
        vec = amplitudes(block)
        other = Pauli(selector + "II" + data).to_matrix()
        require(np.array_equal(other @ vec, (sign if selector == "Z" else -sign) * vec), "adjoint selector")
        states.append(vec)
        coords.append(one + sign * basis[1 + axes.index((selector, data))])
    v, w = np.stack(states), np.stack(coords)
    require(np.array_equal(v.conj() @ v.T, 16 * (w @ w.T)), "Gram isometry")
    rays, keep, counts = np.unique(w, axis=0, return_index=True, return_counts=True)
    require(len(rays) == 8 and bool(np.all(counts == 2)), "multiplicities")
    require(sum(np.max(np.abs(v[keep]) ** 2, axis=0)) == 48, "computational success numerator")
    effects = np.zeros((5, 5), dtype=np.int64)
    dual = np.diag([6, 3, 3, 3, 3])
    for ray in rays:
        direction = ray - one
        m = one + 2 * direction
        effects += np.outer(m, m)
        require(int(m @ ray) ** 2 == 9, "primal numerator")
        slack = dual - 2 * np.outer(ray, ray)
        z = 2 * one - direction
        complement = basis - np.outer(one, one) - np.outer(direction, direction)
        require(np.array_equal(slack, np.outer(z, z) + 3 * complement), "dual slack")
        require(np.array_equal(complement, complement.T @ complement), "positive projector")
    require(np.array_equal(effects, 8 * basis) and int(np.trace(dual)) == 18, "complete and tight")


def test_sector_permutation() -> None:
    import gram_contrast

    for k in range(16):
        bins = gram_contrast.sectors(np.array([k], dtype=np.uint8))["counts"]
        flipped = gram_contrast.sectors(np.array([k ^ 12], dtype=np.uint8))["counts"]
        require(flipped == [bins[j ^ 6] for j in range(8)], "sector permutation")


def test_vote_by_bits_and_all_shifts() -> None:
    words = np.arange(16, dtype=np.uint8).reshape(1, -1)
    other = words[:, ::-1]

    def vote(word: int) -> int:
        if word & 3 in (0, 3):
            return 0
        return 1 if word >> 2 in (0, 3) else -1

    for aligned in (True, False):
        sign = 1 if aligned else -1
        left, right = [[sign * vote(int(w)) for w in v[0]] for v in (words, other)]
        failures = [sum(x + right[(i + k) % 16] <= 0 for i, x in enumerate(left)) for k in range(16)]
        single = sum(v[i] + v[i + 1] <= 0 for v in (left, right) for i in range(0, 16, 2))
        require(phase.compare(words, other, 2, aligned) == [16, single, failures[0], sum(failures)], "votes")
