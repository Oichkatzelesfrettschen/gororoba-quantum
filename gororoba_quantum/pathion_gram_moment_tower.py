"""Second Gram moments of the coset blocks of two-term operands at levels 5, 6 and 7, real and complex, on four qubits.

The circuit is the one of `pathion_gram_moment`: for a = e_i + t e_j (t = +-1 or +-i) in the Cayley-Dickson algebra of
dimension D = 2^k and m = i XOR j, left multiplication maps the pair {x, x XOR m} onto {x XOR i, x XOR j} through the
2 x 2 block M = D_i + t X D_j, and with B = M / 2 the probability that both selectors read 0 is
p_2 = tr((B^* B)^2) / 2 = tr(G^2) / 32 with G = M^* M (the second selector encodes W^*, W^T for real t): 1/2 on an
aligned block (det M = 0) and 1/4 on a misaligned one.
The nullity N of L_a, over R for real t and over C for t = +-i, is the number of aligned blocks, at every level, since
the D / 2 blocks tile L_a. det M = s_i(x) s_i(y) - t^2 s_j(x) s_j(y), so t = +-i aligns exactly the blocks that are
misaligned at t = +-1, and N(e_i + i e_j) = D / 2 - N(e_i + e_j).

Summing over the blocks, sum p_2 = (4 * 2^k + 8 N) / 32, the identity `sum_sq_twoTermGram` of gororoba-math
lean/GororobaMath/CayleyDickson/TwoTermGramMoment.lean (proved for either sign over a commutative ring whose star is the
identity), so N_hat = 4 * sum p_2 - D / 2 = sum 4 (p_2 - 1/4) is the linear estimate and N_count, the number of blocks
above 3/8, the integer estimate. The nullity of e_i - e_j equals that of e_i + e_j (`finrank_ker_mulLeft_e_sub_e`).

Five groups:

- `pathion_gram_moment_signs`: the four A_5 operands of `pathion_gram_moment` with t = +1 and t = -1 (nullities
  8, 12, 4, 0 for each sign), and the one-selector first moment of the 16 blocks of e_1 + e_10.
- `pathion_gram_moment_tower`: e_1 + e_34 (N = 28, the largest nullity D / 2 - 4 at D = 64), e_1 - e_18 (24) and the
  invertible e_1 + e_2 (0) in A_6; e_1 + e_66 (60, the largest at D = 128) and e_1 - e_10 (32) in A_7; and the first
  moment of the 16 lowest blocks of e_1 - e_18.
- `pathion_gram_moment_complex`: e_1 + i e_3 (N = 16 over C), e_1 + i e_26 and e_1 - i e_26 (12) and e_1 + i e_10 (8) in
  A_5, the strata of gororoba-quantum docs/evidence/a5-complex-kernel-map/, and the first moment of e_1 + i e_26. The
  Lean identity covers real t only; the complex nullities are the exact values of that record.
- `pathion_gram_moment_basis`: the circuit depends only on the block's sign pattern, so the 416 blocks of the three
  groups above use 16 distinct circuits up to global phase (8 real, which the retained run already used, and 8 at
  t = +-i). The basis group runs each once with both moments; its summary maps every operand of the three groups onto
  the measured pattern table, so each count there is the measured classification of its patterns, weighted by
  cd_core's block census, and not an independent device reading per block.

- `pathion_gram_transfer` adds a simultaneous all-zero and all-one readout pair on every placement.

`pathion_gram_moment` stays the producer that the retained kingston run names (each run reproduces at its recorded
commit, since `live_run.experiment_digest` hashes the whole source manifest); this module carries the general form.

Noise bounds are those of `pathion_gram_moment`: independent selector relaxation r lifts the null to (1 + r)^2 / 4 and
selector depolarization p lowers an aligned block to 1/2 - p/4, so N_count holds while r < sqrt(3/2) - 1 and p < 1/2.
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

DATA, REFERENCE, SELECTOR_B, SELECTOR_BT = 0, 1, 2, 3
WIDTH = 4
THRESHOLD = 3.0 / 8.0
FIRST_MOMENT_BLOCKS = 16

Operand = tuple[int, int, int, complex]
"""(D, i, j, t) for the operand e_i + t e_j of the algebra of dimension D, t in {1, -1, 1j, -1j}."""
PHASES: tuple[complex, ...] = (1, -1, 1j, -1j)

SIGNS_OPERANDS: tuple[Operand, ...] = tuple((32, 1, j, t) for t in (1, -1) for j in (10, 18, 26, 17))
SIGNS_NULLITIES: tuple[int, ...] = (8, 12, 4, 0, 8, 12, 4, 0)
SIGNS_FIRST_MOMENT: Operand = (32, 1, 10, 1)
TOWER_OPERANDS: tuple[Operand, ...] = (
    (64, 1, 34, 1),
    (64, 1, 18, -1),
    (64, 1, 2, 1),
    (128, 1, 66, 1),
    (128, 1, 10, -1),
)
TOWER_NULLITIES: tuple[int, ...] = (28, 24, 0, 60, 32)
TOWER_FIRST_MOMENT: Operand = (64, 1, 18, -1)
COMPLEX_OPERANDS: tuple[Operand, ...] = ((32, 1, 3, 1j), (32, 1, 26, 1j), (32, 1, 26, -1j), (32, 1, 10, 1j))
COMPLEX_NULLITIES: tuple[int, ...] = (16, 12, 12, 8)
COMPLEX_FIRST_MOMENT: Operand = (32, 1, 26, 1j)


@dataclass(frozen=True)
class Block:
    """The pair {x, x XOR m} of the operand e_i + t e_j of dimension D, with x the smaller member."""

    operand: Operand
    x: int

    def __post_init__(self) -> None:
        dim, i, j, t = self.operand
        if dim not in (32, 64, 128):
            raise ValueError(f"dimension {dim} is not 32, 64 or 128")
        if not (0 < i < dim and 0 < j < dim and i != j and t in PHASES):
            raise ValueError(
                f"operand {self.operand} is not e_i + t e_j with distinct imaginary units and t = +-1, +-i"
            )
        if not 0 <= self.x < self.x ^ (i ^ j) < dim:
            raise ValueError(f"{self.x} is not the smaller member of its pair for m = {i ^ j}")

    @property
    def name(self) -> str:
        return f"{operand_tag(self.operand)}_x{self.x}"


def operand_tag(operand: Operand) -> str:
    dim, i, j, t = operand
    sign = {1: "p", -1: "m", 1j: "pi", -1j: "mi"}[t]
    return f"gt{dim}_e{i}{sign}e{j}"


def blocks(operand: Operand) -> list[Block]:
    dim, i, j, _ = operand
    m = i ^ j
    return [Block(operand, x) for x in range(dim) if x < x ^ m]


def block_matrix(block: Block) -> np.ndarray:
    """M = D_i + t X D_j from cd_core.cd_sign."""
    dim, i, j, t = block.operand
    x, y = block.x, block.x ^ (i ^ j)
    s = cd_core.cd_sign
    return np.array([[s(dim, i, x), t * s(dim, j, y)], [t * s(dim, j, x), s(dim, i, y)]], dtype=complex)


def left_block(block: Block) -> np.ndarray:
    """The same block read from L_i + t L_j, each from cd_core.left_mult_matrix_exact."""
    dim, i, j, t = block.operand
    full = left_matrix(dim, i) + t * left_matrix(dim, j)
    x, y = block.x, block.x ^ (i ^ j)
    rows, columns = (x ^ i, x ^ j), (x, y)
    return full[np.ix_(rows, columns)]


def left_matrix(dim: int, k: int) -> np.ndarray:
    unit = [0] * dim
    unit[k] = 1
    return np.array(cd_core.left_mult_matrix_exact(dim, unit), dtype=complex)


def aligned(block: Block) -> bool:
    return bool(abs(np.linalg.det(block_matrix(block))) < 1e-9)


def select_unitary(block: Block) -> np.ndarray:
    """W on (data, selector) with Qiskit's little-endian index data + 2 selector: diag(D_i, t X D_j)."""
    dim, i, j, t = block.operand
    x, y = block.x, block.x ^ (i ^ j)
    s = cd_core.cd_sign
    u0 = np.diag([complex(s(dim, i, x)), complex(s(dim, i, y))])
    u1 = t * np.array([[0.0, 1.0], [1.0, 0.0]]) @ np.diag([complex(s(dim, j, x)), complex(s(dim, j, y))])
    w = np.zeros((4, 4), dtype=complex)
    w[:2, :2], w[2:, 2:] = u0, u1
    return w


