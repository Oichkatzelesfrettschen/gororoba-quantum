"""Disjoint replica placement and packing of compiled circuits.

A compiled group occupies a pattern: the physical qubits its ISA circuits touch
and the CZ edges between them. Every subgraph-isomorphic embedding of that
pattern in the backend's CZ coupling graph runs the identical gate sequence on
other hardware, so a replica differs from the compiled original only in the
qubits it occupies. The placement policy separates same-group replicas by one
hop in the admitted routing graph; cross-group buffering also follows the
physical couplers, including excluded edges. Each replica carries its own
classical registers, named by a replica prefix, so one shot yields a labeled
outcome per replica and the registers recover per-replica distributions.
Disjoint registers and separated qubits do not establish statistical
independence; inference must state its dependence assumptions.
"""

from __future__ import annotations

import hashlib
import json
import numbers
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import rustworkx as rx
from qiskit import ClassicalRegister, QuantumCircuit

Op = tuple[str, tuple[int, ...]]


@dataclass(frozen=True)
class Replica:
    """One placement: base physical qubit -> replica physical qubit, its score, and its register prefix."""

    index: int
    mapping: dict[int, int]
    score: float

    @property
    def prefix(self) -> str:
        return f"r{self.index}_"

    @property
    def qubits(self) -> list[int]:
        return sorted(self.mapping.values())


def coupling_graph(target: object, num_qubits: int) -> rx.PyGraph:
    """Undirected graph of the target's CZ couplers over every physical qubit.

    An admission target that excludes every coupler, as an operation exclusion
    leaving one qubit does, carries no CZ instruction and yields an edgeless graph.
    """
    graph = rx.PyGraph()
    graph.add_nodes_from(range(num_qubits))
    couplers = target["cz"] if "cz" in target else {}  # type: ignore[index, operator]
    edges = {tuple(sorted(qargs)) for qargs in couplers}
    graph.add_edges_from_no_data(sorted(edges))
    return graph


def pattern(ops: Iterable[Op]) -> tuple[list[int], set[tuple[int, int]]]:
    """Qubits and undirected two-qubit edges the operations touch."""
    qubits: set[int] = set()
    edges: set[tuple[int, int]] = set()
    for _, qargs in ops:
        qubits.update(qargs)
        if len(qargs) == 2:
            a, b = sorted(qargs)
            edges.add((a, b))
    return sorted(qubits), edges


def place(
    used: list[int],
    edges: set[tuple[int, int]],
    graph: rx.PyGraph,
    admissible: Callable[[dict[int, int]], bool],
    score: Callable[[dict[int, int]], float],
    floor: float,
    max_replicas: int | None,
) -> list[Replica]:
    """Best-first disjoint embeddings of the pattern, each scoring at least floor times the best.

    Every embedding is a candidate, the identity included, so replica 0 is the
    best-scoring placement of the compiled pattern rather than the transpiler's
    own. Candidates rank by score, ties broken by mapping, and a candidate is
    taken when its qubits avoid every taken replica and its neighbors. The
    floor stops placement at the first candidate below floor times the best
    score, so an added replica never sits on hardware much worse than the best.
    """
    candidates = candidate_replicas(
        used, edges, graph, lambda mapping: score(mapping) if admissible(mapping) else None, floor
    )
    chosen: list[Replica] = []
    blocked: set[int] = set()
    for candidate in candidates:
        if max_replicas is not None and len(chosen) >= max_replicas:
            break
        qubits = set(candidate.qubits)
        if qubits & blocked:
            continue
        chosen.append(Replica(len(chosen), candidate.mapping, candidate.score))
        blocked |= qubits | {neighbor for qubit in qubits for neighbor in graph.neighbors(qubit)}
    return chosen


