"""Bounded checks of the Gram-moment coset blocks: the block is the restriction of L_a, the ideal laws match the
closed form, the aligned blocks count the nullity, and a sign mutant changes a block."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import pathion_gram_moment as gm  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_block_is_the_restriction_of_left_multiplication() -> None:
    for operand in gm.OPERANDS:
        for block in gm.blocks(operand):
            expect(bool(np.array_equal(gm.block_matrix(block), gm.left_block(block))), True)


def test_aligned_blocks_count_the_nullity() -> None:
    for operand, nullity in zip(gm.OPERANDS, (8, 12, 4, 0), strict=True):
        i, j, t = operand
        a = [0] * gm.DIM
        a[i], a[j] = 1, t
        rank = np.linalg.matrix_rank(np.array(cd_core.left_mult_matrix_exact(gm.DIM, a), dtype=float))
        expect(gm.DIM - int(rank), nullity)
        expect(sum(gm.aligned(block) for block in gm.blocks(operand)), nullity)


def test_ideal_laws_match_the_closed_form() -> None:
    for block in (block for operand in gm.OPERANDS for block in gm.blocks(operand)):
        for moment in (1, 2):
            circuit = gm.moment_circuit(block, moment)
            expect(round(gm.selectors_zero(gm.law(circuit)), 12), round(gm.ideal_moment(block, moment), 12))
        expect(gm.ideal_moment(block, 2), 0.5 if gm.aligned(block) else 0.25)
        expect(gm.ideal_moment(block, 1), 0.5)


def test_a_sign_mutant_moves_the_second_moment() -> None:
    block = next(b for b in gm.blocks((1, 10, 1)) if gm.aligned(b))
    u0, u1 = gm.unitaries(block)
    mutant = u1.copy()
    mutant[1, 0] = -mutant[1, 0]
    good, bad = (u0 + u1) / 2.0, (u0 + mutant) / 2.0
    expect(round(float(np.trace(np.linalg.matrix_power(good.T @ good, 2)) / 2.0), 12), 0.5)
    expect(round(float(np.trace(np.linalg.matrix_power(bad.T @ bad, 2)) / 2.0), 12), 0.25)


def test_group_summary_reads_the_ideal_nullities() -> None:
    group = gm.pathion_gram_moment_group()
    summary = group.summarize({member.name: member.ideal for member in group.members})
    for operand, nullity in zip(gm.OPERANDS, (8, 12, 4, 0), strict=True):
        tag = gm.operand_tag(operand)
        expect(summary[f"{tag}_nullity_count"], float(nullity))
        expect(round(summary[f"{tag}_nullity_hat"], 9), float(nullity))
    expect(round(summary["first_moment_mean"], 12), 0.5)
