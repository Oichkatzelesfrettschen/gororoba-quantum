"""Second Gram moments of the two-dimensional coset blocks of a two-term A_5 operand, on four qubits.

For the operand a = e_i + t e_j (t = +-1) put m = i XOR j. Left multiplication L_a sends the pair {x, x XOR m} onto the
pair {x XOR i, x XOR j}: e_x goes to s(i, x) e_(x XOR i) + t s(j, x) e_(x XOR j), with s the cd_core sign. In the
coordinates (x, x XOR m) for the input and (x XOR i, x XOR j) for the output the block is the 2 x 2 signed matrix

    M = [[s(i, x), t s(j, x XOR m)], [t s(j, x), s(i, x XOR m)]] = D_i + t X D_j,

with D_i = diag(s(i, x), s(i, x XOR m)) and D_j = diag(s(j, x), s(j, x XOR m)). The 16 blocks of the 32 basis states
tile L_a, and the kernel of L_a has one dimension for each block with det M = 0 (an aligned block), so the nullity N of
L_a is the number of aligned blocks. G = M^T M has eigenvalues 0 and 4 on an aligned block and 2, 2 on a misaligned one.

B = M / 2 is the selector block of the linear combination of the unitaries U_0 = D_i and U_1 = t X D_j: H on a selector,
W = |0><0| (x) U_0 + |1><1| (x) U_1 on (data, selector), H on the selector. The circuit prepares the data qubit 0 and a
reference qubit 1 in (|00> + |11>) / sqrt 2, applies B with selector 2 and B^T (the encoding of W^dagger) with
selector 3, and measures all four qubits. The probability that both selectors read 0 is

    p_2 = ||(B^T B (x) I) Phi||^2 = tr((B^T B)^2) / 2,

1/2 on an aligned block and 1/4 on a misaligned one, with no division by a postselection rate. The one-selector circuit
(selector 3 left idle) gives p_1 = tr(B^T B) / 2 = 1/2 on every block, the blind control: the first moment carries no
nullity. Full depolarization of the two selectors also gives P(00) = 1/4, the misaligned value, so the aligned blocks
carry the signal and the misaligned blocks the null. The block count N_count of blocks above 3/8 is an integer
estimate of N with no visibility division; it holds while the noise keeps both classes on their side of 3/8:
independent selector relaxation r lifts the null to (1 + r)^2 / 4 (crossing at r = sqrt(3/2) - 1), and selector
depolarization p lowers an aligned block to 1/2 - p/4 (crossing at p = 1/2). N_hat = sum of 4 (p_2 - 1/4) is the
linear estimate, which a visibility V scales to V N.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

import cd_core
import parallel
from experiments import Group, Member

DIM = 32
DATA, REFERENCE, SELECTOR_B, SELECTOR_BT = 0, 1, 2, 3
WIDTH = 4
THRESHOLD = 3.0 / 8.0
OPERANDS: tuple[tuple[int, int, int], ...] = ((1, 10, 1), (1, 18, 1), (1, 26, 1), (1, 17, 1))
"""e_1 + e_10 (N = 8), e_1 + e_18 (N = 12), e_1 + e_26 (N = 4) and the invertible e_1 + e_17 (N = 0), the nullities of
the retained Fez kernel map (results/live/PATHION_KERNEL_MAP_FINDINGS.md)."""
FIRST_MOMENT_OPERAND = (1, 10, 1)
"""The operand whose 16 blocks also run the one-selector first-moment control."""


@dataclass(frozen=True)
class Block:
    """The pair {x, x XOR m} of the operand e_i + t e_j, with x the smaller member."""

    operand: tuple[int, int, int]
    x: int

    def __post_init__(self) -> None:
        i, j, t = self.operand
        if not (0 < i < DIM and 0 < j < DIM and i != j and t in (1, -1)):
            raise ValueError(f"operand {self.operand} is not e_i + t e_j with distinct imaginary units and t = +-1")
        if not 0 <= self.x < self.x ^ (i ^ j) < DIM:
            raise ValueError(f"{self.x} is not the smaller member of its pair for m = {i ^ j}")

    @property
    def name(self) -> str:
        i, j, t = self.operand
        return f"gm_e{i}{'p' if t > 0 else 'm'}e{j}_x{self.x}"


def blocks(operand: tuple[int, int, int]) -> list[Block]:
    m = operand[0] ^ operand[1]
    return [Block(operand, x) for x in range(DIM) if x < x ^ m]


def block_matrix(block: Block) -> np.ndarray:
    """M of the module docstring, from cd_core.cd_sign."""
    i, j, t = block.operand
    x, y = block.x, block.x ^ (i ^ j)
    s = cd_core.cd_sign
    return np.array([[s(DIM, i, x), t * s(DIM, j, y)], [t * s(DIM, j, x), s(DIM, i, y)]], dtype=float)


def left_block(block: Block) -> np.ndarray:
    """The same block read from cd_core.left_mult_matrix_exact, the check that M is the restriction of L_a."""
    i, j, t = block.operand
    a = [0] * DIM
    a[i], a[j] = 1, t
    full = cd_core.left_mult_matrix_exact(DIM, a)
    x, y = block.x, block.x ^ (i ^ j)
    rows, columns = (x ^ i, x ^ j), (x, y)
    return np.array([[float(full[r][c]) for c in columns] for r in rows])


def aligned(block: Block) -> bool:
    return bool(abs(np.linalg.det(block_matrix(block))) < 1e-9)


def unitaries(block: Block) -> tuple[np.ndarray, np.ndarray]:
    i, j, t = block.operand
    x, y = block.x, block.x ^ (i ^ j)
    s = cd_core.cd_sign
    u0 = np.diag([float(s(DIM, i, x)), float(s(DIM, i, y))])
    u1 = t * np.array([[0.0, 1.0], [1.0, 0.0]]) @ np.diag([float(s(DIM, j, x)), float(s(DIM, j, y))])
    return u0, u1


def select_unitary(block: Block) -> np.ndarray:
    """W on (data, selector) with Qiskit's little-endian index data + 2 selector: diag(U_0, U_1)."""
    u0, u1 = unitaries(block)
    w = np.zeros((4, 4))
    w[:2, :2], w[2:, 2:] = u0, u1
    return w


