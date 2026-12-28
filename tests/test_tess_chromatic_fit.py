"""Use independent geometric and linear controls for stellar transfer."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from tess import chromatic_fit as cf  # noqa: E402


def sample(points):
    n = len(points)
    return dict(
        site=np.asarray(points, dtype=float),
        seeing=np.full(n, 1.75),
        green=np.zeros(n, dtype=bool),
        zenith=np.tile([2.0, -1.0], (n, 1)),
        camera=np.tile(np.eye(2), (n, 1, 1)),
        response=np.zeros((n, 2)),
    )


def test_zenith_projection_at_equator():
    # At zero longitude and latitude the local tangent axes are Cartesian y and z.
    center = np.zeros((1, 2))
    np.testing.assert_allclose(cf.tangent_zenith(center, np.array([2, 3, -1])), [[1.5, -0.5]])
    with pytest.raises(ValueError, match="horizon"):
        cf.tangent_zenith(center, np.array([0, 1, 0]))


def test_joint_hull_rejects_even_inside_each_coordinate_range():
    train = sample([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    query = sample([[0.1] * 3, [0.4] * 3, *[[0.1] * 3] * 3])
    query["green"][2] = True
    query["seeing"][3] = 2.0
    query["zenith"][4, 1] = -0.99
    use, counts = cf.support(train, np.ones(4, dtype=bool), query)
    np.testing.assert_array_equal(use, [True, False, False, False, False])
    np.testing.assert_equal(counts["g"], {"missing_training_hull": 1})
    np.testing.assert_equal(counts["r"], {"detector_color": 1, "seeing": 1, "zenith": 1})


def test_whole_star_fold_excludes_both_of_its_measurements():
    data = sample([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [0.2, 0.2, 0.2], [0.2, 0.2, 0.2]])
    data["response"][-2:] = [2, -1]
    totals, residual = cf.cross_validate(data, np.array([0, 0, 0, 0, 1, 1]))
    np.testing.assert_allclose(residual["translation"][-2:], [[2, -1], [2, -1]])
    np.testing.assert_allclose(totals["totals"]["translation"]["squared_arcsec"], 10.0, rtol=1e-14)
    np.testing.assert_equal(totals["totals"]["band_zenith"], None)


def test_chromatic_detector_can_absorb_a_single_zenith_vector():
    sample_data = sample([[0, 0, c] for c in (-0.2, 0.1, 0.5)])
    sample_data["green"][:] = True
    x = cf.designs(sample_data)["green_camera"][:, :, -3:]
    # A constant vertical (2,-1) is two columns minus one row in an aligned camera.
    np.testing.assert_allclose(x[:, :, 0], 2 * x[:, :, 1] - x[:, :, 2])
    result = cf.solve(x, np.zeros((3, 2)))
    np.testing.assert_equal(result["rank"], 2)
    np.testing.assert_equal(result["coefficients"], None)
    x[1, 0, 0] += 0.1
    coef = np.array([3.0, 0.2, -0.4])
    np.testing.assert_allclose(cf.solve(x, x @ coef)["coefficients"], coef)
    x[0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="nonfinite"):
        cf.solve(x, np.zeros((3, 2)))


def test_paired_error_aligns_stars_and_preserves_the_difference_sign():
    data = sample([[0, 0, -0.28]] * 4)
    data.update(frame=np.array([1, 1, 2, 2]), star=np.array([4, 5, 5, 4]))
    residual = np.array([[1, 0], [3, 1], [4, 2], [np.nan, np.nan]])
    summary = cf.paired_errors(data, residual, 1, 2)
    np.testing.assert_equal(summary["supported"], 1)
    np.testing.assert_equal(summary["error"]["median_east_north"], [-1, -1])
    data["star"][-1] = 5
    with pytest.raises(ValueError, match="duplicate"):
        cf.paired_errors(data, residual, 1, 2)


def test_color_holdout_keeps_both_frames_out_and_refuses_too_few_pairs():
    anchors = [[x, y, c] for x in (-1, 1) for y in (-1, 1) for c in (-0.6, 0.2)]
    positions = anchors + [[0, 0, -0.28]] * 5
    n = len(positions)
    data = sample(positions * 2)
    data["green"][:n] = True
    data.update(star=np.tile(np.arange(n), 2), frame=np.repeat([5, 6], n))
    data["response"][n - 5 : n, 0] = -1
    target = sample([[0, 0, -0.28]] * 2)
    target["green"][0] = True
    summary = cf.reserve_color(data, target, 5, 6)
    fit = summary["models"]["translation"]
    np.testing.assert_equal(summary["held_rows"], 10)
    np.testing.assert_equal(fit["pairs"]["supported"], 5)
    np.testing.assert_equal(fit["pairs"]["error"]["median_east_north"], [-1, 0])
    np.testing.assert_equal(fit["green_minus_red"], [0, 0])
    missing = cf.reserve_color(data, target, 5, 6, minimum=6)
    np.testing.assert_equal(missing["models"]["translation"]["pairs"]["error"], None)
    data["site"][-1, 2] = 0.2
    with pytest.raises(ValueError, match="holdout"):
        cf.reserve_color(data, target, 5, 6)
