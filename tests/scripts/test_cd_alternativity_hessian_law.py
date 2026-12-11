"""Bounded checks of the Hessian-law record script: the law, the verdict flags and the replay comparator."""

from __future__ import annotations

import copy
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
    record = law.example_record()
    check(all(law.verdicts(record).values()))
    record["hessian"][0].update(changes)
    check(not all(law.verdicts(record).values()))


def test_verdicts_reject_an_empty_record() -> None:
    check(not any(law.verdicts({"hessian": []}).values()))


def test_example_record_is_consistent_and_passes() -> None:
    record = law.example_record()
    check(all(law.verdicts(record).values()))
    law.consistency(record)


@pytest.mark.parametrize(
    "edit_record",
    [
        lambda r: r["hessian"][0]["observed"].update(max_law_deviation=1.0),
        lambda r: r["hessian"][1]["observed"].update(max_excess=1.0),
        lambda r: r["hessian"][0]["observed"].update(top_max=1.0),
        lambda r: r["hessian"][0]["observed"].update(top_max=float("nan")),
        lambda r: r["lifts"][0]["observed"][0].update(e_d_ratio=999.0),
        lambda r: r["lifts"][1]["observed"][0].update(e_d_gradient=999.0),
        lambda r: r["lifts"][2]["observed"][0].update(e_1_gradient=0.0),
    ],
)
def test_stored_observations_must_agree_with_their_flags(edit_record: Any) -> None:
    record = law.example_record()
    edit_record(record)
    with pytest.raises(SystemExit):
        law.consistency(record)


@pytest.mark.parametrize(
    "edit_record",
    [lambda r: r["hessian"].pop(), lambda r: r["hessian"].append(copy.deepcopy(r["hessian"][0]))],
)
def test_verdicts_need_exactly_the_hessian_levels(edit_record: Any) -> None:
    record = law.example_record()
    edit_record(record)
    check(not all(law.verdicts(record).values()))


@pytest.mark.parametrize(
    "edit_record",
    [
        lambda r: r["hessian"][0].update(law_within_tol=False),
        lambda r: r["hessian"][0].update(observed=None),
        lambda r: r["hessian"][0].update(observed={"max_excess": 0.0}),
        lambda r: r["hessian"][0]["observed"].update(top_max=float("nan")),
        lambda r: r["hessian"][0]["observed"].update(top_max=True),
        lambda r: r["hessian"][0].update(predicted_lowest=-5439.0),
    ],
)
def test_replay_rejects_flag_and_shape_changes(edit_record: Any) -> None:
    base = law.example_record()
    changed = copy.deepcopy(base)
    edit_record(changed)
    with pytest.raises(SystemExit):
        law.compare(changed, base)


def test_replay_ignores_observation_numbers_and_platform() -> None:
    base = law.example_record()
    noisy = copy.deepcopy(base)
    noisy["hessian"][0]["observed"] = {"max_excess": 2e-13, "max_law_deviation": 9e-11, "top_max": 2e-5}
    noisy["platform"] = {"cpu_model": "b"}
    law.compare(noisy, base)
