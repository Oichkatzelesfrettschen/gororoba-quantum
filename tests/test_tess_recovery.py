"""Negative controls for selection, clocks and paired support."""

import numpy as np
import pytest

from tess.recovery import (
    calibration,
    detector_count,
    direct_check,
    empirical_template,
    paired_fit,
    rank_fields,
    response,
)


def test_density():
    counts = {(100 + 180 * i, 1): n for i, n in enumerate([4, 20, 5, 10, 8, 0, 21])}
    np.testing.assert_equal(rank_fields(10, counts), [(640, 1), (820, 1), (280, 1), (460, 1)])
    for v in (None, -1, False, 0):
        with pytest.raises(ValueError):
            rank_fields(10, {**counts, (280, 1): v})


def test_reflection():
    h = np.arange(4) / 24
    v = np.column_stack([np.ones(4), h, np.zeros(4)])
    direct = np.stack([v[[0, 1, 3]], v[[3, 2, 0]]])

    epochs = np.stack([h[[0, 1, 3]], h[[3, 2, 0]]])

    def check(d):
        return direct_check(h[[0, 1, 3]], h, v, d, epochs, lambda z: 10 * z[..., :2])

    np.testing.assert_allclose(check(direct)[1], 0, atol=1e-12)
    epochs[1, 1] += 1e-5
    with pytest.raises(ValueError, match="epochs"):
        check(direct)
    epochs[1, 1] = h[2]
    direct[1, 1] = v[1]
    with pytest.raises(ValueError, match="ephemeris"):
        check(direct)


def test_common_mask_and_phase():
    stars = np.zeros((5, 19, 19))
    stars[:, 9, 9] = 1
    centers = np.full((5, 2), 9)
    k = empirical_template(stars, centers, [0.5, 0])
    np.testing.assert_allclose(k.sum(), 1.0)
    np.testing.assert_allclose(k[5, 5], k[5, 6])
    stars[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        empirical_template(stars, centers, [0, 0])
    patches = np.stack([k, 3 * k])
    patches[0, 0, :] = np.nan
    noise = np.ones_like(patches)
    noise[1, 1, :] = 0
    a, b = paired_fit(np.tile(k, (2, 2, 1, 1)), patches, noise)
    np.testing.assert_equal([a[-1], b[-1]], [99, 99])
    np.testing.assert_allclose(b[0] - a[0], 2.0)


def test_response():
    a = np.zeros((51, 3))
    b = np.tile([2, -0.1, 0.04], (51, 1))
    b[0, 2] = np.nan
    var = np.ones(51)
    ratios, leak, bins, _ = response(a, b, var, 2.0)
    np.testing.assert_allclose(ratios, [1, -0.05, 0.02])
    np.testing.assert_allclose(leak, 0.05)
    np.testing.assert_equal(bins, np.arange(1, 51))
    var[1] = 1e-9
    with pytest.raises(ValueError, match="effective"):
        response(a, b, var, 2.0)
    a[2, 0] = np.nan
    with pytest.raises(ValueError, match="common"):
        response(a, b, var, 2.0)


def test_detector_count():
    def count(ids):
        return detector_count(
            ids, [[99.5, 10], [239.5, 10]], [10, 18], 2, lambda sky, base: sky + base - 1, (100, 10), 140
        )

    np.testing.assert_equal(count([2**59, 2**59 + 1]), 1)
    for ids in ([1], [2, 2], [2.0, 3.0]):
        with pytest.raises(ValueError):
            count(ids)


def test_complete_calibration():
    null = np.zeros((5, 4, 2))
    tracks = np.tile([0.9, -0.05, 0.01], (5, 3, 4, 5, 1))
    tracks[0, 0, 0, :2] = np.nan
    np.testing.assert_equal(calibration(null, tracks)[0], True)
    null[0, 2, 1] = -3
    np.testing.assert_equal(calibration(null, tracks)[0], False)
    null.fill(0)
    tracks[0, 0, 0, 2] = np.nan
    np.testing.assert_equal(calibration(null, tracks)[0], False)
    tracks[-1, -1, :, :, 2] = 0.051
    np.testing.assert_equal(calibration(null, tracks)[2][-1]["accepted"], False)
    tracks[0, 0, 0, 2, 1] = 0
    with pytest.raises(ValueError):
        calibration(null, tracks)


def test_marginal_gate_and_grid():
    with pytest.raises(ValueError, match="grid"):
        rank_fields(10, {(100 + i, 1): 10 for i in range(4)})
    with pytest.raises(ValueError, match="flux"):
        response(np.zeros((50, 3)), np.ones((50, 3)), np.ones(50), True)
    tracks = np.tile([1.0, 0.0, 0.0], (5, 3, 4, 5, 1))
    cell = tracks[0, 0].reshape(20, 3)
    cell[:9, 0] = 0
    cell[9:18, 1] = 50
    passed, _, records = calibration(np.zeros((5, 4, 2)), tracks)
    np.testing.assert_equal((passed, records[0]["jointly_inside"]), (True, 2))


def test_template_worker_equivalence(monkeypatch):
    stars = np.zeros((64, 19, 19))
    stars[:, 9, 9] = np.arange(1, 65)
    stars[:, 9, 10] = 0.4
    stars[1, 0, 0] = np.nan
    centers = np.full((len(stars), 2), 9)
    monkeypatch.setenv("GOROROBA_WORKERS", "1")
    serial = empirical_template(stars, centers, [-0.3, 0.2])
    monkeypatch.setenv("GOROROBA_WORKERS", "2")
    np.testing.assert_array_equal(serial, empirical_template(stars, centers, [-0.3, 0.2]))
