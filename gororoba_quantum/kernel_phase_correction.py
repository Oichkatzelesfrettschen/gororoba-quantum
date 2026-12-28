"""Kernel circuits on ibm_kingston with a virtual Z that opposes one phase error, at four sizes.

The job of 2026-12-27 found that one Z phase of about -0.14 rad on qubit 53 at each cz with qubit 39 makes half of the
frame shifts of the sign contrast on that placement. These circuits are those of kernel_label_shifts with
rz(+phi) on wire 0 after each cz between wires 0 and 1. The rz takes no time, so the arms share every sx, x and cz. The
placement [53, 39, 54, 52, 33, 55] holds qubit 53 on wire 0 and qubit 39 on wire 1; the two other placements carried no
such phase and are the control, on which the same rz is an error. The first placement is fixed wire by wire. The others
are fixed by their qubits and their center, since either assignment of their wires makes a control.

Every form (the identity frame and random Pauli frames) runs at each phi and both signs. A block holds one form, its
eight circuits in their own random order, and the blocks run in a random order, so that no arm keeps a place in the job.

Twelve short circuits read the phase itself: wire 0 in a superposition, wire 1 in 0 or 1, the cz 0, 4 or 16 times, and
wire 0 read along x or y. They run in a random order after the first readout circuit.
"""

from __future__ import annotations

import functools
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import QuantumCircuit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import kernel_echo_frames as base  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402
from experiments import Group, Member  # noqa: E402
from kernel_echo_frames import (  # noqa: E402, F401
    CEILING_SECONDS,
    CZ_DT,
    EDGES,
    PLACEMENT_FLOOR,
    READ,
    REP_DELAY_SECONDS,
    RESERVE_SECONDS,
    SHOTS,
    SIGNS,
    SX_DT,
)

FAMILY = "kernel_phase_correction"
OPERAND, KIND = "e1pie26", "cplx"
PHASES = (0.0, 0.08, 0.16, 0.24)  # rad of the correction
FORMS = 8  # form 0 is the identity frame, forms 1 to 7 are random
PAIR = (0, 1)  # wires of the coupler that the correction follows
LAYOUTS = ((53, 39, 54, 52, 33, 55), (67, 66, 68, 57, 65, 69), (109, 108, 110, 118, 107, 111))
DIRECT = "direct"  # first part of the name of a circuit that reads the phase by repeating the cz
REPEATS = (0, 4, 16)  # cz in a row; even, so that the ideal gate is the identity
UNTIMED = (DIRECT,)  # circuits that share no length with the others
REPLICAS = FEWEST = len(LAYOUTS)
FRAME_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#0"
# Every qubit of ibm_kingston but those of LAYOUTS, so that the runner places the circuits there and nowhere else.
EXCLUDED = frozenset(range(156)) - {q for layout in LAYOUTS for q in layout}


def name_of(sign: str, arm: int, form: int) -> str:
    return f"{OPERAND}-{sign}-p{arm}-f{form}"


def corrected(circuit: QuantumCircuit, phase: float, name: str) -> QuantumCircuit:
    """circuit with rz(phase) on wire 0 after each cz between the wires of PAIR."""
    out = QuantumCircuit(circuit.num_qubits, circuit.num_clbits, name=name, metadata=dict(circuit.metadata))
    for step in circuit.data:
        out.append(step.operation, step.qubits, step.clbits)
        wires = sorted(circuit.find_bit(q).index for q in step.qubits)
        if step.operation.name == "cz" and tuple(wires) == PAIR:
            out.rz(phase, PAIR[0])
    return out


def direct_name(bit: int, repeats: int, axis: str) -> str:
    return f"{DIRECT}-b{bit}-n{repeats}-{axis}"


def direct(bit: int, repeats: int, axis: str) -> QuantumCircuit:
    """The phase that repeated cz leave on wire 0 with wire 1 in bit, as a mean along axis."""
    out = QuantumCircuit(base.WIRES, base.WIRES, name=direct_name(bit, repeats, axis))
    # Without the contract the compiler removes the repeated cz, whose pairs are the identity.
    out.metadata = {"compilation_contract": base.STRUCTURE_PRESERVING_CONTRACT}

    def turn() -> None:
        out.rz(np.pi / 2, PAIR[0])
        out.sx(PAIR[0])
        out.rz(np.pi / 2, PAIR[0])

    if bit:
        out.x(PAIR[1])
    turn()
    out.barrier()
    for _ in range(repeats):
        out.cz(*PAIR)
    out.barrier()
    if axis == "y":
        out.rz(-np.pi / 2, PAIR[0])
    turn()
    out.barrier()
    out.measure(range(base.WIRES), range(base.WIRES))
    return out