def moment_circuit(block: Block, moment: int) -> QuantumCircuit:
    """The four-qubit circuit of pathion_gram_moment; moment 1 leaves selector 3 idle."""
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
        qc.append(UnitaryGate(w.conj().T, label="Wt"), [DATA, SELECTOR_BT])
        qc.h(SELECTOR_BT)
    qc.measure(range(WIDTH), range(WIDTH))
    return qc


def law(circuit: QuantumCircuit) -> np.ndarray:
    return np.asarray(Statevector(circuit.remove_final_measurements(inplace=False)).probabilities())


def selectors_zero(dist: np.ndarray) -> float:
    """P(selector 2 = 0 and selector 3 = 0)."""
    index = np.arange(dist.size)
    return float(dist[((index >> SELECTOR_B) & 1 == 0) & ((index >> SELECTOR_BT) & 1 == 0)].sum())


def ideal_moment(block: Block, moment: int) -> float:
    b = block_matrix(block) / 2.0
    g = b.conj().T @ b
    return float(np.real(np.trace(np.linalg.matrix_power(g, moment))) / 2.0)


def member_item(task: tuple[Block, int]) -> Member:
    """One member: the circuit of a block at one moment and its ideal law (a parallel.ordered_map worker)."""
    block, moment = task
    circuit = moment_circuit(block, moment)
    return Member(circuit.name, circuit, law(circuit))


