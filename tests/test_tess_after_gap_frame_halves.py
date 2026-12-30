"""The frame halves study: the split, the shared variance, the fits it reads and its self-test."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from numpy.testing import assert_allclose
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    # The script puts its own folder on the path for its sibling modules.
    spec = importlib.util.spec_from_file_location("after_gap_frame_halves", FOLDER / "after_gap_frame_halves.py")
    if spec is None or spec.loader is None:
        raise ImportError("after_gap_frame_halves.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["after_gap_frame_halves"] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.audit
def test_the_self_test(study: ModuleType) -> None:
    study.self_test()


def test_a_planted_pattern_reads_as_shared_on_both_splits(study: ModuleType) -> None:
    got = study.study("pixels", ("path",), (0, 1))
    for split in study.SPLITS:
        equal(got[split]["window"]["at_least_structure"], 2)


def test_the_halves_of_every_bin_are_disjoint_and_cover_it(study: ModuleType) -> None:
    t = np.r_[np.arange(40) * 0.01, 1.0 + np.arange(3) * 0.01]
    ok = np.ones(len(t), bool)
    ok[[3, 7]] = False
    groups = study.cadence_groups(t, ok)
    equal(np.concatenate(groups), np.flatnonzero(ok))
    for split in study.SPLITS:
        for group in groups:
            first, second = study.split_cadences(group, split)
            equal(np.sort(np.r_[first, second]), group)


def test_shared_variance_matches_the_covariance_of_normal_readings(study: ModuleType) -> None:
    rng = np.random.default_rng([study.SEED, 100])
    common = 3 * rng.standard_normal(200_000)
    a, b = common + rng.standard_normal((2, common.size))
    s, n = study.shared(a, b)
    assert_allclose([s, n], [9.0, 1.0], rtol=0.05)
    # One wild track moves neither.
    a[0] = 1e6
    assert_allclose(study.shared(a, b), [s, n], rtol=1e-3)


def test_the_readings_move_the_whole_path(study: ModuleType) -> None:
    xy = np.stack([50.3 - 0.33 * np.arange(60), np.full(60, 20.2)], axis=1)
    equal(study.read_path(xy, "move-15", 4, 2), xy + (-15, 0))
    parked = study.read_path(xy, "parked", 32, 2)
    assert_allclose(parked - xy, np.tile([10.0, 0.0], (60, 1)), rtol=0, atol=1e-12)
    equal(np.abs(parked[32] - xy[2]) <= 0.5, [True, True])


def test_the_verdict_needs_both_squares(study: ModuleType) -> None:
    def square(most: int, least: int) -> dict[str, object]:
        row = {"window": {"at_least_structure": most, "at_most_noise": least}}
        return dict.fromkeys(study.SPLITS, row)

    equal(study.verdict({"a": square(8, 0), "b": square(10, 0)})["overall"], "structure")
    equal(study.verdict({"a": square(8, 0), "b": square(7, 0)})["overall"], "both")
    equal(study.verdict({"a": square(0, 8), "b": square(0, 9)})["overall"], "noise")


def test_a_constant_step_and_a_rising_ramp_do_not_read_as_the_level(study: ModuleType) -> None:
    got = {kind: study.mutant(kind) for kind in ("level", "step", "ramp")}
    name = "correlation_of_the_amplitude_with_the_level"
    equal(got["level"][name] >= 0.9, True)
    equal(got["step"]["residual_share_of_a_constant"] <= 0.05, True)
    equal(got["ramp"][name] <= -0.9, True)
    fits = {kind: got[kind]["fit"]["verdict"] for kind in got}
    equal(fits, {"level": "follows the level", "step": "constant", "ramp": "both terms"})
    equal(got["ramp"]["registered_fit"]["verdict"], "neither")


def test_the_weight_verdict_reads_a_lost_and_a_kept_pattern(study: ModuleType) -> None:
    rng = np.random.default_rng([study.SEED, 101])
    common = rng.standard_normal((84, 10))
    fits = np.empty((2, 84, 10, 3))
    fits[..., 1] = 1
    fits[..., 0] = 3 * common + 0.1 * rng.standard_normal((2, 84, 10))
    fits[..., 2] = 3 * common + 0.1 * rng.standard_normal((2, 84, 10))
    equal(study.weight_split(fits)["verdict"], "the weights do not")
    fits[..., 2] = 0.1 * rng.standard_normal((2, 84, 10))
    equal(study.weight_split(fits)["verdict"], "the weights make the scatter")
    fits[..., 2] = 3 * rng.standard_normal((84, 10)) + 0.1 * rng.standard_normal((2, 84, 10))
    equal(study.weight_split(fits)["verdict"], "undecided")
