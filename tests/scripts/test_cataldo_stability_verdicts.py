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


def test_classify_branches() -> None:
    nominal = csv_.NOMINAL
    grow = spectra(*([[SLOPE[0], -1.0]] * 4))
    check(csv_.classify(grow, nominal)[0] == csv_.GROWING)
    none = spectra(*([[-1e-12, -1.0]] * 4))
    check(csv_.classify(none, nominal)[0] == csv_.NONE)
    pair = [-1.6577 + 0.1767j, -1.6577 - 0.1767j, -3.0]
    check(csv_.classify(spectra(pair, pair, pair, pair), nominal)[0] == csv_.MATCHED)
    near = [-0.19 + 7.7e-4j, -0.19 - 7.7e-4j, -3.0]
    check(csv_.classify(spectra([-3.0], [-3.0], near, near), nominal)[0] == csv_.UNMATCHED)
    ill = spectra([10.0, -1.0], [40.0, -1.0], [10.0, -1.0], [40.0, -1.0])
    check(csv_.classify(ill, nominal)[0] == csv_.ILL)
    positive = spectra([74.29, -1.0], [74.48, -1.0], [73.51, -1.0], [74.29, -1.0])
    check(csv_.classify(positive, nominal)[0] == csv_.POSITIVE)


def test_margin_refuses_a_verdict_near_a_threshold() -> None:
    refused("the verdict moves", lambda: csv_.row_digest(spectra(*([[1.05e-6, -1.0]] * 4)), "near floor"))
    near_count = [-0.19 + 1.05e-6j, -0.19 - 1.05e-6j, -3.0]
    refused("the verdict moves", lambda: csv_.row_digest(spectra([-3.0], [-3.0], near_count, near_count), "near cut"))


def test_identity_sized_move_keeps_the_digest() -> None:
    base = spectra([SLOPE[0], -1.0], [SLOPE[1], -1.0], [SLOPE[2], -1.0], [SLOPE[3], -1.0])
    digest = csv_.row_digest(base, "slope")
    check(digest == {"verdict": csv_.GROWING, "s2": "2.220", "growth_time": "0.6712"}, str(digest))
    moved = {k: (lo * (1 + 1e-10), hi * (1 - 1e-10)) for k, (lo, hi) in base.items()}
    check(csv_.row_digest(moved, "slope") == digest)


def test_retained_record_validates_and_holds_no_float() -> None:
    record = retained()
    csv_.validate(record)

    def walk(value: Any) -> None:
        check(not isinstance(value, float), f"float in the record: {value}")
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(record)
    verdicts = {f"{r['omega']}:{r['closure']}": r["verdict"] for r in record["search"] + record["closure_probe"]}
    check(verdicts["3:stiff:4"] == csv_.UNMATCHED and verdicts["3:stiff:10"] == csv_.MATCHED, str(verdicts))
    check(record["rule"]["verdict_margin"] == str(csv_.MARGIN) and record["rule"]["edge"] == str(csv_.EDGE))
