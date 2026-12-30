"""Circuits on ibm_kingston that read the phase of a cz by repeating it, on the three couplers of three qubits.

A search of the kernel jobs of 2026-11-30 chose one Z phase of +0.12 rad on qubit 151 at each cz with qubit 138
(docs/evidence/kingston-frame-angle/README.md). Here a center, wire 0, is in a superposition, one of its neighbors in 0
or 1, and their cz runs 4 or 16 times, an even number, so that the ideal gates are the identity. The mean along x and y
then turns by the phase of the gates alone. The kinds of circuit, for the neighbor w in 0 or in 1:

  zero     no cz;
  gate     4 or 16 cz of the center and w;
  wait     a wait of WAIT_DT, as long as 16 cz of 20 dt: the turn by the frequency of the center and by w at rest;
  planted  16 cz with wire 1, each followed by rz(PLANTED) on the center: a known angle that the reading must return.

The neighbors stand on the wires in any order, and the analysis goes by the qubits. The center 151 is the subject; the
center 53 carried -0.14 rad with qubit 39 and the center 109 -0.006 rad with qubit 108 on 2026-12-27.
"""

from __future__ import annotations

import functools
import sys
from collections.abc import Sequence
from itertools import zip_longest
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import qrng_seeds  # noqa: E402
from experiments import Group, Member  # noqa: E402
from kernel_echo_frames import (  # noqa: E402, F401
    CZ_DT,
    PLACEMENT_FLOOR,
    READ,
    REP_DELAY_SECONDS,
    RESERVE_SECONDS,
    SHOTS,
    STRUCTURE_PRESERVING_CONTRACT,
    SX_DT,
)

FAMILY = "kernel_cz_phase"
CEILING_SECONDS = 15
WIRES = 4
EDGES = ((0, 1), (0, 2), (0, 3))
SITES = {151: (138, 150, 152), 53: (39, 52, 54), 109: (108, 110, 118)}  # neighbors by center, the subject first
SUBJECT = (151, 138)
CZ_LENGTHS = {frozenset(SUBJECT): 20}  # dt, where it differs from CZ_DT
FEW, MANY = 4, 16
WAIT_DT = MANY * 20
PLANTED = 0.1  # rad at each cz
KINDS = UNTIMED = ("zero", "gate", "wait", "planted")
REPLICAS = FEWEST = len(SITES)
ORDER_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#961"
EXCLUDED = frozenset(range(156)) - {q for center, near in SITES.items() for q in (center, *near)}


def name_of(kind: str, wire: int, bit: int, repeats: int, axis: str) -> str:
    """wire is the neighbor; 0 stands for none, with every neighbor in 0."""
    return f"{kind}-w{wire}-b{bit}-n{repeats}-{axis}"


def probe(kind: str, wire: int, bit: int, repeats: int, axis: str) -> QuantumCircuit:
    out = QuantumCircuit(WIRES, WIRES, name=name_of(kind, wire, bit, repeats, axis))
    # Without the contract the compiler removes the repeated cz, whose pairs are the identity.
    out.metadata = {"compilation_contract": STRUCTURE_PRESERVING_CONTRACT}

    def turn() -> None:
        out.rz(np.pi / 2, 0)
        out.sx(0)
        out.rz(np.pi / 2, 0)

    if bit:
        out.x(wire)
    turn()
    out.barrier()
    if kind == "wait":
        out.delay(WAIT_DT, range(WIRES), unit="dt")
    for _ in range(repeats):
        out.cz(0, wire)
        if kind == "planted":
            out.rz(PLANTED, 0)
    out.barrier()
    if axis == "y":
        out.rz(-np.pi / 2, 0)
    turn()
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def readout(bit: int) -> QuantumCircuit:
    out = QuantumCircuit(WIRES, WIRES, name=f"{READ}-{bit}-c0")
    if bit:
        out.x(range(WIRES))
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def rows() -> list[tuple[str, int, int, int]]:
    """Kind, neighbor, its bit and the number of cz of each pair of circuits along x and y."""
    ones = [(w, 1) for w in (1, 2, 3)]
    still = [(kind, w, bit, 0) for kind in ("zero", "wait") for w, bit in ((0, 0), *ones)]
    gates = [("gate", w, bit, n) for w in (1, 2, 3) for bit in (0, 1) for n in (FEW, MANY)]
    return [*still, *gates, ("planted", 1, 0, MANY)]


@functools.cache
def design() -> tuple[QuantumCircuit, ...]:
    """The design in sending order: all probes in one random order between the two readout circuits."""
    probes = [probe(*row, axis) for row in rows() for axis in "xy"]
    order = np.random.default_rng(qrng_seeds.resolve(ORDER_SEED)[0]).permutation(len(probes))
    return (readout(0), *(probes[n] for n in order), readout(1))


def circuits() -> list[QuantumCircuit]:
    return [c.copy() for c in design()]


