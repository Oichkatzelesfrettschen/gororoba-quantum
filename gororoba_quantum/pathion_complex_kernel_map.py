"""Complex kernel map of two-term A_5 operands e_i + t e_j, t = +-i, on six qubits, beside their real twins.

The circuit is the kernel map of `pathion_kernel_map` (which keeps its bytes: digest-bound records cite it) for the real
operand e_i + e_j with two added gates, S for t = i and S-dagger for t = -i: one on data qubit h, the highest set bit of
m = i XOR j, after the orientation oracle, and one on the selector after its first H. The oracle then carries the phase
t on every upper member and the selector the phase t before the SELECT, which is the complex map of
docs/evidence/a5-complex-kernel-map/ (scripts/a5_complex_kernel_map_statevector.py checks the same construction
against an exact statevector on all 465 pairs). The selector contrast P_plus(s = 0) - P_minus(s = 0) is N / 16
with N the nullity of L_(e_i + t e_j) over C, and t^2 = -1 swaps aligned and misaligned pairs, so N(e_i + i e_j) =
16 - N(e_i + e_j).

Members, each in the minus and plus arms (one parametrized circuit per operand):

- e_1 + i e_3 (N = 16 over C) and its real twin e_1 + e_3 (0), the extreme pair: the full contrast against none;
- e_1 + i e_26 and e_1 - i e_26 (12) and the real twin e_1 + e_26 (4).

Visibility-free readings: the ratio of the contrasts of e_1 + i e_26 and e_1 + e_26 is 3, and the contrasts of a complex
operand and its real twin sum to the visibility, which the two complex signs measure twice.
"""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit

import parallel
import pathion_kernel_map as pkm
from experiments import Group, Member

DATA = pkm.DATA
COMPLEX_OPERANDS: tuple[tuple[int, int, complex], ...] = ((1, 3, 1j), (1, 26, 1j), (1, 26, -1j))
REAL_TWINS: tuple[tuple[int, int, int], ...] = ((1, 3, 1), (1, 26, 1))
NULLITIES: dict[str, int] = {"e1pie3": 16, "e1pie26": 12, "e1mie26": 12, "e1pe3": 0, "e1pe26": 4}


def tag(operand: tuple[int, int, complex]) -> str:
    i, j, t = operand
    return f"e{i}{ {1: 'p', -1: 'm', 1j: 'pi', -1j: 'mi'}[t] }e{j}"


def complex_template(operand: tuple[int, int, complex]) -> QuantumCircuit:
    """The pinned real template of e_i + e_j with the two phase gates of t inserted; ORIENTATION stays free."""
    i, j, t = operand
    if t not in (1j, -1j):
        raise ValueError(f"phase {t} is not +-i")
    template = pkm.kernel_map_template((i, j, 1))
    target = pkm.upper_bit((i, j, 1))
    out = QuantumCircuit(*template.qregs, *template.cregs)
    selector_done = False
    oracle_done = False
    for instruction in template.data:
        out.append(instruction.operation, instruction.qubits, instruction.clbits)
        indices = [template.find_bit(q).index for q in instruction.qubits]
        if instruction.operation.name == "diagonal" and len(indices) == DATA:
            oracle_done = True
            (out.s if t == 1j else out.sdg)(target)
        if instruction.operation.name == "h" and indices == [DATA] and not selector_done:
            selector_done = True
            (out.s if t == 1j else out.sdg)(DATA)
    if not (oracle_done and selector_done):
        raise RuntimeError("the template lacks the five-qubit oracle or the selector H")
    return out


def operand_members(operand: tuple[int, int, complex]) -> list[Member]:
    """Both arms of one operand as one parametrized template, with their ideal laws (a parallel.ordered_map worker)."""
    prefix = f"ckmap_{tag(operand)}"
    template = complex_template(operand) if operand[2] in (1j, -1j) else pkm.kernel_map_template(operand)  # type: ignore[arg-type]
    template.name = prefix
    out: list[Member] = []
    for plus in (False, True):
        phase = np.pi if plus else 0.0
        ideal = pkm.ideal_law(template.assign_parameters({pkm.ORIENTATION: phase}))
        out.append(Member(f"{prefix}_{'plus' if plus else 'minus'}", template, ideal, {pkm.ORIENTATION: phase}))
    return out


def members() -> tuple[Member, ...]:
    operands: list[tuple[int, int, complex]] = [*COMPLEX_OPERANDS, *REAL_TWINS]
    return tuple(member for pair in parallel.ordered_map(operand_members, operands) for member in pair)


def pathion_complex_kernel_map_group() -> Group:
    group_members = members()
    ideal = {member.name: member.ideal for member in group_members}
    prefixes = sorted({member.name.rsplit("_", 1)[0] for member in group_members})

    def summarize(dist: dict[str, np.ndarray]) -> dict[str, float]:
        summary: dict[str, float] = {}
        for prefix in prefixes:
            summary |= pkm._pair_summary(prefix, dist, ideal)
        contrast = {prefix.removeprefix("ckmap_"): summary[f"{prefix}_contrast"] for prefix in prefixes}
        summary["ratio_ie26_over_e26"] = (
            contrast["e1pie26"] / contrast["e1pe26"] if abs(contrast["e1pe26"]) > pkm.ZERO else float("nan")
        )
        summary["visibility_from_ie26"] = contrast["e1pie26"] + contrast["e1pe26"]
        summary["visibility_from_mie26"] = contrast["e1mie26"] + contrast["e1pe26"]
        summary["visibility_from_ie3"] = contrast["e1pie3"] + contrast["e1pe3"]
        return summary

    return Group("pathion_complex_kernel_map", group_members, summarize)
