"""Calibrate common-bin support and robust dispersion."""

import numpy as np
import pytest

from tess.field_reader import read_field, reduce_bin
from tess.paired import on_science_pixels, paired_contrast, tile_corner
from tess.path_photometry import matched_patch


def test_offset_specific_gaps():
    target = np.arange(51, dtype=float)
    controls = target + np.arange(1, 41)[:, None]
    controls[0, 0] = np.nan
    counts, means, score = paired_contrast(np.vstack([target, controls]))
    np.testing.assert_equal(counts[0], 50)
    np.testing.assert_allclose(means, -np.arange(1, 41))
    np.testing.assert_allclose(score, -20.5 / (1.4826 * 10))
    controls[0, 1] = np.nan
    counts, means, score = paired_contrast(np.vstack([target, controls]))
    np.testing.assert_equal(counts[0], 49)
    np.testing.assert_equal(means[0], np.nan)
    np.testing.assert_equal(score, None)


def test_disjoint_support():
    x = np.zeros((41, 100))
    x[0, :50] = np.nan
    x[1:, 50:] = np.nan
    counts, _, score = paired_contrast(x)
    np.testing.assert_equal(counts, np.zeros(40))
    np.testing.assert_equal(score, None)


def test_invalid_score():
    x = np.zeros((41, 50))
    with pytest.raises(ValueError, match="degenerate"):
        paired_contrast(x)
    x[1, 0] = np.inf
    with pytest.raises(ValueError, match="finite"):
        paired_contrast(x)


def test_field_limits():
    np.testing.assert_equal(on_science_pixels(45, 1, 2048), True)
    np.testing.assert_equal(on_science_pixels(45, 1909, 140), True)
    for x, y in [(44, 1), (1954, 1), (903, 1939), (45, 1910), (45, 0)]:
        np.testing.assert_equal(on_science_pixels(x, y, 140), False)


def test_persistent_exclusion_rejects_complete_patch():
    images = np.ones((3, 25, 25))
    t = np.array([0.0, 2.0, 4.0])
    path = np.array([[10.0, 12.0], [12.0, 12.0], [14.0, 12.0]])
    np.testing.assert_equal(matched_patch(images, t, 1, path, 12, 12), None)
    path[0, 0] = 1.0
    path[2, 0] = 23.0
    np.testing.assert_equal(matched_patch(images, t, 1, path, 12, 12), np.zeros((11, 11)))
    np.testing.assert_equal(images, np.ones_like(images))


@pytest.mark.parametrize("shape", [(51,), (1, 51), (2, 51, 2)])
def test_invalid_tracks(shape):
    with pytest.raises(ValueError, match="target and controls"):
        paired_contrast(np.zeros(shape))


def test_physical_reference():
    h = {"1CRV5P": 900, "2CRV5P": 1937, "1CRP5P": 1, "2CRP5P": 1, "1CDL5P": 1, "2CDL5P": 1}
    np.testing.assert_equal(tile_corner(h), [900, 1937])
    h["1CRP5P"] = 5
    np.testing.assert_equal(tile_corner(h), [896, 1937])
    h["2CDL5P"] = -1
    with pytest.raises(ValueError, match="unit grid"):
        tile_corner(h)


def test_bin_retains_transient_saturation():
    frames = np.array([[[80000.0, 12.0]], [[2.0, 14.0]]], dtype=np.float32)
    time, image, mask = reduce_bin((np.array([0.0, 0.0625]), frames))
    np.testing.assert_equal(time, 0.03125)
    np.testing.assert_equal(image, [[40001.0, 13.0]])
    np.testing.assert_equal(mask, [[True, False]])
    with pytest.raises(ValueError, match="four tiles"):
        read_field([], 12, 1, 2)
