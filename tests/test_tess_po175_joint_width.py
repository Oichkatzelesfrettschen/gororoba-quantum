"""The joint width of eight known bodies: their places, stacks, guards and verdict."""

import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_body_width as bw  # noqa: E402
import po175_joint_width as jw  # noqa: E402


def strip_of(band: str) -> bw.Strip:
    first, last = jw.BANDS[band]
    times = np.arange(2910.33, 2936.8, 0.125)
    parts = times[:, None] + (np.arange(6) - 2.5) / 48
    return bw.Strip(
        Path(), np.arange(len(times)), times, parts, np.array([45, first]), np.array([2048, last - first + 1])
    )


class BodyTest(unittest.TestCase):
    def test_the_place_of_every_body_judged_is_known_to_a_tenth_of_a_pixel(self) -> None:
        with (jw.OUT / "orbit-uncertainty.tsv").open(newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        good = []
        for row in rows:
            errors = [row["ra_3sigma_arcsec"], row["dec_3sigma_arcsec"]]
            known = "-" not in errors and max(map(float, errors)) <= jw.MOST_UNCERTAIN
            self.assertEqual(known, row["judged"] == "yes")
            good += [("59:" if row["sector"] == "59" else "") + row["name"]] if known else []
        self.assertEqual(set(good), set(jw.ORDER))

    def test_every_body_has_its_box_and_its_places(self) -> None:
        known = jw.bodies()
        paths = [b.at(np.arange(*jw.TIMES, 0.125)) for b in known.values()]
        for name in jw.BODIES:
            bw.box_of(strip_of("low"), known[name], (0, 0))
            self.assertTrue(np.isfinite([known[name].core, known[name].share]).all())
            moves = bw.places(strip_of("old"), known[name], paths, bw.PLACES)
            self.assertEqual(len(set(moves)), bw.PLACES)

    def test_the_stack_names_no_body_twice_and_knows_the_light_of_each(self) -> None:
        self.assertEqual(len(set(jw.ORDER)), 8)
        light = jw.lights(jw.ORDER)
        self.assertEqual(int(light.argmax()), jw.ORDER.index(jw.BRIGHTEST))
        self.assertNotIn(jw.BRIGHTEST, jw.rest(jw.ORDER))
        np.testing.assert_allclose(light[3:], bw.lights(bw.ORDER))


class VerdictTest(unittest.TestCase):
    def test_a_contradiction_of_the_rest_is_undecided(self) -> None:
        self.assertEqual(jw.joined("stands", "reverses"), "undecided")
        self.assertEqual(jw.joined("reverses", "stands"), "undecided")
        for whole in ("stands", "reverses", "undecided", "no reading"):
            self.assertEqual(jw.joined(whole, "undecided"), whole)
            self.assertEqual(jw.joined(whole, "no reading"), whole)

    def test_a_stack_far_from_its_planted_stars_in_height_is_undecided(self) -> None:
        at = {"height": 20.0, "planted_height": 19.0, "whole": 1.0, "excess_interval": [-0.1, 0.05]}
        self.assertEqual(jw.call_of(at, 0.075), "stands")
        self.assertEqual(jw.call_of({**at, "planted_height": 17.5}, 0.075), "undecided")
        self.assertEqual(jw.call_of({**at, "height": 0.0}, 0.075), "no reading")


class GuardTest(unittest.TestCase):
    def test_nothing_fixed_before_changes_once_a_sector_is_open(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(jw, "OUT", Path(name)):
            (Path(name) / "opened-59").write_text("x")
            with self.assertRaises(SystemExit):
                jw.rehearse_cmd(Path(name))

    def test_the_sector_is_marked_before_its_pixels_and_read_once(self) -> None:
        jw.bodies()
        with tempfile.TemporaryDirectory() as name, mock.patch.object(jw, "OUT", Path(name)):
            out = Path(name)
            with self.assertRaises(SystemExit):
                jw.read_cmd(out)
            (out / "rehearsal.json").write_text("{}")
            seen = []

            def fake(strip: bw.Strip, moves: dict[str, list[None]]) -> dict[str, np.ndarray]:
                seen.append((out / "opened-59").exists())
                self.assertEqual(moves, {n: [None] for n in jw.BODIES})
                return {n: np.ones((1, 1, 2, 5)) for n in moves}

            with (
                mock.patch.object(jw, "gate_strip"),
                mock.patch.object(bw, "load_strip", return_value=strip_of("low")),
                mock.patch.object(jw, "read_all", fake),
            ):
                jw.read_cmd(out)
                with self.assertRaises(SystemExit):
                    jw.read_cmd(out)
                (out / "sums-59-low.npz").rename(out / "moved.npz")
                with self.assertRaises(FileExistsError):
                    jw.read_cmd(out)
            self.assertEqual(seen, [True])


@unittest.skipUnless((jw.OUT / "sums-59-old.npz").exists(), "the rehearsal is not recorded")
class WholeRunTest(unittest.TestCase):
    """The judgment from the sums to the verdict, on planted stars of the old bands in place of the eight bodies."""

    def judge(self, broken: tuple[str, ...] = (), kind: int = bw.EXPECTED) -> dict:
        ours, theirs = jw.load_sums("old"), bw.load_sums("old")
        with tempfile.TemporaryDirectory() as name:
            out, other = Path(name) / "joint", Path(name) / "five"
            out.mkdir()
            other.mkdir()
            shutil.copy(jw.OUT / "sums-59-old.npz", out)

            def body(held: dict[str, np.ndarray], key: str) -> np.ndarray:
                one = held[f"planted/{key}"][7, kind]
                return np.full_like(one, np.nan) if key in broken else one

            bw.save_sums(out / "sums-59-low.npz", {f"body/59:{n}": body(ours, f"59:{n}") for n in jw.BODIES})
            (out / "opened-59").write_text(";".join(jw.BODIES) + "\n")
            for band, names in bw.BODIES.items():
                held = {f"planted/{n}": theirs[f"planted/{n}"] for n in names}
                bw.save_sums(other / f"sums-{band}.npz", {**held, **{f"body/{n}": body(theirs, n) for n in names}})
                (other / f"opened-{band}").write_text(";".join(names) + "\n")
            jw.bodies(), bw.bodies()
            with (
                mock.patch.object(jw, "OUT", out),
                mock.patch.object(bw, "OUT", other),
                mock.patch.object(bw, "ROUNDS", 2),
                mock.patch.object(bw, "false_passes", return_value={}),
                mock.patch.object(bw, "break_even", return_value=0.085),
            ):
                jw.main(["judge"])
                found = json.loads((out / "verdict.json").read_text())
                with self.assertRaises(SystemExit):
                    jw.main(["judge"])
        return found

    def test_planted_stars_in_place_of_the_bodies(self) -> None:
        found = self.judge()
        self.assertEqual(found["bodies"], list(jw.ORDER))
        self.assertIn(found["verdict"], ("stands", "undecided"))

    def test_bodies_without_a_reading_leave_the_stack(self) -> None:
        found = self.judge((jw.BRIGHTEST,))
        self.assertEqual(found["bodies"], list(jw.rest(jw.ORDER)))
        self.assertEqual(found["all"], found["without_2003_VS2"])
        self.assertEqual(self.judge(jw.ORDER)["verdict"], "no reading")


if __name__ == "__main__":
    unittest.main()
