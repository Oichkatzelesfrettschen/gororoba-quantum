"""Variance, reference grouping, image masks and matched-support controls."""

import hashlib
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from tess import reference_noise as noise  # noqa: E402
from tess import warp_controls as warp


def test_shared_reference_and_separation():
    east = np.arange(-91, 92)
    raw = np.stack([np.stack([east.astype(float), np.ones(len(east))])] * 2)
    shared, _ = noise.evaluate(raw, [1, 1], east)
    separate, _ = noise.evaluate(raw, [1, 2], east)
    np.testing.assert_allclose(shared["grouped"], 2 * shared["diagonal"])
    np.testing.assert_allclose(separate["grouped"], separate["diagonal"])
    raw[:, 0, east > 10] *= 10
    louder, _ = noise.evaluate(raw, [1, 1], east)
    np.testing.assert_equal(louder["grouped"], shared["grouped"])
    np.testing.assert_allclose(louder["observed"], 100 * shared["observed"])
    raw[0, 1, :2] = 0
    np.testing.assert_equal(noise.evaluate(raw, [1, 1], east), None)
    with pytest.raises(ValueError, match="invalid exposure"):
        noise.evaluate(raw, [1], east)


def test_every_completion_preserves_known_exceedances():
    result = noise.bounds([[4, 3, 1, np.nan], [1, np.nan, 4, 0]], 0, [1, 2, 3])
    np.testing.assert_equal(result["lower"], 0.5)
    np.testing.assert_equal(result["upper"], 1.0)
    with pytest.raises(ValueError):
        noise.bounds([[1.0, 0.0]], 0, [0])
    with pytest.raises(ValueError):
        noise.bounds([[np.nan, 0.0]], 0, [1])


def test_masked_photometry_and_star_loss():
    data = np.full((50, 50), 4.0)
    mask = np.zeros_like(data, dtype=int)
    variance = np.ones_like(data)
    data[24, 24] += 80
    data[0, 0] = np.nan
    xy = np.array([[24.0, 24.0], [4.0, 4.0]])
    np.testing.assert_allclose(warp.photometry(data, mask, variance, xy), [80, np.nan])
    mask[24, 24] = 1
    np.testing.assert_equal(np.isnan(warp.photometry(data, mask, variance, xy)).all(), True)
    mask[24, 24] = 0
    variance[24, 24] = 0
    np.testing.assert_equal(np.isnan(warp.photometry(data, mask, variance, xy)).all(), True)
    with pytest.raises(ValueError):
        warp.photometry(data, mask[:, 1:], variance, xy)


def test_selection_requires_common_positions_and_halves():
    flux = np.r_[15.0, np.linspace(-1, 1, 100)]
    sample = [({"mjd": 52900 + i}, (flux.copy(), 1.0)) for i in range(6)]
    np.testing.assert_equal(warp.summarize(sample)["passes"], True)
    for i in [1, 3, 5]:
        sample[i][1][0][0] = -1
    np.testing.assert_equal(warp.summarize(sample)["passes"], False)
    sample[0][1][0][1] = np.nan
    sample[1][1][0][2] = np.nan
    np.testing.assert_equal(warp.summarize(sample)["status"], "insufficient matched support")
    np.testing.assert_equal(warp.summarize(sample[:4])["status"], "insufficient epochs")


def test_wrong_file_and_escape(tmp_path):
    p = tmp_path / "file"
    p.write_bytes(b"right")
    records = {"file": hashlib.sha256(p.read_bytes()).hexdigest()}
    np.testing.assert_equal(warp.verified(tmp_path, "file", records), p)
    p.write_bytes(b"wrong")
    with pytest.raises(ValueError, match="changed"):
        warp.verified(tmp_path, "file", records)
    with pytest.raises(ValueError, match="unregistered"):
        warp.verified(tmp_path, "../file", records)
