"""The width of known bodies: their places, their planted stars, the stack and the verdict."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_body_width as bw  # noqa: E402
import po175_height_width as hw  # noqa: E402

VALUES = json.loads((ROOT / "docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json").read_text())["values"]


def gaussian_sums(width: float, height: float, at: tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
    """Sums of unit weight whose map is a round Gaussian over controls of mean near 0."""
    z = height * np.exp(-((bw.GRID - np.array(at)) ** 2).sum(1) / (2 * width**2))
    controls = np.tile([-1.0, 1.0], 32) * np.sqrt(63 / 64)
    u = np.concatenate([z, controls]) * np.sqrt(bw.ps.kappa())
    return np.stack([u, np.ones(len(u))])


def strip_of(rows: int, first_row: int) -> bw.Strip:
    times = np.arange(3636.3, 3663.0, 0.125)
    parts = times[:, None] + (np.arange(6) - 2.5) / 48
    corner, size = np.array([45, first_row]), np.array([2048, rows])
    return bw.Strip(Path(), np.arange(len(times)), times, parts, corner, size)


class BodyTest(unittest.TestCase):
    def test_the_stack_holds_the_bodies_expected_above_the_light_of_the_rest(self) -> None:
        known = bw.bodies()
        rows = {"low": hw.BANDS["low"], "high": hw.BANDS["high"]}
        middle = {n: b.at(3649.6) for n, b in known.items()}
        new = [n for n, m in middle.items() if m[0] <= 2092 and any(a <= m[1] <= b for a, b in rows.values())]
        brightest = sorted(new, key=lambda n: -known[n].light)[: len(bw.ORDER)]
        self.assertEqual(set(brightest), set(bw.ORDER))
        for band, names in bw.BODIES.items():
            for name in names:
                self.assertTrue(rows[band][0] <= middle[name][1] <= rows[band][1])

    def test_places_keep_the_box_on_the_strip_and_clear_of_every_known_body(self) -> None:
        known = bw.bodies()
        paths = bw.paths_of(known)
        for band, names in (*bw.BODIES.items(), ("old", bw.ORDER)):
            first, last = hw.BANDS[band]
            strip = strip_of(last - first + 1, first)
            for name in names:
                moves = bw.places(strip, known[name], paths, bw.PLACES)
                self.assertEqual(len(set(moves)), bw.PLACES)
                for move in moves:
                    path = known[name].at(strip.times) + move
                    self.assertTrue((path - bw.MARGIN >= strip.corner - 1).all())
                    self.assertTrue((path + bw.MARGIN <= strip.corner + strip.size).all())
                    box = path.min(0) - bw.MARGIN, path.max(0) + bw.MARGIN
                    self.assertFalse(any(((p > box[0] + 1) & (p < box[1] - 1)).all(1).any() for p in paths))

    def test_the_box_of_every_body_lies_on_its_strip(self) -> None:
        known = bw.bodies()
        for band, names in bw.BODIES.items():
            first, last = hw.BANDS[band]
            strip = strip_of(last - first + 1, first)
            blank = np.zeros((len(strip.times), last - first + 1, 2048), np.float32)
            with mock.patch.object(np, "load", return_value=blank):
                for name in names:
                    cube, track, light = bw.cut(strip, known[name], (0, 0))
                    self.assertTrue((track >= np.array(bw.MARGIN)).all())
                    self.assertTrue((track <= np.array(cube.shape[2:0:-1]) - 1 - bw.MARGIN).all())
                    self.assertLess(np.abs(light.mean(1) - track).max(), 0.1)


class ReadingTest(unittest.TestCase):
    def test_measure_returns_the_width_and_the_place(self) -> None:
        found = bw.measure(gaussian_sums(0.87, 6.0, (0.5, -0.25)))
        self.assertAlmostEqual(found["width"], 0.87, places=6)
        self.assertEqual((found["gx"], found["gy"]), (0.5, -0.25))
        self.assertAlmostEqual(found["height"], 6.0, places=6)

    def test_a_higher_peak_beyond_the_reach_is_left(self) -> None:
        both = gaussian_sums(0.8, 5.0)
        both[0] += gaussian_sums(0.5, 9.0, (2.5, 2.5))[0]
        found = bw.measure(both)
        self.assertLessEqual(max(abs(found["gx"]), abs(found["gy"])), bw.REACH)

    def test_the_slope_of_a_source_beside_the_place_is_no_reading(self) -> None:
        beside = bw.measure(gaussian_sums(1.0, 20.0, (2.25, 0.0)))
        self.assertGreater(beside["height"], bw.LEAST_HEIGHT)
        self.assertEqual(beside["whole"], 0.0)
        self.assertEqual(bw.measure(gaussian_sums(0.4, 9.0))["whole"], 0.0)
        with self.assertRaises(ValueError):
            bw.measure(gaussian_sums(1.0, np.nan))

    def test_a_stack_weighs_by_light(self) -> None:
        one, other = gaussian_sums(0.8, 5.0), gaussian_sums(1.6, 5.0)
        alone = bw.measure(bw.stack(np.stack([one, other]), np.array([1.0, 0.0])))
        self.assertAlmostEqual(alone["width"], 0.8, places=6)
        # two equal places of independent noise and equal light gain a factor of sqrt(2) in u over sqrt(w)
        total = bw.stack(np.stack([one, one]), np.array([1.0, 1.0]))
        np.testing.assert_allclose(total[0] / np.sqrt(total[1]), np.sqrt(2) * one[0])

    def test_a_planted_star_holds_its_light_and_smears_along_its_motion(self) -> None:
        light = np.zeros((1, bw.PARTS, 2)) + 20.0
        still = bw.plant(np.zeros((1, 41, 41)), light, 2.0, 0.0, 0.71, 0.74)[0]
        light[0, :, 0] += np.linspace(-1.5, 1.5, bw.PARTS)
        moving = bw.plant(np.zeros((1, 41, 41)), light, 2.0, 0.0, 0.71, 0.74)[0]
        self.assertAlmostEqual(still.sum(), 2.0, delta=0.05)
        self.assertAlmostEqual(moving.sum(), 2.0, delta=0.05)
        x = np.arange(41) - 20.0
        spread = [float((image.sum(0) * x**2).sum() / image.sum()) for image in (still, moving)]
        self.assertAlmostEqual(spread[1] - spread[0], float(np.linspace(-1.5, 1.5, 6).var()), delta=0.05)


class VerdictTest(unittest.TestCase):
    def test_the_four_verdicts(self) -> None:
        def call(height: float, whole: float, *interval: float) -> str:
            return bw.verdict_of({"height": height, "whole": whole, "excess_interval": list(interval)}, 0.085)

        self.assertEqual(call(3.9, 1.0, 0.2, 0.4), "no reading")
        self.assertEqual(call(6.0, 0.0, 0.2, 0.4), "no reading")
        self.assertEqual(call(float("nan"), 1.0, 0.2, 0.4), "no reading")
        self.assertEqual(call(6.0, 1.0, 0.09, 0.4), "reverses")
        self.assertEqual(call(6.0, 1.0, -0.2, 0.08), "stands")
        self.assertEqual(call(6.0, 1.0, -0.1, 0.1), "undecided")

    def test_the_excess_is_read_beside_planted_stars_of_like_height(self) -> None:
        rng = np.random.default_rng(VALUES[2])
        near = [
            {"height": 6 + 0.1 * v, "width": 0.9 + 0.05 * w, "whole": 1.0} for v, w in rng.standard_normal((300, 2))
        ]
        far = [{"height": 12.0, "width": 2.0, "whole": 1.0} for _ in range(900)]
        slopes = [{"height": 6.0, "width": 3.0, "whole": 0.0} for _ in range(300)]
        found = bw.compared({"height": 6.0, "width": 1.2, "whole": 1.0}, near + far + slopes)
        self.assertAlmostEqual(found["excess"], 0.3, delta=0.02)
        self.assertTrue(found["excess_interval"][0] < 0.3 < found["excess_interval"][1])
        self.assertAlmostEqual(found["excess_interval"][1] - found["excess_interval"][0], 0.196, delta=0.05)

    def test_break_even_agrees_with_the_published_counts(self) -> None:
        stored = json.loads((hw.OUT / "descriptive.json").read_text())["false_passes_by_added_px"]
        for added, counts in stored.items():
            self.assertEqual(bw.false_passes(float(added)), counts)
        limit = bw.break_even()
        self.assertTrue(0.05 < limit < 0.10)


class GuardTest(unittest.TestCase):
    def test_nothing_fixed_before_changes_once_a_band_is_open(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(bw, "OUT", Path(name)):
            (Path(name) / "opened-high").write_text("x")
            with self.assertRaises(SystemExit):
                bw.rehearse_cmd(Path(name), Path(name))
            with self.assertRaises(SystemExit):
                bw.stars_cmd({})

    def test_a_band_is_marked_before_its_pixels_and_read_once(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(bw, "OUT", Path(name)):
            out = Path(name)
            with self.assertRaises(SystemExit):
                bw.read_cmd(out, "low")
            (out / "rehearsal.json").write_text("{}")
            seen = []

            def fake(*_: object, **__: object) -> dict[str, np.ndarray]:
                seen.append((out / "opened-low").exists())
                return {"x": np.zeros(1)}

            with mock.patch.object(hw, "gate_strip"), mock.patch.object(bw, "read_strip", fake):
                bw.read_cmd(out, "low")
                self.assertEqual(seen, [True])
                with self.assertRaises(SystemExit):
                    bw.read_cmd(out, "low")
                (out / "sums-low.npz").rename(out / "moved.npz")
                with self.assertRaises(FileExistsError):
                    bw.read_cmd(out, "low")
            self.assertEqual(seen, [True])


if __name__ == "__main__":
    unittest.main()
