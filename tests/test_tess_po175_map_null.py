"""The PO175 map null: the batched map, the lattice, the rule, the intervals and the planted controls."""

import json
import sys
import unittest
from itertools import product
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_map_null as mn  # noqa: E402
import po175_sector as ps  # noqa: E402

# Development draws: values of one retained ANU record fix the synthetic fields.
VALUES = json.loads((ROOT / "docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json").read_text())["values"]


def noise_images(bins: int, ny: int, nx: int) -> np.ndarray:
    rng = np.random.default_rng(VALUES[0])
    images = rng.standard_normal((bins, ny, nx, 2)).astype(np.float32)
    images[..., 1] = rng.uniform(0.5, 1.5, (bins, ny, nx)).astype(np.float32)
    return images


def field(bins: int = 160, ny: int = 64, nx: int = 128) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """White noise on a flat sky with one orbit gap, and a track like the sector 59 one, shortened."""
    rng = np.random.default_rng(VALUES[0])
    times = np.arange(bins) * 0.125
    times[bins // 2 :] += 1.375
    cube = 100 + rng.standard_normal((bins, ny, nx))
    track = np.stack([np.linspace(40.0, 86.0, bins), np.linspace(30.0, 32.0, bins)], 1)
    return cube, times, track


def sector_of(images: np.ndarray, track: np.ndarray) -> ps.Sector:
    n = len(track)
    return ps.Sector(59, images[..., 0], np.arange(float(n)), track, np.arange(n), ps.OFFSETS, None)


class BatchedMapTest(unittest.TestCase):
    def setUp(self) -> None:
        self.images = noise_images(48, 48, 80)
        # Bins without weight must leave the map, as in po175_sector.map_support.
        self.images[[0, 5, 47]] = 0.0
        self.track = np.stack([np.linspace(20.3, 58.9, 48), np.linspace(22.1, 24.6, 48)], 1)
        self.sector = sector_of(self.images, self.track)

    def test_bit_for_bit_against_map_scores(self) -> None:
        for center in ((0.0, 0.0), (8.0, -8.0), (-3.0, 5.0)):
            old, _, used = ps.map_scores(self.sector, self.images, np.array(center), 0.71)
            new, bins = mn.map_values(mn.as_images(self.images), self.track, np.arange(48), np.array(center), 0.71)
            np.testing.assert_array_equal(new, old)
            self.assertEqual(len(bins), used)
            self.assertEqual(used, 45)

    def test_a_transposed_grid_and_a_float32_sum_are_rejected(self) -> None:
        old = ps.map_scores(self.sector, self.images, np.zeros(2), 0.71)[0]
        self.assertFalse(np.array_equal(old.reshape(41, 41).T.ravel(), old))
        images = mn.as_images(self.images)
        bins = mn.map_values(images, self.track, np.arange(48), np.zeros(2), 0.71)[1]
        values = mn.gather(images, bins, *mn.coordinates(self.track, bins, np.zeros(2), ps.MAP_AXIS))
        self.assertFalse(np.array_equal(ps.scores(values, 0.71), old))

    def test_position_reads_the_track_as_reproduce_does(self) -> None:
        found = mn.position(mn.as_images(self.images), self.track, np.array([8.0, -8.0]), 0.71)
        uw = ps.sample(self.images, self.track, np.arange(48), np.array([[8.0, -8.0]]))
        self.assertEqual(found["single"], float(ps.scores(uw, 0.71)[0]))


def pixels(track: np.ndarray, center: tuple[int, int], half: int) -> set[tuple[int, int, int]]:
    """(bin, x, y) of every raw pixel within half of the rounded track moved by center."""
    out = set()
    for t, (x, y) in enumerate(np.rint(track + center).astype(int)):
        out |= {(t, x + i, y + j) for i, j in product(range(-half, half + 1), repeat=2)}
    return out


class LatticeTest(unittest.TestCase):
    track = np.stack([np.linspace(190.0, 286.0, 40), np.linspace(157.0, 159.0, 40)], 1)

    def test_disjoint_spacing_follows_the_kernel(self) -> None:
        import blind_s19_cross_search as xs

        self.assertEqual(mn.KERNEL_HALF, xs.KERNEL_HALF)
        self.assertEqual((mn.RAW_HALF, mn.DISJOINT_PX), (10, 21))
        base = pixels(self.track[:3], (0, 0), mn.RAW_HALF)
        self.assertFalse(base & pixels(self.track[:3], (mn.DISJOINT_PX, 0), mn.RAW_HALF))
        self.assertTrue(base & pixels(self.track[:3], (mn.DISJOINT_PX - 1, 0), mn.RAW_HALF))
        self.assertGreaterEqual(mn.PITCH, mn.DISJOINT_PX)
        self.assertEqual(mn.PITCH % 8, 0)

    def test_margins_and_the_target_exclusion(self) -> None:
        shape = (320, 640)
        kept = mn.lattice(shape, self.track, True)
        every = mn.lattice(shape, self.track, False)
        reach = int(ps.MAP_HALF) + ps.EDGE_PX
        for center in every:
            at = self.track[None] + (np.asarray(center) + mn.ALL_OFFSETS)[:, None]
            self.assertTrue((at >= reach - 0.5).all())
            self.assertTrue((at <= np.array(shape[::-1]) - 1 - reach + 0.5).all())
        box = np.rint(self.track).min(0) - mn.RAW_HALF, np.rint(self.track).max(0) + mn.RAW_HALF

        def meets(center: tuple[int, int]) -> bool:
            for offset in mn.ALL_OFFSETS:
                low, high = box[0] + center + offset, box[1] + center + offset
                if (low <= box[1]).all() and (high >= box[0]).all():
                    return True
            return False

        self.assertGreater(len(kept), 0)
        self.assertFalse(any(meets(c) for c in kept))
        dropped = set(every) - set(kept)
        self.assertIn((0, 0), dropped)
        self.assertTrue(all(meets(c) for c in dropped))


def found(top: float, controls: list[float], edge: bool = False) -> list[dict]:
    singles = [(-1.0) ** k for k in range(64)]
    own = {"top": top, "gx": 0.0, "gy": 0.0, "edge": edge, "single": 0.0}
    return [own, *({"top": v, "single": s} for v, s in zip(controls, singles, strict=True))]


class RuleTest(unittest.TestCase):
    def test_primary_and_secondary_readings(self) -> None:
        sd = float(np.std([(-1.0) ** k for k in range(64)], ddof=1))
        controls = [5.0] * 3 + [1.0] * 61
        published = np.array([9.0] * 4 + [1.0] * 60)
        ruled = mn.rule(found(4.0, controls), published)
        self.assertEqual((ruled["reached"], ruled["passes"]), (3, 1))
        self.assertAlmostEqual(ruled["zmax"], 4.0 / sd)
        self.assertEqual((ruled["reached_registered"], ruled["passes_registered"]), (4, 0))
        self.assertEqual(mn.rule(found(4.0, [5.0] * 4 + [1.0] * 60), published)["passes"], 0)
        self.assertEqual(mn.rule(found(9.5, controls, edge=True), published)["passes"], 0)
        with self.assertRaises(ValueError):
            mn.rule(found(4.0, controls)[:-1], published)

    def test_exchangeable_chance(self) -> None:
        self.assertEqual(mn.RANK_CHANCE, 4 / 65)

    def test_wilson_and_clustered_maps(self) -> None:
        np.testing.assert_allclose(mn.wilson(0.0, 10), [0.0, 0.277533], atol=1e-5)
        # Passes that come in whole slabs carry far fewer independent maps than their count.
        rows = [{"strip": "s", "cx": 24 * k, "hit": float(k // 5 % 4 == 0)} for k in range(200)]
        read = mn.interval(rows, "hit", VALUES[1])
        self.assertEqual((read["maps"], read["blocks"]), (200, 40))
        self.assertLess(read["effective_maps"], 60)
        width = read["wilson_effective_95"][1] - read["wilson_effective_95"][0]
        self.assertGreater(width, 1.5 * np.subtract(*read["wilson_all_maps_95"][::-1]))
        # Passes spread more evenly than chance would leave count as no more than the maps there are.
        even = [{"strip": "s", "cx": 24 * k, "hit": float(k % 5 == 0)} for k in range(203)]
        self.assertEqual(mn.interval(even, "hit", VALUES[1])["effective_maps"], 203)


@pytest.mark.audit
class PlantedControlTest(unittest.TestCase):
    """Every reading moves past what it reads with no cause planted, on one white-noise field."""

    readings: dict[str, dict]
    plants: dict[str, str | None]

    @classmethod
    def setUpClass(cls) -> None:
        cube, times, track = field()
        peak = np.array([1.0, 4.0])
        images = mn.as_images(np.ascontiguousarray(ps.fields(cube, times), dtype=np.float32))
        bins = mn.map_values(images, track, np.arange(len(track)), np.zeros(2), ps.kappa())[1]
        planted = mn.planted_cubes(cube, times, track, bins, peak, ps.FLUXES[1])
        control = mn.Control(times, track, peak, ps.kappa())
        cls.plants = {name: expected for name, (_, expected) in planted.items()}
        cls.readings = {"unplanted": control(cube)}
        for name, (copy, _) in planted.items():
            cls.readings[name] = control(copy)

    def beyond(self, plant: str, key: str, others: tuple[str, ...] = ("unplanted", "moving")) -> None:
        self.assertGreater(self.readings[plant][key], max(self.readings[name][key] for name in others))

    def test_each_plant_moves_its_reading(self) -> None:
        self.beyond("star", "corr_flux")
        self.beyond("jitter", "corr_gradient")
        self.beyond("light", "corr_level")
        self.beyond("light", "corr_level_residual")
        self.beyond("gap", "gap_share")
        self.beyond("static", "reversed_ratio")
        self.beyond("static", "row_width_px")
        self.beyond("tall", "column_width_px")
        low = min(self.readings[n]["segment_min_ratio"] for n in ("unplanted", "moving"))
        self.assertLess(self.readings["segment"]["segment_min_ratio"], low)

    def test_shoulder_fires_for_the_outside_source_alone(self) -> None:
        self.assertEqual(self.readings["outside"]["shoulder"], 1)
        self.assertEqual(self.readings["moving"]["shoulder"], 0)
        self.assertEqual(
            set(self.plants), {"moving", "outside", "star", "jitter", "light", "gap", "segment", "static", "tall"}
        )


def null_rows(reach: int, count: int = 100, shoulders: float = 0.0) -> list[dict]:
    """Null readings spread over 0 to 1, of which reach have a z of 9."""
    keys = [key for key, _ in mn.FLAGS.values()]
    return [
        {
            **{key: k / count for key in keys},
            "edge": 0,
            "zmax": 9.0 if k < reach else 1.0,
            "gx": 0.0,
            "gy": 0.0,
            "shoulder": int(k < shoulders * count),
        }
        for k in range(count)
    ]


class ShoulderTest(unittest.TestCase):
    def test_only_a_higher_point_outside_the_registered_map_makes_a_shoulder(self) -> None:
        axis = mn.EXTENDED_AXIS
        yy, xx = np.meshgrid(axis, axis, indexing="ij")
        column, row = (int(np.argmin(np.abs(axis - v))) for v in (1.0, 4.0))

        def bump(x: float, y: float) -> np.ndarray:
            return np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2)

        self.assertFalse(mn.beyond_map(bump(1.0, 4.0), column, row))
        # A higher point inside the registered map is not a shoulder of anything outside it.
        self.assertFalse(mn.beyond_map(bump(0.5, 4.25), column, row))
        self.assertTrue(mn.beyond_map(bump(1.0, 6.5), column, row))


class AssignmentTest(unittest.TestCase):
    quiet = {key: 0.5 for key, _ in mn.FLAGS.values()} | {"reversed_ratio": 0.4, "shoulder": 0, "gx": 1.0, "gy": 4.0}

    def test_noise_is_assigned_or_rejected_by_the_measured_share(self) -> None:
        self.assertEqual(mn.assign(self.quiet, null_rows(5), 4.48)["causes"]["noise_extreme"], "assigned")
        rare = mn.assign(self.quiet, null_rows(0, 2000), 4.48)["causes"]
        self.assertEqual(rare["noise_extreme"], "rejected")
        self.assertEqual(rare["moving_object"], "assigned")
        self.assertEqual(mn.assign(self.quiet, null_rows(0), 4.48)["causes"]["noise_extreme"], "undecided")

    def test_a_flag_assigns_and_a_missed_plant_blocks_rejection(self) -> None:
        fired = mn.assign(self.quiet | {"gap_share": 2.0}, null_rows(5), 4.48)["causes"]
        self.assertEqual((fired["gap_bins"], fired["noise_extreme"]), ("assigned", "undecided"))
        blind = mn.assign(self.quiet, null_rows(5), 4.48, frozenset({"gap"}))["causes"]
        self.assertEqual((blind["gap_bins"], blind["noise_extreme"]), ("undecided", "undecided"))
        low = mn.assign(self.quiet | {"segment_min_ratio": -1.0}, null_rows(0, 2000), 4.48)["causes"]
        self.assertEqual((low["one_segment"], low["moving_object"]), ("assigned", "rejected"))

    def test_clustered_maps_and_common_shoulders_weaken_a_verdict(self) -> None:
        rows = null_rows(0, 400)
        self.assertEqual(mn.assign(self.quiet, rows, 4.48)["causes"]["noise_extreme"], "rejected")
        few = mn.assign(self.quiet, rows, 4.48, independent=0.1)["causes"]["noise_extreme"]
        self.assertEqual(few, "undecided")
        outside = self.quiet | {"shoulder": 1}
        self.assertEqual(mn.assign(outside, null_rows(5), 4.48)["causes"]["outside_structure"], "assigned")
        common = mn.assign(outside, null_rows(5, shoulders=0.2), 4.48)["causes"]["outside_structure"]
        self.assertEqual(common, "undecided")

    def test_a_plant_is_caught_only_where_the_unplanted_cube_is_silent(self) -> None:
        silent: dict[str, bool | None] = {"gap": False, "shoulder": False}
        fired: dict[str, bool | None] = {"gap": True, "shoulder": False}
        self.assertTrue(mn.caught(fired, silent, "gap"))
        self.assertTrue(mn.caught(fired, silent | {"gap": None}, "gap"))
        self.assertFalse(mn.caught(fired, fired, "gap"))
        self.assertFalse(mn.caught(silent, silent, "gap"))
        self.assertTrue(mn.caught(fired, fired, None))
        self.assertFalse(mn.caught(fired, silent, None))

    def test_blind_flags_carry_their_companions(self) -> None:
        controls = {
            "center": [0, 0],
            "unplanted": {},
            "moving": {"expected": "no flag", "caught": False},
            "light": {"expected": "light", "caught": False},
            "gap": {"expected": "gap", "caught": True},
        }
        self.assertEqual(mn.blind_flags(controls), {"light", "light_residual"})


if __name__ == "__main__":
    unittest.main()
