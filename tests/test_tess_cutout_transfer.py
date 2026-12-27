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
