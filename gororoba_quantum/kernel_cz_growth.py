"""Circuits on ibm_kingston that read how the turn of a qubit grows with the number of cz in a row.

The job of 2026-12-29 (kernel_cz_phase) found that 4 cz of qubits 151 and 138 turn qubit 151 by 0.76 and 0.57 rad and 16
by 1.27 and 1.14: the first gates turn more. Here the center, wire 0, starts along x, its target neighbor, wire 3,
stands in 0 or 1, and the kinds of circuit are:

  row      0, 1, 2, 3, 4, 5, 7, 10 or 16 cz in a row, the center read along x, y and z;
  gap      7 cz, each followed by a wait of 70 or 310 dt: whether the first gates' effect returns after a rest;
  after    1 cz and then a wait of 33, 100, 310, 800 or 2170 dt: whether the turn goes on after the gate, or swings
           back; 7 cz and then 310 dt: whether the reading pulse adds a turn where it follows the last gate at once;
  lead     a wait of 310 or 2170 dt and then 7 cz: whether the effect belongs to the pulse before the first gate;
  wait     a wait of 320 or 2310 dt without a cz: the turn by the frequencies at rest;
  partner  the target neighbor starts along x and the center stands in 0 or 1: the phase of the other qubit,
           with a wait of 320 dt for its turn at rest;
  busy     4 or 16 cz, each at the same time as a cz of both other neighbors with their outer qubits;
  outer    16 cz of the other neighbors with their outer qubits alone;
  one, two 16 cz of the center with wire 1 or wire 2 in 0: its other two couplers on the same day;
  planted  the wait of 320 dt and rz(PLANTED) on the center, no cz: a known angle that no fault of the gate can touch.

The centers are 151 with 138, the subject; 53 with 52, whose cz turned 53 by 0.085 rad in nearly equal steps; 67 with
66, whose cz turned 67 by -0.036 rad on 2026-12-27; and 109 with 118, which showed no turn. The stars play at the same
time, so another one takes no more of the machine.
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
import qrng_seeds  # noqa: E402
from experiments import Group, Member  # noqa: E402
from kernel_echo_frames import (  # noqa: E402, F401
    CZ_DT,
    EDGES,
    PLACEMENT_FLOOR,
    READ,
    REP_DELAY_SECONDS,
    RESERVE_SECONDS,
    SHOTS,
    SX_DT,
)

FAMILY = "kernel_cz_growth"
CEILING_SECONDS = 25
WIRES, TARGET = base.WIRES, 3
OUTER = ((1, 4), (2, 5))
LEGS = {"one": 1, "two": 2}
# Center, target neighbor, and the two other neighbors each with its outer qubit; the subject first.
SITES = {
    151: (138, frozenset({(150, 149), (152, 153)})),
    53: (52, frozenset({(39, 33), (54, 55)})),
    109: (118, frozenset({(108, 107), (110, 111)})),
    67: (66, frozenset({(57, 47), (68, 69)})),
}
CZ_LENGTHS = first.CZ_LENGTHS
ROW = (0, 1, 2, 3, 4, 5, 7, 10, 16)
# In dt. The waits after one gate share no period of 10 dt or more.
GAPS, GAPPED, LEADS = (70, 310), 7, (310, 2170)
WAITS = (320, 2310)  # the second lasts as long as the longest circuit
TRAIL = 310  # behind the last of GAPPED cz
TAILS = (33, 100, 310, 800, 2170)  # with 33, an exchange of 10 or 20 dt shows as well
PLANTED = 1.0  # rad
KINDS = UNTIMED = ("row", "gap", "after", "lead", "wait", "partner", "busy", "outer", *LEGS, "planted")
REPLICAS = FEWEST = len(SITES)
ORDER_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#968"
EXCLUDED = frozenset(range(156)) - {
    q for center, (near, legs) in SITES.items() for q in (center, near, *(q for leg in legs for q in leg))
}


def name_of(kind: str, bit: int, repeats: int, rest: int, axis: str) -> str:
    """rest is the wait in dt: after each cz of a gap circuit, and in all of any other."""
    return f"{kind}-b{bit}-n{repeats}-t{rest}-{axis}"


def probe(kind: str, bit: int, repeats: int, rest: int, axis: str) -> QuantumCircuit:
    out = QuantumCircuit(WIRES, WIRES, name=name_of(kind, bit, repeats, rest, axis))
    # Without the contract the compiler removes pairs of cz.
    out.metadata = {"compilation_contract": base.STRUCTURE_PRESERVING_CONTRACT}
    turned, other = (TARGET, 0) if kind == "partner" else (0, TARGET)

    def turn() -> None:
        out.rz(np.pi / 2, turned)
        out.sx(turned)
        out.rz(np.pi / 2, turned)

    if bit:
        out.x(other)
    turn()
    out.barrier()
    if kind in ("wait", "planted") or (kind == "partner" and rest):
        out.delay(rest, range(WIRES), unit="dt")
    if kind == "planted":
        out.rz(PLANTED, turned)
    if kind == "lead":
        out.delay(rest, range(WIRES), unit="dt")
        out.barrier()
    for _ in range(repeats):
        if kind != "outer":
            out.cz(0, LEGS.get(kind, TARGET))
        if kind in ("busy", "outer"):
            for pair in OUTER:
                out.cz(*pair)
            out.barrier()
        if kind == "gap":
            out.barrier()
            out.delay(rest, range(WIRES), unit="dt")
            out.barrier()
    if kind == "after":
        out.barrier()
        out.delay(rest, range(WIRES), unit="dt")
    out.barrier()
    if axis == "y":
        out.rz(-np.pi / 2, turned)
    if axis != "z":
        turn()
    out.barrier()
    out.measure(range(WIRES), range(WIRES))
    return out


def rows() -> list[tuple[str, int, int, int, str]]:
    """Kind, bit, number of cz, wait and axes of each set of circuits."""
    out = []
    for bit in (0, 1):
        out += [("row", bit, n, 0, "xyz") for n in ROW]
        out += [("gap", bit, GAPPED, rest, "xy") for rest in GAPS]
        out += [("after", bit, 1, rest, "xy") for rest in TAILS]
        out += [("after", bit, GAPPED, TRAIL, "xy")]
        out += [("lead", bit, GAPPED, rest, "xy") for rest in LEADS]
        out += [("wait", bit, 0, rest, "xy") for rest in WAITS]
        out += [("partner", bit, n, rest, "xy") for n, rest in ((0, 0), (0, WAITS[0]), (4, 0), (16, 0))]
        out += [("busy", bit, n, 0, "xy") for n in (4, 16)]
        out += [("outer", bit, 16, 0, "xy")]
    out += [(kind, 0, 16, 0, "xy") for kind in LEGS]
    return [*out, ("planted", 0, 0, WAITS[0], "xy")]


@functools.cache
def design() -> tuple[QuantumCircuit, ...]:
    """The design in sending order: all probes in one random order between the two readout circuits."""
    probes = [probe(kind, bit, n, rest, axis) for kind, bit, n, rest, axes in rows() for axis in axes]
    order = np.random.default_rng(qrng_seeds.resolve(ORDER_SEED)[0]).permutation(len(probes))
    return (base.readout(0, 0), *(probes[n] for n in order), base.readout(1, 0))


def circuits() -> list[QuantumCircuit]:
    return [c.copy() for c in design()]


def placed(layouts: Sequence[Sequence[int]]) -> list[int] | None:
    """Where each site stands in layouts, or None if these are not the sites of the case. The two other neighbors may
    change places, each with its outer qubit."""
    found = {x[0]: (n, (x[TARGET], frozenset((x[a], x[b]) for a, b in OUTER))) for n, x in enumerate(layouts)}
    if len(layouts) != len(SITES) or {c: site for c, (_, site) in found.items()} != SITES:
        return None
    return [found[center][0] for center in SITES]


def compiled_failures(record: dict[str, Any], compiled: Sequence[QuantumCircuit]) -> list[str]:
    return first.played_otherwise(record, compiled, design())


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
    known = {c.name: base.law(c) for c in design()}

    def exact(circuit: QuantumCircuit) -> np.ndarray:
        return known[circuit.name]

    def summarize(dist: dict[str, Any]) -> dict[str, float]:
        """The mean of the center along x without a cz, 1 on an ideal device."""
        still = [base.selector_zero(np.asarray(v), 0) for k, v in dist.items() if "row-b" in k and "-n0-t0-x" in k]
        return {"mean_x_without_cz": float(2 * np.mean(still) - 1)}

    return Group(
        FAMILY, tuple(Member(c.name, c, exact(c)) for c in circuits()), summarize, replica_floor=PLACEMENT_FLOOR
    )