def candidate_replicas(
    used: list[int],
    edges: set[tuple[int, int]],
    graph: rx.PyGraph,
    evaluate: Callable[[dict[int, int]], float | None],
    floor: float,
    mapper: Callable[[Callable[[dict[int, int]], float | None], list[dict[int, int]]], list[float | None]]
    | None = None,
) -> list[Replica]:
    """Every admissible embedding at the score floor, in deterministic best-first order.

    evaluate returns an embedding's score, or None when the embedding is
    inadmissible. mapper applies evaluate to every embedding in order; an
    order-preserving parallel map leaves the result unchanged.
    """
    small = rx.PyGraph()
    small.add_nodes_from(used)
    pattern_index = {qubit: index for index, qubit in enumerate(used)}
    small.add_edges_from_no_data([(pattern_index[first], pattern_index[second]) for first, second in sorted(edges)])
    mappings = [
        {used[small_node]: big_node for big_node, small_node in found.items()}
        for found in rx.vf2_mapping(graph, small, subgraph=True, induced=False, id_order=True)
    ]
    scores = mapper(evaluate, mappings) if mapper is not None else [evaluate(mapping) for mapping in mappings]
    candidates = [
        (value, tuple(sorted(mapping.items())))
        for mapping, value in zip(mappings, scores, strict=True)
        if value is not None
    ]
    candidates.sort(key=lambda item: (-item[0], item[1]))
    if not candidates:
        return []
    threshold = floor * candidates[0][0]
    return [Replica(index, dict(items), value) for index, (value, items) in enumerate(candidates) if value >= threshold]


def relabel(isa: QuantumCircuit, mapping: dict[int, int], prefix: str, name: str | None = None) -> QuantumCircuit:
    """isa moved onto mapping's qubits, its classical registers renamed with prefix.

    Barriers keep only the qubits in mapping, so a barrier spanning the full
    width never couples a replica to the others. compose carries each
    control-flow condition to the renamed registers.
    """
    width = isa.num_qubits
    trimmed = isa.copy_empty_like()
    for inst in isa.data:
        if inst.name == "barrier":
            kept = [q for q in inst.qubits if isa.find_bit(q).index in mapping]
            if kept:
                trimmed.barrier(kept)
            continue
        _keep(trimmed, inst)
    targets = set(mapping.values())
    spare_sources = [q for q in range(width) if q not in mapping]
    spare_targets = [q for q in range(width) if q not in targets]
    perm = [0] * width
    for source, target in mapping.items():
        perm[source] = target
    for source, target in zip(spare_sources, spare_targets, strict=True):
        perm[source] = target
    out = QuantumCircuit(*isa.qregs, name=name or isa.name)
    registers = [ClassicalRegister(register.size, prefix + register.name) for register in isa.cregs]
    for register in registers:
        out.add_register(register)
    out.compose(trimmed, qubits=perm, clbits=[bit for register in registers for bit in register], inplace=True)
    return out


def pack(isa: QuantumCircuit | Sequence[QuantumCircuit], replicas: Sequence[Replica], name: str) -> QuantumCircuit:
    """One circuit running isa once per replica, each on its own qubits and registers.

    isa is one circuit that every replica runs, or one circuit per replica in
    replica order, each relabeled onto its own replica; the circuits then
    share their width and quantum registers.
    Every replica's body precedes every replica's terminal measurements -- the
    trailing run of measurements and barriers of that replica's circuit -- so
    a packed static circuit keeps all its measurements after all its gates and
    stays static; replicas share no qubit or clbit, so the reordering leaves
    each replica's computation unchanged.
    """
    if isinstance(isa, QuantumCircuit):
        first = isa
        isas = [isa] * len(replicas)
    else:
        isas = list(isa)
        if not isas or len(isas) != len(replicas):
            raise ValueError(f"{name}: {len(isas)} replica circuits for {len(replicas)} replicas")
        first = isas[0]
    shape = [(register.name, register.size) for register in first.qregs]
    for other in isas[1:]:
        if other.num_qubits != first.num_qubits or [(r.name, r.size) for r in other.qregs] != shape:
            raise ValueError(f"{name}: replica circuit {other.name} differs from {first.name} in width or registers")
    tail_starts = [_measurement_tail_start(circuit) for circuit in isas]
    out = QuantumCircuit(*first.qregs, name=name)
    moved = [relabel(circuit, replica.mapping, replica.prefix) for circuit, replica in zip(isas, replicas, strict=True)]
    for circuit in moved:
        out.global_phase += circuit.global_phase
        for register in circuit.cregs:
            out.add_register(register)
    for tail in (False, True):
        for circuit, tail_start in zip(moved, tail_starts, strict=True):
            part = slice(tail_start, None) if tail else slice(0, tail_start)
            piece = circuit.copy_empty_like()
            # The output owns each replica's phase once across both slices.
            piece.global_phase = 0
            for inst in circuit.data[part]:
                _keep(piece, inst)
            out.compose(piece, qubits=range(first.num_qubits), clbits=circuit.clbits, inplace=True)
    return out