def _group(name: str, operands: tuple[Operand, ...], first: Operand) -> Group:
    first_blocks = blocks(first)[:FIRST_MOMENT_BLOCKS]
    tasks = [(block, 2) for operand in operands for block in blocks(operand)] + [(block, 1) for block in first_blocks]
    group_members: list[Member] = parallel.ordered_map(member_item, tasks)

    def summarize(dist: dict[str, np.ndarray]) -> dict[str, float]:
        summary: dict[str, float] = {}
        for operand in operands:
            dim = operand[0]
            values: list[float] = []
            nulls: list[float] = []
            signals: list[float] = []
            for block in blocks(operand):
                p2 = selectors_zero(dist[f"{block.name}_p2"])
                values.append(p2)
                (signals if aligned(block) else nulls).append(p2)
                summary[f"{block.name}_p2"] = p2
            tag = operand_tag(operand)
            summary[f"{tag}_nullity_ideal"] = float(sum(aligned(block) for block in blocks(operand)))
            summary[f"{tag}_nullity_count"] = float(sum(value > THRESHOLD for value in values))
            summary[f"{tag}_nullity_hat"] = float(4.0 * sum(values) - dim / 2)
            if nulls:
                summary[f"{tag}_misaligned_mean"] = float(np.mean(nulls))
            if signals:
                summary[f"{tag}_aligned_mean"] = float(np.mean(signals))
        first_values = [selectors_zero(dist[f"{block.name}_p1"]) for block in first_blocks]
        for block, value in zip(first_blocks, first_values, strict=True):
            summary[f"{block.name}_p1"] = value
        summary["first_moment_mean"] = float(np.mean(first_values))
        summary["first_moment_spread"] = float(np.max(first_values) - np.min(first_values))
        return summary

    return Group(name, tuple(group_members), summarize)


def pathion_gram_moment_signs_group() -> Group:
    return _group("pathion_gram_moment_signs", SIGNS_OPERANDS, SIGNS_FIRST_MOMENT)


def pathion_gram_moment_tower_group() -> Group:
    return _group("pathion_gram_moment_tower", TOWER_OPERANDS, TOWER_FIRST_MOMENT)


