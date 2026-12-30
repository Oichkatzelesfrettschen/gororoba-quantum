"""The per-bin error scaling study: its self-test, and the replay of its records on demand."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
RECORDS = FOLDER / "bin-error-scaling"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    # The script puts its own folder on the path for its sibling modules.
    spec = importlib.util.spec_from_file_location("bin_error_scaling", FOLDER / "bin_error_scaling.py")
    if spec is None or spec.loader is None:
        raise ImportError("bin_error_scaling.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["bin_error_scaling"] = module
    spec.loader.exec_module(module)
    return module


def text(record: object) -> str:
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def test_the_self_test(study: ModuleType) -> None:
    study.self_test()


@pytest.mark.audit
@pytest.mark.parametrize("name", ["tno2-73-gls-gap", "ed138-39-gls-gap", "ed138-66-gls-gap"])
def test_the_field_records_replay(study: ModuleType, name: str) -> None:
    equal(text(study.compare(*study.load(name))), (RECORDS / f"{name}.json").read_text())


@pytest.mark.audit
def test_the_other_records_replay(study: ModuleType) -> None:
    equal(text(study.overall(RECORDS)), (RECORDS / "overall.json").read_text())
    equal(text(study.calibration(study.CALIBRATION)), (RECORDS / "calibrate.json").read_text())
    equal(text(study.rescore()), (RECORDS / "rescore.json").read_text())
