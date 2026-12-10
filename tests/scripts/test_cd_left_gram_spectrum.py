"""Tests of scripts/cd_left_gram_spectrum.py: pairings, two-blade spectra, exact moments and the retained record."""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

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


def test_retained_record_verdicts() -> None:
    record = json.loads(gram.RECORD.read_text(encoding="utf-8"))
    held = {key for key, value in record["verdicts"].items() if value}
    failed = {key for key, value in record["verdicts"].items() if not value}
    expected_failed = {
        "F2_ks_1024",
        "F2_lambda_max_1024",
        "F3_control_far_from_mp",
        "stage3_h4_every_enumerated_d",
    }
    if failed != expected_failed or "stage2_m3_256" not in held or gram.verdicts(record) != record["verdicts"]:
        raise AssertionError(failed)


def test_dense_oracle_matches_the_pairing_sum_at_sixteen() -> None:
    """E tr M^3 by dense matrix words over the 15 pairings. Moving the transposes to the odd positions leaves the trace
    unchanged by cyclicity, so the control drops them: E tr L_a^6 differs."""
    dim = 16
    table = gram.table_for(dim)
    eye = np.eye(dim)
    left = [gram.left_matrix(table, eye[i]) for i in range(dim)]

    def total(transposed: bool) -> int:
        out = 0.0
        for pairing in gram.PAIRINGS[3]:
            for labels in itertools.product(range(dim), repeat=3):
                word = eye
                for pos, label in enumerate(pairing):
                    mat = left[labels[label]]
                    word = word @ (mat.T if transposed and pos % 2 == 0 else mat)
                out += float(np.trace(word))
        return round(out)

    expected = gram.exact_moments((dim,), twisted=True, order=3)[0]["gaussian_moment"]
    if expected != 172800 or total(True) != expected:
        raise AssertionError(expected)
    if total(False) == expected:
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