def pathion_gram_moment_complex_group() -> Group:
    return _group("pathion_gram_moment_complex", COMPLEX_OPERANDS, COMPLEX_FIRST_MOMENT)


def pattern_key(block: Block) -> tuple[complex, ...]:
    """W up to global phase, rounded: two blocks with one key run the same circuit."""
    w = select_unitary(block).ravel()
    first = w[np.flatnonzero(np.abs(w) > 1e-9)[0]]
    return tuple(complex(round(v.real, 9), round(v.imag, 9)) for v in w / first)


BASIS_SOURCES: tuple[Operand, ...] = SIGNS_OPERANDS + TOWER_OPERANDS + COMPLEX_OPERANDS


def basis_blocks() -> list[Block]:
    """One representative block per distinct circuit, in first-seen order over BASIS_SOURCES."""
    seen: dict[tuple[complex, ...], Block] = {}
    for operand in BASIS_SOURCES:
        for block in blocks(operand):
            seen.setdefault(pattern_key(block), block)
    return list(seen.values())


def pathion_gram_moment_basis_group() -> Group:
    representatives = basis_blocks()
    by_key = {pattern_key(block): block for block in representatives}
    group_members: list[Member] = parallel.ordered_map(
        member_item, [(block, moment) for block in representatives for moment in (2, 1)]
    )

    def summarize(dist: dict[str, np.ndarray]) -> dict[str, float]:
        summary: dict[str, float] = {}
        measured: dict[tuple[complex, ...], float] = {}
        for key, block in by_key.items():
            p2 = selectors_zero(dist[f"{block.name}_p2"])
            p1 = selectors_zero(dist[f"{block.name}_p1"])
            measured[key] = p2
            summary[f"{block.name}_p2"] = p2
            summary[f"{block.name}_p1"] = p1
        aligned_values = [measured[k] for k, b in by_key.items() if aligned(b)]
        null_values = [measured[k] for k, b in by_key.items() if not aligned(b)]
        summary["pattern_aligned_mean"] = float(np.mean(aligned_values))
        summary["pattern_misaligned_mean"] = float(np.mean(null_values))
        summary["pattern_misclassified"] = float(
            sum((measured[k] > THRESHOLD) != aligned(b) for k, b in by_key.items())
        )
        first = [summary[f"{b.name}_p1"] for b in representatives]
        summary["first_moment_mean"] = float(np.mean(first))
        summary["first_moment_spread"] = float(np.max(first) - np.min(first))
        for operand in BASIS_SOURCES:
            values = [measured[pattern_key(block)] for block in blocks(operand)]
            tag = operand_tag(operand)
            summary[f"{tag}_nullity_ideal"] = float(sum(aligned(block) for block in blocks(operand)))
            summary[f"{tag}_nullity_count"] = float(sum(value > THRESHOLD for value in values))
            summary[f"{tag}_nullity_hat"] = float(4.0 * sum(values) - operand[0] / 2)
        return summary

    return Group("pathion_gram_moment_basis", tuple(group_members), summarize)


def pathion_gram_transfer_group() -> Group:
    """Keep the 16 pattern labels and test assignment on every physical wire."""
    basis = pathion_gram_moment_basis_group()
    controls = []
    for bit in (0, 1):
        circuit = QuantumCircuit(WIDTH, WIDTH, name=f"gram_readout_{bit}")
        if bit:
            circuit.x(range(WIDTH))
        circuit.measure(range(WIDTH), range(WIDTH))
        controls.append(Member(circuit.name, circuit, law(circuit)))

    def summarize(dist: dict[str, np.ndarray]) -> dict[str, float]:
        values = basis.summarize(dist)
        for wire in range(WIDTH):
            ones = (np.arange(1 << WIDTH) >> wire) & 1
            values[f"assignment_{wire}"] = float((dist["gram_readout_1"] - dist["gram_readout_0"]) @ ones)
        return values

    return Group("pathion_gram_transfer", (*basis.members, *controls), summarize)
