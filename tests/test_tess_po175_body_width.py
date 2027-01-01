"""The width of known bodies: their places, their planted stars, the stack and the verdict."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np
import pytest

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
        # Each step scores every retained map again, so this reads the steps beside the limit alone.
        near = bw.STEPS[(bw.STEPS > 0.0725) & (bw.STEPS < 0.0925)]
        with mock.patch.object(bw, "STEPS", near):
            self.assertEqual(bw.break_even(), 0.085)
        self.assertLess(near[0], 0.085)

    @pytest.mark.audit
    def test_break_even_is_the_first_of_all_steps(self) -> None:
        self.assertEqual(bw.break_even(), 0.085)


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

            gates = mock.patch.object(hw, "gate_strip"), mock.patch.object(bw, "plan_of")
            with gates[0], gates[1], mock.patch.object(bw, "read_strip", fake):
                bw.read_cmd(out, "low")
                self.assertEqual(seen, [True])
                with self.assertRaises(SystemExit):
                    bw.read_cmd(out, "low")
                (out / "sums-low.npz").rename(out / "moved.npz")
                with self.assertRaises(FileExistsError):
                    bw.read_cmd(out, "low")
            self.assertEqual(seen, [True])

    def test_a_missing_star_stops_the_read_before_the_mark(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(bw, "OUT", Path(name)):
            (Path(name) / "rehearsal.json").write_text("{}")
            strip = strip_of(1469, 1)
            with mock.patch.object(hw, "gate_strip"), mock.patch.object(bw, "load_strip", return_value=strip):
                with self.assertRaises(SystemExit):
                    bw.read_cmd(Path(name), "low")
            self.assertFalse((Path(name) / "opened-low").exists())


def serial(call: Any, items: Any, **_: Any) -> list[Any]:
    return [call(item) for item in items]


class WholeRunTest(unittest.TestCase):
    """read and judge from the first step to the verdict, on planted stars of the old band in place of the bodies."""

    def run_all(self, out: Path, broken: tuple[str, ...] = ()) -> dict[str, Any]:
        import parallel

        for name in ("stars.json", "rehearsal.json"):
            shutil.copy(bw.OUT / name, out / name)
        held = bw.load_sums("old")
        calls: list[str] = []

        def fake_sums(cube: np.ndarray, times: np.ndarray, track: np.ndarray) -> np.ndarray:
            # Each item reads one body: its planted stars place by place, then, at the end of a band, the bodies.
            name, place, kind = queue.pop(0)
            calls.append(name)
            if place is None:
                if name in broken:
                    raise ValueError("a map keeps under half of its bins")
                return np.asarray(held[f"planted/{name}"][7, bw.EXPECTED])
            return np.asarray(held[f"planted/{name}"][place, kind])

        with mock.patch.object(bw, "OUT", out), mock.patch.object(hw, "gate_strip"):
            for band, names in bw.BODIES.items():
                first, last = hw.BANDS[band]
                strip = strip_of(last - first + 1, first)
                blank = np.broadcast_to(np.float32(0), (len(strip.times), last - first + 1, 2048))
                queue: list[tuple[str, int | None, int]] = [
                    (n, k, kind) for n in names for k in range(bw.PLACES) for kind in range(len(bw.KINDS))
                ]
                queue += [(n, None, 0) for n in names]
                load, patches = np.load, {"load_strip": strip, "sums": fake_sums}

                def fake_load(path: Path, *args: Any, blank: np.ndarray = blank, load: Any = load, **more: Any) -> Any:
                    return blank if Path(path).name == "cube.npy" else load(path, *args, **more)

                with (
                    mock.patch.object(bw, "load_strip", return_value=patches["load_strip"]),
                    mock.patch.object(bw, "sums", fake_sums),
                    mock.patch.object(bw, "plant", side_effect=lambda cube, *_: cube),
                    mock.patch.object(np, "load", fake_load),
                    mock.patch.object(parallel, "ordered_map", serial),
                ):
                    bw.main(["read", "--strip", str(out), "--band", band])
                self.assertEqual(queue, [])
            bw.main(["judge"])
            stored: dict[str, Any] = json.loads((out / "verdict.json").read_text())
            bw.ps.compare(json.loads(json.dumps(bw.verdict_record())), stored, "verdict", bw.ps.TABLE_TOLERANCE)
            with self.assertRaises(SystemExit):
                bw.main(["judge"])
        return stored

    def quick(self, broken: tuple[str, ...] = ()) -> dict[str, Any]:
        """The run with two rounds of stacks and without the retained maps."""
        counts = mock.patch.object(bw, "false_passes", return_value={})
        limit = mock.patch.object(bw, "break_even", return_value=0.085)
        with counts, limit, mock.patch.object(bw, "ROUNDS", 2), tempfile.TemporaryDirectory() as name:
            return self.run_all(Path(name), broken)

    @pytest.mark.audit
    def test_the_whole_run_counts_the_false_passes(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            found = self.run_all(Path(name))
        self.assertEqual(set(found["false_passes"]), {"excess", "low", "high"})
        self.assertEqual({v["map_rule"] for v in found["false_passes"].values()}, {224})
        self.assertEqual(found["limit_px"], 0.075)

    def test_planted_stars_in_place_of_the_bodies_give_their_own_verdict(self) -> None:
        found = self.quick()
        self.assertEqual(found["bodies"], list(bw.ORDER))
        self.assertEqual(set(found["alone"]), set(bw.ORDER))
        held, light = bw.load_sums("old"), bw.lights(bw.ORDER)
        parts = np.stack([held[f"planted/{n}"][7, bw.EXPECTED] for n in bw.ORDER])
        self.assertAlmostEqual(found["stack"]["width"], bw.measure(bw.stack(parts, light))["width"], places=6)
        self.assertIn(found["verdict"], ("undecided", "stands"))

    def test_a_body_without_a_reading_leaves_the_stack(self) -> None:
        found = self.quick(("(2023 XA13)",))
        self.assertEqual(found["bodies"], list(bw.BODIES["low"]))

    def test_no_body_with_a_reading_gives_no_reading(self) -> None:
        found = self.quick(bw.ORDER)
        self.assertEqual((found["bodies"], found["verdict"]), ([], "no reading"))

    def test_a_planted_place_without_a_reading_is_dropped(self) -> None:
        held = bw.load_sums("old")
        held[f"planted/{bw.ORDER[0]}"][3] = np.nan
        stacks = bw.planted_stacks(held, bw.ORDER, bw.lights(bw.ORDER), bw.EXPECTED)
        self.assertEqual(sum(s["whole"] == 0 for s in stacks), bw.ROUNDS)


if __name__ == "__main__":
    unittest.main()
