"""Offline controls for a gate-twirled template and packing bounds on a dated coupling graph."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Any

import numpy as np
import rustworkx as rx
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from samplomatic.samplex.nodes import SamplingNode, TwirlSamplingNode
from samplomatic.virtual_registers import VirtualType
from scipy.optimize import Bounds, LinearConstraint, milp

from placement_feasibility import SOLVER_SECONDS


class FramePair:
    """Supply identity and X at every UniformPauli site in one deterministic evaluation."""

    def __init__(self) -> None:
        self.draws: Counter[int] = Counter()

    def spawn(self, count: int) -> list[FramePair]:
        return [self] * count

    def integers(self, low: int, high: int, size: tuple[int, int], dtype: Any) -> np.ndarray:
        if (low, high, size[1], dtype) != (0, 4, 2, np.uint8):
            raise ValueError("expected two columns of uniform Pauli indices")
        self.draws[size[0]] += 1
        return np.tile(np.array([0, 2], dtype=dtype), (size[0], 1))


def verify_frames(registers: list[Any]) -> None:
    """Check both treatment labels against matrices, independently of operator equivalence."""
    expected = np.array([np.eye(2), [[0, 1], [1, 0]]])
    if not registers:
        raise ValueError("missing frame registers")
    for register in registers:
        actual = register.convert_to(VirtualType.U2).virtual_gates
        if actual.shape != (register.num_subsystems, 2, 2, 2) or not np.all(actual == expected):
            raise ValueError("expected identity then X in every frame register")


def require_matching_slots(a: QuantumCircuit, b: QuantumCircuit) -> None:
    """Compare ordered native instructions and delays. Allow only virtual Z angles to vary."""
    if a.num_qubits != b.num_qubits or a.num_clbits != b.num_clbits or len(a.data) != len(b.data):
        raise ValueError("incompatible template dimensions")
    for left, right in zip(a.data, b.data, strict=True):
        if (
            left.qubits != right.qubits
            or left.clbits != right.clbits
            or left.operation.name != right.operation.name
            or (left.operation.name != "rz" and left.operation != right.operation)
        ):
            raise ValueError("changed dense slot")


def bind_frames(template: QuantumCircuit, program: Any) -> tuple[QuantumCircuit, QuantumCircuit]:
    """Return two angle bindings of the same dense program, with measurement twirling disabled."""
    if any(inst.operation.is_parameterized() and inst.operation.name != "rz" for inst in template.data):
        raise ValueError("a frame changes more than virtual Z angles")
    program.finalize()
    # Clifford propagation changes registers in place. Probe the sampling boundary first.
    probe, frames = FramePair(), FramePair()
    inputs = program.inputs()
    for node in program.graph.nodes():
        if isinstance(node, SamplingNode):
            if not isinstance(node, TwirlSamplingNode):
                raise ValueError("expected gate-only sampling")
            registers: dict[Any, Any] = {}
            node.sample(registers, probe, inputs, 2)
            verify_frames(list(registers.values()))
    out = program.sample(num_randomizations=2, rng=frames, max_workers=1)
    if not probe.draws or frames.draws != probe.draws:
        raise ValueError("unexpected frame draws")
    if set(out) != {"parameter_values"}:
        raise ValueError("expected gate-only twirling")
    values = out["parameter_values"]
    if values.shape != (2, template.num_parameters) or not np.isfinite(values).all() or np.array_equal(*values):
        raise ValueError("invalid or identical frame bindings")
    identity, x = template.assign_parameters(values[0]), template.assign_parameters(values[1])
    require_matching_slots(identity, x)
    return identity, x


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
    return buffered_selection(size, physical, tiles)


def buffered_selection(
    size: int, physical: set[tuple[int, int]], tiles: list[tuple[int, ...]]
) -> list[tuple[int, ...]]:
    """Solve the physical packing on exactly the admitted footprints, including any score cuts."""
    if any(not 0 <= a < b < size for a, b in physical):
        raise ValueError("invalid coupling graph")
    covered = {q for edge in physical for q in edge}
    if any(len(tile) != 6 or len(set(tile)) != 6 or not set(tile) <= covered for tile in tiles):
        raise ValueError("invalid six-wire footprint")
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


def validate_cells(cells: np.ndarray) -> None:
    """Reject incomplete row, period or predecessor balance."""
    if cells.ndim != 2 or cells.shape[1] != 6 or cells.dtype.kind not in "iu":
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


def frame_scores(cells: np.ndarray, zeros: np.ndarray, exposure: np.ndarray, shots: int) -> list[int]:
    """Build exact T-minus-D scores from selector-zero counts in complete, equally exposed blocks."""
    if (
        cells.shape != zeros.shape
        or exposure.shape != cells.shape
        or cells.ndim != 3
        or not 1 <= len(cells) <= 32
        or cells.shape[2] != 6
        or cells.dtype.kind not in "iu"
        or zeros.dtype.kind not in "iu"
        or exposure.dtype.kind not in "iu"
    ):
        raise ValueError("expected integer block, tile and period arrays")
    if (
        type(shots) is not int
        or shots <= 0
        or not np.all(exposure == shots)
        or not np.all((zeros >= 0) & (zeros <= shots))
        or shots * cells.size > np.iinfo(np.int64).max // 2
    ):
        raise ValueError("unequal or invalid exposure")
    for design in cells:
        validate_cells(design)
    signed = np.array([0, 0, 1, -1, -1, 1], dtype=np.int64)[cells] * zeros.astype(np.int64)
    return signed.sum(axis=(1, 2)).tolist()


def block_estimates(cells: np.ndarray, rates: np.ndarray) -> np.ndarray:
    """Return sparse, dense and twirled contrasts, then the frame and schedule effects."""
    validate_cells(cells)
    if cells.shape != rates.shape:
        raise ValueError("one rate per tile and period required")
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


def group_scatter(zeros: np.ndarray, shots: int) -> dict[str, dict[str, float]]:
    """Compare equal-sized groups of ordered selector bits by sign, tile and shot."""
    if (
        zeros.ndim != 3
        or zeros.shape[0] != 2
        or not zeros.shape[1]
        or zeros.dtype.kind != "b"
        or type(shots) is not int
        or shots <= 0
        or zeros.shape[2] < 2 * shots
        or zeros.shape[2] % shots
    ):
        raise ValueError("expected two arms with complete groups of selector bits")
    shape = zeros.shape[:2]
    contiguous = zeros.reshape(*shape, -1, shots).mean(axis=3)
    interleaved = zeros.reshape(*shape, shots, -1).mean(axis=2)
    return {
        key: {
            "tile_variance": float(values.var(axis=2, ddof=1).mean()),
            "pooled_variance": float(values.mean(axis=1).var(axis=1, ddof=1).mean()),
        }
        for key, values in (("contiguous", contiguous), ("interleaved", interleaved))
    }


def concurrent_cells(permutations: np.ndarray, swaps: np.ndarray) -> np.ndarray:
    """Rotate two complex monitors through ten tiles in each set of five blocks.

    Codes 0..3 denote real D-, D+, T-, T+. Codes 4..7 denote their complex twins.
    Each column assigns all tiles to one circuit. Circuit order remains unspecified.
    """
    if (
        permutations.shape != (6, 10)
        or permutations.dtype.kind not in "iu"
        or not np.all(np.sort(permutations, axis=1) == np.arange(10))
        or swaps.shape != (30,)
        or swaps.dtype != np.bool_
    ):
        raise ValueError("expected six tile permutations and thirty binary swaps")
    cells = np.empty((30, 10, 4), dtype=np.int64)
    # Each real row has two copies of every treatment. Monitor phases differ by one
    # sign within a treatment, so the two monitors share schedule type in each row.
    phases = np.array([0, 1, 2, 3, 0, 1, 2, 3, 0, 1])
    for block in range(30):
        tiles = np.roll(permutations[block // 5], 2 * (block % 5))
        row = (phases[:, None] ^ np.arange(4)) ^ (2 * int(swaps[block]))
        row[8:] += 4
        cells[block, tiles] = row
    return cells


def concurrent_scores(cells: np.ndarray, zeros: np.ndarray, exposure: np.ndarray, shots: int) -> np.ndarray:
    """Return per-block real and complex signed counts on the rotating panel."""
    if (
        cells.shape != (30, 10, 4)
        or cells.dtype.kind not in "iu"
        or np.any(cells > 7)
        or np.any(cells < 0)
        or zeros.shape != cells.shape
        or zeros.dtype.kind not in "iu"
        or exposure.shape != cells.shape
        or exposure.dtype.kind not in "iu"
        or type(shots) is not int
        or not 1 <= shots <= np.iinfo(np.int64).max // cells.size
        or not np.all(exposure == shots)
        or not np.all((zeros >= 0) & (zeros <= shots))
    ):
        raise ValueError("invalid concurrent counts or exposure")
    monitors = cells >= 4
    ordered = np.sort(cells, axis=1)
    signed = np.array([1, -1, -1, 1], dtype=np.int64)[cells % 4]
    if (
        not np.all(np.sort(cells % 4, axis=2) == np.arange(4))
        or not np.all(monitors == monitors[:, :, :1])
        or not np.all(monitors[:, :, 0].reshape(6, 5, 10).sum(axis=1) == 1)
        or not np.all(ordered[:, :8, :] == np.repeat(np.arange(4), 2)[None, :, None])
        or not np.all((ordered[:, 8, :] ^ 1) == ordered[:, 9, :])
    ):
        raise ValueError("unbalanced concurrent assignments")
    weighted = signed * zeros.astype(np.int64)
    return np.stack([(weighted * mask).sum(axis=(1, 2)) for mask in (~monitors, monitors)], axis=1)
