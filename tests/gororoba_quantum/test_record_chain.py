"""record_chain: change files fold back to the refreshed record, and a fork, a gap or an edit fails."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import record_chain


def _require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _serialize(record: dict[str, Any]) -> str:
    return json.dumps(record, indent=1) + "\n"


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _base(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    record = {"schema": "s", "runs": [{"run": "a", "x": 1}, {"run": "b", "x": 2}]}
    path = tmp_path / "result.json"
    path.write_text(_serialize(record), encoding="utf-8")
    return path, record


def test_changes_fold_back_and_keep_the_base(tmp_path: Path) -> None:
    path, base = _base(tmp_path)
    pinned = path.read_bytes()
    first = {"schema": "s", "merged": [1], "runs": [{"run": "a", "x": 1}, {"run": "b", "x": 3}, {"run": "c", "x": 4}]}
    second = {"merged": [1, 2], "schema": "s", "runs": [*first["runs"], {"run": "d", "x": 5}]}
    _require(record_chain.append(path, first, _read, _serialize) == tmp_path / "result.chain/0001.json", "first change")
    _require(
        record_chain.append(path, second, _read, _serialize) == tmp_path / "result.chain/0002.json", "second change"
    )
    _require(record_chain.append(path, second, _read, _serialize) is None, "an unchanged record writes no change")
    _require(_serialize(record_chain.fold(path, _read, _serialize)) == _serialize(second), "fold reproduces")
    _require(path.read_bytes() == pinned, "the base keeps its bytes")
    step = _read(tmp_path / "result.chain/0001.json")
    _require(sorted(step["runs"]) == ["b", "c"], "only added and replaced runs are stored")


def test_a_forked_chain_fails(tmp_path: Path) -> None:
    path, base = _base(tmp_path)
    one = {**base, "runs": [*base["runs"], {"run": "c", "x": 4}]}
    other = {**base, "runs": [*base["runs"], {"run": "e", "x": 6}]}
    record_chain.append(path, one, _read, _serialize)
    fork = record_chain.change(base, other, _serialize)
    (tmp_path / "result.chain/0002.json").write_text(json.dumps(fork), encoding="utf-8")
    with pytest.raises(RuntimeError, match="forked chain"):
        record_chain.fold(path, _read, _serialize)


def test_a_run_named_twice_fails(tmp_path: Path) -> None:
    path, base = _base(tmp_path)
    step = record_chain.change(base, {**base, "runs": [*base["runs"], {"run": "c", "x": 4}]}, _serialize)
    step["order"].append("a")
    with pytest.raises(RuntimeError, match="names a run twice"):
        record_chain.apply(base, step, _serialize)


def test_a_gap_or_an_edit_fails(tmp_path: Path) -> None:
    path, base = _base(tmp_path)
    record_chain.append(path, {**base, "runs": [*base["runs"], {"run": "c", "x": 4}]}, _read, _serialize)
    step_path = tmp_path / "result.chain/0001.json"
    step = _read(step_path)
    step["runs"]["c"]["x"] = 5
    step_path.write_text(json.dumps(step), encoding="utf-8")
    with pytest.raises(RuntimeError, match="differs from the one the change recorded"):
        record_chain.fold(path, _read, _serialize)
    step_path.rename(tmp_path / "result.chain/0002.json")
    with pytest.raises(RuntimeError, match="0001.json belongs"):
        record_chain.fold(path, _read, _serialize)
