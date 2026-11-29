"""The hosted repeat enforces the frozen plan and preserves mismatch evidence."""

from __future__ import annotations

import importlib
import json
import shutil
from pathlib import Path
from typing import Any

import pytest


def test_ci_plan_checks_manifest_and_bounds(monkeypatch: pytest.MonkeyPatch) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    manifest = {"settings": [1]}
    monkeypatch.setattr(checker, "_reported_case", lambda *_, **__: ({}, manifest))
    plan: dict[str, Any] = {
        "cases_sha256": checker.context._sha(checker.context._json_bytes(manifest)),
        "platform": "qpu:ascella",
        "credit_ceiling": checker.context.CREDIT_CEILING,
        "admitted_statuses": ["available", "running"],
    }
    checker.check_plan(plan)
    for field, replacement in (
        ("cases_sha256", "changed"),
        ("platform", "qpu:belenos"),
        ("credit_ceiling", checker.context.CREDIT_CEILING + 1),
        ("admitted_statuses", ["calibration"]),
        ("admitted_statuses", ["available"]),
    ):
        altered = {**plan, field: replacement}
        with pytest.raises(ValueError, match="differs"):
            checker.check_plan(altered)


def test_ci_result_refuses_a_path_outside_run_inventory(tmp_path: Path) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    with pytest.raises(ValueError):
        checker.check_result(tmp_path)


def test_timestamped_ci_run_keeps_the_frozen_campaign_run_identity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    original_run = checker.repeat.RUN
    run = tmp_path / "results/quandela/runs/timestamped-repeat"
    run.mkdir(parents=True)
    (run / "results.json").write_text("{}", encoding="utf-8")
    bundle = tmp_path / checker.repeat.BUNDLE
    bundle.mkdir(parents=True)
    (bundle / checker.SUCCESSOR_CAMPAIGN).write_text("{}", encoding="utf-8")
    monkeypatch.setattr(checker.repeat, "ROOT", tmp_path)
    monkeypatch.setattr(checker, "_reported_case", lambda *_, **__: ({"baseline_start_unix": 0}, {}))
    monkeypatch.setattr(checker.repeat.qd, "load_case", lambda _: ({}, None, None))
    monkeypatch.setattr(checker.context, "read_run", lambda _: ({"start_time": 86_400}, [{"name": "setting"}]))
    monkeypatch.setattr(checker.context, "ordered_map", lambda *args, **kwargs: [{"matched_mesh": True}] * 5)
    monkeypatch.setattr(checker, "validate_registration", lambda *args: None)
    checker.check_result(run)
    if checker.repeat.RUN != original_run:
        raise AssertionError("the frozen run identity changed to the scheduler's result path")


@pytest.mark.parametrize("retained", [False, True])
def test_only_a_retained_analysis_replays_against_frozen_producers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, retained: bool
) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    run = tmp_path / "results/quandela/runs/scheduled-repeat"
    run.mkdir(parents=True)
    (run / "results.json").write_text("{}", encoding="utf-8")
    if retained:
        (run / "day-repeat-analysis.json").write_text("{}", encoding="utf-8")
    bundle = tmp_path / checker.repeat.BUNDLE
    bundle.mkdir(parents=True)
    (bundle / checker.SUCCESSOR_CAMPAIGN).write_text("{}", encoding="utf-8")
    seen: list[bool] = []

    def reported(_: Path, *, live_producers: bool) -> tuple[dict[str, Any], dict[str, Any]]:
        seen.append(live_producers)
        return {"baseline_start_unix": 0}, {}

    monkeypatch.setattr(checker.repeat, "ROOT", tmp_path)
    monkeypatch.setattr(checker, "_reported_case", reported)
    monkeypatch.setattr(checker.repeat.qd, "load_case", lambda _: ({}, None, None))
    monkeypatch.setattr(checker.context, "read_run", lambda _: ({"start_time": 86_400}, [{"name": "setting"}]))
    monkeypatch.setattr(checker.context, "ordered_map", lambda *args, **kwargs: [{"matched_mesh": True}] * 5)
    monkeypatch.setattr(checker, "validate_registration", lambda *args: None)
    monkeypatch.setattr(checker, "_replay_retained", lambda path, result, bundle: result)
    checker.check_result(run)
    if seen != [not retained]:
        raise AssertionError(f"live_producers was {seen} for a run with retained analysis {retained}")


