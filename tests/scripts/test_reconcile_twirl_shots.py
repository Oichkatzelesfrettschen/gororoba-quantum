"""The retention audit's shot denominator for twirled runs: the service reports shots per randomization."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def load(name: str, path: Path):  # noqa: ANN201
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


reconcile = load("reconcile_qpu_inventory", ROOT / "scripts" / "reconcile_qpu_inventory.py")


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def write_record(tmp_path: Path, twirl: bool, shots: int, kind: str = "static") -> Path:
    submission = {"jobs": [{"job_id": "job", "pubs": [{"name": "pub_01", "kind": kind}]}]}
    record = {"policy": {"twirl": twirl}, "shots": shots, "submission": submission}
    (tmp_path / "record.json").write_text(json.dumps(record))
    return tmp_path


def test_untwirled_run_keeps_the_service_count(tmp_path: Path) -> None:
    run = write_record(tmp_path, False, 16384)
    expect(reconcile.expected_register_shots({"job_id": "job", "shots_per_pub": 16384}, run), 16384)


def test_twirled_run_counts_every_randomization(tmp_path: Path) -> None:
    run = write_record(tmp_path, True, 16384)
    expect(reconcile.expected_register_shots({"job_id": "job", "shots_per_pub": 512}, run), 16384)


def test_twirled_run_with_a_wrong_randomization_count_fails(tmp_path: Path) -> None:
    run = write_record(tmp_path, True, 16384)
    with pytest.raises(ValueError, match="twirled shot count"):
        reconcile.expected_register_shots({"job_id": "job", "shots_per_pub": 1024}, run)


def test_constant_matches_live_run() -> None:
    text = (ROOT / "gororoba_quantum" / "live_run.py").read_text()
    expect(f"TWIRLING_RANDOMIZATIONS = {reconcile.TWIRLING_RANDOMIZATIONS}" in text, True)


def test_dynamic_job_of_a_twirled_run_keeps_the_service_count(tmp_path: Path) -> None:
    run = write_record(tmp_path, True, 16384, kind="dynamic")
    expect(reconcile.expected_register_shots({"job_id": "job", "shots_per_pub": 16384}, run), 16384)


def test_a_job_of_a_nonuniform_allocation_uses_its_own_shots(tmp_path: Path) -> None:
    submission = {"jobs": [{"job_id": "job", "shots": 4096, "pubs": [{"name": "pub_01", "kind": "static"}]}]}
    (tmp_path / "record.json").write_text(
        json.dumps({"policy": {"twirl": True}, "shots": 16384, "submission": submission})
    )
    expect(reconcile.expected_register_shots({"job_id": "job", "shots_per_pub": 128}, tmp_path), 4096)
