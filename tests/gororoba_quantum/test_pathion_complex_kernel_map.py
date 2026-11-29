"""Bounded checks of the complex kernel map: ideal selector contrasts read N / 16 over C, the complex circuit adds only
two phase gates to the real template, and the summary's visibility-free readings hold on ideal laws."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import pathion_complex_kernel_map as ck  # noqa: E402
import pathion_kernel_map as pkm  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_ideal_contrasts_read_the_nullity_over_c() -> None:
    group = ck.pathion_complex_kernel_map_group()
    summary = group.summarize({member.name: member.ideal for member in group.members})
    for key, nullity in ck.NULLITIES.items():
        expect(round(summary[f"ckmap_{key}_contrast"] * 16, 9), float(nullity))
        expect(round(summary[f"ckmap_{key}_nullity_estimate"], 9) if nullity else 0.0, float(nullity))
    expect(round(summary["ratio_ie26_over_e26"], 9), 3.0)
    for key in ("visibility_from_ie26", "visibility_from_mie26", "visibility_from_ie3"):
        expect(round(summary[key], 9), 1.0)


def test_complex_template_adds_two_phase_gates() -> None:
    for operand in ck.COMPLEX_OPERANDS:
        i, j, t = operand
        real = pkm.kernel_map_template((i, j, 1)).count_ops()
        complex_ = ck.complex_template(operand).count_ops()
        gate = "s" if t == 1j else "sdg"
        expect(complex_.get(gate, 0) - real.get(gate, 0), 2)
        expect(sum(complex_.values()) - sum(real.values()), 2)


def test_a_misplaced_phase_moves_the_contrast() -> None:
    template = ck.complex_template((1, 26, 1j))
    mutant = template.copy()
    mutant.data = [
        ins
        for ins in mutant.data
        if not (ins.operation.name == "s" and template.find_bit(ins.qubits[0]).index == pkm.DATA)
    ]
    plus = pkm.ideal_law(mutant.assign_parameters({pkm.ORIENTATION: 3.141592653589793}))
    minus = pkm.ideal_law(mutant.assign_parameters({pkm.ORIENTATION: 0.0}))
    expect(abs(pkm.selector_zero(plus) - pkm.selector_zero(minus) - 12 / 16) > 1e-6, True)


def test_a_misplaced_data_phase_moves_the_contrast() -> None:
    template = ck.complex_template((1, 26, 1j))
    target = pkm.upper_bit((1, 26, 1))
    mutant = template.copy()
    mutant.data = [
        ins
        for ins in mutant.data
        if not (ins.operation.name == "s" and template.find_bit(ins.qubits[0]).index == target)
    ]
    plus = pkm.ideal_law(mutant.assign_parameters({pkm.ORIENTATION: 3.141592653589793}))
    minus = pkm.ideal_law(mutant.assign_parameters({pkm.ORIENTATION: 0.0}))
    expect(abs(pkm.selector_zero(plus) - pkm.selector_zero(minus) - 12 / 16) > 1e-6, True)


def test_nullities_match_the_exact_real_form() -> None:
    for (i, j, t), key in zip(ck.COMPLEX_OPERANDS, ("e1pie3", "e1pie26", "e1mie26"), strict=True):
        expect(pkm.nullity((i, j, 1)), 16 - ck.NULLITIES[key])
    for twin, key in zip(ck.REAL_TWINS, ("e1pe3", "e1pe26"), strict=True):
        expect(pkm.nullity(twin), ck.NULLITIES[key])