def test_ci_window_admits_any_start_24_hours_after_the_baseline() -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    baseline = 1_793_147_885.339165
    if checker.elapsed_allowed(baseline + 86_399, baseline):
        raise AssertionError("a start under 24 hours after the baseline qualified")
    for hours in (24, 33, 72):
        if not checker.elapsed_allowed(baseline + hours * 3_600, baseline):
            raise AssertionError(f"a start {hours} hours after the baseline was refused")
    if checker.elapsed_allowed(float("nan"), baseline):
        raise AssertionError("a non-finite start qualified")


def test_ci_registration_admits_a_start_33_hours_after_the_baseline() -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    baseline = 1_793_147_885.339165
    comparisons = [
        {"setting": name, "matched_mesh": True, "simultaneous_total_variation_bounds": [0.0, 0.1]}
        for _, name in checker.context.SELECTION
    ]
    result = {
        "schema": "ascella-transition-day-repeat-analysis-v1",
        "campaign_sha256": "campaign",
        "analysis_source_sha256": "producer",
        "endpoints": 140,
        "confidence": 0.95,
        "baseline": {"start_time": baseline},
        "repeat": {"start_time": baseline + 33 * 3_600},
        "matched_meshes": 5,
        "comparisons": comparisons,
    }
    collected = {"samples": 5 * checker.context.SAMPLES, "status": {"status": "completed", "duration": 20}}
    original = checker.repeat.time_allowed
    checker.validate_registration(result, collected, "campaign", "producer")
    if checker.repeat.time_allowed is not original:
        raise AssertionError("the runner's next-day rule was not restored")
    with pytest.raises(ValueError, match="next-day window"):
        checker.repeat.validate_registration(result, collected, "campaign", "producer")
    early = {**result, "repeat": {"start_time": baseline + 23 * 3_600}}
    with pytest.raises(ValueError, match="next-day window"):
        checker.validate_registration(early, collected, "campaign", "producer")


def test_successor_campaign_binds_current_sources_and_the_retained_campaign_by_digest() -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle = checker.repeat.ROOT / checker.repeat.BUNDLE
    checker.check_files(bundle, live_producers=False)
    campaign = json.loads((bundle / checker.SUCCESSOR_CAMPAIGN).read_bytes())
    retained = (bundle / checker.RETAINED_CAMPAIGN).read_bytes()
    if campaign["successor_of"] != {"file": "campaign.json", "sha256": checker.context._sha(retained)}:
        raise AssertionError("the successor does not name the retained campaign by digest")
    if json.loads(retained)["dependencies"] == campaign["dependencies"]:
        raise AssertionError("the successor repeats the retained campaign's stale dependency digests")


def test_retained_campaign_fails_the_current_source_check_and_the_successor_replays() -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle = checker.repeat.ROOT / checker.repeat.BUNDLE
    with pytest.raises(ValueError, match="differs"):
        checker.repeat.check_files(bundle)
    checker.check_files(bundle, live_producers=False)


