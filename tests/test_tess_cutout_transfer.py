"""Finite controls for the cutout amplitude response."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"))
import cutout_transfer as c  # noqa: E402


def test_local_box_is_the_full_image_operator():
    a = np.sin(np.arange(2 * 34 * 41).reshape(2, 34, 41) * 0.721)
    xy = np.array([[12.0, 12.0], [27.6, 20.5]])
    patch = c.patches(a, xy, c.MARGIN)
    for width in c.WIDTHS:
        full = a - median_filter(a, size=(1, width, width))
        np.testing.assert_array_equal(c.spatial(patch, width), c.patches(full, xy, 5))
    with pytest.raises(ValueError, match="margin"):
        c.patches(a, xy - 1, c.MARGIN)


def test_amplitude_projection():
    template = np.arange(12.0).reshape(3, 2, 2)
    for factor in (0.0, 0.5, 1.0, -1.0):
        np.testing.assert_equal(c.project(template, template * factor), factor)
    with pytest.raises(ValueError, match="empty"):
        c.project(template * 0, template)
    with pytest.raises(ValueError, match="support"):
        c.project(template, template * np.nan)


def test_radius_control_preserves_direct_light():
    base = np.arange(25 * 25, dtype=float).reshape(1, 25, 25)
    light = np.zeros_like(base)
    light[0, 12, 12] = 2.0
    change = np.zeros_like(base)
    change[0, 12, 15] = 10.0
    path = np.zeros((1, 2))
    original = c.spatial(base, 7)
    measured = base + light - change
    np.testing.assert_allclose(
        c.response_at_radius(base, measured, light, path, 2), c.spatial(base + light, 7) - original
    )
    full = c.spatial(measured, 7) - original
    np.testing.assert_allclose(c.response_at_radius(base, measured, light, path, 10), full)
    np.testing.assert_equal(np.any(full != c.spatial(base + light, 7) - original), True)
