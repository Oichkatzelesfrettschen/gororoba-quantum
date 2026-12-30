"""The sector 86 map null: the rate a control layout gives, the replayed rule and the source-free centers."""

import json
import sys
import unittest
from itertools import product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_sector as ps  # noqa: E402
import po175_sector86_null as sn  # noqa: E402

# Development draws: values of one retained ANU record fix the synthetic fields.
VALUES = json.loads((ROOT / "docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json").read_text())["values"]


def simulated_shares(offsets: np.ndarray, fields: int, per_px2: float) -> np.ndarray:
    """The pass shares counted on fields of random points with random heights, map by map, with no area formula."""
    rng = np.random.default_rng(VALUES[1])
    reach = float(np.abs(offsets).max()) + ps.MAP_HALF
    passes = np.zeros(ps.MAX_REACHED + 1)
    for _ in range(fields):
        count = rng.poisson(per_px2 * (2 * reach) ** 2)
        x, y = rng.uniform(-reach, reach, (2, count))
        height = rng.random(count)
        inside = (np.abs(x) <= ps.MAP_HALF) & (np.abs(y) <= ps.MAP_HALF)
        if not inside.any():
            continue
        best = int(np.flatnonzero(inside)[np.argmax(height[inside])])
        if max(abs(x[best]), abs(y[best])) > ps.EDGE_LIMIT:
            continue
        held = (np.abs(x - offsets[:, :1]) <= ps.MAP_HALF) & (np.abs(y - offsets[:, 1:]) <= ps.MAP_HALF)
        above = int((held & (height >= height[best])).any(1).sum())
        if above <= ps.MAX_REACHED:
            passes[above] += 1
    return passes / fields


class LayoutTest(unittest.TestCase):
    def test_separate_controls_give_the_rank_chance(self) -> None:
        # 64 controls that share no pixel with each other or the center are exchangeable with it.
        apart = np.array([p for p in product(range(-44, 45, 11), repeat=2) if p != (0, 0)][:64], float)
        shares = sn.pass_shares(apart)
        expected = (ps.EDGE_LIMIT / ps.MAP_HALF) ** 2 / 65
        self.assertAlmostEqual(shares[0], expected, delta=1e-5)
        # Two higher maxima in one map count twice in the sum of multiplicities, so the other shares lie below.
        self.assertTrue((np.diff(shares) < 0).all())
        self.assertLess(1 - shares.sum() / (4 * expected), 0.03)

    def test_crowded_controls_against_counted_fields(self) -> None:
        # The fields count the maps that hold a higher maximum, with no sum of multiplicities.
        fields = 6000
        counted = simulated_shares(sn.OFFSETS_86, fields, 0.05)
        shares = sn.pass_shares(sn.OFFSETS_86)
        self.assertLess(abs(counted.sum() - shares.sum()), 4 * np.sqrt(shares.sum() / fields) + 0.003)
        self.assertGreater(counted[0] / counted.sum(), 0.6)

    def test_the_two_layouts_differ_in_the_passes_with_none_above(self) -> None:
        wide, dense = sn.pass_shares(ps.OFFSETS), sn.pass_shares(sn.OFFSETS_86)
        self.assertLess(wide[0] / wide.sum(), 0.35)
        self.assertGreater(dense[0] / dense.sum(), 0.75)


class ReplayTest(unittest.TestCase):
    def setUp(self) -> None:
        bins = 96
        times = np.arange(bins) * 0.125
        times[bins // 2 :] += 1.375
        track = np.stack([np.linspace(85.0, 30.0, bins), np.linspace(30.4, 32.6, bins)], 1)
        self.box = sn.Box(times, track, (64, 112))
        rng = np.random.default_rng(VALUES[2])
        self.cube = 100 + rng.standard_normal((bins, 64, 112))

    def test_both_routes_to_the_background_modes_agree(self) -> None:
        first = sn.replay(self.box, self.cube, 0.71)
        second = sn.replay(self.box, self.cube, 0.71, gram=True)
        self.assertEqual((first["by_gram"], second["by_gram"]), (0, 1))
        self.assertAlmostEqual(first["zmax"], second["zmax"], places=3)
        self.assertEqual((first["gx"], first["gy"], first["reached"]), (second["gx"], second["gy"], second["reached"]))

    def test_a_planted_source_passes_and_reads_its_place(self) -> None:
        import blind_s19_cross_search as xs

        planted = xs.gaussian_inject(self.cube, (self.box.track + [1.0, -2.0])[None], 8.0, ps.SIGMA_PSF)
        found = sn.replay(self.box, planted, 0.71)
        self.assertEqual(found["passes"], 1)
        self.assertLessEqual(np.hypot(found["gx"] - 1.0, found["gy"] + 2.0), 0.75)

    def test_a_diverging_svd_takes_the_other_route(self) -> None:
        from unittest import mock

        with mock.patch.object(ps, "fields", side_effect=np.linalg.LinAlgError):
            self.assertEqual(sn.replay(self.box, self.cube, 0.71)["by_gram"], 1)


class CentersTest(unittest.TestCase):
    def test_no_center_reads_a_raw_pixel_of_the_target(self) -> None:
        track = np.stack([np.linspace(128.0, 28.7, 40), np.linspace(30.4, 32.7, 40)], 1)
        box = sn.Box(np.arange(40.0), track, (64, 128))
        strip = sn.Strip(Path(), np.arange(40), (400, 93), (248, 900))
        found = sn.centers(strip, box)
        self.assertGreater(len(found), 50)
        rounded = np.rint(track).astype(int)
        reach = sn.mn.RAW_HALF
        low, high = rounded.min(0) - reach, rounded.max(0) + reach
        shifts = np.vstack([[0.0, 0.0], sn.OFFSETS_86])
        for center in found:
            apart = (low + center + shifts > high) | (high + center + shifts < low)
            self.assertTrue(apart.any(1).all(), center)
            x, y = 400 + center[0], 93 + center[1]
            self.assertTrue(0 <= x <= 900 - 128 and 0 <= y <= 248 - 64)


if __name__ == "__main__":
    unittest.main()