def _bundle_copy(checker: Any, tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    bundle = tmp_path / "bundle"
    shutil.copytree(checker.repeat.ROOT / checker.repeat.BUNDLE, bundle)
    return bundle, json.loads((bundle / checker.SUCCESSOR_CAMPAIGN).read_bytes())


def _drifted_sources(checker: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the current sources build a successor whose producer digests differ, as a producer edit does."""
    built = checker.successor_files()
    campaign = json.loads(built[checker.SUCCESSOR_CAMPAIGN])
    campaign["dependencies"][3]["sha256"] = "0" * 64
    campaign["producer_sha256"] = "0" * 64
    built[checker.SUCCESSOR_CAMPAIGN] = checker.context._json_bytes(campaign)
    monkeypatch.setattr(checker, "successor_files", lambda: dict(built))


def test_replay_reads_producer_digests_from_the_frozen_successor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle, _ = _bundle_copy(checker, tmp_path)
    _drifted_sources(checker, monkeypatch)
    checker.check_files(bundle, live_producers=False)
    with pytest.raises(ValueError, match="frozen next-day case"):
        checker.check_files(bundle, live_producers=True)


def test_replay_refuses_an_edited_frozen_successor(tmp_path: Path) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle, campaign = _bundle_copy(checker, tmp_path)
    campaign["dependencies"][3]["sha256"] = "0" * 64
    (bundle / checker.SUCCESSOR_CAMPAIGN).write_bytes(checker.context._json_bytes(campaign))
    with pytest.raises(ValueError, match="differs"):
        checker.check_files(bundle, live_producers=False)


def _undrifted_sources(checker: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the current sources build exactly the frozen bundle, as on the commit that froze it."""
    bundle = checker.repeat.ROOT / checker.repeat.BUNDLE
    built = {name: (bundle / name).read_bytes() for name in checker.successor_files()}
    monkeypatch.setattr(checker, "successor_files", lambda: dict(built))


def test_plan_check_binds_the_current_producer_digests(monkeypatch: pytest.MonkeyPatch) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle = checker.repeat.ROOT / checker.repeat.BUNDLE
    _undrifted_sources(checker, monkeypatch)
    checker.check_files(bundle, live_producers=True)
    _, manifest = checker._reported_case(bundle, live_producers=True)
    plan = {
        "cases_sha256": checker.context._sha(checker.context._json_bytes(manifest)),
        "platform": "qpu:ascella",
        "credit_ceiling": checker.context.CREDIT_CEILING,
        "admitted_statuses": ["available", "running"],
    }
    checker.check_plan(plan)
    _drifted_sources(checker, monkeypatch)
    with pytest.raises(ValueError, match="frozen next-day case"):
        checker.check_plan(plan)


def test_replay_refuses_a_changed_field_outside_the_producer_digests(tmp_path: Path) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle, campaign = _bundle_copy(checker, tmp_path)
    campaign["baseline_start_unix"] = campaign["baseline_start_unix"] + 1
    (bundle / checker.SUCCESSOR_CAMPAIGN).write_bytes(checker.context._json_bytes(campaign))
    with pytest.raises(ValueError, match="differs"):
        checker.check_files(bundle, live_producers=False)


def test_replay_refuses_a_missing_successor(tmp_path: Path) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle, _ = _bundle_copy(checker, tmp_path)
    (bundle / checker.SUCCESSOR_CAMPAIGN).unlink()
    with pytest.raises(ValueError, match="differs"):
        checker.check_files(bundle, live_producers=False)


def test_successor_with_a_wrong_dependency_digest_fails(tmp_path: Path) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    source = checker.repeat.ROOT / checker.repeat.BUNDLE
    bundle = tmp_path / "bundle"
    shutil.copytree(source, bundle)
    path = bundle / checker.SUCCESSOR_CAMPAIGN
    campaign = json.loads(path.read_bytes())
    campaign["dependencies"][3]["sha256"] = "0" * 64
    path.write_bytes(checker.context._json_bytes(campaign))
    with pytest.raises(ValueError, match="differs"):
        checker.check_files(bundle, live_producers=True)


def test_retained_analysis_replays_with_its_own_campaign_and_refuses_changed_measurements(tmp_path: Path) -> None:
    checker = importlib.import_module("ascella_transition_ci_check")
    bundle = checker.repeat.ROOT / checker.repeat.BUNDLE
    campaign_hash = checker.context._sha((bundle / checker.RETAINED_CAMPAIGN).read_bytes())
    recomputed = {"campaign_sha256": "new", "scheduled_analysis_source_sha256": "new", "matched_meshes": 5}
    path = tmp_path / "day-repeat-analysis.json"
    retained = {"campaign_sha256": campaign_hash, "scheduled_analysis_source_sha256": "old", "matched_meshes": 5}
    path.write_bytes(checker.context._json_bytes(retained))
    if checker._replay_retained(path, recomputed, bundle) != retained:
        raise AssertionError("the retained analysis was not replayed as retained")
    for altered in ({**retained, "matched_meshes": 4}, {**retained, "campaign_sha256": "unknown"}):
        path.write_bytes(checker.context._json_bytes(altered))
        with pytest.raises(ValueError, match="retained"):
            checker._replay_retained(path, recomputed, bundle)
