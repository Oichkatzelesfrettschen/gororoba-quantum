"""Cross signed selector exposure with late spectator preparation on Kingston."""

from math import pi
from typing import Any

import numpy as np
from qiskit import QuantumCircuit

import parallel
import qrng_seeds
from experiments import Group, Member
from gram_decoder import require

FAMILIES = ("selector_response_a", "selector_response_b")
LAYOUT = (58, 51, 77)
SHOTS = 8192
DRAW = "docs/evidence/anu_qrng/draw-2026-12-16T054452Z.json"
DIGEST = "d09c23e02d91eaaa190e9f4ee2804f3cadb94f431e6c351b4637c6af139c7d77"
LENGTHS = (1, 4, 16)
DRIVES = ("same", "reverse")
Cell = tuple[str, int, int, str]
CELLS = tuple(
    (arm, k, word, "z")
    for arm, lengths in (("idle", (0, *LENGTHS, 500)), ("same", LENGTHS), ("reverse", LENGTHS))
    for k in lengths
    for word in range(8)
) + tuple(
    (arm, k, word, "y")
    for arm, lengths in (("idle", (0,)), ("same", (4, 16)), ("reverse", (4, 16)))
    for k in lengths
    for word in range(2)
)
SIZE = len(CELLS)


def target_check(target: Any) -> None:
    require(
        target.dt == 4e-9
        and all(
            target[g][q,].duration == ticks * target.dt for q in LAYOUT for g, ticks in (("x", 8), ("sx", 8), ("rz", 0))
        ),
        "native timing",
    )


def orders() -> list[list[Cell]]:
    draw = qrng_seeds.read_record(DRAW)
    require(draw["type"] == "uint16", "assignment type")
    values = iter(draw["values"][4:])
    result = []
    for _ in FAMILIES:
        cells = list(CELLS)
        for n in range(len(cells), 1, -1):
            while True:
                x = next(values, None)
                require(type(x) is int and 0 <= x < 65536, "assignment entropy")
                if x < 65536 - 65536 % n:
                    break
            j = x % n
            cells[n - 1], cells[j] = cells[j], cells[n - 1]
        result.append(cells)
    return result


def name(cell: Cell) -> str:
    return "_".join(map(str, cell))


def build(cell: Cell) -> Member:
    arm, k, word, basis = cell
    circuit = QuantumCircuit(3, 3, name=name(cell))

    def prepare(q: int) -> None:
        if word & (1 << q):
            circuit.x(q)
        else:
            circuit.delay(8, q, unit="dt")

    prepare(0)
    circuit.barrier()
    if arm == "idle":
        if k:
            circuit.delay(16 * k, 0, unit="dt")
    else:
        for j in range(2 * k):
            if j:
                circuit.barrier(0)
            reverse = arm == "reverse" and j % 2
            if reverse:
                circuit.rz(pi, 0)
                circuit.barrier(0)
            circuit.x(0)
            if reverse:
                circuit.barrier(0)
                circuit.rz(-pi, 0)
    if k:
        circuit.barrier()
    prepare(1)
    prepare(2)
    if basis == "y":
        circuit.sx(0)
    else:
        circuit.delay(8, 0, unit="dt")
    circuit.barrier()
    circuit.measure(range(3), range(3))
    law = np.eye(8)[word]
    if basis == "y":
        law = (law + np.eye(8)[word ^ 1]) / 2
    return Member(name(cell), circuit, law)


def group(family: str) -> Group:
    members = parallel.ordered_map(build, orders()[FAMILIES.index(family)], min_items=2)

    def summary(dist: dict[str, np.ndarray]) -> dict[str, float]:
        return {key: float(law[1::2].sum()) for key, law in dist.items()}

    return Group(family, tuple(members), summary)
