"""Kernel circuits on ibm_kingston that split the error of the sign contrast by label, Pauli frame and time.

The selector of the complex e1pie26 circuit has a noiseless sign for each of 32 labels. The circuits are those of
kernel_echo_frames without the real twin and with an echo in every long wait: every form plays the same sx, x and cz at
the same times. Twelve forms, the identity frame and eleven random Pauli frames, each run in three copies. What repeats
with a form and differs between forms is set by the frame; what differs between copies is noise in time; what all forms
share is left by the frames.

Each block holds every form once in its own random order, so no form keeps a place in the job, and ends with two
circuits that read all wires in 0 and in 1.
"""

from __future__ import annotations

import functools
import sys
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import QuantumCircuit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import kernel_echo_frames as base  # noqa: E402
import parallel  # noqa: E402
from experiments import Group, Member  # noqa: E402
from kernel_echo_frames import (  # noqa: E402, F401
    CEILING_SECONDS,
    CZ_DT,
    EDGES,
    PLACEMENT_FLOOR,
    READ,
    REP_DELAY_SECONDS,
    REPLICAS,
    RESERVE_SECONDS,
    SHOTS,
    SIGNS,
    SX_DT,
)

FAMILY = "kernel_label_shifts"
ECHOES = ("on",)
FORMS, COPIES = 12, 3  # form 0 is the identity frame
FRAME_SEED = 7339  # index 900 of docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json
OPERAND, KIND = "e1pie26", "cplx"
# The centers of the five placements of 2026-12-26 beside the exclusions of that job, so that every placement stands on
# another center. Without all thirty qubits of that job only three weak placements fit.
FIRST_CENTERS = frozenset({71, 93, 105, 129, 143})
EXCLUDED = base.EXCLUDED | FIRST_CENTERS


def name_of(sign: str, echo: str, form: int, copy: int) -> str:
    return f"{OPERAND}-{sign}-{echo}-f{form}-c{copy}"


def built(item: tuple[str, int]) -> list[QuantumCircuit]:
    """All circuits of one sign."""
    sign, seed = item
    source, draws = base.source_of(KIND, sign), np.random.default_rng(seed)
    out = []
    for form in range(FORMS):
        steps = base.steps_of(source.circuit, draws if form else None)
        out += [
            base.scheduled(steps, echo == "on", name_of(sign, echo, form, copy))
            for copy in range(COPIES)
            for echo in ECHOES
        ]
    return out


@functools.cache
def design() -> tuple[QuantumCircuit, ...]:
    """The design in sending order."""
    base.map_templates()
    draws = np.random.default_rng(FRAME_SEED)
    seeds = [int(v) for v in draws.integers(2**31, size=len(SIGNS))]
    rows = [c for part in parallel.ordered_map(built, list(zip(SIGNS, seeds, strict=True)), min_items=1) for c in part]
    out = []
    for copy in range(COPIES):
        mine = [c for c in rows if c.name.endswith(f"-c{copy}")]
        out += [mine[n] for n in draws.permutation(len(mine))]
        out += [base.readout(bit, copy) for bit in (0, 1)]
    return tuple(out)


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
    laws = {s: base.law(base.source_of(KIND, s).circuit) for s in SIGNS}

    def exact(circuit: QuantumCircuit) -> np.ndarray:
        return base.law(circuit) if circuit.name.startswith(READ) else laws[circuit.name.split("-")[1]]

    def summarize(dist: dict[str, Any]) -> dict[str, float]:
        """The difference of the selector between the two signs, by echo setting."""
        out = {}
        for echo in ECHOES:
            zero = {
                s: np.mean([base.selector_zero(v, wires[s]) for k, v in dist.items() if f"-{s}-{echo}-" in k])
                for s in SIGNS
            }
            out[f"{OPERAND}_{echo}_contrast"] = float(zero["plus"] - zero["minus"])
        return out

    members = tuple(Member(c.name, c, exact(c)) for c in circuits())
    return Group(FAMILY, members, summarize, replica_floor=PLACEMENT_FLOOR)
