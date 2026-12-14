"""Cross matched Gram circuits on two pinned Kingston tiles."""

import numpy as np
from qiskit import QuantumCircuit

import gram_retention as retention
import parallel
from experiments import Group, Member
from gram_decoder import require

FAMILY = "pathion_gram_context"
LAYOUT = (51, 50, 58, 52, 65, 64, 77, 66)
ARMS = ("joint", "target", "reference", "read")
SHOTS = 16384


def tasks() -> list[Member]:
    """Four aligned imaginary blocks cross phase and factorization."""
    blocks = {retention.coordinates(b): b for b in retention.tower.basis_blocks()}
    science = [
        retention.member((blocks[z, d, True], arm)) for z in (-1j, 1j) for d in (1, -1) for arm in ("rot", "comp")
    ]
    return science + [retention.control(i) for i in range(16)]


def build(item: tuple[Member, str, bool]) -> Member:
    task, arm, echo = item
    require(arm in ARMS and (not echo or arm in ("joint", "target")), "context")
    name = f"{arm}_{'xx_' if echo else ''}{task.name}"
    joint = arm in ("joint", "read")
    qc = QuantumCircuit(8, 8 if joint else 4, name=name)
    if echo:
        qc.x(2)
        qc.barrier(2)
        qc.x(2)
        qc.barrier(2)
    body = task.circuit.remove_final_measurements(inplace=False)
    if arm != "reference":
        qc.compose(body, qubits=list(range(4)), inplace=True)
    if arm in ("reference", "joint"):
        # Keep spectator compilation local to each two-wire block across packing contexts.
        for inst in body.data:
            wires = [4 + body.find_bit(q).index for q in inst.qubits]
            qc.append(inst.operation, wires)
            if len(wires) == 2:
                qc.barrier(*wires)
    wires = list(range(8) if joint else range(4, 8) if arm == "reference" else range(4))
    qc.barrier(*wires)
    qc.measure(wires, range(len(wires)))
    law = task.ideal
    if joint:
        other = law if arm == "joint" else np.eye(1, 16)[0]
        law = np.kron(other, law)
    return Member(name, qc, law)


def group() -> Group:
    jobs = [(m, arm, False) for m in tasks() for arm in ARMS]
    jobs.extend((retention.control(i), arm, True) for i in range(16) for arm in ("target", "joint"))
    members = tuple(parallel.ordered_map(build, jobs, min_items=2))

    def summary(dist: dict[str, np.ndarray]) -> dict[str, float]:
        return {k: float(v.reshape(-1, 16).sum(axis=0) @ retention.WALSH[5]) for k, v in dist.items()}

    return Group(FAMILY, members, summary)
