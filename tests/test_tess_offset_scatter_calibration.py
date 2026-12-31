"""The calibration of the offset scatter error: its self-test, its verdict rule and the held-out records."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
RECORDS = FOLDER / "offset-scatter-calibration"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    # The script puts its own folder on the path for its sibling modules.
    spec = importlib.util.spec_from_file_location(
        "offset_scatter_calibration", FOLDER / "offset_scatter_calibration.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError("offset_scatter_calibration.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["offset_scatter_calibration"] = module
    spec.loader.exec_module(module)
    return module


def test_the_self_test(study: ModuleType) -> None:
    study.self_test()


@pytest.mark.parametrize("name, verdict", [("ed138-12-gls", "fails"), ("ed138-104-gls", "holds")])
def test_the_rule_gives_the_recorded_verdict(study: ModuleType, name: str, verdict: str) -> None:
    record = json.loads((RECORDS / f"{name}.json").read_text())
    calls = {k: row["call"] for k, row in record["ratios"]["standard_deviation"].items()}
    bias = record["mean_size_of_the_jackknife_bias"]
    equal([record["verdict"], study.heldout_verdict(record["offset_tracks"], calls, bias)], [verdict] * 2)


def test_no_autoregression_shows_an_impossible_pair(study: ModuleType) -> None:
    draws = study.np.random.default_rng(study.SEED).standard_normal((200, 2 * study.SIDE))
    with pytest.raises(ValueError):
        study.fit_tracks(study.np.array([0.9, -0.9]), draws)
