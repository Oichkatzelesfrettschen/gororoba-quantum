"""Regression fixtures for the radial, mismatch, image-edge and night controls."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/survey-response"))
import far_windows as far  # noqa: E402


def test_distinct_cuts():
    class Family:
        def refit(self, d, radial):
            return [0, 0, 0, 0, d, radial], 11.0 if radial < 0 else 10.5

        def radial_limit(self, state):
            if state[4] < 50:
                return None
            return 0.5 if state[5] > 0 else 1.0

    rows = [(45, 5, None, (12, [])), far.refits((Family(), 52, 10.5))]
    record = far.summarize(rows)
    np.testing.assert_equal(record["no_radial_interval"], 1)
    np.testing.assert_equal(record["energy_rejected"], 2)
    np.testing.assert_equal(record["bound_mismatch_rejected"], 4)
    np.testing.assert_equal(record["admitted"], 3)


def test_east_west_and_omission():
    weights = np.ones((2, 5, 5))
    weights[1, 2, 3] = 0
    offsets = np.zeros((1, 2, 2))
    times = np.array([0, 1])
    east = far.support(weights, times, 1, offsets, [1.0], 2)
    west = far.support(weights, times, 1, offsets, [-1.0], 2)
    np.testing.assert_equal(east["all_nights_positive"], 0)
    np.testing.assert_equal(east["all_other_nights_positive"], 1)
    np.testing.assert_equal(west["all_nights_positive"], 1)
    np.testing.assert_equal(west["whole_lattice_in_bounds"], 0)
    np.testing.assert_equal(west["whole_lattice_in_bounds_omitting_dense"], 1)
    np.testing.assert_equal(far.support(weights, times, 1, offsets, [-3.0], 0)["minimum_supported_nights"], 1)
    with pytest.raises(ValueError, match="dense"):
        far.support(weights, times, 2, offsets, [-1.0], 0)


def test_projected_witness_preserves_an_open_case():
    class Family:
        times = np.array([-1, 1])
        seen = np.array([[-2, 0], [2, 0]])

        def refit(self, d, radial):
            return np.array([0.0, 0.0, 2.0, 0.0, d, radial]), 0.0

        def radial_limit(self, state):
            return 1.0 if abs(state[2]) < 1.0 else None

        def tess(self, times):
            return np.zeros_like(times)

        def path(self, state, times, site):
            return np.outer(times, state[2:4])

    record = far.summarize([far.refits((Family(), 45.0, 10.5))])
    np.testing.assert_equal(record["admitted"], 0)
    np.testing.assert_equal(record["projected_survivors"], 1)
    np.testing.assert_allclose(record["projected_example"][0], 1.0001)


def test_joint_rank_uses_paired_cells():
    one = {k: 5 for k in range(80)}
    two = dict(one)
    two[1] = 8
    np.testing.assert_allclose(far.joint_bar([one, two]), [8, 1 / 81])
    two[85] = two.pop(2)
    with pytest.raises(ValueError, match="unpaired"):
        far.joint_bar([one, two])


def test_exact_displaced_radius_changes_binding():
    class Geometry:
        n0, east, north = np.eye(3)
        tess0 = -east

    # The displaced direction points along (3, 4, 0)/5 and its squared radius is 10.6.
    trial = [4 / 3, 0, 0.5, 0, 4, 0]
    np.testing.assert_allclose(far.energy_slack(Geometry(), trial, 1, 1), 2 / np.sqrt(10.6) - 0.25)
    with pytest.raises(ValueError, match="radial"):
        far.energy_slack(Geometry(), [*trial[:5], 0.01], 1, 1)


def test_minimax_on_a_straight_track_with_exact_solution():
    class Geometry:
        n0, east, north = np.eye(3)
        tess0 = np.zeros(3)
        times = np.linspace(-1, 1, 27)
        seen = np.outer(times, [2.0, 0])

        def refit(self, distance, radial):
            return [0.2, 0.1, 0.002, 0.0, distance, radial], 0.0

        def tess(self, times):
            return np.zeros((len(times), 3))

        def path(self, state, times, site):
            return state[:2] + np.outer(times, state[2:4] * 1000)

    # The speed cap is 0.001. The two endpoints require opposite residuals of at least one.
    geo = Geometry()
    state, _, _ = far.minimize_gap(geo, 1.0, 5e-7, 1.0)
    gap = np.linalg.norm(geo.path(state, geo.times, None) - geo.seen, axis=1)
    np.testing.assert_allclose(gap.max(), 1.0, atol=0.001)
    if far.energy_slack(geo, state, 5e-7, 1.0) <= 0:
        raise AssertionError("minimax returned an unbound solution")


def test_joint_maximum_rejects_late_missing_values():
    controls = dict.fromkeys(range(80), 1.0)
    with pytest.raises(ValueError, match="nonfinite"):
        far.joint_bar([controls, {**controls, 79: np.nan}])
