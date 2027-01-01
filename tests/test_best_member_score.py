"""The scorer of the best-member follow-up gives each verdict on records made for it."""

import sys
from pathlib import Path
from typing import Any

import pytest

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/injections-moving-sun"
sys.path.insert(0, str(HERE))

import best_member_score as bs  # noqa: E402


def stages(moving: int, same_state: int, off: bool = False) -> dict[str, Any]:
    """Of 64 bodies a chip 40 pass with the Sun at rest, MOVING and SAME_STATE of them with the Sun moving."""
    rows: list[dict[str, Any]] = []
    alarms: list[dict[str, Any]] = []
    for key in ("a", "b"):
        for test, kept in (("members", moving), ("same_state", same_state)):
            for arm, good in (("sun_at_rest", 40), ("sun_moving", kept)):
                rows += [
                    {"key": key, "arm": arm, "flux": 1.0, "test": test, "member": m, "p": 0.001 if m < good else 0.5}
                    for m in range(64)
                ]
        alarms += [{"key": key, "member": m, "score": 1.0, "p": 0.001 if m < 5 else 0.5} for m in range(1000)]
        alarms += [{"key": key, "member": None, "score": 1.0, "p": 0.5} for _ in range(64)]
    return {
        "control": {"control_rows_off": [["a"]] if off else []},
        "false-alarms": {"rows": alarms, "rejected": []},
        "peaks": {"rows": [{"p": 0.2}]},
        "power": {"rows": rows, "deciding_flux": {"a": 1.0, "b": 1.0}},
    }


def test_each_verdict() -> None:
    cases = (
        (stages(38, 2), "passes"),
        (stages(10, 2), "fails"),
        (stages(28, 2), "undecided"),
        (stages(38, 38), "no verdict (read alone: passes)"),
        (stages(38, 2, off=True), "no verdict (read alone: passes)"),
    )
    for given, want in cases:
        got = bs.score(given)["B4"][0]
        if got != want:
            raise AssertionError((got, want))


def test_second_look() -> None:
    def rows(moving: int, same_state: int) -> list[dict[str, Any]]:
        kept = {("members", "sun_moving"): moving, ("same_state", "sun_moving"): same_state}
        return [
            {
                "key": "73-1-4",
                "arm": a,
                "flux": 1.0,
                "test": t,
                "member": m,
                "best": m,
                "p": 0.001 if m < kept.get((t, a), 110) else 1.0,
            }
            for t in ("members", "same_state")
            for a in ("sun_at_rest", "sun_moving")
            for m in range(189)
        ]

    for given, want in ((rows(95, 9), "passes"), (rows(50, 9), "fails"), (rows(70, 9), "undecided")):
        got = bs.second_look(given)["C1"][0]
        if got != want:
            raise AssertionError((got, want))
    if not bs.second_look(rows(95, 100))["C1"][0].startswith("no verdict"):
        raise AssertionError


def test_arms_with_different_bodies_are_refused() -> None:
    given = stages(38, 2)
    given["power"]["rows"][0]["member"] = 64
    with pytest.raises(ValueError, match="different bodies"):
        bs.score(given)


def test_sweep_finds_a_loss_that_one_cut_hides() -> None:
    def row(arm: str, member: int, p: float) -> dict[str, Any]:
        return {"key": "a", "arm": arm, "flux": 1.0, "test": "members", "member": member, "p": p}

    rows = [row("sun_at_rest", m, 0.002) for m in range(40)] + [row("sun_moving", m, 0.009) for m in range(40)]
    limit, cut = bs.sweep(rows, "a", 1.0, 1.645)
    if bs.pairs(rows, "a", 1.0, "members")["loss"] != 0 or cut != 0.002 or limit < 1:
        raise AssertionError((limit, cut))