def built(item: tuple[str, int]) -> list[QuantumCircuit]:
    """All circuits of one sign: the arms of a form share its frame."""
    sign, seed = item
    source, draws = base.source_of(KIND, sign), np.random.default_rng(seed)
    out = []
    for form in range(FORMS):
        plain = base.scheduled(base.steps_of(source.circuit, draws if form else None), True, "plain")
        out += [corrected(plain, phase, name_of(sign, arm, form)) for arm, phase in enumerate(PHASES)]
    return out


@functools.cache
def design() -> tuple[QuantumCircuit, ...]:
    """The design in sending order."""
    base.map_templates()
    draws = np.random.default_rng(qrng_seeds.resolve(FRAME_SEED)[0])
    seeds = [int(v) for v in draws.integers(2**31, size=len(SIGNS))]
    rows = [c for part in parallel.ordered_map(built, list(zip(SIGNS, seeds, strict=True)), min_items=1) for c in part]
    out = []
    for form in draws.permutation(FORMS):
        mine = [c for c in rows if c.name.endswith(f"-f{form}")]
        out += [mine[n] for n in draws.permutation(len(mine))]
    short = [direct(bit, repeats, axis) for bit in (0, 1) for repeats in REPEATS for axis in "xy"]
    return (base.readout(0, 0), *(short[n] for n in draws.permutation(len(short))), *out, base.readout(1, 0))


def placed(layouts: Sequence[Sequence[int]]) -> list[int] | None:
    """Where each placement of LAYOUTS stands in layouts, or None if these are not the placements of the case."""
    keys = [(x[0], frozenset(x)) for x in layouts]
    want = [(x[0], frozenset(x)) for x in LAYOUTS]
    if sorted(keys, key=str) != sorted(want, key=str) or list(LAYOUTS[0]) not in [list(x) for x in layouts]:
        return None
    return [keys.index(k) for k in want]


def compiled_failures(record: dict[str, Any], compiled: Sequence[QuantumCircuit]) -> list[str]:
    """What the compiled circuits play otherwise than the case.

    On each placement every cz between its first two qubits is followed by rz(phi) of the arm on the first, before any
    other gate on that qubit. Apart from that rz the four arms of a form and sign play the same gates.
    """
    found, by_name = [], {c.name: c for c in compiled}
    plain: dict[str, list[Any]] = {}
    for pub in record["execution_pubs"]:
        member = pub["components"][0]["member"]
        if member.startswith(READ):
            continue
        circuit = by_name.get(pub["name"])
        if circuit is None:
            found.append(f"{member} is absent from the compiled circuits")
            continue
        repeated = member.startswith(DIRECT)
        phase = None if repeated else PHASES[int(member.split("-")[2][1:])]
        steps: list[tuple[str, tuple[int, ...], float]] = []
        for step in circuit.data:
            name = step.operation.name
            if name not in ("delay", "barrier"):
                angle = float(step.operation.params[0]) if name == "rz" else 0.0
                steps.append((name, tuple(circuit.find_bit(q).index for q in step.qubits), angle))
        counts = []
        bare = list(steps)
        for layout in record["groups"][0]["tile_template"]["assignments"]:
            first, second = layout["initial_layout"][:2]
            own = [s for s in steps if first in s[1]]
            after = [
                own[n + 1] if n + 1 < len(own) else None
                for n, s in enumerate(own)
                if s[0] == "cz" and set(s[1]) == {first, second}
            ]
            counts.append(len(after))
            ready = False
            for n, step in enumerate(steps):
                if ready and first in step[1]:
                    bare[n] = (*step[:2], 0.0) if step[0] == "rz" else step
                    ready = False
                ready = ready or (step[0] == "cz" and set(step[1]) == {first, second})
            if phase is None:
                bit, wanted = (int(part[1:]) for part in member.split("-")[1:3])
                plays = [(s[0], s[2]) for s in own if s[0] != "measure"]
                source = direct(bit, wanted, member[-1])
                case = [
                    (s.operation.name, float(s.operation.params[0]) if s.operation.name == "rz" else 0.0)
                    for s in source.data
                    if s.operation.name not in ("measure", "barrier") and source.find_bit(s.qubits[0]).index == PAIR[0]
                ]
                same = [n for n, _ in plays] == [n for n, _ in case]
                turned = same and any(abs(a - b) > 1e-9 for (_, a), (_, b) in zip(plays, case, strict=True))
                partner = [s[0] for s in steps if second in s[1] and s[0] not in ("cz", "measure")]
                flip = ["x"] * bit
                if partner != flip:
                    found.append(f"{member}: {second} plays {partner} beside the cz, not {flip}")
                if not same or len(after) != wanted:
                    found.append(f"{member}: {first} plays {len(after)} cz with {second}, not {wanted} in a row")
                if turned:
                    found.append(f"{member}: a turn of {first} has another angle than the case")
            elif any(s is None or s[0] != "rz" or abs(s[2] - phase) > 1e-9 for s in after):
                found.append(f"{member}: a cz of {first} and {second} without its rz({phase})")
        if len(set(counts)) != 1 or (phase is not None and not counts[0]):
            found.append(f"{member}: {counts} cz by placement")
        key = member.replace(f"-p{PHASES.index(phase)}-", "-") if phase is not None else member
        if plain.setdefault(key, bare) != bare:
            found.append(f"{member}: other gates than another arm beside the correction")
    return found


