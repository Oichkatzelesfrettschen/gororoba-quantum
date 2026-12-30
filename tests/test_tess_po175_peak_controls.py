"""The planted causes of the sector 59 peak: the moved crop, the plants, the cause rule and the body bound."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_map_null as mn  # noqa: E402
import po175_peak_controls as pc  # noqa: E402
import po175_sector as ps  # noqa: E402


def strip(name: str, track: np.ndarray, crop: tuple[int, int, int, int]) -> mn.Strip:
    n = len(track)
    return mn.Strip(name, 59, name == pc.TARGET, Path(), np.arange(n) / 8, np.arange(n), track, (226, 1241), crop)


class NeighborTest(unittest.TestCase):
    def test_the_neighbor_crop_holds_its_track_as_the_target_crop_does(self) -> None:
        home = np.stack([np.linspace(186.6, 90.7, 50), np.linspace(159.0, 156.4, 50)], 1)
        crop = (30, 96, 248, 221)
        moved = pc.neighbor_strip(strip(pc.NEIGHBOR, home - np.floor(home.min(0)), crop))
        np.testing.assert_allclose(moved.track - moved.crop[:2], home - crop[:2])
        work = mn.CropCenter(moved, np.zeros(64), 0.71)
        centers = pc.neighbor_centers(moved, work)
        self.assertEqual(len(centers), 172)
        self.assertTrue(all(min(work.box(c)[:2]) >= 0 for c in centers))

    def test_the_target_strip_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            pc.neighbor_strip(strip(pc.TARGET, np.zeros((4, 2)), (0, 0, 9, 9)))


class PlantTest(unittest.TestCase):
    def test_a_pattern_follows_the_light_under_the_track(self) -> None:
        track = np.stack([np.arange(10.0, 50.0), np.full(40, 20.0)], 1)
        light = np.zeros((40, 60))
        light[24, 30] = 8.0
        here = mn.Scene(
            mn.Images(np.zeros(0), (40, 40, 60)), track, np.arange(40.0), np.stack([light, light]), light, light, 0.71
        )
        found = pc.patterns(here, np.arange(40), np.array([1.0, 4.0]))
        self.assertEqual(np.flatnonzero(found["star"]).tolist(), [19])
        for pattern in found.values():
            self.assertAlmostEqual(float(pattern.mean()), 1.0)
        # Read at the mirror point the star lies off the track, so no star plant exists there.
        self.assertNotIn("star", pc.patterns(here, np.arange(40), np.array([-1.0, -4.0])))

    def test_the_outside_source_lies_beyond_the_map_on_either_side(self) -> None:
        track = np.zeros((3, 2))
        for side in pc.SIDES:
            peak = side * np.array([1.0, 4.0])
            ((path,),) = [paths for name, (_, paths) in pc.layouts(track, peak, side).items() if name == "outside"]
            self.assertGreater(abs(path[0, 1]), ps.MAP_HALF)
            self.assertEqual(np.sign(path[0, 1]), side)

    def test_the_order_visits_every_site_once(self) -> None:
        order = pc.ordered(860)
        self.assertEqual(sorted(order), list(range(860)))
        self.assertGreater(np.ptp(order[:20]), 700)


class FluxTest(unittest.TestCase):
    goal = 4.483

    def test_a_late_crossing_is_closed_and_not_given_up(self) -> None:
        # Flat until the last doubling: the crossing appears only at the largest flux.
        for jump in (90.0, 200.0, 300.0):
            flux, reached = pc.find_flux(lambda f, at=jump: 1.0 if f < at else 1.0 + (f - at) / 5, 0.8, 0.5, self.goal)
            self.assertTrue(reached)
            self.assertAlmostEqual(1.0 + (flux - jump) / 5, self.goal, delta=pc.Z_TOLERANCE)

    def test_a_height_between_two_doublings_is_found(self) -> None:
        def hump(flux: float) -> float:
            return 4.8 - 6 * abs(np.log2(flux / 0.8) - 3.5)

        flux, reached = pc.find_flux(hump, 0.8, 0.0, self.goal)
        self.assertTrue(reached)
        self.assertAlmostEqual(hump(flux), self.goal, delta=pc.Z_TOLERANCE)

    def test_a_narrow_hump_between_two_samples_is_found(self) -> None:
        def hump(flux: float) -> float:
            return float(5 * np.exp(-100 * np.log(flux / 5) ** 2))

        flux, reached = pc.find_flux(hump, 0.8, 0.0, self.goal)
        self.assertTrue(reached)
        self.assertAlmostEqual(hump(flux), self.goal, delta=pc.Z_TOLERANCE)

    def test_a_step_across_the_height_counts_as_reached(self) -> None:
        flux, reached = pc.find_flux(lambda f: 1.0 if f < 7.0 else 9.0, 0.8, 0.0, self.goal)
        self.assertTrue(reached)
        self.assertAlmostEqual(flux, 7.0, places=3)

    def test_a_cause_without_the_height_returns_its_highest_flux(self) -> None:
        flux, reached = pc.find_flux(lambda f: 3.0 - abs(np.log2(f / 3.2)), 0.8, 0.0, self.goal)
        self.assertFalse(reached)
        self.assertAlmostEqual(flux, 3.2, delta=0.1)


def rows(values: list[float], reached: list[int]) -> list[dict[str, float | str]]:
    return [{"cause": "star", "corr_flux": v, "reached": r, "quiet": 0} for v, r in zip(values, reached, strict=True)]


class RuleTest(unittest.TestCase):
    peak = {"corr_flux": -0.003}

    def verdict(self, values: list[float], reached: list[int]) -> dict[str, object]:
        return pc.weigh(rows(values, reached), self.peak, "star")

    def test_two_alike_of_150_reject_and_three_do_not(self) -> None:
        for alike, expected in ((2, "rejected"), (3, "undecided")):
            found = self.verdict([-0.1] * alike + [0.3] * (150 - alike), [1] * 150)
            self.assertEqual((found["like_the_peak"], found["verdict"]), (alike, expected))

    def test_a_missing_reading_betrays_nothing(self) -> None:
        self.assertEqual(self.verdict([float("nan")] * 5 + [0.3] * 145, [1] * 150)["like_the_peak"], 5)

    def test_a_site_out_of_reach_is_not_like_the_peak(self) -> None:
        found = self.verdict([-0.1] * 10 + [0.3] * 140, [0] * 10 + [1] * 140)
        self.assertEqual((found["like_the_peak"], found["reach_the_height"]), (0, 140))

    def test_few_sites_never_reject(self) -> None:
        self.assertEqual(self.verdict([0.3] * 40, [1] * 40)["verdict"], "undecided")

    def test_chance_counts_both_ccds_off_the_edge(self) -> None:
        def maps(high: int, edge: int, n: int) -> list[dict[str, float]]:
            top = [{"zmax": 5.0, "edge": 0.0}] * high + [{"zmax": 5.0, "edge": 1.0}] * edge
            return top + [{"zmax": 3.0, "edge": 0.0}] * (n - high - edge)

        found = pc.chance(maps(2, 3, 430), maps(1, 4, 172), 4.48)
        self.assertEqual((found["reaching"], found["verdict"]), ([2, 1], "rejected"))
        self.assertEqual(pc.chance(maps(2, 0, 430), maps(2, 0, 172), 4.48)["verdict"], "undecided")

    def test_the_body_bound_takes_the_next_fainter_limit(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            counts = {"counts_by_v": {"20.50": 10, "20.75": 20, "21.00": 40}}
            (Path(name) / "distant-bodies.json").write_text(json.dumps(counts))
            # 1.8 e-/s is 20.44 - 0.64 = 19.80 in the TESS band, 20.70 in V.
            found = pc.body_rate(Path(name), 1.8)
        self.assertEqual((found["v_limit"], found["bodies_on_the_sky"]), (20.75, 20))
        self.assertAlmostEqual(found["bodies_in_one_map"], 20 / 41252.96 * 5 * 0.0034352, places=9)


if __name__ == "__main__":
    unittest.main()
