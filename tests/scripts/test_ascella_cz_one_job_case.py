"""The one-job Ascella case: its request, its readings and its analysis on synthetic runs."""

from __future__ import annotations

import json
from typing import Any

import ascella_cz_ensemble_case as ens
import ascella_cz_one_job_case as case
import numpy as np
import pytest
import qd_platform

LAW = np.array([0.88, 0.04, 0.04, 0.04])
SURFACE = "docs/evidence/quandela/platform-surface-2026-12-22.json"
NOISIEST_SUBMISSION = "results/quandela/cases/ascella_associator_character/job-00/submission.json"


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
                "digest": (
                    f"mesh of seed {row['compilation_seed']}"
                    if not (anchor and same_mesh_as_november)
                    else case.november()[row["setting"]]["digest"]
                ),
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
    if [k // case.BLOCK for k, r in enumerate(rows) if r["role"] == "anchor"] != list(range(12)):
        raise AssertionError("a block of five settings does not hold one anchor")
    anchors = {(r["setting"], r["compilation_seed"]) for r in rows if r["role"] == "anchor"}
    if anchors != {(name, row["seed"]) for name, row in case.november().items()}:
        raise AssertionError(anchors)
    if {row["seed"] for row in case.november().values()} & set(seeds):
        raise AssertionError("a new seed repeats an anchor's")


TWO = [0.0001, 0.0001, *[0.5] * 6]


@pytest.mark.parametrize(
    ("anchors", "ensemble", "trimmed", "ratio", "wanted"),
    [
        ([0.5] * 4, [0.5] * 8, [0.5] * 8, 9.0, "no mesh dependence seen"),
        ([0.5] * 4, TWO, TWO, 1.5, "the serving mesh sets the outcomes"),
        ([0.0001] * 4, TWO, TWO, 1.5, "the serving mesh sets the outcomes"),
        ([0.5] * 4, TWO, TWO, 1.4, "undecided"),
        ([0.5] * 4, TWO, [0.5] * 8, 9.0, "undecided"),
        ([0.5] * 4, TWO, [0.0001, *[0.5] * 7], 9.0, "undecided"),
        ([0.0001, 0.5, 0.5, 0.5], [0.5] * 8, [0.5] * 8, 0.5, "undecided"),
        ([0.003] * 4, [0.002] * 8, [0.002] * 8, 9.0, "no mesh dependence seen"),
    ],
)
def test_the_reading_of_the_job(
    anchors: list[float], ensemble: list[float], trimmed: list[float], ratio: float, wanted: str
) -> None:
    drift, mesh, five = ({str(k): p for k, p in enumerate(values)} for values in (anchors, ensemble, trimmed))
    found = case.job_reading(drift, mesh, five, ratio)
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


def test_three_bad_iterations_do_not_read_as_a_mesh_effect(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ens, "MC_TABLES", 5000)
    rows = tallies()
    bad = {row["setting"]: k for k, row in enumerate(rows) if row["role"] == "ensemble"}
    for k in list(bad.values())[:3]:
        rows[k]["eligible"] = [500, 500, 500, 500]
    found = case.summarize(rows, 0, "completed", 88.0)
    if found["reading"] != "undecided" or min(found["mesh_p"].values()) > 0.001:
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


def test_seeds_that_return_one_mesh_carry_no_mesh_reading() -> None:
    rows = tallies(0.08)
    same = [row for row in rows if row["role"] == "ensemble" and row["setting"] == "in-0+-ZX"]
    for digest in (same[0]["digest"], None):
        same[1]["digest"] = digest
        found = case.summarize(rows, 0, "completed", 88.0)
        if not found["reading"].startswith("undecided: the seeds") or found["meshes"]["in-0+-ZX"] != 5:
            raise AssertionError(found)


def test_the_live_figures_of_a_plan_are_held_to_the_floor_and_the_cut() -> None:
    perfs = ens.read_perfs()
    if not case.admit(perfs).startswith("admitted"):
        raise AssertionError("the stored read is refused")
    with pytest.raises(RuntimeError, match="below the floor"):
        case.admit({**perfs, "HOM (%)": 84.9})
    with pytest.raises(RuntimeError, match="g2"):
        case.admit({**perfs, "g2 (%)": 35.0})
    with pytest.raises(RuntimeError, match="figures read"):
        case.admit({**perfs, "Clock (MHz)": -1.0})
    with pytest.raises(RuntimeError, match="shot cap"):
        case.admit({**perfs, "Transmittance (%)": 4.5})


def test_a_chip_with_many_dark_counts_is_refused() -> None:
    """The figures of qpu:ascella on 2026-12-22, in maintenance, with the mean dark count of the retained surface read
    on every detector: source and rate pass, and about half of the forecast outcomes are wrong."""
    surface = json.loads((case.ROOT / SURFACE).read_text(encoding="utf-8"))
    dark = [surface["platforms"][ens.PLATFORM]["numeric"]["perfs.Dark counts (detection/s)"]["mean"]] * 12
    perfs = {"Clock (MHz)": 13.33, "Dark counts (detection/s)": dark, "HOM (%)": 88.24, "Transmittance (%)": 4.84}
    if round(ens.eligible_floor("job-00", {**perfs, "g2 (%)": 2.5})) != 394:
        raise AssertionError("the forecast of eligible events moved")
    fractions = {f"{fraction:.2f}" for fraction in case.forecast_correct({**perfs, "g2 (%)": 2.5}).values()}
    if fractions != {"0.49", "0.63"}:
        raise AssertionError(fractions)
    with pytest.raises(RuntimeError, match="of the outcomes is correct, below"):
        case.admit({**perfs, "g2 (%)": 2.5})
    noisiest = json.loads((case.ROOT / NOISIEST_SUBMISSION).read_text(encoding="utf-8"))["perfs_at_plan"]
    if not case.admit(noisiest).startswith("admitted"):
        raise AssertionError("the stored submission with the largest dark count is refused")
    for dark_counts, refusal in (
        ([0.0] * 11, "dark counts read"),
        ([float("nan")] * 12, "dark counts read"),
        ([1e6] * 12, "dark clicks an attempt"),
    ):
        with pytest.raises(RuntimeError, match=refusal):
            case.admit({**ens.read_perfs(), "Dark counts (detection/s)": dark_counts})


@pytest.mark.audit
def test_every_stored_submission_clears_the_floors() -> None:
    """The least forecast fractions over the stored qpu:ascella submissions that state a transmittance."""
    reads: list[dict[str, Any]] = []
    largest = 0.0
    for path in sorted((case.ROOT / "results/quandela").rglob("submission.json")):
        submission = json.loads(path.read_text(encoding="utf-8"))
        perfs = submission.get("perfs_at_plan") or {}
        if submission.get("platform") != ens.PLATFORM:
            continue
        largest = max([largest, *perfs.get("Dark counts (detection/s)", [])])
        if "Transmittance (%)" in perfs and perfs not in reads:
            reads.append(perfs)
    noisiest = json.loads((case.ROOT / NOISIEST_SUBMISSION).read_text(encoding="utf-8"))["perfs_at_plan"]
    if largest != max(noisiest["Dark counts (detection/s)"]):
        raise AssertionError(
            f"a stored submission reads {largest} dark counts, more than the one the gate is tested on"
        )
    least = {"interference": 1.0, "other": 1.0}
    for perfs in reads:
        for name, fraction in case.forecast_correct(perfs).items():
            kind = "interference" if name in case.INTERFERING else "other"
            least[kind] = min(least[kind], fraction)
    if len(reads) != 21 or {k: f"{v:.4f}" for k, v in least.items()} != {"interference": "0.7374", "other": "0.9691"}:
        raise AssertionError(f"{len(reads)} reads give {least}")


def test_the_gate_reads_the_chip_after_the_plan(monkeypatch: pytest.MonkeyPatch) -> None:
    perfs = qd_platform.scrub(ens.read_perfs())
    planned = {"perfs_at_plan": perfs, "perfs_at_estimate": perfs}
    live = {"perfs": perfs, "specs": {"connected_input_modes": [0, 2, 4]}}
    monkeypatch.setattr(qd_platform, "get", lambda route: live)
    case.Gate()(planned)
    for change in (
        {"specs": {"connected_input_modes": [2, 4]}},
        {"perfs": {**perfs, "HOM (%)": 87.0}},
    ):
        monkeypatch.setattr(qd_platform, "get", lambda route, change=change: {**live, **change})
        with pytest.raises(qd_platform.PlatformError):
            case.Gate()(planned)
    with pytest.raises(qd_platform.PlatformError, match="moved during the plan"):
        case.Gate()({**planned, "perfs_at_estimate": {}})


def test_the_job_is_planned_and_sent_on_the_terms_of_the_manifest(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[Any, ...]] = []
    monkeypatch.setattr(case.Gate, "__call__", lambda self, planned: calls.append(("gate", planned)))

    def plan(*terms: Any) -> str:
        calls.append(("plan", *terms))
        return "planned"

    def submit(*terms: Any, verify: Any) -> dict[str, str]:
        calls.append(("submit", *terms, type(verify)))
        return {"job_id": "x"}

    monkeypatch.setattr(qd_platform, "plan", plan)
    monkeypatch.setattr(qd_platform, "submit", submit)
    policy = case.submission_policy()
    terms = (policy["credit_ceiling"], 217.0, 1.0, ("running",))
    case.send(None)
    case.send("the owner's words")
    wanted = [
        ("plan", case.CASE, ens.PLATFORM, *terms),
        ("gate", "planned"),
        ("submit", case.CASE, ens.PLATFORM, "the owner's words", *terms, case.Gate),
    ]
    if calls != wanted:
        raise AssertionError(calls)
    with pytest.raises(RuntimeError, match="approval"):
        case.send(" ")


def test_the_platform_refuses_the_case_without_its_gate() -> None:
    with pytest.raises(qd_platform.PlatformError, match="submits only through"):
        qd_platform.submit(case.CASE, ens.PLATFORM, "a test", 3.4, 217.0, 1.0)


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
