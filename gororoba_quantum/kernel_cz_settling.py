"""Circuits on ibm_kingston that follow the phase of a qubit behind a cz, and the return of the gate, from 2 dt on.

The job of 2026-12-31 (kernel_cz_rest) left two questions. At 151 (neighbor 138) a pulse that starts as a cz ends moves
the phase; at 109 (neighbor 118) a rest of 70 dt behind a cz brings nearly all of the change that one of 310 dt brings.

Let psi(t) be the phase of the qubit against its own drive at a time t behind a cz. Short pulses x and its inverse at
t1 and t2 add 2 (psi(t1) - psi(t2)) to the turn, whether the qubit's frequency is off or the axis of the pulse: both
enter by psi alone. So the circuits follow psi and do not try to tell the two apart. The center, wire 0, starts along
x and is read along x and y, and in some circuits along z; its target neighbor, wire 3, stands in 0 or 1. The kinds are:

  start      nothing, for the zero of all angles;
  plain      7 cz, the first six followed by a wait of 0 to 310 dt;
  flip<d>    7 cz, each followed by 310 dt with x starting d dt behind the cz and its inverse at the end;
  early      the same with both pulses at once, right behind the cz: if pulses only read psi, it adds what flip0 adds
             less what flip8 adds;
  still..    each of these without the cz: the turn by waits and pulses at rest, taken off;
  planted    rz(PLANTED) on the center without a cz;
  legs       the other four couplers of the star seven times, in no verdict: the planner places a star only by
             couplers that some circuit plays.

Behind the last cz every circuit waits 310 dt, so that the pulse that reads the qubit never follows a cz closely.

Every circuit is sent four times: in one order, twice in the reversed order, and in the first order again, each pass
with its own readout in its middle. Circuits that are taken off each other last equally long.

The centers are those of kernel_cz_rest: all four play every circuit.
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
import kernel_cz_phase as first  # noqa: E402
import kernel_echo_frames as base  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402
from experiments import Group, Member  # noqa: E402
from kernel_cz_rest import (  # noqa: E402, F401
    CZ_DT,
    CZ_LENGTHS,
    EDGES,
    EXCLUDED,
    FEWEST,
    FILL,
    LONGEST,
    MANY,
    PASSES,
    PLACEMENT_FLOOR,
    PLANTED,
    READ,
    REP_DELAY_SECONDS,
    REPLICAS,
    RESERVE_SECONDS,
    SHOTS,
    SITES,
    STILL,
    SX_DT,
    TARGET,
    WIRES,
    name_of,
    placed,
    sent_as,
    uncopied,
)

FAMILY = "kernel_cz_settling"
CEILING_SECONDS = 30
LONG = 310  # dt, the wait behind the last cz and around the pulses
RESTS = (0, 8, 17, 34, 70, LONG)
STARTS = (0, 2, 4, 8, 16, 40, 120)
FLIPS = {f"flip{start}": start for start in STARTS}
PULSED = (*FLIPS, "early")
KINDS = UNTIMED = ("start", "plain", *PULSED, *(STILL + kind for kind in ("plain", *PULSED)), "planted", "legs")
ORDER_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#979"


def starts_of(kind: str) -> tuple[int, int] | None:
    """When the two pulses of a kind start, in dt behind the cz."""
    if kind == "early":
        return 0, SX_DT
    return (FLIPS[kind], LONG - SX_DT) if kind in FLIPS else None


def waited(out: QuantumCircuit, kind: str, rest: int) -> None:
    """A wait of rest dt on every wire, with the pulses of the kind on the center inside it."""
    out.barrier()
    if rest:
        out.delay(rest, range(1, WIRES), unit="dt")
        now = 0
        for start, sign in zip(starts_of(kind) or (), (1, -1), strict=False):
            if start > now:
                out.delay(start - now, 0, unit="dt")
            if sign < 0:
                out.rz(np.pi, 0)
            out.x(0)
            if sign < 0:
                out.rz(-np.pi, 0)
            now = start + SX_DT
        if rest > now:
            out.delay(rest - now, 0, unit="dt")
    out.barrier()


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
    if kind == "legs":
        for pairs in FILL * MANY:
            for pair in pairs:
                out.cz(*pair)
            out.barrier()
        out.delay(LONG, range(WIRES), unit="dt")
    bare = kind.removeprefix(STILL)
    if bare in ("plain", *PULSED):
        for n in range(MANY):
            if repeats:
                out.cz(0, TARGET)
            waited(out, bare, rest if n < MANY - 1 else LONG)
    out.barrier()
    if axis == "y":
        out.rz(-np.pi / 2, 0)
    if axis != "z":
        turn()
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def rows() -> list[tuple[str, int, int, int, str]]:
    """Kind, bit, number of cz, wait and axes of each set of circuits."""
    out = [("start", bit, 0, 0, "xy") for bit in (0, 1)]
    for bit in (0, 1):
        for kind, rest in [("plain", rest) for rest in RESTS] + [(kind, LONG) for kind in PULSED]:
            tall = rest in (0, LONG) if kind == "plain" else kind in ("flip0", "flip8", "early")
            out.append((kind, bit, MANY, rest, "xyz" if tall else "xy"))
            out.append((STILL + kind, bit, 0, rest, "xy"))
    return [*out, ("planted", 0, 0, 0, "xy"), ("legs", 0, 0, 0, "xy")]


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
    spans: dict[str, set[int]] = {}
    for pub in record["execution_pubs"]:
        name = pub["components"][0]["member"]
        if not name.startswith((READ, "start", "planted", "legs")):
            spans.setdefault(name.split("-")[3], set()).add(pub["target_gate_lower_bound_dt"])
    found += [f"circuits of {rest} last {sorted(v)} dt, not equally long" for rest, v in spans.items() if len(v) > 1]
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


def group() -> Group:
    # The passes send equal circuits, so one law serves all copies of a probe.
    known = dict(zip(map(uncopied, design()), design(), strict=True))
    laws = dict(zip(known, parallel.ordered_map(base.law, list(known.values())), strict=True))

    def exact(circuit: QuantumCircuit) -> np.ndarray:
        return laws[uncopied(circuit)]

    def summarize(dist: dict[str, Any]) -> dict[str, float]:
        """The mean of the center along x without a cz, 1 on an ideal device."""
        start = [base.selector_zero(np.asarray(v), 0) for k, v in dist.items() if "start-b" in k and "-t0-x" in k]
        return {"mean_x_without_cz": float(2 * np.mean(start) - 1)}

    return Group(
        FAMILY, tuple(Member(c.name, c, exact(c)) for c in circuits()), summarize, replica_floor=PLACEMENT_FLOOR
    )
