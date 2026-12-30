"""Independent limits for a signed speed extension and symmetric phase diagnostics."""

import sys
from pathlib import Path
from unittest import TestCase

import numpy as np
import pytest

MODEL = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
BOX = MODEL / "background-box-size"
sys.path[:0] = [str(MODEL), str(BOX)]
import phase_neighbors as pairs  # noqa: E402
import signed_reach as reach  # noqa: E402
from velocity_search import field_settings  # noqa: E402

check = TestCase()


def test_annulus():
    # At 80 au the escape disk ends near 7 arcseconds/day. Choose a two-unit step.
    direction = np.array([1.0, 0.0, 0.0])
    grid = reach.annulus(direction, 80.0, 21.0) * (180 * 3600 / np.pi / 80)
    np.testing.assert_array_equal(grid[:, 0], np.zeros(len(grid)))
    offsets = {tuple(pair) for pair in np.rint(grid[:, 1:]).astype(int)}
    check.assertEqual(len(offsets), len(grid))
    np.testing.assert_allclose(grid, np.rint(grid), atol=1e-12)
    for u, v in [(18, 0), (-18, 0), (0, -18), (0, 18), (0, 22)]:
        check.assertIn((u, v), offsets)
    for u, v in [(0, 0), (6, 0), (16, 16), (0, 24)]:
        check.assertNotIn((u, v), offsets)
    check.assertEqual(reach.annulus(direction, 30.0, 21.0).shape, (0, 3))
    for span in (0, np.nan, np.inf):
        with pytest.raises(ValueError):
            reach.annulus(direction, 80.0, span)


def test_signed_grid():
    for field in ("14", "32"):
        with field_settings(field):
            rows = reach.sites()
            check.assertEqual(len(rows), 32)
            check.assertEqual([next(c for c, _, _ in rows if c // 16 == j) for j in range(4)], [0, 16, 33, 50])


def test_tail():
    # The two largest sampled pixels straddle the 32-row strip boundary.
    cube = np.broadcast_to(np.arange(8.0)[:, None, None], (8, 64, 32)).copy()
    cube[0, 31:33, 2] = -30
    use = np.ones(len(cube), bool)
    q, adj, energy = pairs.measure(cube, use, 0)
    check.assertEqual(adj, 0.25)
    check.assertAlmostEqual(energy.sum(), 8 * 64 * 32)
    cube[0, 32, 2], cube[0, 33, 2] = cube[0, 33, 2], cube[0, 32, 2]
    other, isolated, _ = pairs.measure(cube, use, 0)
    check.assertEqual(isolated, 0)
    check.assertEqual(other, q)
    with pytest.raises(ValueError, match="sampled"):
        pairs.measure(cube, use, 8)
    with pytest.raises(ValueError):
        pairs.measure(np.zeros_like(cube), use, 0)
    with pytest.raises(ValueError):
        pairs.measure(cube, use & False, 0)
