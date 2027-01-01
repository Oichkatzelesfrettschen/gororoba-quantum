"""scripts/ghost_residual.py --check rejects each corruption of the retained record and admits the record itself."""

from __future__ import annotations

import copy
import json
import os
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import ghost_residual  # noqa: E402

pytestmark = pytest.mark.audit

RECORD = ROOT / "docs/evidence/ghost-error-residual/result.json"
LARGE, SOURCE, CONTROL = ghost_residual.RUNS


def held_per_group(runs: dict[str, Any]) -> None:
    row = runs[LARGE]["rungs"]["5"]
    row["held_per_group"] = [999.0 for _ in row["held_per_group"]]


def parameter_count(runs: dict[str, Any]) -> None:
    runs[LARGE]["rungs"]["5"]["parameters"] = 1


def unidentified_groups(runs: dict[str, Any]) -> None:
    runs[LARGE]["rungs"]["3"]["unidentified_groups"] = []


def control_fields(runs: dict[str, Any]) -> None:
    runs[LARGE]["rungs"]["5"]["control"].update(all_fit=[0.0], shift=999, shifts=999)


def passing_deleted(runs: dict[str, Any]) -> None:
    del runs[LARGE]["passing"]


def rung_deleted(runs: dict[str, Any]) -> None:
    del runs[SOURCE]["rungs"]["5"]


def transfer_parameters(runs: dict[str, Any]) -> None:
    runs[CONTROL]["transfer"]["kappa"]["params"] = [["kappa", -999.0]]


def leave_one_out_invented(runs: dict[str, Any]) -> None:
    runs[SOURCE]["rungs"]["1b"]["leave_one_out"] = {"baseline": 0.999, "held": 0.0001}


CORRUPTIONS: tuple[Callable[[dict[str, Any]], None], ...] = (
    held_per_group,
    parameter_count,
    unidentified_groups,
    control_fields,
    passing_deleted,
    rung_deleted,
    transfer_parameters,
    leave_one_out_invented,
)


@pytest.fixture(scope="module")
def models() -> Iterator[dict[str, Any]]:
    # conftest.py gives each test one CPU slot; the exact laws of three runs take minutes in one, so a session
    # without xdist workers beside it hands the module its whole allocation back.
    with pytest.MonkeyPatch.context() as patch:
        if "PYTEST_XDIST_WORKER" not in os.environ:
            patch.delenv("GOROROBA_WORKERS", raising=False)
        yield ghost_residual.load_models()


@pytest.fixture(scope="module")
def retained() -> dict[str, Any]:
    record: dict[str, Any] = json.loads(RECORD.read_text(encoding="utf-8"))
    return record


def test_retained_record_passes(models: dict[str, Any], retained: dict[str, Any]) -> None:
    ghost_residual.check_record(retained, models)


@pytest.mark.parametrize("corrupt", CORRUPTIONS, ids=lambda f: f.__name__)
def test_corruption_fails(
    models: dict[str, Any], retained: dict[str, Any], corrupt: Callable[[dict[str, Any]], None]
) -> None:
    changed = copy.deepcopy(retained)
    corrupt(changed["runs"])
    ghost_residual.require(changed != retained, "the corruption changes nothing")
    with pytest.raises(SystemExit):
        ghost_residual.check_record(changed, models)
