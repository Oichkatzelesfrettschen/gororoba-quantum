"""local_idle_falsifier --merge: only the runs a retained result lacks are evaluated, and every retained run stays."""

from __future__ import annotations

from typing import Any

import local_idle_falsifier as lif
import pytest


def _require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_merge_evaluates_only_the_missing_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    retained: dict[str, Any] = {
        "schema": lif.SCHEMA,
        "versions": {"numpy": "old"},
        "platforms": {"a": {"cpu": "old"}},
        "runs": [{"run": "a", "mean_difference": -0.1, "standard_error": 0.01}],
        "decision": lif.decision([{"run": "a", "mean_difference": -0.1, "standard_error": 0.01}]),
    }
    evaluated: list[str] = []

    def fake_evaluate(name: str, index: dict[str, Any], plan: bool = False) -> dict[str, Any]:
        evaluated.append(name)
        return {"run": name, "out": "no dynamic member"}

    monkeypatch.setattr(lif.ghost_run, "audited_runs", lambda: ["a", "b", "c"])
    monkeypatch.setattr(lif, "evaluate", fake_evaluate)
    monkeypatch.setattr(lif, "platform", lambda: {"cpu": "new"})
    merged = lif.merge(retained, {})
    _require(evaluated == ["b", "c"], f"evaluated {evaluated}")
    _require(merged["runs"][0] == retained["runs"][0], "a retained run changed")
    _require([run["run"] for run in merged["runs"]] == ["a", "b", "c"], "runs are retained ones then added ones")
    _require(merged["platforms"]["a"] == {"cpu": "old"}, "a retained platform changed")
    _require(merged["merged"][0]["runs"] == ["b", "c"], "the merge lists its added runs")
    _require(merged["decision"] == retained["decision"], "header-only runs moved the decision")
    _require(lif.merge(merged, {})["merged"] == merged["merged"], "a merge with nothing to add records nothing")
