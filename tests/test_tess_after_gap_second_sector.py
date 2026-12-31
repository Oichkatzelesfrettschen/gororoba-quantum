"""The second sector study: its self-test, its retained verdicts and the order of its rules."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
HELD = FOLDER / "after-gap-second-sector"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    # The script puts its own folder on the path for its sibling modules.
    spec = importlib.util.spec_from_file_location("after_gap_second_sector", FOLDER / "after_gap_second_sector.py")
    if spec is None or spec.loader is None:
        raise ImportError("after_gap_second_sector.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["after_gap_second_sector"] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.audit
def test_the_self_test(study: ModuleType) -> None:
    study.self_test()


def test_the_planted_pattern_returns_and_the_moved_one_does_not() -> None:
    for name, verdict, peak in (("planted", "returns", [0, 0]), ("moved", "does not return", [0, 15])):
        record = json.loads((HELD / f"control-{name}.json").read_text())
        for square in record["squares"].values():
            for split in ("interleaved", "time"):
                equal((square[split]["verdict"], square[split]["peak"]), (verdict, peak))


def test_the_order_of_the_rules(study: ModuleType) -> None:
    row = {"half_correlation": [0.9, 0.9], "peak": [0, 0], "shared_fraction_error": 0.02}
    cases = (
        ({"sigma": 9.0, "shared_fraction": 0.6}, "returns"),
        ({"sigma": 9.0, "shared_fraction": 0.2}, "part of it returns"),
        ({"sigma": 9.0, "shared_fraction": 0.05}, "a trace returns"),
        ({"sigma": 9.0, "shared_fraction": 0.6, "peak": [0, 2]}, "undecided"),
        ({"sigma": 4.0, "shared_fraction": 0.2}, "undecided"),
        ({"sigma": 1.0, "shared_fraction": 0.05}, "does not return"),
        ({"sigma": 1.0, "shared_fraction": 0.05, "shared_fraction_error": 0.3}, "undecided"),
        ({"sigma": 9.0, "shared_fraction": 0.6, "half_correlation": [0.9, 0.2]}, "no power"),
    )
    for change, verdict in cases:
        equal(study.read({**row, **change}), verdict)


def test_a_track_from_the_shifted_tile_fails_the_rerun_control(study: ModuleType, tmp_path: Path) -> None:
    held = study.load(HELD / "weights-read-original.npz")
    equal(study.weights(HELD / "weights-read-original.npz")["verdict"], "the weights do not")
    held["fits"][0, 0, 3, 0, 0] += 0.01
    np.savez(tmp_path / "moved.npz", allow_pickle=False, **held)
    with pytest.raises(ValueError, match="differs from the halves"):
        study.weights(tmp_path / "moved.npz")
