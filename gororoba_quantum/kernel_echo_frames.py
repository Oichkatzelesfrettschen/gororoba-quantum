"""Kernel circuits on ibm_kingston with and without echo pulses, in one fixed form and in random Pauli frames.

One operand, read as 8 + 8 (c_C - c_R) / (c_C + c_R) from the selector contrasts c of its complex and its real circuit:
e1pie26 (exact 12), the six-qubit map whose reading moved from 10.37 to 11.63 with decoupling on 2026-11-30. It runs on
the wires of one spider, a degree-three qubit whose neighbors are 1, 2 and 3 with 4 behind 1 and 5 behind 2.

Every circuit is written as two sx per wire before each cz and before the measurement, so a frame changes only rz
angles.
The fixed form carries the identity frame, and a random form carries Pauli pairs around each cz. Each wire's wait
between two gates is an explicit delay (echo off) or a delay of the same length around two x pulses (echo on). The two
factors therefore cross on circuits of one schedule, and one job holds all of them.

Each block of the design runs in its own random order and ends with two circuits that read all wires in 0 and in 1.
live_run compiles the circuits at optimization level 0, which keeps every delay and pulse.
"""

from __future__ import annotations

import functools
import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit.transpiler import CouplingMap

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402
import pathion_complex_kernel_map as cmap  # noqa: E402
import pathion_kernel_map as pkm  # noqa: E402
from coherence_probes import STRUCTURE_PRESERVING_CONTRACT  # noqa: E402
from experiments import Group, Member  # noqa: E402

FAMILY = "kernel_echo_frames"
PAULIS = [
    np.array(m, dtype=complex) for m in ([[1, 0], [0, 1]], [[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]])
]
FLIPS = (1, 2)  # X and Y anticommute with Z, so each sends a Z through the cz onto the other wire
WIRES = 6
EDGES = ((0, 1), (0, 2), (0, 3), (1, 4), (2, 5))
INNER = (1, 2, 3)  # every edge joins one of these to one of the others
EXACT = {"e1pie26": 12.0}
KINDS, SIGNS = ("cplx", "real"), ("minus", "plus")
ECHOES = ("off", "on")
COPIES, FRAMES = 4, 8  # copies of the fixed form, one per block, and frames
READ = "read"  # first part of the name of a circuit that prepares every wire in 0 or in 1
FRAME_SEED = 974  # index 57 of docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json
ROUTE_SEED = 53704  # index 58 of the same draw
SX_DT, CZ_DT = 8, 17  # durations on ibm_kingston in dt of 4 ns
SHORTEST_ECHO = 40  # dt; a shorter wait keeps its plain delay
SHOTS, REPLICAS = 4096, 8
REP_DELAY_SECONDS, CEILING_SECONDS, RESERVE_SECONDS = 0.00002, 30, 60
# Share of the best placement's score. The rule compares the cells of one placement with each other, so a weaker
# placement costs contrast and adds no bias.
PLACEMENT_FLOOR = 0.4
# Qubits 0 to 4 and 16 by the rule of the kernel-map runs; 7, 30, 34 and 138 end the four couplers whose cz takes longer
# than CZ_DT (read 2026-12-25), which would add waits that the circuits do not hold.
EXCLUDED = frozenset({0, 1, 2, 3, 4, 7, 16, 30, 34, 138})
# The centers of the five placements of 2026-12-26. A repeat that excludes them puts every placement on another center;
# without all thirty qubits of that job only three weak placements fit.
FIRST_CENTERS = frozenset({71, 93, 105, 129, 143})


class Source(NamedTuple):
    circuit: QuantumCircuit  # one-qubit gates and cz on the spider's wires, without a measurement
    selector: int  # the wire whose 0 the reading counts


def spider() -> CouplingMap:
    return CouplingMap([*EDGES, *((b, a) for a, b in EDGES)])


