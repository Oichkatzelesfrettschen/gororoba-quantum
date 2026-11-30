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
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


reconcile = load("reconcile_qpu_inventory", ROOT / "scripts" / "reconcile_qpu_inventory.py")


def write_record(tmp_path: Path, twirl: bool, shots: int) -> Path:
    (tmp_path / "record.json").write_text(json.dumps({"policy": {"twirl": twirl}, "shots": shots}))
    return tmp_path


def test_untwirled_run_keeps_the_service_count(tmp_path: Path) -> None:
    run = write_record(tmp_path, False, 16384)
    assert reconcile.expected_register_shots({"shots_per_pub": 16384}, run) == 16384


def test_twirled_run_counts_every_randomization(tmp_path: Path) -> None:
    run = write_record(tmp_path, True, 16384)
    assert reconcile.expected_register_shots({"shots_per_pub": 512}, run) == 16384


def test_twirled_run_with_a_wrong_randomization_count_fails(tmp_path: Path) -> None:
    run = write_record(tmp_path, True, 16384)
    with pytest.raises(RuntimeError):
        reconcile.expected_register_shots({"shots_per_pub": 1024}, run)


def test_constant_matches_live_run() -> None:
    sys.path.insert(0, str(ROOT / "gororoba_quantum"))
    text = (ROOT / "gororoba_quantum" / "live_run.py").read_text()
    assert f"TWIRLING_RANDOMIZATIONS = {reconcile.TWIRLING_RANDOMIZATIONS}" in text
