"""Bounded checks of the Hessian-law record script: the law, the verdict flags and the replay comparator."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_alternativity_hessian_law as law  # noqa: E402
from cd_left_gram_spectrum import table_for  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def check(condition: bool) -> None:
    if not condition:
        raise AssertionError("a check failed")


def row(**changes: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "dim": 128,
        "bound": "1368",
        "starts": 2,
        "reach_bound": 2,
        "excess_within_cap": True,
        "predicted_lowest": -5440.0,
        "law_within_tol": True,
        "null_counts": {"11": 2},
        "top_within_tol": True,
        "observed": {"max_excess": 0.0, "max_law_deviation": 2e-11, "top_max": 1e-5},
    }
    return {**base, **changes}


def test_law_values_at_every_level() -> None:
    expect([law.law(d) for d in (16, 32, 64, 128, 256)], [-64.0, -320.0, -1344.0, -5440.0, -21824.0])


def test_control_maximizer_at_sixteen_has_the_law_and_nullity_eleven() -> None:
    item = law.hessian_item((16, law.draw(16, 1)[0]))
    check(item["reached"])
    check(abs(item["lowest"] + 64.0) <= 1e-6 * 64.0)
    expect(item["null"], 11)


def test_unpolished_start_is_below_the_bound() -> None:
    value, _ = law.moment.value_and_gradient(law.draw(16, 1)[0], table_for(16).astype(np.float64))
    check(abs(value - 24.0) > 1e-3)


@pytest.mark.parametrize(
    "changes",
    [
        {"reach_bound": 1},
        {"excess_within_cap": False},
        {"law_within_tol": False},
        {"null_counts": {"10": 2}},
        {"top_within_tol": False},
    ],
)
def test_verdicts_reject_each_broken_flag(changes: dict[str, Any]) -> None:
    check(all(law.verdicts({"hessian": [row()]}).values()))
    check(not all(law.verdicts({"hessian": [row(**changes)]}).values()))


def test_verdicts_reject_an_empty_record() -> None:
    check(not any(law.verdicts({"hessian": []}).values()))


def test_replay_ignores_observations_and_rejects_flags_and_shape() -> None:
    base = {"hessian": [row()], "platform": {"cpu_model": "a"}}
    noisy = row(observed={"max_excess": 1e-13, "max_law_deviation": 9e-11, "top_max": 2e-5})
    law.compare({"hessian": [noisy], "platform": {"cpu_model": "b"}}, base)
    for bad in (
        row(law_within_tol=False),
        row(observed=None),
        row(observed={"max_excess": 0.0}),
        row(predicted_lowest=-5439.0),
    ):
        with pytest.raises(SystemExit):
            law.compare({"hessian": [bad], "platform": {"cpu_model": "a"}}, base)
