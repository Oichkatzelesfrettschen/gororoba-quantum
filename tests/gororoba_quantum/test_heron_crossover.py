"""Controls for the offline Heron packing and frame comparison."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
from qiskit import QuantumCircuit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gororoba_quantum"))

import heron_crossover as hc  # noqa: E402


def test_ignored_spectator_delays_and_rejected_drives() -> None:
    circuit = QuantumCircuit(7, 6)
    circuit.delay(12, 6)
    circuit.sx(0)
    circuit.measure(range(6), range(6))
    region = next(iter(hc.regions(circuit).values()))
    ref = QuantumCircuit(6)
    ref.sx(0)
    ref.global_phase = 1
    np.testing.assert_array_less(hc.operator_error((ref, region)), 1e-12)
    region.x(5)
    with pytest.raises(ValueError, match="operator mismatch"):
        hc.operator_error((ref, region))
    circuit.x(6)
    with pytest.raises(ValueError, match="outside region"):
        hc.regions(circuit)


def test_coupled_registers_rejected() -> None:
    from qiskit import ClassicalRegister, QuantumRegister

    circuit = QuantumCircuit(QuantumRegister(12), ClassicalRegister(6), ClassicalRegister(6))
    circuit.cz(5, 6)
    circuit.measure(range(12), range(12))
    with pytest.raises(ValueError, match="outside region"):
        hc.regions(circuit)


def test_buffer_includes_unusable_edges() -> None:
    forks = {(i + a, i + b) for i in (0, 6) for a, b in [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5)]}
    np.testing.assert_equal(len(hc.buffered_forks(12, forks, forks)), 2)
    np.testing.assert_equal(len(hc.buffered_forks(12, forks | {(5, 6)}, forks)), 1)
    np.testing.assert_equal(hc.buffered_forks(12, forks, forks - {(0, 1), (6, 7)}), [])


def test_frames() -> None:
    frames = hc.FramePair().spawn(1)[0]
    np.testing.assert_equal(frames.integers(0, 4, (3, 2), np.uint8).tolist(), [[0, 2]] * 3)
    with pytest.raises(ValueError):
        frames.integers(0, 2, (3, 2), np.uint8)


def test_block_cancels_tile_and_period_offsets() -> None:
    cells = hc.crossover(12)
    np.testing.assert_equal(Counter(cells[:, 0]), dict.fromkeys(range(6), 2))
    rates = np.array([0.3, 0.4, 0.2, 0.26, 0.2, 0.21])[cells] + np.arange(12)[:, None] / 100 + np.arange(6) / 30
    np.testing.assert_allclose(hc.block_estimates(cells, rates), [0.1, 0.06, 0.01, -0.05, -0.04])
    with pytest.raises(ValueError, match="transitions"):
        hc.block_estimates((np.arange(12)[:, None] + np.arange(6)) % 6, rates)
    with pytest.raises(ValueError, match="incomplete"):
        hc.block_estimates(np.zeros_like(cells), rates)
    rates[0, 0] = np.nan
    with pytest.raises(ValueError, match="rate"):
        hc.block_estimates(cells, rates)
    with pytest.raises(ValueError):
        hc.crossover(13)


def test_frame_tail_matches_enumeration() -> None:
    from itertools import product

    scores = [3, -2, 0, 8, -3, 1, 4]
    totals = [sum(x) for x in product(*[(s, -s) for s in scores])]
    expected = sum(abs(x) >= abs(sum(scores)) for x in totals)
    np.testing.assert_equal(hc.frame_tail(scores), (expected, len(totals)))
    np.testing.assert_equal(hc.frame_tail([1, -1]), (4, 4))
    np.testing.assert_equal(hc.frame_tail([1] * 32), (2, 2**32))
    with pytest.raises(ValueError):
        hc.frame_tail([])
    with pytest.raises(ValueError):
        hc.frame_tail([2**62])