def moment_circuit(block: Block, moment: int) -> QuantumCircuit:
    """The four-qubit circuit of the module docstring; moment 1 leaves selector 3 idle."""
    if moment not in (1, 2):
        raise ValueError(f"moment {moment} is not 1 or 2")
    w = select_unitary(block)
    qc = QuantumCircuit(WIDTH, WIDTH, name=f"{block.name}_p{moment}")
    qc.h(DATA)
    qc.cx(DATA, REFERENCE)
    qc.h(SELECTOR_B)
    qc.append(UnitaryGate(w, label="W"), [DATA, SELECTOR_B])
    qc.h(SELECTOR_B)
    if moment == 2:
        qc.h(SELECTOR_BT)
        qc.append(UnitaryGate(w.T, label="Wt"), [DATA, SELECTOR_BT])
        qc.h(SELECTOR_BT)
    qc.measure(range(WIDTH), range(WIDTH))
    return qc


def law(circuit: QuantumCircuit) -> np.ndarray:
    """Outcome law indexed by the four clbits, clbit k the bit k of the index."""
    return np.asarray(Statevector(circuit.remove_final_measurements(inplace=False)).probabilities())


def selectors_zero(dist: np.ndarray) -> float:
    """P(selector 2 = 0 and selector 3 = 0)."""
    index = np.arange(dist.size)
    return float(dist[((index >> SELECTOR_B) & 1 == 0) & ((index >> SELECTOR_BT) & 1 == 0)].sum())


def ideal_moment(block: Block, moment: int) -> float:
    """tr((B^T B)^moment) / 2 from the matrix alone."""
    b = block_matrix(block) / 2.0
    g = b.T @ b
    return float(np.trace(np.linalg.matrix_power(g, moment)) / 2.0)


def member_item(task: tuple[Block, int]) -> Member:
    """One member: the circuit of a block at one moment and its ideal law (a parallel.ordered_map worker)."""
    block, moment = task
    circuit = moment_circuit(block, moment)
    return Member(circuit.name, circuit, law(circuit))


def members() -> tuple[Member, ...]:
    tasks = [(block, 2) for operand in OPERANDS for block in blocks(operand)]
    tasks += [(block, 1) for block in blocks(FIRST_MOMENT_OPERAND)]
    return tuple(parallel.ordered_map(member_item, tasks))


def operand_tag(operand: tuple[int, int, int]) -> str:
    i, j, t = operand
    return f"gm_e{i}{'p' if t > 0 else 'm'}e{j}"


def pathion_gram_moment_group() -> Group:
    group_members = members()
    by_block = {block.name: block for operand in OPERANDS for block in blocks(operand)}

    def summarize(dist: dict[str, np.ndarray]) -> dict[str, float]:
        summary: dict[str, float] = {}
        for operand in OPERANDS:
            values: list[float] = []
            nulls: list[float] = []
            signals: list[float] = []
            for block in blocks(operand):
                p2 = selectors_zero(dist[f"{block.name}_p2"])
                values.append(p2)
                (signals if aligned(by_block[block.name]) else nulls).append(p2)
                summary[f"{block.name}_p2"] = p2
            tag = operand_tag(operand)
            summary[f"{tag}_nullity_ideal"] = float(sum(aligned(block) for block in blocks(operand)))
            summary[f"{tag}_nullity_count"] = float(sum(value > THRESHOLD for value in values))
            summary[f"{tag}_nullity_hat"] = float(sum(4.0 * (value - 0.25) for value in values))
            if nulls:
                summary[f"{tag}_misaligned_mean"] = float(np.mean(nulls))
            if signals:
                summary[f"{tag}_aligned_mean"] = float(np.mean(signals))
        first = []
        for block in blocks(FIRST_MOMENT_OPERAND):
            p1 = selectors_zero(dist[f"{block.name}_p1"])
            summary[f"{block.name}_p1"] = p1
            first.append(p1)
        summary["first_moment_mean"] = float(np.mean(first))
        summary["first_moment_spread"] = float(np.max(first) - np.min(first))
        return summary

    return Group("pathion_gram_moment", group_members, summarize)
