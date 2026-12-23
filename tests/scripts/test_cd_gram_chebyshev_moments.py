"""Bounded checks of the Gram-moment record script: detectors against known inputs, and small exact cases."""

from __future__ import annotations

import copy
import json
import sys
from fractions import Fraction
from pathlib import Path

from flint import fmpz_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_root_bound_and_bracket() -> None:
    cubic = fmpz_poly([-6, 11, -6, 1])
    expect(record.bounds_roots(cubic, Fraction(3)), True)
    expect(record.bounds_roots(cubic, Fraction(47, 16)), False)
    expect(record.largest_root_floor(cubic, 1, 8), 47)
    expect(record.largest_root_floor(fmpz_poly([-2, 0, 1]), 1, 2), 22)


def test_power_sums_and_chebyshev() -> None:
    expect(record.power_sums(fmpz_poly([-6, 11, -6, 1]), 3), [3, 6, 14, 36])
    expect(record.chebyshev(5), (0, 5, 0, -20, 0, 16))
    # tr T_2(A / 4) / 2 for eigenvalues 2 and 3: (2 * 4 / 16 - 1 + 2 * 9 / 16 - 1) / 2 = -3 / 16.
    entry = record.truncation_degree([2, 5, 13], 2, 4, 2)
    expect(entry, {"degree": 2, "moment_millionths": -187500})


def test_fourth_power_form() -> None:
    expect(
        record.fourth_power_form(fmpz_poly([-3, 0, 1]) ** 4), {"fourth_power": True, "degree": 2, "squarefree": True}
    )
    expect(record.fourth_power_form(fmpz_poly([-3, 0, 1]) ** 3)["fourth_power"], False)
    expect(record.fourth_power_form(fmpz_poly([-1, 1]) ** 8)["squarefree"], False)


def test_contraction_equals_dense_trace_and_mutant_differs() -> None:
    for n, support, power in ((4, (1, 10), 2), (5, (3, 12, 20, 27), 2), (6, (2, 9, 33, 47), 3)):
        reference = record.dense_trace(n, support, power)
        expect(record.contraction(n, support, power)[0], reference)
        if record.contraction(n, support, power, True)[0] == reference:
            raise AssertionError("the mutant contraction agrees with the dense trace")


def test_two_term_second_moment_follows_the_aligned_pair_count() -> None:
    for n, pair in ((4, (1, 10)), (5, (1, 18)), (6, (5, 43)), (7, (9, 100))):
        count = record.aligned_pair_closed_form(n, *pair)
        expect(record.dense_trace(n, pair, 2), (4 << n) + 8 * count)
        expect(record.contraction(n, pair, 2)[0], (4 << n) + 8 * count)


def test_witness_and_scalar_support() -> None:
    expect(
        record.witness_item(4),
        {"terms": 2, "norm_squared": 2, "root": True, "bounds_roots": True, "smaller_fails": True},
    )
    expect(record.scalar_item(5), True)
    expect(record.is_scalar(record.gram(4, ((1, 1), (10, 1)))), False)


def test_defects_at_the_sedenions() -> None:
    expect(
        record.defect_item((4, True)),
        {"nonzero": 42, "span_rank": 22, "walsh": {"min_weight": 2, "min_size": 2, "max_size": 2}},
    )
    expect(record.defect_item((3, True)), {"nonzero": 0, "span_rank": 1})


def test_validate_rejects_mutated_records() -> None:
    path = ROOT / "docs/evidence/cd-gram-chebyshev-moments/result.json"
    retained = json.loads(path.read_text(encoding="utf-8"))
    # The digests of the retained record are the on-demand gate's check; the content requires are tested here.
    retained["sources"] = record.sources()
    record.validate(retained)

    def changed_degree(r: dict) -> None:
        r["truncation"]["cases"][0]["degrees"]["224"]["degree"] = 0

    def changed_verdict(r: dict) -> None:
        r["verdicts"]["G3"] = True

    def changed_contraction(r: dict) -> None:
        r["contraction"]["dense"][0]["equals_dense"] = False

    def changed_control(r: dict) -> None:
        r["contraction"]["dense"][1]["mutant_differs"] = False

    def changed_support(r: dict) -> None:
        r["spectra"]["5"][0]["support"][1] = r["spectra"]["5"][0]["support"][0]

    def changed_ratio(r: dict) -> None:
        r["truncation"]["cases"][0]["degrees"]["224"]["degree"] += 2

    def changed_cut_ranks(r: dict) -> None:
        r["spectra"]["6"][0]["cut_ranks"][2] = 1

    def changed_peak(r: dict) -> None:
        for entry in r["contraction"]["anticommuting"]:
            entry["peak_states"] = 99

    def changed_defect_count(r: dict) -> None:
        r["defects"]["7"]["nonzero"] = 9999

    def changed_index(r: dict) -> None:
        r["truncation"]["cases"][3]["support"][0] ^= 1

    def changed_reads(r: dict) -> None:
        r["draw"]["values_read"] -= 1

    mutations = (
        changed_degree,
        changed_verdict,
        changed_contraction,
        changed_control,
        changed_support,
        changed_ratio,
        changed_cut_ranks,
        changed_peak,
        changed_defect_count,
        changed_index,
        changed_reads,
    )
    for mutate in mutations:
        mutant = copy.deepcopy(retained)
        mutate(mutant)
        try:
            record.validate(mutant)
        except RuntimeError:
            continue
        raise AssertionError(f"validate accepts {mutate.__name__}")


def test_retained_entries_recompute() -> None:
    """One spectrum entry and one truncation entry of the retained record, recomputed from their supports."""
    path = ROOT / "docs/evidence/cd-gram-chebyshev-moments/result.json"
    retained = json.loads(path.read_text(encoding="utf-8"))
    for level in ("5", "6"):
        for entry in retained["spectra"][level]:
            expect(record.spectrum_item((int(level), tuple(entry["support"]))), entry)
    case = retained["truncation"]["cases"][0]
    expect(record.truncation_item((retained["truncation"]["level"], tuple(case["support"]))), case)
