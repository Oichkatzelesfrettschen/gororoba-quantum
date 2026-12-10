"""Tests of scripts/cd_left_gram_spectrum.py: pairings, two-blade spectra, exact moments and the verdicts."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_left_gram_spectrum as gram  # noqa: E402


def test_pairing_counts() -> None:
    if (len(gram.PAIRINGS[3]), len(gram.PAIRINGS[4])) != (15, 105):
        raise AssertionError("pairings of six and eight positions")


def test_two_blade_spectrum_at_sixteen() -> None:
    row = gram.blade_item(16)
    if row["nullity_sum"] != 168 or row["nullity_histogram"] != {"0": 63, "4": 42}:
        raise AssertionError(row)


def test_two_blade_nullity_is_half_the_sector() -> None:
    table = gram.table_for(32)
    for i, j in ((1, 10), (3, 17), (5, 30)):
        if 2 * gram.reflection_pairs(table, i, j) != gram.sector_size(table, i, j):
            raise AssertionError((i, j))


def test_exact_third_moment_and_control() -> None:
    rows = gram.exact_moments((8, 16, 32), twisted=True, order=3)
    if [Fraction(row["moment"]) for row in rows] != [Fraction(1), Fraction(15, 8), Fraction(1629, 544)]:
        raise AssertionError(rows)
    if any(Fraction(row["moment"]) != gram.closed_m3(row["dim"]) for row in rows):
        raise AssertionError("closed form of m_3")
    control = gram.exact_moments((16,), twisted=False, order=4)
    if Fraction(control[0]["moment"]) != gram.control_moment(16, 4):
        raise AssertionError(control)


def test_exact_fourth_moment_at_sixteen_refutes_h4() -> None:
    value = Fraction(gram.exact_moments((16,), twisted=True, order=4)[0]["moment"])
    if value != Fraction(647, 220) or value == gram.h4_m4(16):
        raise AssertionError(value)


def test_normal_left_multiplication_pairs_eigenvalues() -> None:
    lam = gram.spectrum_item((64, True, np.random.SeedSequence(gram.SEED)))
    if float(np.abs(lam[0::2] - lam[1::2]).max()) > gram.TOL:
        raise AssertionError("an unpaired eigenvalue")


def test_marchenko_pastur_cdf() -> None:
    values = gram.mp_cdf(np.array([0.0, 1.0, 4.0]))
    if abs(values[0]) > 1e-15 or abs(values[2] - 1.0) > 1e-15 or not 0.6 < values[1] < 0.62:
        raise AssertionError(values)


def synthetic_record() -> dict[str, Any]:
    """A constructed record on which every prediction holds."""

    def stats(mean: float) -> dict[str, float]:
        return {"mean": mean, "se": 0.01}

    sampled: list[dict[str, Any]] = []
    for dim in (16, 1024):
        sampled.append(
            {
                "dim": dim,
                "algebra": "cayley-dickson",
                "max_abs_odd_central_moment": 0.0,
                "z_m3_exact": 0.5,
                "z_m4_h4": 0.5,
                "m3": stats(4.9),
                "m4": stats(13.5),
                "lambda_max": stats(4.0),
                "ks_marchenko_pastur": 0.01,
                "max_quad_gap": 0.0,
            }
        )
        sampled.append(
            {"dim": dim, "algebra": "untwisted group algebra", "ks_marchenko_pastur": 0.2, "ks_control_law": 0.01}
        )
    return {
        "third_moment_exact": [{"dim": d, "moment": str(gram.closed_m3(d))} for d in (8, 16, 32, 256)],
        "fourth_moment_exact": [
            {"dim": 16, "moment": str(gram.h4_m4(16)), "crossing_part": "-3"},
            {"dim": 32, "moment": str(gram.h4_m4(32)), "crossing_part": "-2"},
        ],
        "sampled": sampled,
        "edge": [
            {
                "lambda_max": stats(4.3),
                "m4": stats(14.0),
                "gap_below_top_block": stats(0.2),
                "top_block_spread": stats(0.0),
            },
            {
                "lambda_max": stats(4.5),
                "m4": stats(14.1),
                "gap_below_top_block": stats(0.3),
                "top_block_spread": stats(0.0),
            },
        ],
        "sign_map": [{"dim": d} for d in gram.SIGN_DIMS],
    }


def test_verdicts_on_a_constructed_record() -> None:
    """Every verdict holds on the fixture, and each perturbation fails exactly its own verdict; the retained record is
    checked by the --check gate, which recomputes the verdicts from the stored values."""
    if not all(gram.verdicts(synthetic_record()).values()):
        raise AssertionError(gram.verdicts(synthetic_record()))
    perturbations = {
        "F2_ks_1024": lambda r: r["sampled"][2].update(ks_marchenko_pastur=0.05),
        "stage5_e3_crossing_falls": lambda r: r["fourth_moment_exact"][1].update(crossing_part="-4"),
        "stage5_e4_isolated_top_block": lambda r: r["edge"][1]["gap_below_top_block"].update(mean=0.01),
        "stage4_e1_rises_to_4096": lambda r: r["edge"][1]["lambda_max"].update(mean=4.2),
    }
    for key, change in perturbations.items():
        record = synthetic_record()
        change(record)
        failed = [name for name, held in gram.verdicts(record).items() if not held]
        if failed != [key]:
            raise AssertionError((key, failed))


def test_dense_oracle_matches_the_pairing_sum_at_sixteen() -> None:
    """E tr M^3 by dense matrix words over the 15 pairings. Moving the transposes to the odd positions leaves the trace
    unchanged by cyclicity, so the control drops them: E tr L_a^6 differs."""
    expected = gram.exact_moments((16,), twisted=True, order=3)[0]["gaussian_moment"]
    if expected != 172800 or gram.dense_oracle(16, True) != expected:
        raise AssertionError(expected)
    if gram.dense_oracle(16, False) == expected:
        raise AssertionError("the oracle misses the transposes")


def test_kolmogorov_location_and_crossing_count() -> None:
    values = np.array([0.1, 0.2, 0.9])
    distance, at = gram.kolmogorov_at(values, values)
    if abs(distance - 7 / 15) > 1e-12 or at != 0.2:
        raise AssertionError((distance, at))
    if (
        sum(not gram.crossing(p) for p in gram.PAIRINGS[4]) != 14
        or sum(not gram.crossing(p) for p in gram.PAIRINGS[3]) != 5
    ):
        raise AssertionError("noncrossing pairing counts are Catalan numbers")


def test_compare_rejects_a_bool_for_a_number() -> None:
    try:
        gram.compare(1.0, True)
    except RuntimeError:
        return
    raise AssertionError("compare accepted a bool for a float")
