"""Check common support, normalization, temporal gaps and weight concentration."""

import numpy as np
import pytest

from tess.calibration import background, contrast, fit_patch, measure, registration_counts


def test_mask_keeps_unit_flux():
    y, x = np.indices((11, 11))
    k = np.exp(-((x - 5) ** 2 + (y - 5) ** 2) / 5)
    image = 7 + 3 * k / k.sum()
    mask = y >= 3
    scale = np.ones_like(k)
    fit = fit_patch(np.stack([k, 2 * k]), image, scale, mask)
    np.testing.assert_allclose(fit[0], 3)
    np.testing.assert_allclose(fit[1], 7)
    np.testing.assert_allclose(fit[2], 1 / fit[3])
    np.testing.assert_equal(fit_patch(np.stack([k, -k]), image, scale, mask) is None, True)
    np.testing.assert_equal(fit_patch(np.stack([k, k]), image, scale, ~mask) is None, True)
    np.testing.assert_equal(fit_patch(np.stack([k, k]), image, scale, (k < 0.2)) is None, True)
    np.testing.assert_equal(fit_patch(np.stack([k, k]), image, 0 * scale, mask) is None, True)


def test_background_sides_and_tube():
    t = np.array([-3, -2, -1.5, 0, 1.5, 2, 3])
    path = np.full((7, 2), 5.0)
    cube = np.broadcast_to(t[:, None, None], (7, 11, 11)).copy()
    cube[0, 0, 0] = np.nan
    patch, noise = background(cube, t, path, 3, 5, 5)
    np.testing.assert_equal(np.isnan(patch[0, 0]) and np.isnan(patch[5, 8]), True)
    np.testing.assert_equal(patch[5, 9] == 0, True)
    np.testing.assert_allclose(noise[5, 9], 2 * 1.4826)


def sample():
    a = np.zeros((85, 50, 2))
    a[1:] = -np.arange(1, 85)[:, None, None]
    return a, np.ones_like(a)


def test_pair_support():
    a, v = sample()
    r = contrast(a, v)
    np.testing.assert_allclose(r["scores"], 42.5 / (1.4826 * 21))
    np.testing.assert_allclose(r["effects"], 0, atol=1e-12)
    a[1, 4, 1] = np.nan
    v[44, 1:, 0] = 1e6
    r = contrast(a, v)
    np.testing.assert_equal(r["keep"][:3], [False, False, True])
    np.testing.assert_equal(np.isnan(r["means"][:, :2]).all(), True)
    np.testing.assert_equal(r["count"][0] == 49 and r["effective"][1, 1, 0] < 30, True)
    np.testing.assert_equal(np.isnan(contrast(a, v, exclude=np.arange(42) < 23)["scores"]).all(), True)


def test_template_uses_shared_weights():
    a, v = sample()
    a[:, :, 1] *= 2
    a[1:, 0, 1] += 12
    v[1:, 0, 1] = 100
    r = contrast(a, v)
    np.testing.assert_allclose(r["means"][0, 0, :4], [1, 1.76, 1, 1.76])
    np.testing.assert_equal(r["means"][0, 0, 4] > 1.9, True)
    np.testing.assert_equal(np.isnan(contrast(a * 0, v)["scores"]).all(), True)
    with pytest.raises(ValueError):
        contrast(a[:-1], v[:-1])


def test_registered_track():
    times = np.arange(7.0)
    cube = np.zeros((7, 20, 20))
    params = np.ones((7, 529))
    path = np.full((7, 2), 10.0)
    args = times, cube, cube.astype(bool), params, path
    with pytest.raises(ValueError):
        measure(*args, np.zeros(2))
    fits = measure(*args, np.array([1.0, 0.0]))
    np.testing.assert_equal(fits.amplitude.shape == (85, 7, 2), True)
    np.testing.assert_equal(np.isnan(fits.amplitude).all(), True)


def test_registration_physical_edge_and_neighbors():
    xy = np.array([[3.75, 5], [10, 10], [12, 10], [16, 10]], float)
    g = np.array([12, 12, 9, 14])
    motion = np.zeros((4, 2))
    ids = ["1", "2", "3", "4"]
    counts, train, check = registration_counts(xy, g, motion, ids, 25, edge=3.5)
    np.testing.assert_equal(train, ["4"])
    np.testing.assert_equal(check, ["1"])
    np.testing.assert_equal(counts[:2], [1, 1])
    np.testing.assert_equal(registration_counts(xy, g, motion, ids, 25)[0][:2], [1, 0])
    for bad in ("1", "02", "2 ", "-2"):
        with pytest.raises(ValueError):
            registration_counts(xy, g, motion, ["1", bad, "3", "4"], 25)


def test_empty_time_and_subnormal_variances():
    a, v = sample()
    with pytest.raises(ValueError, match="empty time"):
        contrast(a[:, :0], v[:, :0])
    np.testing.assert_allclose(contrast(a, v * 1e-310)["scores"], contrast(a, v)["scores"])


def test_aperture_and_parameter_bounds():
    times = np.arange(7.0)
    cube = np.ones((7, 11, 11))
    track = np.full((7, 2), 5.0)
    for i, x, y in [(-1, 5, 5), (7, 5, 5), (2, 4, 5), (3, 5, 6)]:
        with pytest.raises(ValueError, match="outside cube"):
            background(cube, times, track, i, x, y)
    with pytest.raises(ValueError, match="parameter geometry"):
        measure(times, cube, cube.astype(bool), np.ones((1, 529 * 7)), track, np.array([1.0, 0.0]))
    with pytest.raises(ValueError, match="catalog geometry"):
        registration_counts(track, times, track, list("1234567"), 11, separation=np.nan)
