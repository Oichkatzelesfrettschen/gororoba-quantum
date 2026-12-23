"""Wide member count: an all-coarse plane counts its one lattice point once, and the plane limit holds before the
product is built."""

from __future__ import annotations

import sys
import unittest
import unittest.mock
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_wide_member_count as mc  # noqa: E402


def all_coarse(admitted: bool) -> tuple[float, float, int, int]:
    def admit(frame, sky, ref, params, device):
        return np.full(len(params), admitted)

    world = SimpleNamespace(frame=SimpleNamespace(params_from_unit=lambda slab, u: u), sky19=None)
    coarse, fine = np.array([0, 1]), np.array([], dtype=int)
    with unittest.mock.patch.object(mc.cs, "admit", admit):
        x = np.zeros((10, 0))
        return mc.plane_count(world, 1, np.eye(2), None, coarse, fine, (0, 0), np.array([0.5, 0.5]), x, "cpu")


class AllCoarsePlane(unittest.TestCase):
    def test_admitted_point_counts_once(self):
        self.assertEqual(all_coarse(True), (1.0, 0.0, 10, 10))

    def test_rejected_point_counts_zero(self):
        self.assertEqual(all_coarse(False), (0.0, 0.0, 10, 0))


class PlaneLimit(unittest.TestCase):
    def test_count_checked_before_the_product(self):
        # 2,000,001 planes a side on three axes: the product would not fit in memory.
        with self.assertRaisesRegex(ValueError, "exceed 256"):
            mc.plane_values(np.full(3, 1e6), np.arange(3), 256)

    def test_planes_within_the_limit(self):
        self.assertEqual(mc.plane_values(np.array([1.4, 0.6]), np.arange(2), 256), [(-1, 0), (0, 0), (1, 0)])
