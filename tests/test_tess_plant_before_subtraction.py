"""The plant before the star subtraction: its self-test, its retained verdict and its replay control."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
HELD = FOLDER / "plant-before-subtraction"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    # The script puts its own folder on the path for its sibling modules.
    spec = importlib.util.spec_from_file_location("plant_before_subtraction", FOLDER / "plant_before_subtraction.py")
    if spec is None or spec.loader is None:
        raise ImportError("plant_before_subtraction.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["plant_before_subtraction"] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.audit
def test_the_self_test(study: ModuleType) -> None:
    study.self_test()


def test_the_retained_verdict_replays(study: ModuleType) -> None:
    equal(study.verdict(HELD / "plants-far1.npz"), json.loads((HELD / "verdict.json").read_text()))


def test_a_moved_bare_table_gets_no_verdict(study: ModuleType, tmp_path: Path) -> None:
    with np.load(HELD / "plants-far1.npz") as data:
        held = {k: data[k] for k in data.files}
    held["bare"][3, np.flatnonzero(np.isfinite(held["bare"][3, :, 0]))[0], 0] += 5.0
    np.savez(tmp_path / "moved.npz", allow_pickle=False, **held)
    with pytest.raises(ValueError, match="no verdict"):
        study.verdict(tmp_path / "moved.npz")


def test_the_source_is_lost_where_the_star_model_has_leverage(study: ModuleType) -> None:
    record = study.tail(HELD / "plants-far1.npz", HELD / "leverage.npz")
    equal(record, json.loads((HELD / "tail.json").read_text()))
    left = [row["left"] for row in record["source_left_by_leverage"]]
    equal(left, sorted(left, reverse=True))
    for row in record["source_left_by_the_linear_prediction"]:
        equal(abs(row["left"] - row["predicted"]) < 0.15, True)