def routed(item: tuple[str, int]) -> QuantumCircuit:
    kind, seed = item
    template = cmap.complex_template((1, 26, 1j)) if kind == "cplx" else pkm.kernel_map_template((1, 26, 1))
    template.remove_final_measurements()
    return transpile(
        template,
        basis_gates=["cz", "rz", "sx", "x"],
        coupling_map=spider(),
        optimization_level=3,
        seed_transpiler=seed,
    )


def skeleton(circuit: QuantumCircuit) -> list[tuple[int, ...]]:
    return [tuple(sorted(circuit.find_bit(q).index for q in s.qubits)) for s in circuit.data if len(s.qubits) == 2]


@functools.cache
def map_templates() -> dict[str, QuantumCircuit]:
    """The six-qubit complex circuit and its real twin on one cz skeleton of 146 gates. None of the first 200 seeds that
    ROUTE_SEED draws gives a shorter one."""
    seed = int(np.random.default_rng(ROUTE_SEED).integers(2**31))
    pair = {kind: routed((kind, seed)) for kind in KINDS}
    if skeleton(pair["cplx"]) != skeleton(pair["real"]):
        raise RuntimeError("the routing gives the complex circuit and its real twin two cz skeletons")
    return pair


def source_of(kind: str, sign: str) -> Source:
    template = map_templates()[kind]
    # By name: a worker process that imports the module holds another Parameter object of this name.
    bound = template.assign_parameters({pkm.ORIENTATION.name: math.pi if sign == "plus" else 0.0})
    return Source(bound, template.layout.final_index_layout()[pkm.DATA])


def slot_angles(gate: np.ndarray) -> tuple[float, float, float]:
    """(a, b, c) with gate = rz(a) sx rz(b) sx rz(c) up to a phase."""
    if abs(gate[0, 0]) < 1e-9:
        return float(np.angle(-gate[1, 0] / gate[0, 1])) + math.pi, 2 * math.pi, 0.0
    if abs(gate[1, 0]) < 1e-9:
        return float(np.angle(gate[1, 1] / gate[0, 0])) + math.pi, math.pi, 0.0
    polar = 2 * math.atan2(abs(gate[1, 0]), abs(gate[0, 0]))
    first, last = np.angle(gate[1, 0] / gate[0, 0]), np.angle(-gate[0, 1] / gate[0, 0])
    return float(first) + math.pi, polar + math.pi, float(last)


class Step(NamedTuple):
    wires: tuple[int, ...]
    angles: tuple[float, ...]  # (c, b, a) of rz(c) sx rz(b) sx rz(a) for one wire, empty for a cz


def steps_of(source: QuantumCircuit, draws: np.random.Generator | None) -> list[Step]:
    """Every one-qubit slot as two sx, with random Pauli pairs around each cz when draws is given."""
    pending = [PAULIS[0]] * WIRES
    used: set[int] = set()
    out: list[Step] = []

    def play(wire: int) -> None:
        a, b, c = slot_angles(pending[wire])
        out.append(Step((wire,), (c, b, a)))
        pending[wire] = PAULIS[0]

    for step in source.data:
        wires = [source.find_bit(q).index for q in step.qubits]
        if step.operation.name == "barrier":
            continue
        used.update(wires)
        if len(wires) == 1:
            pending[wires[0]] = np.asarray(step.operation.to_matrix()) @ pending[wires[0]]
            continue
        if step.operation.name != "cz":
            raise ValueError(f"{step.operation.name} is no gate of a source circuit")
        pauli = [0 if draws is None else int(draws.integers(4)) for _ in wires]
        for wire, p in zip(wires, pauli, strict=True):
            pending[wire] = PAULIS[p] @ pending[wire]
            play(wire)
        out.append(Step((wires[0], wires[1]), ()))
        for wire, own, other in ((wires[0], *pauli), (wires[1], *pauli[::-1])):
            image = PAULIS[own] @ (PAULIS[3] if other in FLIPS else PAULIS[0])
            pending[wire] = image.conj().T
    for wire in sorted(used):
        play(wire)
    return out


