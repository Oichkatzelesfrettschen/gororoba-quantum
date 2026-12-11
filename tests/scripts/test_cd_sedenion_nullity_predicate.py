"""Bounded checks of the sedenion nullity-predicate record script: controls, the right action and the verdicts."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_sedenion_nullity_predicate as record  # noqa: E402

import cd_core  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def check(condition: bool) -> None:
    if not condition:
        raise AssertionError("a check failed")


def vector(*indices: int) -> list[int]:
    out = [0] * record.DIM
    for i in indices:
        out[i] = 1
    return out


def test_controls_have_equal_left_and_right_nullity() -> None:
    expect(record.sample_item(vector(1, 10))[:2], (4, 4))
    expect(record.sample_item(vector(1))[:2], (0, 0))


def test_predicate_fails_when_one_condition_is_violated() -> None:
    expect(record.sample_item(vector(1, 10, 3))[2], False)
    expect(record.sample_item(vector(1, 10))[2], True)


def test_right_action_matches_the_exact_product() -> None:
    a = [(-1) ** i * (i % 3) for i in range(record.DIM)]
    v = [i - 7 for i in range(record.DIM)]
    image = [0] * record.DIM
    for index, value in enumerate(a):
        for column, (row, sign) in enumerate(record.right_action(record.DIM)[index]):
            image[row] += value * sign * v[column]
    expect(image, [int(x) for x in cd_core.cd_multiply_exact(record.DIM, v, a)])


def test_a_flipped_sign_removes_nullity_four() -> None:
    check(record.right_nullity(vector(1, 10), flip=(1, 3)) != 4)


def passing() -> dict[str, Any]:
    return {
        "controls": [
            {"control": "e1 + e10", "left_nullity": 4, "right_nullity": 4},
            {"control": "e1", "left_nullity": 0, "right_nullity": 0},
        ],
        "classes": [
            {
                "class": name,
                "samples": record.PER_CLASS,
                "predicate_true": record.PER_CLASS if name == "predicate_true" else 0,
                "conditions_held": record.held_pattern(name),
                "predicate_mismatches": 0,
                "right_differs_from_left": 0,
            }
            for name in record.CLASSES
        ],
    }


def with_class(name: str, **changes: Any) -> dict[str, Any]:
    good = passing()
    good["classes"] = [{**c, **changes} if c["class"] == name else c for c in good["classes"]]
    return good


@pytest.mark.parametrize(
    "mutated",
    [
        with_class("re_p_nonzero", predicate_mismatches=1),
        with_class("re_q_nonzero", right_differs_from_left=1),
        with_class("norm_differs", samples=1999),
        with_class("re_q_nonzero", conditions_held=[0, 2000, 2000, 2000]),
        with_class("predicate_true", predicate_true=0),
        with_class("not_orthogonal", predicate_true=1),
        {**passing(), "classes": [*passing()["classes"], passing()["classes"][1]]},
        {**passing(), "classes": passing()["classes"][:-1]},
        {**passing(), "classes": [passing()["classes"][1], passing()["classes"][0], *passing()["classes"][2:]]},
    ],
)
def test_verdicts_reject_a_broken_class(mutated: dict[str, Any]) -> None:
    check(all(record.verdicts(passing()).values()))
    check(not all(record.verdicts(mutated).values()))


def test_verdicts_reject_an_empty_record() -> None:
    bad = passing()
    bad["classes"] = []
    check(not all(record.verdicts(bad).values()))
