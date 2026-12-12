"""Bounded checks of the Gram-moment tower groups: each block is the restriction of L_a, the aligned blocks count the
exact nullity for both signs at D = 32, 64 and 128 and over C at t = +-i, the block sums obey the Lean identity, and a
sign mutant moves a block."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import pathion_gram_moment_tower as gt  # noqa: E402

REAL = tuple(zip(gt.SIGNS_OPERANDS + gt.TOWER_OPERANDS, gt.SIGNS_NULLITIES + gt.TOWER_NULLITIES, strict=True))
COMPLEX = tuple(zip(gt.COMPLEX_OPERANDS, gt.COMPLEX_NULLITIES, strict=True))
ALL = REAL + COMPLEX


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_blocks_are_restrictions_of_left_multiplication() -> None:
    for operand, _ in ALL:
        dim, i, j, t = operand
        full = gt.left_matrix(dim, i) + t * gt.left_matrix(dim, j)
        for block in gt.blocks(operand):
            x, y = block.x, block.x ^ (i ^ j)
            restriction = full[np.ix_((x ^ i, x ^ j), (x, y))]
            expect(bool(np.array_equal(gt.block_matrix(block), restriction)), True)
    sample = gt.blocks((32, 1, 26, 1j))[0]
    expect(bool(np.array_equal(gt.block_matrix(sample), gt.left_block(sample))), True)


def test_aligned_blocks_count_the_exact_nullity() -> None:
    for operand, nullity in REAL:
        dim, i, j, t = operand
        a = [0] * dim
        a[i], a[j] = 1, int(t.real)
        rank = np.linalg.matrix_rank(np.array(cd_core.left_mult_matrix_exact(dim, a), dtype=float))
        expect(dim - int(rank), nullity)
        expect(sum(gt.aligned(block) for block in gt.blocks(operand)), nullity)


def test_complex_blocks_count_the_nullity_over_c() -> None:
    for operand, nullity in COMPLEX:
        dim, i, j, t = operand
        li, lj = gt.left_matrix(dim, i).real, gt.left_matrix(dim, j).real
        s = int(t.imag)
        real_form = np.block([[li, -s * lj], [s * lj, li]])
        expect((2 * dim - int(np.linalg.matrix_rank(real_form))) // 2, nullity)
        expect(sum(gt.aligned(block) for block in gt.blocks(operand)), nullity)
        real_twin = (dim, i, j, 1)
        expect(sum(gt.aligned(block) for block in gt.blocks(real_twin)), dim // 2 - nullity)


def test_block_sums_obey_the_lean_identity() -> None:
    for operand, nullity in REAL:
        dim = operand[0]
        total = sum(float(np.sum((gt.block_matrix(b).T @ gt.block_matrix(b)).real ** 2)) for b in gt.blocks(operand))
        expect(total, float(4 * dim + 8 * nullity))


def test_ideal_laws_match_the_closed_form() -> None:
    for block in (block for operand, _ in ALL for block in gt.blocks(operand)):
        circuit = gt.moment_circuit(block, 2)
        expect(round(gt.selectors_zero(gt.law(circuit)), 12), round(gt.ideal_moment(block, 2), 12))
        expect(gt.ideal_moment(block, 2), 0.5 if gt.aligned(block) else 0.25)


def test_a_sign_mutant_changes_an_aligned_block() -> None:
    block = next(b for b in gt.blocks((64, 1, 34, 1)) if gt.aligned(b))
    m = gt.block_matrix(block)
    mutant = m.copy()
    mutant[1, 0] = -mutant[1, 0]
    expect(float(abs(np.linalg.det(m))) < 1e-9, True)
    expect(float(abs(np.linalg.det(mutant))) < 1e-9, False)


def test_group_summaries_read_the_ideal_nullities() -> None:
    for group, operands, nullities in (
        (gt.pathion_gram_moment_signs_group(), gt.SIGNS_OPERANDS, gt.SIGNS_NULLITIES),
        (gt.pathion_gram_moment_tower_group(), gt.TOWER_OPERANDS, gt.TOWER_NULLITIES),
        (gt.pathion_gram_moment_complex_group(), gt.COMPLEX_OPERANDS, gt.COMPLEX_NULLITIES),
    ):
        summary = group.summarize({member.name: member.ideal for member in group.members})
        for operand, nullity in zip(operands, nullities, strict=True):
            tag = gt.operand_tag(operand)
            expect(summary[f"{tag}_nullity_count"], float(nullity))
            expect(round(summary[f"{tag}_nullity_hat"], 9), float(nullity))
        expect(round(summary["first_moment_mean"], 12), 0.5)
        expect(len(group.members), sum(len(gt.blocks(o)) for o in operands) + gt.FIRST_MOMENT_BLOCKS)


def test_basis_holds_every_distinct_circuit_once() -> None:
    representatives = gt.basis_blocks()
    expect(len(representatives), 16)
    keys = {gt.pattern_key(b) for o in gt.BASIS_SOURCES for b in gt.blocks(o)}
    expect({gt.pattern_key(b) for b in representatives}, keys)
    expect(sum(gt.aligned(b) for b in representatives), 8)
    expect(sum(b.operand[3] in (1j, -1j) for b in representatives), 8)


def test_basis_summary_reproduces_every_nullity() -> None:
    group = gt.pathion_gram_moment_basis_group()
    expect(len(group.members), 32)
    summary = group.summarize({member.name: member.ideal for member in group.members})
    expect(summary["pattern_misclassified"], 0.0)
    for operand, nullity in ALL:
        tag = gt.operand_tag(operand)
        expect(summary[f"{tag}_nullity_count"], float(nullity))
        expect(round(summary[f"{tag}_nullity_hat"], 9), float(nullity))


def test_transfer_retains_moments_and_detects_one_bad_wire() -> None:
    group = gt.pathion_gram_transfer_group()
    expect(len(group.members), 34)
    laws = {m.name: m.ideal for m in group.members}
    summary = group.summarize(laws)
    expect(summary["pattern_misclassified"], 0)
    np.testing.assert_allclose([summary[f"assignment_{i}"] for i in range(4)], 1)
    laws["gram_readout_1"] = np.eye(16)[11]
    damaged = group.summarize(laws)
    np.testing.assert_allclose([damaged[f"assignment_{i}"] for i in range(4)], [1, 1, 0, 1])


def test_transfer_decision_splits_void_failure_and_pass() -> None:
    from gram_transfer import decision

    group = gt.pathion_gram_transfer_group()
    ideal = group.summarize({m.name: m.ideal for m in group.members})
    rows = [{key: round(value * 8192) / 8192 for key, value in ideal.items()} for _ in range(12)]
    expect(decision(rows, 2048, 8192)["status"], "pass")
    rows[4]["assignment_2"] = 0
    result = decision(rows, 2048, 8192)
    expect(result["excluded"], [4])
    expect(result["status"], "pass")
    expect(decision(rows, 2458, 8192)["status"], "void")
    for row in rows:
        row[group.members[2].name] = 3 / 8
    expect(decision(rows, 2048, 8192)["status"], "fail")
    rows[0]["assignment_1"] = 0
    expect(decision(rows, 2048, 8192)["status"], "void")


def test_same_marginals_different_packing_dependence() -> None:
    from gram_transfer import mean_pair_covariance

    words = ["0011", "1000", "0000", "0111"]
    expect(mean_pair_covariance([words, words], 4), 1 / 3)
    expect(mean_pair_covariance([words, words[::-1]], 4), -1 / 3)
    expect(mean_pair_covariance([words, sorted(words)], 4), 0)


def test_binary_gram_coefficient_by_phase_family() -> None:
    from collections import Counter

    frequencies: Counter[tuple[bool, float]] = Counter()
    for block in gt.basis_blocks():
        b = gt.block_matrix(block) / 2
        g = b.conj().T @ b
        c = float(abs(g[0, 1]))
        frequencies[bool(block.operand[-1].imag), c] += 1
        expect(gt.ideal_moment(block, 2), 0.25 + c**2)
    expect(frequencies, {(phase, c): 4 for phase in (False, True) for c in (0.0, 0.5)})
