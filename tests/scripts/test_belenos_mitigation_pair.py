"""The Belenos mitigation pair: its frozen requests and the reading of k."""

from __future__ import annotations

import functools
import json
import math
import sys
from pathlib import Path
from typing import Any

import belenos_input_override as base
import belenos_mitigation_pair as case
import numpy as np
import pytest

import qrng_seeds

sys.path.insert(0, str(case.ROOT / "docs/evidence/belenos-mitigation-pair"))
import drift_and_noise as simulation  # noqa: E402

SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#7"


@functools.cache
def simulation_seed() -> int:
    return int(qrng_seeds.resolve(SEED)[0])


def test_the_arms_differ_by_the_mitigations_key_and_match_the_override_settings() -> None:
    before, empty, after = (json.loads(case.documents(job)["cases.json"]) for job in case.JOBS)
    if empty["mitigations"] != [] or "mitigations" in before or "mitigations" in after:
        raise AssertionError("the arms carry the wrong mitigation policy")
    if not empty["settings"] == before["settings"] == after["settings"] == base.rows("override"):
        raise AssertionError("the settings differ from the input-override job")
    if case.documents("empty")["circuit.json"] != base.documents("override")["circuit.json"]:
        raise AssertionError("the circuit differs")


@pytest.mark.parametrize("k", [0.0, 1.0])
def test_fit_returns_the_exponent_with_an_intercept_per_mesh(k: float) -> None:
    out = (100.0, 110.0, 120.0, 130.0)
    cells = [(m, m * 0.3 - k * math.log(t), 0.02, math.log(t)) for m in range(2) for t in out]
    found, error = case.fit(cells)
    if found != pytest.approx(k, abs=1e-9) or not 0 < error < 1:
        raise AssertionError((found, error))


@pytest.mark.parametrize(
    ("k", "error", "wanted"),
    [
        (1.0, 0.06, "divides"),
        (0.05, 0.06, "does not divide"),
        (0.5, 0.06, "another processing"),
        (2.0, 0.06, "another processing"),
        (1.0, 0.13, "not read"),
    ],
)
def test_readings(k: float, error: float, wanted: str) -> None:
    if case.reading(k, error) != wanted:
        raise AssertionError((k, error, case.reading(k, error)))


def of_november(order: tuple[int, int, int], **change: Any) -> dict[str, Any]:
    """The reading of the retained jobs of 2026-11-28, of which job 1 sent [] and jobs 0 and 2 the default."""
    retained = case.retained_module()
    rows = [retained.entries(retained.QD / retained.OFFCONE.format(n)) for n in order]
    heads = [{"verdicts": ["pass"] * 6, "first_judged": 0, "mesh_sha256": {"1": ["a"]}, "void": []} for _ in order]
    job = change.get("job", 2)
    plans = [np.array(retained.t_out(retained.OFFCONE.format(0))) for _ in order]
    if "mesh" in change:
        heads[job]["mesh_sha256"] = {"1": change["mesh"]}
    if "verdict" in change:
        heads[job]["verdicts"] = change["verdict"]
        heads[job]["first_judged"] = change.get("first", 0)
    if "void" in change:
        heads[job]["void"] = change["void"]
    mode, factor = change.get("t_out", (21, 1.0))
    plans[job][mode] *= factor
    return case.judge(heads, rows, plans, ["500c4fab"])


def test_the_three_jobs_of_november_read_as_the_division_they_hold() -> None:
    found = of_november((0, 1, 2))
    if found["reading"] != "divides" or abs(float(found["drift"])) > 0.2:
        raise AssertionError(found)


def test_a_jump_between_the_outer_jobs_is_not_read() -> None:
    # The [] job in the place of an outer job stands for a drift as large as the division, one way and the other.
    for order in ((1, 0, 2), (0, 2, 1)):
        found = of_november(order)
        if found["reading"] != "not read":
            raise AssertionError((order, found))


PASS = ["pass"] * 6


@pytest.mark.parametrize("job", [0, 1, 2])
@pytest.mark.parametrize(
    "change",
    [
        {"mesh": ["b"]},
        {"mesh": ["a", "b"]},
        *({"t_out": (mode, factor)} for mode in case.MODES_FITTED for factor in (0.985, 1.015)),
        {"verdict": ["void", *PASS[1:]]},
        {"verdict": ["pass", "fail", *PASS[2:]]},
        {"verdict": ["fail", "fail", "intermediate", *PASS[3:]], "first": 2},
        {"void": ["the job ended error"]},
    ],
)
def test_each_job_can_void_the_reading(job: int, change: dict[str, Any]) -> None:
    found = of_november((0, 1, 2), job=job, **change)
    if found["reading"] != "void" or len(found["void"]) != 1:
        raise AssertionError(found)


