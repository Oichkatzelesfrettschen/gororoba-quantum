"""Offline controls for a gate-twirled template and packing bounds on a dated coupling graph."""

from __future__ import annotations

from itertools import combinations
from typing import Any

import numpy as np
import rustworkx as rx
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from scipy.optimize import Bounds, LinearConstraint, milp

from placement_feasibility import SOLVER_SECONDS


class FramePair:
    """Supply identity and X at every UniformPauli site in one deterministic evaluation."""

    def spawn(self, count: int) -> list[FramePair]:
        return [self] * count

    def integers(self, low: int, high: int, size: tuple[int, int], dtype: Any) -> np.ndarray:
        if (low, high, size[1], dtype) != (0, 4, 2, np.uint8):
            raise ValueError("expected two columns of uniform Pauli indices")
        return np.tile(np.array([0, 2], dtype=dtype), (size[0], 1))


def bind_frames(template: QuantumCircuit, program: Any) -> tuple[QuantumCircuit, QuantumCircuit]:
    """Return two angle bindings of the same dense program, with measurement twirling disabled."""
    if any(inst.operation.is_parameterized() and inst.operation.name != "rz" for inst in template.data):
        raise ValueError("a frame changes more than virtual Z angles")
    program.finalize()
    out = program.sample(num_randomizations=2, rng=FramePair(), max_workers=1)
    if set(out) != {"parameter_values"}:
        raise ValueError("expected gate-only twirling")
    values = out["parameter_values"]
    if values.shape != (2, template.num_parameters) or not np.isfinite(values).all() or np.array_equal(*values):
        raise ValueError("invalid or identical frame bindings")
    return template.assign_parameters(values[0]), template.assign_parameters(values[1])


def regions(circuit: QuantumCircuit) -> dict[tuple[int, ...], QuantumCircuit]:
    """Factor a static, fully measured program in classical register order."""
    width = 6
    if not circuit.cregs or any(reg.size != width for reg in circuit.cregs):
        raise ValueError("expected six-bit outcome registers")
    read: dict[int, int] = {}
    seen: set[int] = set()
    for inst in circuit.data:
        if inst.operation.name == "barrier":
            continue
        wires = [circuit.find_bit(q).index for q in inst.qubits]
        if seen.intersection(wires):
            raise ValueError("operation after measurement")
        if inst.operation.name == "measure":
            bit = circuit.find_bit(inst.clbits[0]).index
            if bit in read:
                raise ValueError("duplicate classical writer")
            read[bit] = wires[0]
            seen.add(wires[0])
    if set(read) != set(range(circuit.num_clbits)):
        raise ValueError("incomplete measurement")
    tiles = [tuple(read[circuit.find_bit(bit).index] for bit in reg) for reg in circuit.cregs]
    owner = {q: tile for tile in tiles for q in tile}
    if len(owner) != len(tiles) * width or set(owner) != seen:
        raise ValueError("overlapping or missing region")
    parts = {tile: QuantumCircuit(width) for tile in tiles}
    for inst in circuit.data:
        name = inst.operation.name
        if name in {"measure", "barrier", "delay"}:
            continue
        wires = [circuit.find_bit(q).index for q in inst.qubits]
        if (
            name not in {"rz", "x", "sx", "cz", "id"}
            or len({owner.get(q) for q in wires}) != 1
            or wires[0] not in owner
        ):
            raise ValueError("unsupported operation or gate outside region")
        tile = owner[wires[0]]
        parts[tile].append(inst.operation, [tile.index(q) for q in wires])
    return parts


def operator_error(pair: tuple[QuantumCircuit, QuantumCircuit]) -> float:
    """Relative Frobenius distance after removing the minimizing global phase."""
    original, candidate = pair
    a = Operator(original).data
    b = Operator(candidate).data
    overlap = np.vdot(a, b)
    phase = overlap / abs(overlap) if overlap else 1
    error = float(np.linalg.norm(b - phase * a) / np.linalg.norm(a))
    if not error <= 1e-4:
        raise ValueError(f"operator mismatch: {error}")
    return error


def fork_graph() -> rx.PyGraph:
    graph = rx.PyGraph()
    graph.add_nodes_from(range(6))
    graph.add_edges_from_no_data([(0, 1), (0, 2), (2, 3), (0, 4), (4, 5)])
    return graph


def require_fork(part: QuantumCircuit) -> None:
    graph = rx.PyGraph(multigraph=False)
    graph.add_nodes_from(range(part.num_qubits))
    graph.add_edges_from_no_data(
        [tuple(part.find_bit(q).index for q in inst.qubits) for inst in part.data if inst.operation.name == "cz"]
    )
    if not rx.is_isomorphic(graph, fork_graph()):
        raise ValueError("routed CZ footprint differs from packing model")


