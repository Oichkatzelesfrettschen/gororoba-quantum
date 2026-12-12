"""Contracts for scripts/cataldo_stability_verdicts.py: the figure rule, the decision transcription and the margin.

The spectra below are short fixed arrays, so every test runs in milliseconds. The replay of the whole search is the
record check of tests/test_cli_record_checks.py, and the full self-test is a gate of tests/test_cli_self_tests.py.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

import cataldo_stability_verdicts as csv_
import numpy as np
import pytest

RECORD = "docs/evidence/cataldo-wormhole/stability-verdicts.json"
# Re s^2 of the omega = 3 slope row on the four discretizations, as the design run printed them.
SLOPE = (2.2197053429600597, 2.2196907270049024, 2.2197519566827726, 2.219702491472641)


def check(condition: bool, message: str = "") -> None:
    if not condition:
        raise AssertionError(message)


def refused(reason: str, action: Any) -> None:
    with pytest.raises(RuntimeError, match=reason):
        action()


def spectra(
    lo2: Sequence[complex], hi2: Sequence[complex], lo4: Sequence[complex], hi4: Sequence[complex]
) -> dict[str, Any]:
    return {
        "2.0": (np.array(lo2, dtype=complex), np.array(hi2, dtype=complex)),
        "4.0": (np.array(lo4, dtype=complex), np.array(hi4, dtype=complex)),
    }


def conjugates(values: Sequence[complex]) -> list[complex]:
    return [w for v in values for w in (v, v.conjugate())]


def retained() -> dict[str, Any]:
    record: dict[str, Any] = json.loads((csv_.ROOT / RECORD).read_text(encoding="utf-8"))
    return record


def test_figures_of_the_slope_row() -> None:
    check(csv_.figures(list(SLOPE)) == "2.220")
    check(csv_.figures([1 / np.sqrt(v) for v in SLOPE]) == "0.6712")


def test_figures_refusals() -> None:
    refused("rounding end", lambda: csv_.figures([0.125]))
    refused("rounding end", lambda: csv_.figures([2.25 * (1 + 1e-12)]))
    refused("share no leading figure", lambda: csv_.figures([0.21, 0.79]))
    refused("non-finite", lambda: csv_.figures([float("nan")]))
    refused("zero value", lambda: csv_.figures([0.0]))


@pytest.mark.parametrize("decade", [0.1, 1.0, 10.0, -1.0, -10.0])
def test_figures_across_a_power_of_ten(decade: float) -> None:
    below, above = decade * (1 - 1e-10), decade * (1 + 1e-10)
    check(csv_.figures([below]) == csv_.figures([above]), f"{decade}: {csv_.figures([below])}")
    check(csv_.figures([below, above]) == csv_.figures([above]))


def test_rounding_interval_at_a_power_of_ten() -> None:
    from decimal import Decimal

    text, low, high = csv_.rounded(Decimal("0.99996"), 4)
    check((str(text), str(low), str(high)) == ("1.000", "0.99995", "1.0005"), f"{(text, low, high)}")
    text, low, high = csv_.rounded(Decimal("-0.99996"), 4)
    check((str(text), str(low), str(high)) == ("-1.000", "-1.0005", "-0.99995"), f"{(text, low, high)}")


def test_classify_branches() -> None:
    grow = spectra(*([[SLOPE[0], -1.0]] * 4))
    check(csv_.classify_nominal(grow)[0] == csv_.GROWING)
    none = spectra(*([[-1e-12, -1.0]] * 4))
    check(csv_.classify_nominal(none)[0] == csv_.NONE)
    pair = conjugates([-1.6577 + 0.1767j]) + [-3.0]
    check(csv_.classify_nominal(spectra(pair, pair, pair, pair))[0] == csv_.MATCHED)
    near = conjugates([-0.19 + 7.7e-4j]) + [-3.0]
    check(csv_.classify_nominal(spectra([-3.0], [-3.0], near, near))[0] == csv_.UNMATCHED)
    ill = spectra([10.0, -1.0], [40.0, -1.0], [10.0, -1.0], [40.0, -1.0])
    check(csv_.classify_nominal(ill)[0] == csv_.ILL)
    disagree = spectra([2.0, -1.0], [2.0, -1.0], [1.5, -1.0], [1.5, -1.0])
    check(csv_.classify_nominal(disagree)[0] == csv_.DISAGREE)
    positive = spectra([74.29, -1.0], [74.48, -1.0], [73.51, -1.0], [74.29, -1.0])
    check(csv_.classify_nominal(positive)[0] == csv_.POSITIVE)


def test_classify_matches_the_four_fastest_pairs() -> None:
    # The fifth complex candidate of the first scale is the only one the second scale carries.
    first = conjugates([-0.5 + y * 1j for y in (0.09, 0.08, 0.07, 0.06, 0.05)])
    second = conjugates([-0.5 + 0.05j])
    check(csv_.classify_nominal(spectra(first, first, second, second))[0] == csv_.UNMATCHED)


def test_non_finite_spectrum_is_refused() -> None:
    refused("non-finite eigenvalue", lambda: csv_.row_digest(spectra(*([[float("nan"), -1.0]] * 4)), "nan"))


def test_margin_refuses_a_verdict_near_a_threshold() -> None:
    refused("the verdict moves", lambda: csv_.row_digest(spectra(*([[1.05e-6, -1.0]] * 4)), "near floor"))


def test_margin_refuses_two_thresholds_crossing_together() -> None:
    # Convergence at the first scale and the pair match both sit at 0.0021, past each cut alone.
    tail = conjugates([-0.7 + 0.001j])
    first_hi = conjugates([-0.25 + 0.0200j]) + tail
    first_lo = conjugates([-0.25 + 0.0221j]) + tail
    second = conjugates([-0.2479 + 0.0200j]) + tail
    rows = spectra(first_lo, first_hi, second, second)
    check(csv_.classify_nominal(rows)[0] == csv_.UNMATCHED)
    refused("the verdict moves", lambda: csv_.row_digest(rows, "joint"))


def test_margin_refuses_a_moved_deciding_eigenvalue() -> None:
    # Both leaders agree at the tightest agreement cut, while the fast root drops at the tightest convergence cut.
    rows = spectra([1.23846, 1.2332], [1.236, 1.234], [1.23846, 1.2332], [1.236, 1.234])
    check(csv_.classify_nominal(rows)[0] == csv_.GROWING)
    refused("the verdict moves", lambda: csv_.margin_verdict(rows, "selected"))


def test_headroom_refuses_a_distance_between_levels() -> None:
    # Convergence distances of 0.0019 and 0.00195 lie between the sampled levels 0.00182 and 0.002.
    fine = conjugates([-0.5 + y * 1j for y in (0.05, 0.06, 0.07, 0.08, 0.09)])
    coarse = [v + (0.00190 if abs(v.imag) == 0.05 else 0.00195) for v in fine]
    second = conjugates([-0.5 + 0.05j])
    refused("within the margin", lambda: csv_.row_digest(spectra(coarse, fine, second, second), "between levels"))


def test_headroom_refuses_unseparated_orderings() -> None:
    nearest_tie = spectra([2.0013, -1.0], [2.0013, -1.0], [2.0008, 2.0018 - 1e-10, -1.0], [2.0013, -1.0])
    refused("tie for nearest", lambda: csv_.row_digest(nearest_tie, "nearest"))
    level = conjugates([-3 + 1e-10 + 4j, -8 + 6j])
    refused("not ordered beyond the drift", lambda: csv_.row_digest(spectra(level, level, level, level), "pairs"))
    grow = [2.0, 2.0 - 1e-10 + 0.01j, 2.0 - 1e-10 - 0.01j, -1.0]
    refused("not separated", lambda: csv_.row_digest(spectra(grow, grow, grow, grow), "grow"))


def test_headroom_refuses_a_large_complex_value_at_the_floor() -> None:
    # A move of 1e-10 relative to |s^2| = 4000 moves Re(s^2) by 4e-7, across the growth floor.
    def pair(real: float, imag: float) -> list[complex]:
        return [complex(real, imag), complex(real, -imag)]

    rows = spectra(pair(1.2e-6, 4000), pair(3.6e-6, 8000), pair(2e-6, 4000), pair(6e-6, 8000))
    refused("within the margin", lambda: csv_.row_digest(rows, "large"))


def test_headroom_refuses_a_coarse_top_of_the_second_scale_at_the_floor() -> None:
    top = csv_.NOMINAL["floor"] / csv_.MARGIN * (1 - 5e-10)
    rest = [-1.0, -2.0, -3.0]
    rows = spectra(rest, rest, [top, -1.0, -2.0], rest)
    check(csv_.margin_grid_only(rows) == csv_.NONE, "the grid alone accepts the row")
    refused("of the coarse grid at the growth floor", lambda: csv_.row_digest(rows, "coarse top"))


def test_headroom_reads_the_converged_ordering_under_an_unconverged_top() -> None:
    near = [2.0, 2.0 - 1e-10 + 1j, 2.0 - 1e-10 - 1j, -1.0]
    rows = spectra(near, [4.0, *near], near, [4.0, *near])
    check(csv_.margin_grid_only(rows) == csv_.GROWING, "the grid alone accepts the row")
    refused("are not separated", lambda: csv_.row_digest(rows, "shielded"))


def test_headroom_matches_pairs_beyond_five_unconverged_candidates() -> None:
    # Five faster pairs that do not converge leave the converged pair in the loose set that the match check reads.
    # sqrt(-0.1 + 10j) has real part 2.2, above the 1.0 of sqrt(-3 + 4j), so the fast pairs rank first.
    fast = conjugates([-0.1 + y * 1j for y in (10.0, 11.0, 12.0, 13.0, 14.0)])
    slow = conjugates([-3.0 + 4j])
    # A match distance just past the loosest sampled level, inside the drift widening of the band.
    q = 2e-3 * csv_.MARGIN + 1e-9
    other = conjugates([-3.0 + 4j + q * 5])
    rows = spectra(slow, fast + slow, other, other)
    check(len(csv_.pair_list(csv_.loose_set(rows, "2.0"))) == 1, "the loose set keeps the converged pair alone")
    check(csv_.margin_grid_only(rows) == csv_.UNMATCHED, "the grid alone accepts the row")
    refused("within the margin.*pair match", lambda: csv_.row_digest(rows, "five fast pairs"))


def test_figures_refuses_a_value_within_its_drift_of_a_rounding_end() -> None:
    check(csv_.figures([0.17771], [1e-6]) == "0.1777", "a small drift moves the string")
    refused("within its drift", lambda: csv_.figures([0.17771], [5e-5]))


def test_non_finite_spectrum_is_refused_by_classify() -> None:
    refused("non-finite eigenvalue", lambda: csv_.classify_nominal(spectra(*([[float("nan"), -1.0]] * 4))))


def test_identity_sized_move_keeps_the_row() -> None:
    lo2, hi2, lo4, hi4 = ([v, -1.0, -3.0] for v in SLOPE)
    nominal = csv_.row_digest(spectra(lo2, hi2, lo4, hi4), "slope")
    check(nominal["verdict"] == csv_.GROWING and nominal["s2"] == "2.220", f"{nominal}")
    signs = (1, -1, -1, 1)
    tiny = [[x * (1 + sign * 1e-10) for x in row] for row, sign in zip((lo2, hi2, lo4, hi4), signs, strict=True)]
    check(csv_.row_digest(spectra(*tiny), "tiny")["s2"] == nominal["s2"])
    big = [[x * (1 + 1e-3) for x in row] for row in (lo2, hi2, lo4, hi4)]
    moved = csv_.row_digest(spectra(*big), "big")
    check(moved["verdict"] == csv_.GROWING and moved["s2"] != nominal["s2"], f"{moved}")


def test_retained_record_is_float_free_and_valid() -> None:
    record = retained()

    def walk(value: Any) -> None:
        check(not isinstance(value, float), f"float in the record: {value}")
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(record)
    csv_.validate(record)
