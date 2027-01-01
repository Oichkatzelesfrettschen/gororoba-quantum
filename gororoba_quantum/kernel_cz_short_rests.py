"""Circuits on ibm_kingston that follow the turn of qubit 151 over the first 34 dt behind a cz with 138.

The job of 2027-01-01 (kernel_cz_settling) found that a rest of 8 dt between seven cz turns 151 back by 0.71 and 0.53
rad, with 138 in 0 and in 1, while 310 dt turn it forward. The turn may come from the gate that follows a short rest,
or from a phase that the qubit gathers in the rest itself. The center, wire 0, starts along x and is read along x and
y, and along z in some circuits; its target neighbor, wire 3, stands in 0 or 1. The kinds are:

  start     nothing, for the zero of all angles;
  plain     7 cz, the first six followed by a rest of 0 to 310 dt;
  pairs     7 cz, a rest behind the first, third and fifth and 310 dt behind the second, fourth and sixth: half of what
            plain shows, if a gate knows only the rest just before it;
  other     6 times a cz, a rest, a cz with wire 1 and 310 dt, then a last cz: the gate behind the rest is one of
            another coupler, so a phase of the qubit itself stays and a change of the cz with wire 3 goes;
  early     as in kernel_cz_settling: two pulses at once behind each cz and 310 dt, read along z for the lift seen
there; still..   each of these without the cz with wire 3, taken off;
  planted   rz(PLANTED) on the center without a cz;
  legs      the other four couplers of the star, in no verdict: the planner places a star only by couplers that play.

Behind the last cz every circuit waits 310 dt. Every circuit is sent four times: in one order, twice in the reversed
order, and in the first order again, each pass with its own readout in its middle.

The centers are those of kernel_cz_rest: all four play every circuit, and 151 is the subject.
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
from kernel_cz_settling import (  # noqa: E402, F401
    CZ_DT,
    CZ_LENGTHS,
    EDGES,
    EXCLUDED,
    FEWEST,
    FILL,
    LONG,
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
    waited,
)

FAMILY = "kernel_cz_short_rests"
CEILING_SECONDS = 40
SIDE = 1  # the wire of the other coupler
SWEEP = (0, *range(2, 13), 14, 17, 24, 34, LONG)
STILLS = (0, 8, 17, 34, LONG)  # the turn of waits alone is a line between these
RESTS = {"plain": SWEEP, "pairs": (0, 4, 8, 17), "other": (0, 4, 8, 17, LONG), "early": (LONG,)}
TALL = {
    "plain": (0, 8, 17, LONG),
    STILL + "plain": (0, LONG),
    "other": (8,),
    "early": (LONG,),
    STILL + "early": (LONG,),
}
KINDS = UNTIMED = ("start", *RESTS, *(STILL + kind for kind in RESTS), "planted", "legs")
ORDER_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#984"


def waits(kind: str, rest: int) -> list[int]:
    """The wait behind each cz with the target."""
    return [rest if kind != "pairs" or n % 2 == 0 else LONG for n in range(MANY - 1)] + [LONG]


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
    if bare in RESTS:
        for n, wait in enumerate(waits(bare, rest)):
            if repeats:
                out.cz(0, TARGET)
            waited(out, bare, wait)
            if bare == "other" and n < MANY - 1:
                out.cz(0, SIDE)
                waited(out, bare, LONG)
    out.barrier()
    if axis == "y":
        out.rz(-np.pi / 2, 0)
    if axis != "z":
        turn()
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def rows() -> list[tuple[str, int, int, int, str]]:
    """Kind, bit, number of cz with the target, rest and axes of each set of circuits."""
    out = [("start", bit, 0, 0, "xy") for bit in (0, 1)]
    for bit in (0, 1):
        for kind, rests in RESTS.items():
            bare = STILLS if kind == "plain" else rests
            for name, n, each in ((kind, MANY, rests), (STILL + kind, 0, bare)):
                out += [(name, bit, n, rest, "xyz" if rest in TALL.get(name, ()) else "xy") for rest in each]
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
    spans: dict[tuple[str, str], set[int]] = {}
    for pub in record["execution_pubs"]:
        name = pub["components"][0]["member"]
        if not name.startswith((READ, "start", "planted", "legs")):
            kind, _, _, rest, *_ = name.split("-")
            spans.setdefault((kind.removeprefix(STILL), rest), set()).add(pub["target_gate_lower_bound_dt"])
    found += [f"circuits of {key} last {sorted(v)} dt, not equally long" for key, v in spans.items() if len(v) > 1]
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