def fuse(circuits: Sequence[QuantumCircuit], prefixes: Sequence[str], name: str) -> QuantumCircuit:
    """Compose disjoint packed circuits into one PUB with namespaced result registers.

    Every component keeps its physical qubit indices. Classical register names
    receive the corresponding prefix, which makes every result field unique.
    All component bodies precede all terminal measurements so fusing static
    circuits cannot turn the PUB into a dynamic circuit.
    """
    if not circuits or len(circuits) != len(prefixes):
        raise ValueError("PUB fusion needs equally many non-empty circuits and prefixes")
    if len(set(prefixes)) != len(prefixes) or any(not prefix for prefix in prefixes):
        raise ValueError(f"PUB fusion prefixes must be unique and non-empty: {list(prefixes)}")
    width = circuits[0].num_qubits
    occupied: set[int] = set()
    namespaced: list[QuantumCircuit] = []
    direct = all(_moves_natively(circuit, circuits[0]) for circuit in circuits)
    clbit_maps: list[dict[Any, Any]] = []
    for circuit, prefix in zip(circuits, prefixes, strict=True):
        if circuit.num_qubits != width:
            raise ValueError(f"{name}: component {circuit.name} has width {circuit.num_qubits}, expected {width}")
        physical = {circuit.find_bit(qubit).index for instruction in circuit.data for qubit in instruction.qubits}
        overlap = occupied.intersection(physical)
        if overlap:
            raise ValueError(f"{name}: component {circuit.name} overlaps fused qubits {sorted(overlap)}")
        occupied.update(physical)
        if sum(register.size for register in circuit.cregs) != circuit.num_clbits:
            raise ValueError(f"{name}: component {circuit.name} has classical bits outside named registers")
        renamed = QuantumCircuit(*circuit.qregs, name=circuit.name)
        registers = [ClassicalRegister(register.size, prefix + register.name) for register in circuit.cregs]
        for register in registers:
            renamed.add_register(register)
        bits = [bit for register in registers for bit in register]
        if direct:
            renamed.global_phase = circuit.global_phase
            clbit_maps.append(dict(zip(circuit.clbits, bits, strict=True)))
        else:
            renamed.compose(circuit, qubits=range(width), clbits=bits, inplace=True)
        namespaced.append(renamed)

    out = QuantumCircuit(*circuits[0].qregs, name=name)
    for circuit in namespaced:
        out.global_phase += circuit.global_phase
        for register in circuit.cregs:
            out.add_register(register)
    if direct:
        starts = [_measurement_tail_start(circuit) for circuit in circuits]
        for tail in (False, True):
            for circuit, start, clbits in zip(circuits, starts, clbit_maps, strict=True):
                for instruction in circuit.data[slice(start, None) if tail else slice(0, start)]:
                    if not instruction.is_standard_gate():
                        # A delay, or a mutable measurement, is a Python object that the source would share.
                        instruction = instruction.replace(
                            operation=instruction.operation.copy(),
                            clbits=tuple(clbits[bit] for bit in instruction.clbits),
                        )
                    out._append(instruction)
        return out
    tail_starts = [_measurement_tail_start(circuit) for circuit in namespaced]
    for tail in (False, True):
        for circuit, tail_start in zip(namespaced, tail_starts, strict=True):
            part = slice(tail_start, None) if tail else slice(0, tail_start)
            piece = circuit.copy_empty_like()
            # The output owns each component's phase once across both slices.
            piece.global_phase = 0
            for instruction in circuit.data[part]:
                _keep(piece, instruction)
            out.compose(piece, qubits=range(width), clbits=circuit.clbits, inplace=True)
    return out


