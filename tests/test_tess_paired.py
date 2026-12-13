"""Calibrate common-bin support and robust dispersion."""

import numpy as np
import pytest

from tess.paired import paired_contrast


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