def test_a_bad_opening_leaves_every_job_and_voids_nothing() -> None:
    found = of_november((0, 1, 2), job=2, verdict=["fail", "fail", *PASS[2:]], first=2)
    if found["reading"] != "divides":
        raise AssertionError(found)


@pytest.mark.parametrize(
    ("k", "error", "drift"),
    [
        (1.0, 0.06, 0.51),
        (1.0, 0.06, -0.51),
        (0.75, 0.06, 0.3),
        (1.15, 0.06, 0.4),
        (math.nan, 0.06, 0.0),
        (1.0, math.nan, 0.0),
    ],
)
def test_what_the_bands_cannot_hold_is_not_read(k: float, error: float, drift: float) -> None:
    if case.reading(k, error, drift) != "not read":
        raise AssertionError((k, error, drift, case.reading(k, error, drift)))


def test_a_drift_or_a_noisy_job_seldom_gives_the_wrong_band() -> None:
    items = [
        (simulation_seed(), "2026-12-28", truth, drift, place, noise, 0.0)
        for truth in simulation.BANDS
        for drift, place, noise in ((0.35, 0.0, (1, 1, 1)), (1.2, 0.75, (1, 1, 1)), (0.0, 0.5, (1, 3, 1)))
    ]
    worst = max(simulation.rates(item)[0] for item in items)
    if worst > 0.04:
        raise AssertionError(worst)


def test_the_simulation_fits_as_the_reading_does() -> None:
    # Both on the retained jobs of November, whose arms differ in size.
    retained = case.retained_module()
    jobs = [retained.entries(retained.QD / retained.OFFCONE.format(n)) for n in range(3)]
    name, modes = "500c4fab", list(case.MODES_FITTED)
    before, empty, after = (retained.each_share([r for r in rows if r["mesh"] == name])[:, modes] for rows in jobs)
    out = np.array(retained.t_out(retained.OFFCONE.format(0)))
    first, second = np.concatenate([before, after]), empty[:3]
    trimmed = [r for r in jobs[1] if r["mesh"] == name][:3]
    k, error, _ = case.fit_pair(jobs[0] + jobs[2], trimmed, [name], out)
    twice = np.stack([first, first])[None], np.stack([second, second])[None]
    same, narrower = simulation.fitted(twice[0], twice[1], case.mode_scatter(), np.log(out[modes]))
    # Two equal meshes halve the variance. The reading pools counts and the simulation shares, hence 0.02.
    if abs(k - same[0]) > 0.02 or error != pytest.approx(narrower[0] * math.sqrt(2), rel=1e-6):
        raise AssertionError((k, same, error, narrower))


def test_november_keeps_its_figures() -> None:
    found = of_november((0, 1, 2))
    if (found["k"], found["standard_error"], found["drift"]) != ("0.951", "0.069", "-0.026"):
        raise AssertionError(found)
    # The plan of the first job is the one that the fit uses, and the opening settings leave the fit when they fail.
    if of_november((0, 1, 2), job=1, t_out=(21, 1.009))["k"] != "0.951":
        raise AssertionError("the fit follows a later plan")
    if of_november((0, 1, 2), job=1, verdict=["fail", "fail", *PASS[2:]], first=2)["k"] == "0.951":
        raise AssertionError("the opening settings stay in the fit")