def buffered_forks(size: int, physical: set[tuple[int, int]], usable: set[tuple[int, int]]) -> list[tuple[int, ...]]:
    """Maximize copies of the six-wire fork. Buffers include even the quality-excluded edges."""
    if not usable <= physical or any(not 0 <= a < b < size for a, b in physical):
        raise ValueError("invalid coupling graph")
    graph = rx.PyGraph()
    graph.add_nodes_from(range(size))
    graph.add_edges_from_no_data(sorted(usable))
    fork = fork_graph()
    tiles = sorted({tuple(sorted(m)) for m in rx.vf2_mapping(graph, fork, subgraph=True, induced=False)})
    if not tiles:
        return []
    # Every occupied node belongs to an edge. At most one selected tile touches either end of each edge.
    occupied = np.zeros((size, len(tiles)), dtype=bool)
    occupied[np.asarray(tiles), np.arange(len(tiles))[:, None]] = True
    first, second = np.array(sorted(physical)).T
    touches = occupied[first] | occupied[second]
    result = milp(
        -np.ones(len(tiles)),
        integrality=1,
        bounds=Bounds(0, 1),
        constraints=LinearConstraint(touches, 0, 1),
        options={"time_limit": SOLVER_SECONDS, "mip_rel_gap": 0.0},
    )
    if not result.success or result.mip_gap != 0:
        raise ValueError("packing optimum unresolved")
    chosen = [tiles[i] for i in np.flatnonzero(result.x > 0.5)]
    if abs(len(chosen) + result.fun) > 1e-6 or any(
        set(a) & set(b) or any(tuple(sorted((x, y))) in physical for x in a for y in b)
        for a, b in combinations(chosen, 2)
    ):
        raise ValueError("invalid packing witness")
    return chosen


def crossover(tiles: int) -> np.ndarray:
    """Williams design in tile by period order. Cells are S-, S+, D-, D+, T-, T+."""
    if type(tiles) is not int or tiles < 6 or tiles % 6:
        raise ValueError("each period requires complete sets of six treatments")
    # Successive differences cover the five nonzero residues once.
    return (np.arange(tiles)[:, None] + np.array([0, 1, 5, 2, 4, 3])) % 6


def block_estimates(cells: np.ndarray, rates: np.ndarray) -> np.ndarray:
    """Return sparse, dense and twirled contrasts, then the frame and schedule effects."""
    if cells.ndim != 2 or cells.shape != rates.shape or cells.shape[1] != 6 or cells.dtype.kind not in "iu":
        raise ValueError("one rate per tile and period required")
    tiles = cells.shape[0]
    expected = crossover(tiles)
    if not np.array_equal(np.sort(cells, axis=0), np.sort(expected, axis=0)) or not np.array_equal(
        np.sort(cells, axis=1), np.sort(expected, axis=1)
    ):
        raise ValueError("incomplete crossover")
    transitions = np.zeros((6, 6), dtype=int)
    np.add.at(transitions, (cells[:, :-1], cells[:, 1:]), 1)
    if not np.array_equal(transitions, (1 - np.eye(6, dtype=int)) * (tiles // 6)):
        raise ValueError("unbalanced transitions")
    if rates.dtype.kind not in "fiu" or not np.all((rates >= 0) & (rates <= 1)):
        raise ValueError("invalid selector rate")
    means = np.take_along_axis(rates.astype(float), np.argsort(cells, axis=1), axis=1).mean(axis=0)
    s, d, t = means[1::2] - means[::2]
    return np.array([s, d, t, t - d, d - s])


def frame_tail(scores: list[int]) -> tuple[int, int]:
    """Two-sided sharp-null randomization tail for equal exposure and fair blockwise D/T swaps.

    Each score is a signed count T+ minus T- minus D+ plus D-. Keep ties and zero scores.
    """
    if not 1 <= len(scores) <= 32 or any(type(x) is not int for x in scores):
        raise ValueError("expected one to 32 integer block scores")
    if sum(map(abs, scores)) > np.iinfo(np.int64).max // 2:
        raise ValueError("score range exceeds exact search")

    def signed(half: list[int]) -> np.ndarray:
        values = np.zeros(1, dtype=np.int64)
        for score in half:
            values = np.concatenate((values + score, values - score))
        return values

    mid = len(scores) // 2
    left, right = signed(scores[:mid]), np.sort(signed(scores[mid:]))
    total = 1 << len(scores)
    threshold = abs(sum(scores))
    if threshold == 0:
        return total, total
    # The lower tail has equal mass by sign symmetry. Positive threshold keeps the tails disjoint.
    upper = np.sum(right.size - np.searchsorted(right, threshold - left))
    return 2 * int(upper), total
