"""The one-job Ascella case: its request, its readings and its analysis on synthetic runs."""

from __future__ import annotations

from typing import Any

import ascella_cz_ensemble_case as ens
import ascella_cz_one_job_case as case
import numpy as np
import pytest

LAW = np.array([0.88, 0.04, 0.04, 0.04])


def tallies(mesh: float = 0.0, drift: float = 0.0, same_mesh_as_november: bool = True) -> list[dict[str, Any]]:
    """A run of expected counts with a small jitter, moved by `mesh` on odd seeds and by `drift` per position."""
    rows: list[dict[str, Any]] = []
    for row in case.schedule():
        anchor = row["role"] == "anchor"
        shift = drift * row["anchor_position"] if anchor else mesh * (row["seed_index"] % 2)
        correct = ens.correct_outcome(row)
        law = np.roll(LAW + shift * np.array([-1, 1, 0, 0]), correct)
        jitter = np.array([0, 9, -9, 0]) * ((row["anchor_position"] if anchor else row["seed_index"]) % 2)
        rows.append(
            {
                "setting": row["setting"],
                "role": row["role"],
                "seed_index": row.get("seed_index"),
                "correct_outcome": correct,
                "eligible": [int(n) for n in np.rint(law * 2000) + jitter],
                "samples": 4000,
                "shots": 200000,
                "digest": case.november()[row["setting"]]["digest"] if anchor and same_mesh_as_november else "other",
            }
        )
    return rows


def test_the_schedule_balances_seeds_and_keeps_the_seeds_of_november() -> None:
    rows = case.schedule()
    seeds = [r["compilation_seed"] for r in rows if r["role"] == "ensemble"]
    if len(rows) != 60 or len(set(seeds)) != 48:
        raise AssertionError("the job does not hold 48 distinct new seeds")
    for row in ens.base_settings():
        for segment in range(2):
            if sum(r["setting"] == row["name"] and r.get("segment") == segment for r in rows) != 3:
                raise AssertionError(f"{row['name']}: segment {segment}")
    anchors = {(r["setting"], r["compilation_seed"]) for r in rows if r["role"] == "anchor"}
    if anchors != {(name, row["seed"]) for name, row in case.november().items()}:
        raise AssertionError(anchors)
    if {row["seed"] for row in case.november().values()} & set(seeds):
        raise AssertionError("a new seed repeats an anchor's")


@pytest.mark.parametrize(
    ("anchors", "ensemble", "ratio", "wanted"),
    [
        ([0.5] * 4, [0.5] * 8, 9.0, "no mesh dependence seen"),
        ([0.5] * 4, [0.0001, *[0.5] * 7], 2.5, "the serving mesh sets the outcomes"),
        ([0.5] * 4, [0.0001, *[0.5] * 7], 2.4, "undecided: the anchors scatter as much"),
        ([0.0001, 0.5, 0.5, 0.5], [0.0001, *[0.5] * 7], 9.0, "undecided: the chip moved inside the job"),
        ([0.003] * 4, [0.002] * 8, 9.0, "no mesh dependence seen"),
    ],
)
def test_the_reading_of_the_job(anchors: list[float], ensemble: list[float], ratio: float, wanted: str) -> None:
    drift, mesh = ({str(k): p for k, p in enumerate(values)} for values in (anchors, ensemble))
    found = case.job_reading(drift, mesh, ratio)
    if found != wanted:
        raise AssertionError(found)


@pytest.mark.parametrize(
    ("changes", "wanted"),
    [
        ((0.0, 0.0), "no mesh dependence seen"),
        ((0.08, 0.0), "the serving mesh sets the outcomes"),
        ((0.08, 0.06), "undecided: the chip moved inside the job"),
    ],
)
def test_synthetic_runs_read_as_they_were_made(
    monkeypatch: pytest.MonkeyPatch, changes: tuple[float, float], wanted: str
) -> None:
    monkeypatch.setattr(ens, "MC_TABLES", 5000)
    found = case.summarize(tallies(*changes), 0, "completed")
    if found["reading"] != wanted:
        raise AssertionError(found)


def test_another_mesh_gives_no_comparison_with_november(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ens, "MC_TABLES", 1000)
    found = case.summarize(tallies(same_mesh_as_november=False), 0, "completed")
    if {row["reading"] for row in found["weeks"].values()} != {"another mesh: no comparison"}:
        raise AssertionError(found["weeks"])


def test_incomplete_runs_and_split_anchors_stay_undecided() -> None:
    rows = tallies()
    split = [dict(r) for r in rows]
    split[0]["digest"] = "elsewhere"
    small = [dict(r) for r in rows]
    small[10]["eligible"] = [100, 0, 0, 0]
    for run, missing, status in (
        (rows, 1, "completed"),
        (rows, 0, "error"),
        (small, 0, "completed"),
        (split, 0, "completed"),
    ):
        if not case.summarize(run, missing, status)["reading"].startswith("undecided"):
            raise AssertionError((missing, status))


@pytest.mark.audit
def test_the_retained_request_equals_the_builder() -> None:
    case.check()
