"""Tests of the orbit cover against the array form of the ZTF stack, on paths without a random generator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from tess import orbit_family  # noqa: E402

DAYS = np.linspace(-50.0, 50.0, 23)


def array_form(paths: np.ndarray, offset: float, rate: float, tolerance: float) -> list[int]:
    """The loop of Geometry.family, which compares each path with every kept one in full."""
    design = np.stack([np.ones_like(DAYS), DAYS], 1)
    solve = np.linalg.pinv(design)
    kept: list[int] = []
    for i, path in enumerate(paths):
        gap = path - paths[kept]
        fit = np.einsum("pt,ntk->npk", solve, gap)
        rest = np.abs(gap - np.einsum("tp,npk->ntk", design, fit)).max((1, 2), initial=0.0)
        near = (np.abs(fit[:, 0]).max(1, initial=0.0) <= offset) & (np.abs(fit[:, 1]).max(1, initial=0.0) <= rate)
        if not (near & (rest <= tolerance)).any():
            kept.append(i)
    return kept


def family(count: int) -> np.ndarray:
    k = np.arange(count)[:, None]
    bend, shift, rate = np.sin(0.37 * k) * 4e-3, np.cos(1.1 * k) * 1.6, np.sin(2.3 * k) * 0.12
    x = shift + rate * DAYS + bend * DAYS**2
    y = -0.6 * shift + 0.5 * rate * DAYS + np.cos(0.19 * k) * 3e-3 * DAYS**2
    return np.stack([x, y], -1)


class Cover(unittest.TestCase):
    def test_it_keeps_the_orbits_of_the_array_form(self) -> None:
        paths = family(240)
        sizes = set()
        for offset, rate, tolerance in ((1.0, 0.08, 1.2), (3.0, 0.3, 1.2), (1.0, 0.08, 6.0), (0.0, 0.0, 0.0)):
            kept = orbit_family.cover(paths, DAYS, offset, rate, tolerance).tolist()
            self.assertEqual(kept, array_form(paths, offset, rate, tolerance))
            sizes.add(len(kept))
        self.assertEqual(max(sizes), 240)
        self.assertLess(min(sizes), 60)

    def test_each_bound_decides_alone(self) -> None:
        still = np.zeros((len(DAYS), 2))
        moves = {
            "offset": still + [0.0, 2.0],
            "rate": still + DAYS[:, None] * [0.0, 0.2],
            "bend": still + (DAYS[:, None] ** 2 - (DAYS**2).mean()) * [0.0, 2e-3],
        }
        for name, moved in moves.items():
            paths = np.stack([still, moved])
            for bound in moves:
                wide = {b: 9.0 if b == bound else 0.1 for b in moves}
                kept = orbit_family.cover(paths, DAYS, wide["offset"], wide["rate"], wide["bend"])
                self.assertEqual(len(kept), 1 if bound == name else 2, (name, bound))

    def test_paths_of_another_shape_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            orbit_family.cover(np.zeros((3, 5, 2)), DAYS, 1.0, 1.0, 1.0)


if __name__ == "__main__":
    unittest.main()
