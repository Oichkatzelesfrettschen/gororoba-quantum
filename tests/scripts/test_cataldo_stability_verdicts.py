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
    # The fast root converges only inside the margin; the verdict stays growing while its eigenvalue changes.
    fine = [2.2197, 1.234]
    coarse = [2.2197 * (1 - 0.002 + 1e-10), 1.234]
    rows = spectra(coarse, fine, coarse, fine)
    check(csv_.classify_nominal(rows)[0] == csv_.GROWING)
    refused("the verdict moves", lambda: csv_.row_digest(rows, "selected"))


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
