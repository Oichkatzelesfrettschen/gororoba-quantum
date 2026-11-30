"""local_idle_falsifier --merge: only runs the retained result lacks, or whose inputs changed, are evaluated."""

from __future__ import annotations

from typing import Any

import local_idle_falsifier as lif
import pytest


def _require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _header(name: str, members: int) -> dict[str, Any]:
    return {
        "run": name,
        "backend": "b",
        "members": members,
        "members_refused": {},
        "dynamic_members": ["m"],
        "widths": [2],
    }


def test_merge_evaluates_missing_and_changed_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GOROROBA_WORKERS", "1")
    row = {"difference": -0.1, "unpadded_tvd": 0.2, "padded_tvd": 0.1}
    kept = lif.run_summary(_header("a", 1), [("m", 0), ("m", 1)], [row, row])
    stale = lif.run_summary(_header("d", 1), [("m", 0)], [row, row][:1])
    retained: dict[str, Any] = {
        "schema": lif.SCHEMA,
        "versions": {"numpy": "old"},
        "platforms": {"a": {"cpu": "old"}, "d": {"cpu": "old"}},
        "runs": [kept, stale],
        "decision": lif.decision([kept, stale]),
    }
    inputs = {
        "a": (_header("a", 1), [("m", 0), ("m", 1)], [1, 2]),
        "b": ({"run": "b", "out": "no dynamic member"}, [], []),
        "c": (_header("c", 1), [("m", 0)], [3]),
        "d": (_header("d", 2), [("m", 0), ("m", 1)], [4, 5]),
    }
    evaluated: list[int] = []

    def fake_pair(item: int) -> dict[str, float]:
        evaluated.append(item)
        return {"difference": item / 100, "unpadded_tvd": 0.3, "padded_tvd": 0.2}

    monkeypatch.setattr(lif.ghost_run, "audited_runs", lambda: ["a", "b", "c", "d"])
    monkeypatch.setattr(lif, "eligible_items", lambda name, index: inputs[name])
    monkeypatch.setattr(lif, "replica_pair", fake_pair)
    monkeypatch.setattr(lif, "platform", lambda: {"cpu": "new"})
    merged = lif.merge(retained, {})
    _require(evaluated == [3, 4, 5], f"evaluated replicas {evaluated}")
    _require(merged["runs"][0] == kept, "a run whose inputs are unchanged keeps its summary")
    _require(merged["runs"][1]["members"] == 2 and merged["runs"][1]["replicas"] == 2, "a changed run is replaced")
    _require([run["run"] for run in merged["runs"]] == ["a", "d", "b", "c"], "retained order, then added runs")
    _require(merged["platforms"]["a"] == {"cpu": "old"}, "an unchanged run keeps its platform")
    _require(merged["merged"][-1]["runs"] == ["b", "c"], "the merge lists its added runs")
    _require(merged["merged"][-1]["replaced"] == ["d"], "the merge lists its replaced runs")
    _require(merged["decision"] == lif.decision(merged["runs"]), "the decision follows every run")
    _require(lif.merge(merged, {})["merged"] == merged["merged"], "a merge with nothing to add records nothing")