@pytest.mark.parametrize("fault", ["missing", "samples"])
def test_a_job_with_other_counts_is_void(monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    import qd_belenos_cone as cone
    import qd_belenos_mesh as mesh

    entries = mesh.raw_result(RUN)["results_list"]
    if fault == "missing":
        monkeypatch.setattr(mesh, "raw_result", lambda _: {"results_list": entries[:5]})
        wanted = ["5 settings served"]
    else:
        monkeypatch.setattr(cone, "entry_problems", lambda entry, *_: ["count"] if entry is entries[2] else [])
        monkeypatch.setattr(mesh, "raw_result", lambda _: {"results_list": entries})
        wanted = ["['count']"]
    if case.head_of(RUN)["void"] != wanted:
        raise AssertionError(case.head_of(RUN))


def test_a_noisier_arm_widens_the_error() -> None:
    retained = case.retained_module()
    run = case.SCATTER_RUNS[-1][0]
    rows = retained.entries(run)
    out = np.array(retained.t_out(str(run)))
    quiet = case.fit_pair(rows, rows, retained.MESHES, out)[1]
    noisy = []
    for n, row in enumerate(rows):
        counts = row["counts"].copy()
        counts[20] *= 1 + 0.1 * (n // 2 - 1)
        noisy.append({**row, "counts": counts})
    if case.fit_pair(rows, noisy, retained.MESHES, out)[1] < 1.3 * quiet:
        raise AssertionError("the error ignores the scatter of the arm")


RUN = case.SCATTER_RUNS[-1][0]


@pytest.mark.parametrize(
    ("opening", "first", "void"),
    [(0.3, 2, []), (0.9, 2, []), (None, 0, ["a setting outside the pass band"])],
)
def test_the_opening_setting_leaves_unless_its_mesh_is_wrong(
    monkeypatch: pytest.MonkeyPatch, opening: float | None, first: int, void: list[str]
) -> None:
    import qd_belenos_cone as cone

    cells = cone.run_cells(RUN)
    monkeypatch.setattr(cone, "run_cells", lambda _: [{**cells[0], "tvd_cone_from_ideal": opening}, *cells[1:]])
    head = case.head_of(RUN)
    plan = np.ones(24)
    if head["first_judged"] != first or case.problems([head], [plan]) != void:
        raise AssertionError(head)


def test_a_mesh_that_changes_within_a_job_voids_it(monkeypatch: pytest.MonkeyPatch) -> None:
    import qd_belenos_cone as cone

    cells = cone.run_cells(RUN)
    other = {**cells[1], "mesh_sha256": cells[1]["mesh_sha256"][:8] + "0" * 56}
    monkeypatch.setattr(cone, "run_cells", lambda _: [cells[0], other, *cells[2:]])
    if case.problems([case.head_of(RUN)], [np.ones(24)]) != ["a mesh served differently"]:
        raise AssertionError("the change went unseen")


def a_plan(path: Path, factor: float = 1.0) -> Path:
    """The plan of the retained run, with t_out of mode 21 scaled."""
    perfs = json.loads((RUN / "submission.json").read_text(encoding="utf-8"))["perfs_at_plan"]
    perfs["Transmission per mode (%)"]["t_out"][21] *= factor
    path.write_text(json.dumps({"perfs_at_plan": perfs}), encoding="utf-8")
    return path


def test_the_next_job_goes_only_after_sound_ones(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(case, "read", lambda run, _: case.head_of(run))
    if "can go" not in case.next_job([RUN], a_plan(tmp_path / "same.json")):
        raise AssertionError("a sound job stopped the series")
    with pytest.raises(SystemExit, match="t_out moved"):
        case.next_job([RUN], a_plan(tmp_path / "moved.json", 1.02))
    failed = tmp_path / "failed"
    failed.mkdir()
    (failed / "submission.json").write_bytes((RUN / "submission.json").read_bytes())
    for status in ("error", "canceled"):
        (failed / "results.json").write_text(json.dumps({"status": {"status": status}}), encoding="utf-8")
        with pytest.raises(SystemExit, match=f"void: the job ended {status}: send no further job"):
            case.next_job([RUN, failed], a_plan(tmp_path / "next.json"))


def test_the_gate_refuses_a_day_with_too_little_spread(tmp_path: Path) -> None:
    perfs: dict[str, Any] = {"Transmission per mode (%)": {"t_out": [100.0] * 24}}
    path = tmp_path / "plan.json"
    for spread, passes in (
        ((102.26, 123.32, 109.36, 98.87), True),
        ((94.2, 107.7, 115.1, 104.5), False),
        ((106.10, 117.42, 129.87, 117.03), False),
    ):
        perfs["Transmission per mode (%)"]["t_out"][20:] = spread
        path.write_text(json.dumps({"perfs_at_plan": perfs}), encoding="utf-8")
        if passes:
            case.gate(path)
        else:
            with pytest.raises(SystemExit):
                case.gate(path)


def test_a_retained_job_of_the_same_shape_reads_without_a_void() -> None:
    run = case.SCATTER_RUNS[-1][0]
    head = case.head_of(run)
    if head["void"] or len(head["verdicts"]) != 6 or sorted(map(len, head["mesh_sha256"].values())) != [1, 1]:
        raise AssertionError(head)


def test_a_failed_job_stops_the_series(tmp_path: Path) -> None:
    (tmp_path / "results.json").write_text(json.dumps({"status": {"status": "error"}}), encoding="utf-8")
    head = case.head_of(tmp_path)
    plan = np.ones(24)
    if case.problems([case.head_of(RUN), head], [plan, plan]) != ["the job ended error"]:
        raise AssertionError(head)
