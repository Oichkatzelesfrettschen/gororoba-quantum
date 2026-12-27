"""Construction tests for the native-pixel offset, flux, and local rank."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/survey-response"))
import night_centroid as night  # noqa: E402


def test_signed_flux_eliminates_a_different_background_in_each_stamp():
    model = np.array([[[0.0, 0.5, 0.5]], [[0.25, 0.5, 0.25]]])
    flux = np.array([3.0, -2.0])
    samples = flux[:, None] * model[:, 0] + np.array([[83], [4]])
    top, weight = night.profile(samples, model, np.array([0.5, 2.0]))
    np.testing.assert_allclose((top / weight)[:, 0], flux)
    with pytest.raises(ValueError, match="unidentified"):
        night.profile(samples, np.ones_like(model), np.ones(2))
    with pytest.raises(ValueError, match="invalid variance"):
        night.profile(samples, model, np.array([1.0, 0]))


def test_detector_axis_order_and_flux_with_a_known_displacement():
    y, x = np.mgrid[-12:13, -12:13]
    psf = np.exp(-(x**2) / 2 - y**2 / 4)
    psf /= psf.sum()
    # Inject a translated asymmetric PSF by direct integer slicing, independently of the trial interpolator.
    detector = np.full((41, 41), 10.0)
    detector[7:32, 9:34] += 6 * psf
    points = np.array([[[20, 20], [21, 19], [19, 21]]], dtype=float)
    top, weight = night.detector_terms(detector, psf, points, 2.0)
    np.testing.assert_equal(int(np.argmax(top / np.sqrt(weight))), 1)
    np.testing.assert_allclose(top[0, 1] / weight[0, 1], 3.0)
    with pytest.raises(ValueError, match="outside"):
        night.detector_terms(detector, psf, points - 20, 2.0)


def test_the_same_position_search_applies_to_controls():
    frames = np.ones((5, 2, 3, 2))
    frames[:, 0] = [[2, 3], [1, 4], [1, 1]]
    offsets = np.array([[0.0, 0.0], [0.25, -0.5]])
    result = night.summarize(frames, offsets)
    np.testing.assert_allclose(result["forced"]["local_rank"], 1 / 3)
    np.testing.assert_allclose(result["fitted"]["local_rank"], 2 / 3)
    np.testing.assert_equal(result["fitted"]["east_north_arcsec"], [0.25, -0.5])
    np.testing.assert_allclose(result["fitted"]["alternating_flux"], [3.0, 3.0])
    frames[0, 1, 2, 1] = 0
    with pytest.raises(ValueError, match="support"):
        night.summarize(frames, offsets)
