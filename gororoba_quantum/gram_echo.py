"""Randomize matched selector exposures and mirror the complete submitted list."""

from itertools import permutations
from typing import Any

import numpy as np
from qiskit import QuantumCircuit

import gram_context
import gram_retention as retention
import parallel
import qrng_seeds
from experiments import Group, Member
from gram_context import LAYOUT as LAYOUT
from gram_decoder import require

FAMILY = "pathion_gram_echo"
SHOTS = 16384
X_TICKS = 8
DRAW = "docs/evidence/anu_qrng/draw-2026-12-14T231942Z.json"
ARMS = ("base", "idle", "xx")
PHASE_REPEATS = 24
SIZE = 192 + 4 * PHASE_REPEATS


def target_check(target: Any) -> None:
    require(target.dt == 4e-9 and target["x"][LAYOUT[2],].duration == X_TICKS * target.dt, "selector X timing")


def allocation() -> list[tuple[str, ...]]:
    draw = qrng_seeds.read_record(DRAW)
    values = draw["values"][2:]
    require(draw["type"] == "uint16" and all(type(x) is int and 0 <= x < 65536 for x in values), "assignment entropy")
    orders = list(permutations(ARMS))
    accepted = [orders[x % 6] for x in values if x < 65532][:32]
    require(len(accepted) == 32, "assignment length")
    return accepted


def build(item: tuple[str, str, Member, int]) -> Member:
    view, arm, task, repeat = item
    member = gram_context.build((task, view, False))
    name = f"{view}_{repeat}_{arm}_{task.name}"
    wires = list(range(member.circuit.num_clbits))
    circuit = QuantumCircuit(8, len(wires), name=name)
    if arm == "xx":
        circuit.x(2)
        circuit.barrier(2)
        circuit.x(2)
    elif arm == "idle":
        circuit.delay(2 * X_TICKS, 2, unit="dt")
    if arm != "phase":
        circuit.barrier(*wires)
    circuit.compose(member.circuit, inplace=True)
    return Member(name, circuit, member.ideal)


def group() -> Group:
    tasks = gram_context.tasks()
    science = [m for m in tasks if m.name.endswith("_comp")]
    require(len(science) == 4, "phase cells")
    orders = allocation()
    half = [
        (view, arm, tasks[8 + j])
        for j in range(16)
        for i, view in enumerate(("target", "joint"))
        for arm in orders[2 * j + i]
    ]
    half.extend(("joint", "phase", m) for _ in range(PHASE_REPEATS // 2) for m in science)
    jobs = []
    seen: dict[tuple[str, str, str], int] = {}
    for view, arm, m in half + half[::-1]:
        key = view, arm, m.name
        repeat = seen.get(key, 0)
        jobs.append((view, arm, m, repeat))
        seen[key] = repeat + 1
    members = tuple(parallel.ordered_map(build, jobs, min_items=2))
    require(len(members) == SIZE and len({m.name for m in members}) == SIZE, "schedule")

    def summary(dist: dict[str, np.ndarray]) -> dict[str, float]:
        return {k: float(v.reshape(-1, 16).sum(axis=0) @ retention.WALSH[5]) for k, v in dist.items()}

    return Group(FAMILY, members, summary)