def extract(circuit: QuantumCircuit, prefix: str, qubits: Iterable[int], name: str) -> QuantumCircuit:
    """Extract one namespaced fusion component while retaining its register objects."""
    own = set(qubits)
    kept = [register for register in circuit.cregs if register.name.startswith(prefix)]
    if not kept:
        raise ValueError(f"{circuit.name}: no classical register carries component prefix {prefix!r}")
    out = QuantumCircuit(*circuit.qregs, *kept, name=name)
    allowed = {bit for register in kept for bit in register}
    index = {qubit: k for k, qubit in enumerate(circuit.qubits)}
    for instruction in circuit.data:
        indices = {index[qubit] for qubit in instruction.qubits}
        if not indices or not indices <= own:
            continue
        if any(bit not in allowed for bit in instruction.clbits):
            raise ValueError(f"{circuit.name}: component {prefix} writes another component's bits")
        _keep(out, instruction)
    return out


def extract_many(circuit: QuantumCircuit, components: Sequence[tuple[str, Iterable[int], str]]) -> list[QuantumCircuit]:
    """extract() of each (prefix, qubits, name) component of one fused circuit, in one pass over disjoint qubits.

    An instruction joins a component when its qubits lie inside that
    component's qubits, so with pairwise disjoint qubit sets each
    instruction has at most one candidate, the owner of its first qubit, and
    one pass places every instruction as extract() would; overlapping sets
    fall back to extract() per component.
    """
    owns = [set(qubits) for _, qubits, _ in components]
    owner: dict[int, int] = {}
    for c, own in enumerate(owns):
        for q in own:
            if q in owner:
                # owns holds each iterable's qubits, which a generator yields once.
                return [
                    extract(circuit, prefix, kept, name)
                    for (prefix, _, name), kept in zip(components, owns, strict=True)
                ]
            owner[q] = c
    outs, allowed = [], []
    for prefix, _, name in components:
        kept = [register for register in circuit.cregs if register.name.startswith(prefix)]
        if not kept:
            raise ValueError(f"{circuit.name}: no classical register carries component prefix {prefix!r}")
        outs.append(QuantumCircuit(*circuit.qregs, *kept, name=name))
        allowed.append({bit for register in kept for bit in register})
    index = {qubit: k for k, qubit in enumerate(circuit.qubits)}
    for instruction in circuit.data:
        indices = [index[qubit] for qubit in instruction.qubits]
        if not indices or indices[0] not in owner:
            continue
        c = owner[indices[0]]
        if not all(q in owns[c] for q in indices):
            continue
        if any(bit not in allowed[c] for bit in instruction.clbits):
            raise ValueError(f"{circuit.name}: component {components[c][0]} writes another component's bits")
        _keep(outs[c], instruction)
    return outs


def _keep(out: QuantumCircuit, instruction: Any) -> None:
    """Append one instruction whose qubits and clbits out already holds, as append would place it.

    out shares the source's quantum registers and the kept classical
    registers, so the instruction's bits are out's own: a bound operation
    enters through _append, which skips append's argument broadcasting, and
    a parameterized one through append, which copies it.
    """
    if instruction.is_parameterized():
        out.append(instruction.operation, instruction.qubits, instruction.clbits)
    else:
        out._append(instruction)


# Operations without parameters to remap. compose drops the label of some of them, so a labeled one takes that path.
_NATIVE_INSTRUCTIONS = frozenset({"barrier", "delay", "measure", "reset"})


