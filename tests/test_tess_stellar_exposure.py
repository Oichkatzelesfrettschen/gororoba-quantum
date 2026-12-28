"""Exercise tilted backgrounds, signed fluxes, withheld stars and common support."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from tess import stellar_exposure as s  # noqa: E402


def test_native_flux_survives_tilt_and_is_signed():
    y, x = np.indices((11, 11))
    psf = np.exp(-((x - 5.25) ** 2 + (y - 5) ** 2) / 2)
    image = 23 + 2 * x - y - 17 * psf / psf.sum()
    xy = np.array([[[5.25, 5.0]]])
    a, q = s.gaussian_terms(image, xy, 1)
    np.testing.assert_allclose(a / q, -17, atol=1e-9)
    with pytest.raises(ValueError, match="outside"):
        s.gaussian_terms(image, xy + 1, 1)
    image[0, 0] = np.nan
    with pytest.raises(ValueError, match="invalid stamp"):
        s.gaussian_terms(image, xy, 1)


def test_validation_leaves_out_the_damaged_star():
    color = np.linspace(0.1, 1.4, 40)
    result = np.column_stack([color * 0.2 + 0.1, color * 0.01, -color * 0.1])
    result[3, 0] += 2
    fit = s.calibration(color, result, 0.7)
    np.testing.assert_allclose(fit["heldout_residuals"][3], [2, 0, 0], atol=1e-12)
    np.testing.assert_allclose(fit["at_color"], [0.24, 0.007, -0.07])
    with pytest.raises(ValueError, match="support"):
        s.calibration(color, result, 2.0)
    with pytest.raises(ValueError, match="support"):
        s.calibration(color[:8], result[:8], 0.7)


def test_peak_refinement_and_edge_failure():
    offsets = s.grid(2, 0.25)
    scores = -np.sum((offsets - [0.08, -0.05]) ** 2, axis=1)
    np.testing.assert_allclose(s.subpixel(scores[None], offsets, 0.25), [[0.08, -0.05]])
    with pytest.raises(ValueError, match="adjacent"):
        s.subpixel(offsets[:, 0][None], offsets, 0.25)


def test_controls_repeat_search_and_keep_ties():
    terms = np.ones((2, 2, 3, 2))
    terms[:, 0] = [[2, 3], [1, 3], [1, 4]]
    offsets = np.array([[0, 0], [0, 1]])
    result = s.summarize(terms, offsets)
    np.testing.assert_equal(result["forced"]["local_rank"], 1 / 3)
    np.testing.assert_equal(result["fitted"]["local_rank"], 1)
    terms[0, 1, 1, 1] = 0
    with pytest.raises(ValueError, match="support"):
        s.summarize(terms, offsets)
