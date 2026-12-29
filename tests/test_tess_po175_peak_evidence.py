"""The peak-shape readings and the same-date ZTF stack of the sector 59 peak, on built inputs."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_map_null as mn  # noqa: E402
import po175_peak_shape as shape  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_ztf_sector59 as ztf  # noqa: E402

EVIDENCE = ROOT / "docs" / "evidence" / "tess-tglc-star-model"


def steady(drift: float, width: float = 1.3, off: tuple[int, int] = (0, 0)) -> tuple[mn.Images, np.ndarray, np.ndarray]:
    """Noiseless filtered images of a source that drifts from the track by drift px at either end."""
    bins = 80
    times = np.arange(bins) / 8
    track = np.stack([np.linspace(40.0, 25.0, bins), np.full(bins, 30.0)], 1)
    lever = np.linspace(-1, 1, bins)
    y, x = np.indices((60, 70))
    u = np.stack(
        [
            np.exp(
                -((x - np.rint(t[0]) - off[0]) ** 2 + (y - np.rint(t[1] + s * drift) - off[1]) ** 2) / (2 * width**2)
            )
            for t, s in zip(track, lever, strict=True)
        ]
    )
    images = np.stack([u, np.ones_like(u)], -1).astype(np.float32)
    return mn.as_images(np.ascontiguousarray(images)), track, times


class ReadingTest(unittest.TestCase):
    def test_a_steady_source_on_the_track(self) -> None:
        images, track, times = steady(0.0)
        found = shape.readings(images, track, times, np.zeros(2), np.arange(len(track)), (0.0, 1.0))
        # Half a pixel at the ends rounds to the same pixels, so it ties.
        self.assertLessEqual(found["drift_px"], 0.5)
        self.assertEqual(found["drift_gain"], 0.0)
        self.assertAlmostEqual(found["bin_dispersion"], 0.0, places=9)
        self.assertGreater(found["fade"], 0.1)
        self.assertLess(abs(found["shape_width"] - 1.3), 0.25)

    def test_a_drifting_source_is_found_at_its_drift(self) -> None:
        images, track, times = steady(3.0)
        found = shape.readings(images, track, times, np.zeros(2), np.arange(len(track)), (0.0, 1.0))
        self.assertAlmostEqual(found["drift_px"], 3.0, delta=0.75)
        self.assertGreater(found["drift_gain"], 0.0)

    def test_a_source_that_goes_out_is_not_steady(self) -> None:
        images, track, times = steady(0.0)
        dark = images.flat.reshape(images.shape).copy()
        dark[40:] = 1j
        found = shape.readings(
            mn.Images(dark.reshape(-1), images.shape), track, times, np.zeros(2), np.arange(80), (0.0, 1.0)
        )
        self.assertGreater(found["segment_dispersion"], 1.0)
        self.assertGreater(found["bin_dispersion"], 0.1 / ps.kappa())

    def test_the_dispersions_do_not_follow_the_spread_of_the_controls(self) -> None:
        # A high z selects maps with a small spread, so a reading divided by it would differ by selection alone.
        images, track, times = steady(3.0)
        first, second = (
            shape.readings(images, track, times, np.zeros(2), np.arange(len(track)), (0.0, sd)) for sd in (1.0, 0.5)
        )
        for name in ("bin_dispersion", "segment_dispersion", "shape_width", "drift_px"):
            self.assertEqual(first[name], second[name])
        self.assertAlmostEqual(second["height"], 2 * first["height"])

    def test_pairs_use_each_planted_source_once(self) -> None:
        planted = [{"zmax": z} for z in (3.5, 3.9, 4.0, 5.0)]
        found = shape.paired([{"zmax": z} for z in (3.9, 3.95, 4.1)], planted)
        self.assertEqual(sorted(p["zmax"] for p in found), [3.5, 3.9, 4.0])
        with self.assertRaises(ValueError):
            shape.paired([{"zmax": 4.0}] * 5, planted)

    def test_the_area_counts_ties_half(self) -> None:
        self.assertEqual(shape.area(np.array([1.0, 2.0]), np.array([1.0, 2.0])), 0.5)
        self.assertEqual(shape.area(np.array([1.0, 2.0]), np.array([3.0])), 1.0)


class StackTest(unittest.TestCase):
    offset = np.array([11.5, 86.3])

    def test_no_offset_cell_holds_the_control(self) -> None:
        found = ztf.cells(self.offset)
        self.assertEqual((found[0], len(found)), ((0.0, 0.0), 79))
        apart = [np.hypot(*(np.array(c) + self.offset)) for c in found[1:]]
        self.assertGreater(min(apart), ztf.CONTROL_CLEAR)

    def test_a_drifting_source_is_recovered(self) -> None:
        times = np.linspace(ztf.START, ztf.STOP, 9)
        body = {"x": 72.0 + 5.0, "y": -72.0 - 3.0, "vx": 0.21, "vy": -0.14, "bend": 2.0}
        size = 2 * ztf.HALF + 1
        top = np.zeros((9, size, size), np.float32)
        weight = np.ones_like(top)
        for k, place in enumerate(np.rint(ztf.drift(body, times)).astype(int) + ztf.HALF):
            top[k, place[1], place[0]] = 4.0
        with mock.patch.multiple(ztf, RATE=0.28, BEND=2.0):
            best, trial = ztf.scan((top, weight, times), [(72.0, -72.0), (0.0, 72.0)])
        self.assertAlmostEqual(best[0], 12.0, places=4)
        self.assertEqual(best[1], 0.0)
        self.assertLessEqual(
            np.abs(ztf.drift(dict(zip(body, trial[0], strict=True)), times) - ztf.drift(body, times)).max(), 2.0
        )

    def verdict(self, target: float, control: float = 9.0, planted: float = 8.0) -> str:
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            zero = {k: 0.0 for k in ("cx", "cy", "x", "y", "vx", "vy", "bend")}
            rows = [{"cell": "offset", **zero, "S": s} for s in np.linspace(5.0, 6.0, 78)]
            ztf.write_table(out / "cells.tsv", [*rows, {"cell": "control", **zero, "S": control}])
            ztf.write_table(out / "injections.tsv", [{"r": m, "S": planted} for m in ztf.MAGNITUDES for _ in range(60)])
            (out / "target.json").write_text(json.dumps({"S": target, "halves": [5.0, 5.0]}))
            return str(ztf.judge(out)["verdict"])

    def test_the_four_verdicts(self) -> None:
        self.assertEqual(self.verdict(15.0), "a body")
        self.assertEqual(self.verdict(6.05), "follow-up")
        self.assertEqual(self.verdict(5.5), "no body to r 22.1")
        self.assertEqual(self.verdict(5.5, control=5.5), "no reading: the control is missed")
        self.assertEqual(self.verdict(5.5, planted=5.0), "no reading: too shallow")

    def test_the_scan_follows_the_sway_of_a_distance(self) -> None:
        times = np.linspace(ztf.START, ztf.STOP, 9)
        sway = np.stack([3.0 * np.cos(times), 3.0 * np.sin(times)], -1)
        size = 2 * ztf.HALF + 1
        top = np.zeros((9, size, size), np.float32)
        for k, place in enumerate(np.rint(np.array([72.0, -72.0]) + sway).astype(int) + ztf.HALF):
            top[k, place[1], place[0]] = 4.0
        maps = (top, np.ones_like(top), times)
        with mock.patch.multiple(ztf, RATE=0.0, BEND=0.0):
            read = [ztf.scan(maps, [(72.0, -72.0)], s)[0][0] for s in (sway, None, -sway)]
        self.assertAlmostEqual(read[0], 12.0, places=4)
        self.assertLess(max(read[1:]), 8.0)

    def test_the_search_over_distance_reaches_both_ends(self) -> None:
        # Bodies at 55 au leave the path of 39 au by 3 arcsec, and one trial distance lost 18 of 30 of them.
        out = EVIDENCE / "blind-s19-ccd3/po175-ztf-sector59"
        one, every = (json.loads((out / f"{n}.json").read_text()) for n in ("parallax", "every-distance"))
        near, far = (f"{au:.1f}" for au in every["ends_au"])
        self.assertLess(one["by_distance_au"][far]["above_the_bar"], 15)
        for au in (near, far):
            self.assertGreaterEqual(every["planted"]["21.7"][au]["above_the_bar"], 27)
        self.assertLess(every["target"]["S"], every["bar"])

    def test_the_target_waits_for_the_null_and_the_planted_bodies(self) -> None:
        with tempfile.TemporaryDirectory() as name, self.assertRaises(ValueError):
            ztf.target_cmd(Path(name), Path(name))


if __name__ == "__main__":
    unittest.main()
