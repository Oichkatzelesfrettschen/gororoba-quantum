"""Bounded checks of the kernel-branching record script: detectors against known inputs, and small exact cases."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from flint import fmpq_mat, fmpq_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_kernel_branching as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_square_form_reads_squares_of_even_polynomials() -> None:
    expect(record.square_form(fmpq_poly([2, 0, 3, 0, 1]) ** 2), {"square": True, "degree": 2, "squarefree": True})
    expect(record.square_form(fmpq_poly([2, 0, 3, 0, 1]) * fmpq_poly([5, 0, 1]))["square"], False)
    expect(record.square_form(fmpq_poly([1, 1]) ** 2)["square"], False)
    expect(record.square_form(fmpq_poly([1, 0, 1]) ** 4)["squarefree"], False)
    expect(record.square_form(2 * fmpq_poly([1, 0, 1]) ** 2)["square"], False)
    expect(record.square_form(-(fmpq_poly([1, 0, 1]) ** 2))["square"], False)


def test_validate_rejects_mutated_records() -> None:
    retained = json.loads((ROOT / "docs/evidence/a5-kernel-branching/result.json").read_text(encoding="utf-8"))
    # The digests of the retained record are the on-demand gate's check; the content requires are tested here.
    retained["sources"] = record.sources()
    record.validate(retained)
    mutations = [
        ("census_a6", "tally", "0"),
        ("census_a5", "with_16", "0"),
        ("unit_bond", "3", "2"),
        ("census_a7", "with_64", "0"),
        ("census_a7", "tally", "8"),
        ("census_a7_wide", "tally", "28"),
        ("spectra_a5_higher", "summary", "kernel 12"),
    ]
    for outer, inner, key in mutations:
        mutant = copy.deepcopy(retained)
        mutant[outer][inner][key] += 1
        try:
            record.validate(mutant)
        except RuntimeError:
            continue
        raise AssertionError(f"validate accepts a changed {outer}/{inner}/{key}")
    mutant = copy.deepcopy(retained)
    mutant["spectra_a6"]["e3+e20"]["kernel"] = 20
    try:
        record.validate(mutant)
    except RuntimeError:
        return
    raise AssertionError("validate accepts a changed A_6 kernel")


def test_layered_width_at_level_five() -> None:
    table = np.frombuffer(record.sign_table(5), dtype=np.uint8).reshape(32, 32)
    expect(max(record.layered_widths(table, 5, True)), 20)
    expect(max(record.layered_widths(table, 5, False)), 11)
    expect(max(record.layered_widths(table, 5, False)[0::2]), 6)


def test_every_unit_of_a4_has_bond_at_most_three() -> None:
    expect(max(record.unit_bond_item((4, p)) for p in range(1, 16)), 3)


def test_kernel_compression_is_square_and_controls_are_not() -> None:
    row = record.spectrum_item((5, record.NAMED["e1+e10"]))
    expect(row["kernel"], 8)
    expect(row["w1"], {"square": True, "degree": 2, "squarefree": True})
    expect(record.control_item("mutant"), {"square": False})
    expect(record.control_item("dense"), {"square": False})
    expect(record.control_item("coordinate"), {"square": True, "octonion_fourth_power": True})


def test_census_chunk_with_the_last_second_index() -> None:
    chunk = record.census5_item(29)
    expect(chunk["without"], {0: 8})
    expect(chunk["with16"], {})


def test_doubling_rule_matches_cd_sign_and_its_mutants_differ() -> None:
    true_signs = np.array([[record.cd_core.cd_sign(32, p, q) for q in range(32)] for p in range(32)], dtype=np.int8)
    expect(bool(np.array_equal(record.doubling_table(5), true_signs)), True)
    expect(bool(np.array_equal(record.doubling_table(5, conjugate=False), true_signs)), False)
    expect(
        record.basis_identities(true_signs),
        {
            "unit_skew": True,
            "conjugation_reverses": True,
            "doubling_unit_anticommutes": True,
        },
    )
    flipped = true_signs.copy()
    flipped[5, 9] *= -1
    expect(all(record.basis_identities(flipped).values()), False)


def test_a7_scan_chunk_keeps_the_doubling_unit_points_at_nullity_zero() -> None:
    chunk = record.census7_item(3)
    expect(chunk["with64"], {0: 8})
    expect(sum(chunk["tally"].values()), 63 * 8)
    expect(all(k % 4 == 0 for k in chunk["tally"]), True)


def test_validate_rejects_sum_preserving_and_relabeled_records() -> None:
    retained = json.loads((ROOT / "docs/evidence/a5-kernel-branching/result.json").read_text(encoding="utf-8"))
    retained["sources"] = record.sources()
    moves = [
        ("census_a7", "8", "16", "the A_7 tally of the README"),
        ("census_a7_wide", "28", "56", "the wide A_7 tally of the README"),
    ]
    for outer, up, down, message in moves:
        mutant = copy.deepcopy(retained)
        mutant[outer]["tally"][up] += 1
        mutant[outer]["tally"][down] -= 1
        with pytest.raises(RuntimeError, match=message):
            record.validate(mutant)
    mutant = copy.deepcopy(retained)
    old = "first of nullity 8: +1e1 +1e2 +1e25 +1e81"
    mutant["spectra_a7"]["first of nullity 8: +1e1 +1e2 +1e25 +1e80"] = mutant["spectra_a7"].pop(old)
    with pytest.raises(RuntimeError, match="the first points of the README"):
        record.validate(mutant)
    mutant = copy.deepcopy(retained)
    row = mutant["spectra_a7"][old]
    row["kernel"] = 16
    for kind in ("w1", "w2"):
        row[kind]["degree"] = 4
    with pytest.raises(RuntimeError, match="nullity 8 at its first point"):
        record.validate(mutant)
    mutant = copy.deepcopy(retained)
    mutant["spectra_a5_family"]["summary"]["kernel 8"] -= 1
    mutant["spectra_a5_family"]["summary"]["kernel 12"] = 1
    with pytest.raises(RuntimeError, match="every family point has nullity 8"):
        record.validate(mutant)


def test_unit_pair_nullity_matches_its_value_and_unit_norm_breaks_it() -> None:
    # One unit q of each case with a nonzero kernel: in A_4, the doubling unit e_16 and e_(16 + r).
    p = ((1, 1), (10, 2))
    for s in (2, 16, 17):
        expect(record.unit_pair_item((4, (p,), (s,))), {"tally": {8: 1}, "departures": 0})
        expect(record.unit_pair_value(4, p, s), 8)
    expect(record.unit_pair_item((4, (p,), (4, 18, 20))), {"tally": {0: 3}, "departures": 0})
    expect(
        record.unit_pair_item((5, (((1, 1), (2, 1), (25, 1)),), (17, 32, 33))),
        {"tally": {8: 2, 16: 1}, "departures": 0},
    )
    # Both summands of the third case are nonzero here, so a value that keeps the larger one alone departs.
    expect(record.unit_pair_item((5, (((1, 1), (2, 1), (9, 1)),), (50,))), {"tally": {16: 1}, "departures": 0})


def test_each_field_of_the_mechanism_fails_for_some_other_unit() -> None:
    point = (5, record.NAMED["e1+e10"])
    fields = {key for key, value in record.mechanism_item(point).items() if value is True}
    expect(set().union(*record.MECHANISM_CONTROLS.values()), fields)
    expect(len(fields), 5)
    for unit, fails in record.MECHANISM_CONTROLS.items():
        row = record.mechanism_item(point, unit)
        expect({key for key in fields if not row[key]}, fails)


def test_shift_control_changes_whether_s_is_squarefree() -> None:
    frame = record.kernel_frame(record.left_matrix(5, record.NAMED["e1+e10"]))
    expect(record.shift_check(5, frame, ((1, 3), (18, 3)), 1), {"shift": False, "squarefree_constant": False})


def test_doubling_unit_facts_fail_on_a_reflection_and_on_a_commuting_form() -> None:
    turn, flip = fmpq_mat(2, 2, [0, -1, 1, 0]), fmpq_mat(2, 2, [1, 0, 0, -1])
    expect(record.doubling_unit_holds(turn, [flip], 2), True)
    expect(record.doubling_unit_holds(flip, [turn], 2), False)
    expect(record.doubling_unit_holds(turn, [flip, turn], 2), False)


def test_unit_norm_keeps_the_value_only_where_p_meets_q() -> None:
    for a in range(1, 16):
        expect(record.unit_pair_item((4, (((a, 1),),), (a,)))["departures"], 0)
    others = tuple(s for s in range(1, 32) if s != 1)
    expect(record.unit_pair_item((4, (((1, 1),),), others))["departures"], 30)


def test_repeated_root_points_and_their_control() -> None:
    for name, zero in (("scalar", False), ("zero", True)):
        expect(
            record.repeated_root_item((6, record.REPEATED_ROOT[name])),
            {"kernel": 8, "zero": zero, "anticommutators_scalar": True, "doubling_unit": True},
        )
    expect(record.repeated_root_item((5, record.REPEATED_ROOT["control"]))["anticommutators_scalar"], False)


def test_another_unit_fails_the_doubling_unit_field_of_the_repeated_root_row() -> None:
    for unit in record.MECHANISM_CONTROLS:
        expect(record.repeated_root_item((5, record.REPEATED_ROOT["control"]), unit)["doubling_unit"], False)


def test_symmetry_dimensions_separate_commutant_and_anticommutant() -> None:
    stretch = fmpq_mat(2, 2, [1, 0, 0, 2])
    expect((record.pencil_symmetry([stretch], 2, -1), record.pencil_symmetry([stretch], 2, 1)), (2, 0))


def test_validate_rejects_changed_unit_pair_and_repeated_root_rows() -> None:
    retained = json.loads((ROOT / "docs/evidence/a5-kernel-branching/result.json").read_text(encoding="utf-8"))
    retained["sources"] = record.sources()
    mutant = copy.deepcopy(retained)
    mutant["unit_pair_nullity"]["a8_kernels"]["departures"] = 1
    with pytest.raises(RuntimeError, match="the nullity equals the value of statement 12 on a8_kernels"):
        record.validate(mutant)
    mutant = copy.deepcopy(retained)
    tally = mutant["unit_pair_nullity"]["a6_two_term"]["tally"]
    tally["8"] -= 1
    tally["12"] = 1
    with pytest.raises(RuntimeError, match="8 divides every nullity of a6_two_term"):
        record.validate(mutant)
    mutant = copy.deepcopy(retained)
    mutant["repeated_root"]["scalar"]["anticommutators_scalar"] = False
    with pytest.raises(RuntimeError, match=r"K18 \(a\)"):
        record.validate(mutant)
    mutant = copy.deepcopy(retained)
    mutant["unit_pair_nullity"]["a6_unit_norm"]["departures"] = 449
    with pytest.raises(RuntimeError, match="all but the 15 points"):
        record.validate(mutant)
    mutant = copy.deepcopy(retained)
    tally = mutant["unit_pair_nullity"]["a6_unit_norm"]["tally"]
    tally["28"] -= 1
    tally["32"] = 1
    with pytest.raises(RuntimeError, match="reaches 4 modulo 8"):
        record.validate(mutant)
    mutant = copy.deepcopy(retained)
    mutant["repeated_root"]["control"]["doubling_unit"] = False
    with pytest.raises(RuntimeError, match=r"K18 \(c\)"):
        record.validate(mutant)