@functools.cache
def laws() -> dict[str, np.ndarray]:
    """Noiseless law of every circuit, bit n for wire n. The four arms of a form and sign differ in the rz of the
    correction alone and are evolved together, which takes a quarter of the time of one simulation each."""
    rows = {c.name: c for c in design()}
    out = {name: base.law(c) for name, c in rows.items() if name.startswith((READ, DIRECT))}
    index = np.arange(2**base.WIRES)
    bit = [index >> q & 1 for q in range(base.WIRES)]
    phases = np.array(PHASES)[:, None]
    for sign in SIGNS:
        for form in range(FORMS):
            circuit = rows[name_of(sign, 0, form)]
            state = np.zeros((len(PHASES), len(index)), dtype=complex)
            state[:, 0] = 1
            for step in circuit.data:
                name, wires = step.operation.name, [circuit.find_bit(q).index for q in step.qubits]
                if name == "cz":
                    state = state * np.where(bit[wires[0]] & bit[wires[1]], -1, 1)
                    if tuple(sorted(wires)) == PAIR:
                        state = state * np.exp(1j * phases * (bit[PAIR[0]] - 0.5))
                elif name in ("rz", "sx", "x"):
                    matrix = step.operation.to_matrix()
                    zero = index[bit[wires[0]] == 0]
                    one = zero | 1 << wires[0]
                    low, high = state[:, zero], state[:, one]
                    state[:, zero] = matrix[0, 0] * low + matrix[0, 1] * high
                    state[:, one] = matrix[1, 0] * low + matrix[1, 1] * high
                elif name not in ("delay", "barrier", "measure"):
                    raise ValueError(f"{circuit.name}: gate {name}")
            for arm, law in enumerate(np.abs(state) ** 2):
                out[name_of(sign, arm, form)] = law
    return out


def circuits() -> list[QuantumCircuit]:
    """Copies of the design, which takes seconds to build and which live_run asks for more than once."""
    return [c.copy() for c in design()]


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


def group() -> Group:
    wires = {s: base.source_of(KIND, s).selector for s in SIGNS}
    known = laws()

    def exact(circuit: QuantumCircuit) -> np.ndarray:
        return known[circuit.name]

    def summarize(dist: dict[str, Any]) -> dict[str, float]:
        """The difference of the selector between the two signs, by arm."""
        out = {}
        for arm in range(len(PHASES)):
            zero = {
                s: np.mean([base.selector_zero(v, wires[s]) for k, v in dist.items() if f"-{s}-p{arm}-" in k])
                for s in SIGNS
            }
            out[f"{OPERAND}_p{arm}_contrast"] = float(zero["plus"] - zero["minus"])
        return out

    members = tuple(Member(c.name, c, exact(c)) for c in circuits())
    return Group(FAMILY, members, summarize, replica_floor=PLACEMENT_FLOOR)
