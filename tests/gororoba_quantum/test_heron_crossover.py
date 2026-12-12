"""Controls for the offline Heron packing and frame comparison."""

import sys
from collections import Counter
from itertools import permutations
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


def test_integer_exposures() -> None:
    cells = np.tile(hc.crossover(12), (32, 1, 1))
    exposure = np.full_like(cells, 512)
    zeros = 256 + (cells == 3) * 8
    scores = hc.frame_scores(cells, zeros, exposure, 512)
    np.testing.assert_equal(scores, [-96] * 32)
    np.testing.assert_equal(hc.frame_tail(scores), (2, 2**32))
    cells[:16] = np.array([0, 1, 4, 5, 2, 3])[cells[:16]]
    np.testing.assert_equal(hc.frame_tail(hc.frame_scores(cells, zeros, exposure, 512)), (2**32, 2**32))
    for invalid in (511, 513):
        exposure[0, 0, 0] = invalid
        with pytest.raises(ValueError, match="exposure"):
            hc.frame_scores(cells, zeros, exposure, 512)
    exposure.fill(512)
    cells[0, 0, 0] = 5
    with pytest.raises(ValueError, match="incomplete"):
        hc.frame_scores(cells, zeros, exposure, 512)


def test_gate_frame_semantics_and_delay_mutant() -> None:
    from samplomatic.distributions import UniformPauli
    from samplomatic.virtual_registers import PauliRegister

    sample = UniformPauli(2).sample(2, hc.FramePair())
    hc.verify_frames([sample])
    with pytest.raises(ValueError, match="identity then X"):
        hc.verify_frames([PauliRegister(sample.virtual_gates[:, ::-1].copy())])
    a, b = QuantumCircuit(1), QuantumCircuit(1)
    a.rz(0, 0)
    b.rz(1, 0)
    a.delay(32, 0)
    b.delay(32, 0)
    hc.require_matching_slots(a, b)
    b.data.pop()
    b.delay(33, 0)
    with pytest.raises(ValueError, match="slot"):
        hc.require_matching_slots(a, b)


@pytest.mark.parametrize("edge", [(0, 1), (1, 2)])
def test_cz_dressings_and_correction(edge: tuple[int, int]) -> None:
    from samplomatic import Twirl, build
    from samplomatic.transpiler.passes import AddTerminalRightDressedBoxes

    boxed = QuantumCircuit(3)
    with boxed.box(annotations=[Twirl()]):
        boxed.cz(*edge)
    template, program = build(AddTerminalRightDressedBoxes()(boxed))
    identity, x = hc.bind_frames(template, program)
    original = QuantumCircuit(3)
    original.cz(*edge)
    for trial, nonidentity in ((identity, False), (x, True)):
        before, after = QuantumCircuit(3), QuantumCircuit(3)
        layer = before
        for inst in trial.data:
            if inst.operation.name == "cz":
                layer = after
            else:
                layer.append(inst.operation, [trial.find_bit(q).index for q in inst.qubits])
        expected = QuantumCircuit(3)
        if nonidentity:
            # Each X draw meets the other box's CZ-conjugated X pair. XY is Z up to phase.
            expected.z(list(edge))
        hc.operator_error((expected, before))
        hc.operator_error((expected, after))
        hc.operator_error((original, trial))


def test_group_scatter_preserves_simultaneous_outcomes() -> None:
    first = np.array([True, True, False, False])
    zeros = np.array([[first, ~first], [first, first]])
    scatter = hc.group_scatter(zeros, 2)
    np.testing.assert_equal(scatter["contiguous"], {"tile_variance": 0.5, "pooled_variance": 0.25})
    np.testing.assert_equal(scatter["interleaved"], {"tile_variance": 0, "pooled_variance": 0})
    with pytest.raises(ValueError, match="complete groups"):
        hc.group_scatter(zeros, 3)


def test_concurrent_margins_and_permutations() -> None:
    order = np.tile(np.arange(10), (6, 1))
    swaps = np.arange(30) % 2 == 0
    design = hc.concurrent_cells(order, swaps)
    shots = np.full_like(design, 512)
    counts = 100 + np.arange(10)[None, :, None] + np.arange(4) + (design % 4 == 3)
    expected = np.tile([8, 2], (30, 1))
    carryover = set()
    for perm in permutations(range(4)):
        assigned = design[:, :, perm]
        history = np.zeros_like(assigned)
        history[:, :, 1:] = assigned[:, :, :-1] == 3
        carryover.add(int(hc.concurrent_scores(assigned, history, shots, 512)[0, 0]))
        np.testing.assert_array_equal(
            hc.concurrent_scores(design[:, :, perm], counts[:, :, perm], shots, 512), expected
        )
    np.testing.assert_array_equal(
        hc.concurrent_scores(hc.concurrent_cells(order, ~swaps), counts, shots, 512), -expected
    )
    if not min(carryover) < 0 < max(carryover):
        pytest.fail("previous T+ should induce either direction under reordering")
    order[0, 0] = 1
    with pytest.raises(ValueError):
        hc.concurrent_cells(order, swaps)
    with pytest.raises(ValueError):
        hc.concurrent_scores(design, counts, shots - 1, 512)
    design[0, 0, 0] = design[0, 0, 1]
    with pytest.raises(ValueError):
        hc.concurrent_scores(design, counts, shots, 512)


def test_scored_footprints_and_physical_buffer() -> None:
    from types import SimpleNamespace

    import heron_layout as layout
    import packing

    def candidate(start: int, score: float) -> packing.Replica:
        return packing.Replica(0, {j: j + start for j in range(6)}, score)

    candidates = [candidate(6, 0.4), candidate(0, 1.0), candidate(12, 0.49), candidate(6, 0.5)]
    edges = [(q, q + 1) for q in range(17) if q != 5]
    runtime = SimpleNamespace(
        _replica_candidates=lambda *_: (None, candidates, 6),
        physical_cz_graph=lambda _: SimpleNamespace(edge_list=lambda: edges),
    )
    snap = SimpleNamespace(
        backend=SimpleNamespace(num_qubits=18),
        ineligible_reason=lambda _: None,
        name="test",
        calibration="test",
        operational=True,
        pending_jobs=0,
    )
    policy, bodies = layout.routed()
    np.testing.assert_equal(len(bodies), 8)
    screen, picked = layout.placements(runtime, snap, bodies, policy["replica_floor"])
    np.testing.assert_equal(screen["before_floor"], 2)
    np.testing.assert_equal([r.score for r in picked], [1, 0.5])
    candidates.append(candidate(12, float("nan")))
    with pytest.raises(ValueError, match="scored"):
        layout.placements(runtime, snap, bodies, 0.5)
    snap.ineligible_reason = lambda _: "offline"
    with pytest.raises(ValueError, match="offline"):
        layout.placements(runtime, snap, bodies, 0.5)


def test_opposite_weights_do_not_certify_a_matched_monitor_pair() -> None:
    design = hc.concurrent_cells(np.tile(np.arange(10), (6, 1)), np.zeros(30, dtype=bool))
    # D- with T- has opposite weights but mixes schedules at fixed sign.
    design[0, 9, :] ^= 3
    with pytest.raises(ValueError, match="unbalanced"):
        hc.concurrent_scores(design, np.zeros_like(design), np.full_like(design, 512), 512)