def _moves_natively(circuit: QuantumCircuit, first: QuantumCircuit) -> bool:
    """Whether circuit's instructions can enter another circuit on first's qubits without a copy or a remapping."""
    return (
        circuit.qubits == first.qubits
        and not circuit.parameters
        and circuit.num_vars == 0
        and circuit.num_stretches == 0
        and all(
            not instruction.is_control_flow()
            and (
                instruction.is_standard_gate() or instruction.name in _NATIVE_INSTRUCTIONS and instruction.label is None
            )
            for instruction in circuit.data
        )
    )


def _measurement_tail_start(circuit: QuantumCircuit) -> int:
    """Index of the trailing measurement-and-barrier run."""
    tail_start = len(circuit.data)
    while tail_start > 0 and circuit.data[tail_start - 1].name in ("measure", "barrier"):
        tail_start -= 1
    return tail_start


def _canonical_param(value: Any) -> str:
    if isinstance(value, numbers.Real):
        return repr(float(value))
    raise TypeError(f"instruction parameter {value!r} is not a bound number")


def body_digest(circuit: QuantumCircuit, to_base: Mapping[int, int]) -> str:
    """sha256 of circuit's instruction sequence on base qubits: operation, parameters, qubits and clbits.

    to_base maps each qubit index of circuit to the base qubit it stands for,
    so a body relabeled onto a replica (to_base = the inverted placement) and
    the unrelabeled body (to_base = the identity on the placement's base
    qubits) give one digest. Barriers keep only the qubits to_base names, as
    relabel does, and drop out when none remains; any other instruction on an
    unnamed qubit raises. Clbit indices are positions in circuit, which equal
    the base positions for a body split from a packed circuit by one replica's
    registers. Parameters enter as floats, so a number that an archive
    round-trip returns as another numeric type digests the same; the global
    phase is not part of the sequence.
    """
    sequence: list[list[Any]] = []
    for instruction in circuit.data:
        operation = instruction.operation
        qubits = [circuit.find_bit(qubit).index for qubit in instruction.qubits]
        if operation.name == "barrier":
            qubits = sorted(to_base[q] for q in qubits if q in to_base)
            if not qubits:
                continue
        else:
            unnamed = [q for q in qubits if q not in to_base]
            if unnamed:
                raise ValueError(f"{circuit.name}: {operation.name} acts on qubits {unnamed} outside the placement")
            qubits = [to_base[q] for q in qubits]
        sequence.append(
            [
                operation.name,
                [_canonical_param(parameter) for parameter in operation.params],
                qubits,
                [circuit.find_bit(clbit).index for clbit in instruction.clbits],
                getattr(operation, "unit", "") if operation.name == "delay" else "",
            ]
        )
    return hashlib.sha256(json.dumps(sequence, separators=(",", ":")).encode()).hexdigest()


def registers(circuit: QuantumCircuit, prefix: str) -> list[str]:
    """Names of circuit's classical registers carrying prefix, in circuit order."""
    return [register.name for register in circuit.cregs if register.name.startswith(prefix)]


def split(packed: QuantumCircuit, prefix: str, qubits: Iterable[int], name: str | None = None) -> QuantumCircuit:
    """The single replica of packed on qubits whose registers carry prefix.

    The result holds every instruction confined to those qubits and only that
    replica's registers, so its clbit order is the replica's register order and
    its distribution has the width of one replica.
    """
    own = set(qubits)
    kept = [register for register in packed.cregs if register.name.startswith(prefix)]
    if not kept:
        raise ValueError(f"{packed.name}: no classical register carries prefix {prefix!r}")
    out = QuantumCircuit(*packed.qregs, *kept, name=name or packed.name)
    allowed = {bit for register in kept for bit in register}
    index = {qubit: k for k, qubit in enumerate(packed.qubits)}
    for inst in packed.data:
        indices = {index[q] for q in inst.qubits}
        if not indices or not indices <= own:
            continue
        if any(bit not in allowed for bit in inst.clbits):
            raise ValueError(f"{packed.name}: instruction on replica {prefix} writes another replica's bits")
        _keep(out, inst)
    return out
