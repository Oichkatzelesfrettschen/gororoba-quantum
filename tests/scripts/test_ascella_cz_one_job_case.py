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
    for s in range(case.SEEDS):
        part = [r["setting"] for r in rows if r.get("seed_index") == s + 1]
        if sorted(part) != sorted(r["name"] for r in ens.base_settings()):
            raise AssertionError(f"round {s} does not hold every setting once")
    if [k for k, r in enumerate(rows) if r["role"] == "anchor"] != list(range(2, 60, 5)):
        raise AssertionError("the anchors are not in the middle of every five settings")
    anchors = {(r["setting"], r["compilation_seed"]) for r in rows if r["role"] == "anchor"}
    if anchors != {(name, row["seed"]) for name, row in case.november().items()}:
        raise AssertionError(anchors)
    if {row["seed"] for row in case.november().values()} & set(seeds):
        raise AssertionError("a new seed repeats an anchor's")


@pytest.mark.parametrize(
    ("anchors", "ensemble", "ratio", "wanted"),
    [
        ([0.5] * 4, [0.5] * 8, 9.0, "no mesh dependence seen"),
        ([0.5] * 4, [0.0001, 0.0001, *[0.5] * 6], 2.5, "the serving mesh sets the outcomes"),
        ([0.0001] * 4, [0.0001, 0.0001, *[0.5] * 6], 2.5, "the serving mesh sets the outcomes"),
        ([0.5] * 4, [0.0001, 0.0001, *[0.5] * 6], 2.4, "undecided"),
        ([0.5] * 4, [0.0001, *[0.5] * 7], 9.0, "undecided"),
        ([0.0001, 0.5, 0.5, 0.5], [0.5] * 8, 0.5, "undecided"),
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
        ((0.0, 0.06), "undecided"),
    ],
)
def test_synthetic_runs_read_as_they_were_made(
    monkeypatch: pytest.MonkeyPatch, changes: tuple[float, float], wanted: str
) -> None:
    monkeypatch.setattr(ens, "MC_TABLES", 5000)
    found = case.summarize(tallies(*changes), 0, "completed", 88.0)
    if found["reading"] != wanted:
        raise AssertionError(found)


def test_one_bad_iteration_does_not_read_as_a_mesh_effect(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ens, "MC_TABLES", 5000)
    rows = tallies()
    rows[0]["eligible"] = [500, 500, 500, 500]
    found = case.summarize(rows, 0, "completed", 88.0)
    if found["reading"] != "undecided" or found["scatter_ratio"] >= case.SCATTER_RATIO:
        raise AssertionError(found)


@pytest.mark.parametrize(
    ("same_mesh", "hom", "wanted"),
    [
        (False, 88.0, "another mesh: no comparison"),
        (True, 86.9, "another photon quality: no comparison"),
        (True, None, "another photon quality: no comparison"),
    ],
)
def test_the_weeks_are_compared_on_one_mesh_and_photon_quality(
    monkeypatch: pytest.MonkeyPatch, same_mesh: bool, hom: float | None, wanted: str
) -> None:
    monkeypatch.setattr(ens, "MC_TABLES", 1000)
    found = case.summarize(tallies(same_mesh_as_november=same_mesh), 0, "completed", hom)
    if {row["reading"] for row in found["weeks"].values()} != {wanted}:
        raise AssertionError(found["weeks"])


def test_the_live_figures_of_a_plan_are_held_to_the_floor_and_the_cut() -> None:
    perfs = ens.read_perfs()
    if not case.admit(perfs).startswith("admitted"):
        raise AssertionError("the stored read is refused")
    with pytest.raises(RuntimeError, match="below the floor"):
        case.admit({**perfs, "HOM (%)": 84.9})
    with pytest.raises(RuntimeError, match="shot cap"):
        case.admit({**perfs, "Transmittance (%)": 4.5})


def test_incomplete_runs_and_split_anchors_stay_undecided() -> None:
    rows = tallies()
    split = [dict(r) for r in rows]
    next(r for r in split if r["role"] == "anchor")["digest"] = "elsewhere"
    small = [dict(r) for r in rows]
    small[10]["eligible"] = [100, 0, 0, 0]
    cases = ((rows, 1, "completed"), (rows, 0, "error"), (small, 0, "completed"), (split, 0, "completed"))
    for run, missing, status in cases:
        if not case.summarize(run, missing, status, 88.0)["reading"].startswith("undecided: "):
            raise AssertionError((missing, status))
