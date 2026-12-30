"""The per-bin error scaling study: its self-test, and the replay of its records on demand."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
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


def test_the_jackknife_leaves_each_block_out_of_the_factors(study: ModuleType) -> None:
    tables, time = study.synthetic((20, 60))
    replicates, errors = study.jackknife(tables, time)
    offsets = np.arange(1, 85)
    for block, replicate in zip(offsets.reshape(7, 12), replicates, strict=True):
        fewer = tables.copy()
        fewer[block] = np.nan
        kept = np.setdiff1d(offsets, block)
        equal(replicate, study.log_ratios(study.measured(fewer, time, kept)))
    np.testing.assert_allclose(errors, np.sqrt(6 / 7 * ((replicates - replicates.mean(axis=0)) ** 2).sum(axis=0)))


def test_bad_inputs_are_refused(study: ModuleType) -> None:
    for log_ratio, error in ((np.nan, 0.1), (0.1, np.nan), (1e-16, 0.0), (0.1, -0.1), (0.0, -0.1)):
        with pytest.raises(ValueError):
            study.against(log_ratio, error)
    good = dict.fromkeys(study.TESTED, "best")
    for fields in (dict(zip("abc", good.values(), strict=True)), good | {study.TESTED[0]: "garbage"}):
        with pytest.raises(ValueError):
            study.overall_verdict(fields)
    ones = np.ones((86, 4))
    for time in (np.arange(3.0), np.array([0.0, 1.0, 1.0, 2.0]), np.array([0.0, 1.0, np.inf, np.inf])):
        with pytest.raises(ValueError):
            study.held_tables(ones, ones, time)


def test_a_planted_gain_outside_its_tolerance_is_refused(study: ModuleType) -> None:
    np.testing.assert_allclose(study.gain_ratio(np.array([0.95, 1.0, 1.4])), 1.0)
    for value in (0.89, 1.06, np.nan):
        with pytest.raises(ValueError):
            study.gain_ratio(np.full(3, value))


def test_the_student_tail(study: ModuleType) -> None:
    np.testing.assert_allclose(study.student_two_sided(2.0), 0.0924, atol=5e-5)
    np.testing.assert_allclose(study.student_two_sided(2.446912), 0.05, atol=1e-6)
    with pytest.raises(ValueError):
        study.student_two_sided(-2.0)


@pytest.mark.audit
def test_the_exploratory_records_replay(study: ModuleType) -> None:
    equal(text(study.explore()), (RECORDS / "explore.json").read_text())
    equal(text(study.jackknife_calibration()), (RECORDS / "jackknife-calibration.json").read_text())


@pytest.mark.audit
@pytest.mark.parametrize("name", ["tno2-73-gls-gap", "ed138-39-gls-gap", "ed138-66-gls-gap"])
def test_the_field_records_replay(study: ModuleType, name: str) -> None:
    equal(text(study.compare(*study.load(name))), (RECORDS / f"{name}.json").read_text())


@pytest.mark.audit
def test_the_other_records_replay(study: ModuleType) -> None:
    equal(text(study.overall(RECORDS)), (RECORDS / "overall.json").read_text())
    equal(text(study.calibration(study.CALIBRATION)), (RECORDS / "calibrate.json").read_text())
    equal(text(study.rescore()), (RECORDS / "rescore.json").read_text())
