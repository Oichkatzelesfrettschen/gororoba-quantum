"""The ghost-run and local-idle records, folded with their change files, list every audited run exactly once.

Their on-demand gates replay the runs; this check folds the chains alone, so a retention that skips the merge or two
retentions that fork a chain fail core-615 without a replay.
"""

from __future__ import annotations

import json
from pathlib import Path

import ghost_run
import local_idle_falsifier as lif
import pytest

ROOT = Path(__file__).resolve().parents[2]

# The folds read the pinned ghost-run result and its change files, a large retained bundle, so the check runs on demand
# through core-615 (ci/AGENTS.md, pull-request tests).
pytestmark = pytest.mark.audit


def _require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_ghost_runs_cover_every_audited_run() -> None:
    folded = ghost_run.read_result(ROOT / "docs/evidence/ghost_runs/result.json")
    names = [run["run"] for run in folded["runs"]]
    _require(
        sorted(names) == ghost_run.audited_runs() and len(set(names)) == len(names), "not each audited run exactly once"
    )


def test_folded_report_covers_every_audited_run() -> None:
    rows = json.loads((ROOT / "docs/evidence/ghost_runs/result.chain/report.json").read_text(encoding="utf-8"))["runs"]
    _require(sorted(row["run"] for row in rows) == ghost_run.audited_runs(), "the chain report misses a run")


def test_local_idle_covers_every_audited_run() -> None:
    folded = lif.read_result(ROOT / "docs/evidence/local_idle_padding/result.json.gz")
    names = [run["run"] for run in folded["runs"]]
    _require(
        sorted(names) == ghost_run.audited_runs() and len(set(names)) == len(names), "not each audited run exactly once"
    )
    _require(folded["decision"] == lif.decision(folded["runs"]), "decision differs from its runs")
