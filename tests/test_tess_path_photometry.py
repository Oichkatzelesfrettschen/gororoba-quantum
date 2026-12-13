"""Check track support, projection and the offset worker on bounded arrays."""

import pickle

import numpy as np
import pytest

from tess.path_photometry import _measure, contrasts, track_amplitudes


def test_track_worker_preserves_gaps_and_fits_a_constant():
    yy, xx = np.indices((23, 23))
    grid = np.exp(-((xx - 11) ** 2 + (yy - 11) ** 2) / 8)
    images = np.full((3, 15, 19), 7.0)
    images[:, 2:13, 4:15] += 4 * grid[1:22:2, 1:22:2]
    images[1, 7, 9] = np.nan
    worker = pickle.loads(pickle.dumps(_measure))
    values = worker(
        0,
        curve=np.tile([9.0, 7.0], (3, 1)),
        normal=np.array([0, 1]),
        t=np.arange(3),
        data=images,
        grid=grid,
        matched=False,
    )
    np.testing.assert_allclose(values, [4, np.nan, 4])


def test_reject_truncated_ephemeris():
    images = np.zeros((3, 15, 19))
    with pytest.raises(ValueError, match="cover observations"):
        next(
            track_amplitudes(
                np.arange(3),
                None,
                images.astype(bool),
                images,
                np.ones((3, 532)),
                np.arange(2),
                np.ones((2, 2)),
                [0],
                matched=True,
            )
        )


def test_support_limits():
    rows = np.repeat(np.arange(41.0)[:, None], 50, axis=1)
    for _, _, counts, n, center, _ in contrasts(rows):
        np.testing.assert_equal([min(counts), n, center], [50, 40, 20.5])
    rows[1, 0] = np.nan
    with pytest.raises(ValueError, match="insufficient support"):
        list(contrasts(rows))