def scheduled(steps: Sequence[Step], echo: bool, name: str) -> QuantumCircuit:
    """The steps as late as possible, every wait written out. Only a wait between two gates of a wire takes an echo."""
    length = [CZ_DT if len(s.wires) == 2 else 2 * SX_DT for s in steps]
    end = [0] * WIRES  # time before the measurement at which a wire's next gate starts
    starts = [0] * len(steps)
    for n in range(len(steps) - 1, -1, -1):
        starts[n] = max(end[w] for w in steps[n].wires) + length[n]
        for wire in steps[n].wires:
            end[wire] = starts[n]
    total = max(end)
    out = QuantumCircuit(WIRES, WIRES, name=name)
    out.metadata = {"compilation_contract": STRUCTURE_PRESERVING_CONTRACT}
    clock, begun = [0] * WIRES, [False] * WIRES
    for n in sorted(range(len(steps)), key=lambda n: (-starts[n], n)):
        step, start = steps[n], total - starts[n]
        for wire in step.wires:
            wait(out, wire, start - clock[wire], echo and begun[wire])
            clock[wire], begun[wire] = start + length[n], True
        if len(step.wires) == 2:
            out.cz(*step.wires)
            continue
        (wire,), (c, b, a) = step.wires, step.angles
        out.rz(c, wire)
        out.sx(wire)
        out.rz(b, wire)
        out.sx(wire)
        out.rz(a, wire)
    for wire in range(WIRES):
        wait(out, wire, total - clock[wire], echo and begun[wire])
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def wait(out: QuantumCircuit, wire: int, time: int, echo: bool) -> None:
    """A delay, or a delay around two x of opposite sense, so that a wrong angle of the pulse cancels. A wire plays them
    at 1/4 and 3/4 of the wait and its neighbors at 1/2 and 1. The ZZ phase of two waits that start and end together
    cancels too; the waits of the circuits overlap in part, and about a third of their shared time keeps it."""
    if time <= 0:
        return
    if not echo or time < SHORTEST_ECHO:
        out.delay(time, wire, unit="dt")
        return
    free = time - 2 * SX_DT
    first, second = (free // 4, free - 2 * (free // 4)) if wire in INNER else (free // 2, free - free // 2)
    out.delay(first, wire, unit="dt")
    out.x(wire)
    out.delay(second, wire, unit="dt")
    out.rz(math.pi, wire)
    out.x(wire)
    out.rz(-math.pi, wire)
    if free > first + second:
        out.delay(free - first - second, wire, unit="dt")


def label(operand: str, kind: str, sign: str, echo: str, form: str) -> str:
    return f"{operand}-{kind}-{sign}-{echo}-{form}"


def built(item: tuple[str, str, str, int]) -> list[QuantumCircuit]:
    """All circuits of one source: both echo settings of every form share one set of frames."""
    operand, kind, sign, seed = item
    source, draws = source_of(kind, sign), np.random.default_rng(seed)
    out = []
    for n in range(FRAMES + 1):
        steps = steps_of(source.circuit, draws if n else None)
        forms = [f"f{n - 1}"] if n else [f"c{c}" for c in range(COPIES)]
        out += [
            scheduled(steps, echo == "on", label(operand, kind, sign, echo, form)) for form in forms for echo in ECHOES
        ]
    return out


def law(circuit: QuantumCircuit) -> np.ndarray:
    """Noiseless law of the six wires, bit n for wire n."""
    body = QuantumCircuit(WIRES)
    for step in circuit.data:
        if step.operation.name not in ("delay", "barrier", "measure"):
            body.append(step.operation, [circuit.find_bit(q).index for q in step.qubits])
    return np.asarray(Statevector(body).probabilities(), dtype=float)


def exposure_holds(args: Any) -> bool:
    """Whether live_run's parsed flags are the exposure that the written case prices: one backend, the shots, delay,
    ceilings and reserve of the price, and no suppression beside the pulses that the circuits hold."""
    fixed = {
        "backends": ["ibm_kingston"],
        "max_replicas": REPLICAS,
        "shots": SHOTS,
        "rep_delay": REP_DELAY_SECONDS,
        "max_execution_seconds": CEILING_SECONDS,
        "max_total_execution_seconds": CEILING_SECONDS,
        "reserve_seconds": RESERVE_SECONDS,
    }
    excluded = getattr(args, "exclude_qubits", None)
    if excluded not in ({"ibm_kingston": EXCLUDED}, {"ibm_kingston": EXCLUDED | FIRST_CENTERS}):
        return False
    return not (args.dd or args.twirl or args.isolated_reference or getattr(args, "pub_shots", None)) and all(
        getattr(args, name) == value for name, value in fixed.items()
    )


def circuits() -> list[QuantumCircuit]:
    """The design in sending order: one block per copy, each with a copy of the fixed form and its part of the frames of
    every source at both echo settings, shuffled on its own."""
    map_templates()
    draws = np.random.default_rng(FRAME_SEED)
    keys = [(o, k, s) for o in EXACT for k in KINDS for s in SIGNS]
    seeds = [int(v) for v in draws.integers(2**31, size=len(keys))]
    items = [(*k, seed) for k, seed in zip(keys, seeds, strict=True)]
    rows = [c for group in parallel.ordered_map(built, items, min_items=1) for c in group]
    out = []
    for block in range(COPIES):
        forms = {f"c{block}", *(f"f{n}" for n in range(block * FRAMES // COPIES, (block + 1) * FRAMES // COPIES))}
        mine = [c for c in rows if c.name.rsplit("-", 1)[1] in forms]
        out += [mine[n] for n in draws.permutation(len(mine))]
        out += [readout(bit, block) for bit in (0, 1)]
    return out


def readout(bit: int, block: int) -> QuantumCircuit:
    """Every wire prepared in bit and measured, to read the assignment of each placement."""
    out = QuantumCircuit(WIRES, WIRES, name=f"{READ}-{bit}-c{block}")
    if bit:
        out.x(range(WIRES))
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def key_of(name: str) -> tuple[str, str, str]:
    operand, kind, sign, *_ = name.split("-")
    return operand, kind, sign


def selector_wires() -> dict[tuple[str, str, str], int]:
    return {(o, k, s): source_of(k, s).selector for o in EXACT for k in KINDS for s in SIGNS}


def selector_zero(values: np.ndarray, wire: int) -> float:
    return float(values[np.arange(len(values)) >> wire & 1 == 0].sum() / values.sum())


def readings(dist: dict[str, np.ndarray], wires: dict[tuple[str, str, str], int]) -> dict[str, float]:
    """Reading of every operand, echo setting and form, the frames pooled, with its contrast."""
    out = {}
    for operand in EXACT:
        for echo in ECHOES:
            for form, letter in (("fixed", "c"), ("random", "f")):
                p = []
                for kind in KINDS:
                    for sign in SIGNS:
                        head = f"{operand}-{kind}-{sign}-{echo}-{letter}"
                        found = [
                            selector_zero(v, wires[(operand, kind, sign)])
                            for k, v in dist.items()
                            if k.startswith(head)
                        ]
                        p.append(float(np.mean(found)))
                cell = f"{operand}_{echo}_{form}"
                own, twin = p[1] - p[0], p[3] - p[2]
                out[cell] = 8 + 8 * (own - twin) / (own + twin) if own + twin else math.nan
                out[f"{cell}_contrast"] = own + twin
    return out


def group() -> Group:
    wires = selector_wires()
    rows = circuits()
    laws = {k: law(source_of(*k[1:]).circuit) for k in wires}

    def exact(circuit: QuantumCircuit) -> np.ndarray:
        return law(circuit) if circuit.name.startswith(READ) else laws[key_of(circuit.name)]

    def summarize(dist: dict[str, Any]) -> dict[str, float]:
        return readings(dist, wires)

    return Group(FAMILY, tuple(Member(c.name, c, exact(c)) for c in rows), summarize, replica_floor=PLACEMENT_FLOOR)
