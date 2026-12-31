"""Circuits on ibm_kingston that tell whether a rest behind a cz turns the qubit itself or changes the next gate.

The job of 2026-12-30 (kernel_cz_growth) found that a wait of 310 dt behind each of seven cz adds 0.58 and 0.29 rad to
the turn of qubit 151 (neighbor 138 in 0 and in 1) and 0.39 and 0.23 to that of 109. Either the waits turn the qubit, by
a shift of its frequency that a row of gates leaves behind, or a rested gate turns it by another angle.

A pair of pulses, x and its inverse, at the two ends of a wait reverses every turn about z that the wait adds, whatever
its course in time, and leaves the turn of the gates. Half the sum of the turns with and without the pair is the part of
the gates, half the difference that of the waits. The center, wire 0, starts along x and is read along x and y, and
along z where a gate about a tilted axis would show; its target neighbor, wire 3, stands in 0 or 1. The kinds are:

  row      0 or 7 cz without a wait;
  plain    7 cz, each followed by a wait of 70 or 310 dt;
  flip     the same with x at the start and its inverse at the end of each wait;
  early    310 dt with both pulses at the start of each wait: they reverse nothing, so a change is theirs;
  late     the same with both at the end, next to the following gate;
  still..  each of these four without the cz: the turn by the waits and the pulses at rest, taken off;
  filled   7 cz, each followed by a cz with wire 1 and one with wire 2, while the other two play with their outer
           qubits: whether time that other gates fill counts as a rest, as in a kernel circuit;
  filler   the same without the cz of the target;
  planted  rz(PLANTED) on the center without a cz.

Every circuit is sent four times: in one order, twice in the reversed order, and in the first order again. A drift
that is linear in time then moves all sums alike, a quadratic one by a sixteenth of what two mirrored passes leave, and
the passes against each other show both. Each pass holds its own readout in its middle.

The service gives no time for a single circuit, so the order of play is an assumption. Circuits that are taken off each
other last equally long, by a wait before the first pulse: an order by length then leaves the passes as they are.

The centers are those of kernel_cz_growth: 151 with 138 and 109 with 118, the subjects; 53 with 52 and 67 with 66, where
a rest added nothing.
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
import kernel_cz_growth as before  # noqa: E402
import kernel_cz_phase as first  # noqa: E402
import kernel_echo_frames as base  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402
from experiments import Group, Member  # noqa: E402
from kernel_cz_growth import (  # noqa: E402, F401
    CZ_LENGTHS,
    EXCLUDED,
    FEWEST,
    PLANTED,
    REPLICAS,
    SITES,
    TARGET,
    WIRES,
    name_of,
    placed,
)
from kernel_echo_frames import (  # noqa: E402, F401
    CZ_DT,
    EDGES,
    PLACEMENT_FLOOR,
    READ,
    REP_DELAY_SECONDS,
    RESERVE_SECONDS,
    SX_DT,
)

FAMILY = "kernel_cz_rest"
CEILING_SECONDS = 20
MANY = before.GAPPED
SHOTS, PASSES = 1024, (0, 1, 2, 3)
RESTS, PAIRED = (70, 310), 310
ARMS = {"plain": RESTS, "flip": RESTS, "early": (PAIRED,), "late": (PAIRED,)}
LONGEST = max(CZ_DT, *CZ_LENGTHS.values())
STILL = "still"
FILL = (((0, 1), (2, 5)), ((0, 2), (1, 4)))
KINDS = UNTIMED = ("row", *ARMS, *(STILL + arm for arm in ARMS), "filled", "filler", "planted")
ORDER_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#974"


def rested(out: QuantumCircuit, arm: str, rest: int) -> None:
    """A wait of rest dt on every wire, with the pulses of the arm on the center inside it."""
    free = rest - 2 * SX_DT
    out.barrier()
    out.delay(rest, range(1, WIRES), unit="dt")
    if arm == "plain":
        out.delay(rest, 0, unit="dt")
    else:
        if arm == "late":
            out.delay(free, 0, unit="dt")
        out.x(0)
        if arm == "flip":
            out.delay(free, 0, unit="dt")
        out.rz(np.pi, 0)
        out.x(0)
        out.rz(-np.pi, 0)
        if arm == "early":
            out.delay(free, 0, unit="dt")
    out.barrier()


def sent_as(name: str, turn: int) -> str:
    """Name of the copy of a circuit in one of the passes."""
    return f"{name}-p{turn}"


def probe(kind: str, bit: int, repeats: int, rest: int, axis: str, copy: int) -> QuantumCircuit:
    out = QuantumCircuit(WIRES, WIRES, name=sent_as(name_of(kind, bit, repeats, rest, axis), copy))
    # Without the contract the compiler removes pairs of cz and of x.
    out.metadata = {"compilation_contract": base.STRUCTURE_PRESERVING_CONTRACT}

    def turn() -> None:
        out.rz(np.pi / 2, 0)
        out.sx(0)
        out.rz(np.pi / 2, 0)

    short = (0 if repeats else MANY * LONGEST) + (SX_DT if axis == "z" else 0)
    if short:
        out.delay(short, range(WIRES), unit="dt")
        out.barrier()
    if bit:
        out.x(TARGET)
    turn()
    out.barrier()
    if kind == "planted":
        out.rz(PLANTED, 0)
    arm = kind.removeprefix(STILL)
    if arm in ARMS:
        for _ in range(MANY):
            if repeats:
                out.cz(0, TARGET)
            rested(out, arm, rest)
    elif kind in ("filled", "filler"):
        for _ in range(MANY):
            if repeats:
                out.cz(0, TARGET)
            for pairs in FILL:
                out.barrier()
                for pair in pairs:
                    out.cz(*pair)
            out.barrier()
    else:
        for _ in range(repeats):
            out.cz(0, TARGET)
    out.barrier()
    if axis == "y":
        out.rz(-np.pi / 2, 0)
    if axis != "z":
        turn()
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def rows() -> list[tuple[str, int, int, int, str]]:
    """Kind, bit, number of cz with the target, wait and axes of each set of circuits."""
    out = [("row", bit, n, 0, "xyz" if n else "xy") for bit in (0, 1) for n in (0, MANY)]
    out += [(kind, bit, n, 0, "xy") for bit in (0, 1) for kind, n in (("filled", MANY), ("filler", 0))]
    for bit in (0, 1):
        for arm, rests in ARMS.items():
            for rest in rests:
                out.append((arm, bit, MANY, rest, "xyz" if arm in ("plain", "flip") and rest == PAIRED else "xy"))
                out.append((STILL + arm, bit, 0, rest, "xy"))
    return [*out, ("planted", 0, 0, 0, "xy")]


@functools.cache
def design() -> tuple[QuantumCircuit, ...]:
    """The design in sending order: a random order, twice its reverse, the first again, each about its readout."""
    sets = [(kind, bit, n, rest, axis) for kind, bit, n, rest, axes in rows() for axis in axes]
    order = np.random.default_rng(qrng_seeds.resolve(ORDER_SEED)[0]).permutation(len(sets))
    half, out = len(sets) // 2, []
    for copy, turn in zip(PASSES, (order, order[::-1], order[::-1], order), strict=True):
        probes = [probe(*sets[int(n)], copy) for n in turn]
        out += [*probes[:half], base.readout(copy % 2, copy), base.readout(1 - copy % 2, copy), *probes[half:]]
    return tuple(out)


def circuits() -> list[QuantumCircuit]:
    return [c.copy() for c in design()]


def sent_otherwise(record: dict[str, Any]) -> bool:
    """Whether the circuits run in another order than the case; the four passes balance a drift only in this one."""
    return [pub["components"][0]["member"] for pub in record["execution_pubs"]] != [c.name for c in design()]


def compiled_failures(record: dict[str, Any], compiled: Sequence[QuantumCircuit]) -> list[str]:
    found = first.played_otherwise(record, compiled, design())
    spans: dict[tuple[bool, str], set[int]] = {}
    for pub in record["execution_pubs"]:
        name = pub["components"][0]["member"]
        if not name.startswith(READ):
            kind, _, _, rest, *_ = name.split("-")
            spans.setdefault((kind.startswith("fill"), rest), set()).add(pub["target_gate_lower_bound_dt"])
    found += [
        f"circuits of {rest} last {sorted(v)} dt, not equally long" for (_, rest), v in spans.items() if len(v) > 1
    ]
    if sent_otherwise(record):
        found.append("the circuits run in another order than the case")
    return found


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


def uncopied(circuit: QuantumCircuit) -> str:
    """Name of a probe without its pass; a readout circuit keeps its own."""
    return circuit.name if circuit.name.startswith(READ) else circuit.name[: -len(sent_as("", 0))]


def group() -> Group:
    # The passes send equal circuits, so one law serves all copies of a probe.
    known = dict(zip(map(uncopied, design()), design(), strict=True))
    laws = dict(zip(known, parallel.ordered_map(base.law, list(known.values())), strict=True))

    def exact(circuit: QuantumCircuit) -> np.ndarray:
        return laws[uncopied(circuit)]

    def summarize(dist: dict[str, Any]) -> dict[str, float]:
        """The mean of the center along x without a cz, 1 on an ideal device."""
        start = [base.selector_zero(np.asarray(v), 0) for k, v in dist.items() if "row-b" in k and "-n0-t0-x" in k]
        return {"mean_x_without_cz": float(2 * np.mean(start) - 1)}

    return Group(
        FAMILY, tuple(Member(c.name, c, exact(c)) for c in circuits()), summarize, replica_floor=PLACEMENT_FLOOR
    )