def placed(layouts: Sequence[Sequence[int]]) -> list[int] | None:
    """Where each site stands in layouts, or None if these are not the sites of the case."""
    found = {x[0]: (n, tuple(sorted(x[1:]))) for n, x in enumerate(layouts)}
    if len(layouts) != len(SITES) or {c: near for c, (_, near) in found.items()} != SITES:
        return None
    return [found[center][0] for center in SITES]


def steps_of(circuit: QuantumCircuit, wires: Sequence[int], wire: int) -> list[tuple[str, tuple[int, ...], float, str]]:
    """What the qubit wires[wire] plays: name, partners by wire, angle or length, and unit; barriers once in a row."""
    at = {q: n for n, q in enumerate(wires)}
    steps: list[tuple[str, tuple[int, ...], float, str]] = []
    for s in circuit.data:
        touched = [circuit.find_bit(q).index for q in s.qubits]
        if s.operation.name == "measure" or wires[wire] not in touched:
            continue
        if s.operation.name == "barrier":
            step: tuple[str, tuple[int, ...], float, str] = ("barrier", (), 0.0, "")
            if steps and steps[-1] == step:
                continue
        else:
            partners = tuple(sorted(at.get(q, -1) for q in touched if q != wires[wire]))
            size = round(float(s.operation.params[0]), 9) if s.operation.params else 0.0
            step = (s.operation.name, partners, size, s.operation.unit if s.operation.name == "delay" else "")
        steps.append(step)
    return steps


def played_otherwise(
    record: dict[str, Any], compiled: Sequence[QuantumCircuit], case: Sequence[QuantumCircuit]
) -> list[str]:
    """Every qubit of every placement plays, gate by gate, what the case writes for its wire; no other qubit plays."""
    found, by_name, source = [], {c.name: c for c in compiled}, {c.name: c for c in case}
    layouts = [row["initial_layout"] for row in record["groups"][0]["tile_template"]["assignments"]]
    for pub in record["execution_pubs"]:
        member, circuit = pub["components"][0]["member"], by_name.get(pub["name"])
        if circuit is None or member not in source:
            found.append(f"{member} is absent from the compiled circuits or the case")
            continue
        outside = {circuit.find_bit(q).index for s in circuit.data if s.operation.name != "barrier" for q in s.qubits}
        if outside - {q for layout in layouts for q in layout}:
            found.append(f"{member}: a qubit outside the placements plays")
        read = {
            circuit.find_bit(s.qubits[0]).index: [(r.name, n) for r, n in circuit.find_bit(s.clbits[0]).registers]
            for s in circuit.data
            if s.operation.name == "measure"
        }
        registers = pub["components"][0].get("registers_by_replica", [])
        for layout, names in zip_longest(layouts, registers, fillvalue=()):
            if [read.get(q) for q in layout] != [[(name, n)] for name in names for n in range(len(layout))]:
                found.append(f"{member}: {layout} is read into other bits than {names}")
            found += [
                f"{member}: qubit {qubit} plays other gates than wire {wire} of the case"
                for wire, qubit in enumerate(layout)
                if steps_of(circuit, layout, wire) != steps_of(source[member], range(len(layout)), wire)
            ]
    return found


def compiled_failures(record: dict[str, Any], compiled: Sequence[QuantumCircuit]) -> list[str]:
    return played_otherwise(record, compiled, design())


def exposure_holds(args: Any) -> bool:
    """Whether live_run's parsed flags are the exposure that the written case prices."""
    fixed = {
        "backends": ["ibm_kingston"],
        "max_replicas": REPLICAS,
        "shots": SHOTS,
        "rep_delay": REP_DELAY_SECONDS,
        "max_execution_seconds": CEILING_SECONDS,
        "max_total_execution_seconds": CEILING_SECONDS,
        "reserve_seconds": RESERVE_SECONDS,
        "exclude_qubits": {"ibm_kingston": EXCLUDED},
    }
    return not (args.dd or args.twirl or args.isolated_reference or getattr(args, "pub_shots", None)) and all(
        getattr(args, name) == value for name, value in fixed.items()
    )


def law(circuit: QuantumCircuit) -> np.ndarray:
    """Noiseless law of the four wires, bit n for wire n."""
    body = QuantumCircuit(WIRES)
    for step in circuit.data:
        if step.operation.name not in ("delay", "barrier", "measure"):
            body.append(step.operation, [circuit.find_bit(q).index for q in step.qubits])
    return np.asarray(Statevector(body).probabilities(), dtype=float)


def group() -> Group:
    known = {c.name: law(c) for c in design()}

    def exact(circuit: QuantumCircuit) -> np.ndarray:
        return known[circuit.name]

    def summarize(dist: dict[str, Any]) -> dict[str, float]:
        """The mean of the center along x without a cz, 1 on an ideal device."""
        still = [np.asarray(v) for k, v in dist.items() if "zero-w" in k and k.endswith("-x")]
        return {"mean_x_without_cz": float(np.mean([2 * v[::2].sum() / v.sum() - 1 for v in still]))}

    return Group(
        FAMILY, tuple(Member(c.name, c, exact(c)) for c in circuits()), summarize, replica_floor=PLACEMENT_FLOOR
    )
