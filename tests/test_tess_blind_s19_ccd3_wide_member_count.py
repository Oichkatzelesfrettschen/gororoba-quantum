"""Plane count of the wide member count when every lattice axis is coarse: one lattice point counts once."""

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
        return mc.plane_count(world, 1, np.eye(2), None, coarse, fine, (0, 0), np.array([0.5, 0.5]), 10, "cpu")


class AllCoarsePlane(unittest.TestCase):
    def test_admitted_point_counts_once(self):
        self.assertEqual(all_coarse(True), (1.0, 0.0, 10, 10))

    def test_rejected_point_counts_zero(self):
        self.assertEqual(all_coarse(False), (0.0, 0.0, 10, 0))
