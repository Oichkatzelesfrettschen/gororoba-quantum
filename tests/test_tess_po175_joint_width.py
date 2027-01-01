"""The joint width of eight known bodies: their places, stacks, guards and verdict."""

import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_body_width as bw  # noqa: E402
import po175_joint_width as jw  # noqa: E402

import parallel  # noqa: E402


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
        paths = [b.at(np.arange(jw.TIMES[0], jw.TIMES[1], 0.125)) for b in known.values()]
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

    def test_a_stack_near_the_end_of_the_planted_heights_is_undecided(self) -> None:
        planted = [
            {"height": h, "width": 0.9 + 0.01 * (k % 3), "whole": 1.0} for k, h in enumerate(np.arange(5.0, 45.0))
        ]
        for height, call in ((20.0, "stands"), (6.0, "undecided"), (43.0, "undecided"), (60.0, "undecided")):
            at = jw.beside({"height": height, "width": 0.9, "whole": 1.0}, planted)
            self.assertEqual(bw.verdict_of(at, 0.075), "stands")
            self.assertEqual(jw.call_of(at, 0.075), call)
        self.assertEqual(jw.call_of({**at, "height": 0.0}, 0.075), "no reading")

    def test_no_stack_is_compared_with_one_that_shares_a_place(self) -> None:
        names = tuple("abcdefgh")
        one = np.arange(bw.PLACES)[:, None].repeat(len(jw.KINDS), 1)
        held = {f"planted/{n}": one + 100 * b for b, n in enumerate(names)}
        with (
            mock.patch.object(bw, "stack", lambda parts, light: set(parts.tolist())),
            mock.patch.object(bw, "measured", lambda places: {"places": places}),
        ):
            by_kind = [bw.planted_stacks(held, names, np.ones(8), kind) for kind in range(len(jw.KINDS))]
        self.assertEqual({len(s["places"]) for s in by_kind[0]}, {8})
        seen = []

        def fake(at: dict, others: list[dict]) -> dict:
            self.assertTrue(others)
            self.assertFalse(any(at["places"] & o["places"] for o in others))
            seen.append(at)
            return {}

        serial = mock.patch.object(parallel, "ordered_map", lambda call, items, **_: [call(i) for i in items])
        with serial, mock.patch.object(jw, "beside", fake):
            jw.judged(by_kind, [bw.EXPECTED], 8)
        self.assertEqual(len(seen), bw.ROUNDS * bw.PLACES)

    def test_sector_86_alone_has_no_scale_twice(self) -> None:
        self.assertEqual(jw.scales_of(bw.ORDER), tuple(bw.SCALES))
        self.assertEqual(jw.scales_of(jw.rest(jw.ORDER)), jw.SCALES)


class GuardTest(unittest.TestCase):
    def test_nothing_fixed_before_changes_once_a_sector_is_open(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(jw, "OUT", Path(name)):
            (Path(name) / "opened-59").write_text("x")
            with self.assertRaises(SystemExit):
                jw.rehearse_cmd(Path(name))

    def test_the_stars_of_sector_59_wait_for_the_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(jw, "OUT", Path(name)):
            with self.assertRaisesRegex(SystemExit, "verdict comes first"):
                jw.stars_cmd(Path(name))

    def test_a_star_core_is_flagged_by_size_and_error(self) -> None:
        body = bw.Body("a", 1.0, None, 0.70, 0.8)
        near = [{"core": c, "share": 0.8} for c in (0.75, 0.76, 0.74, 0.75, 0.75, 0.76)]
        self.assertTrue(jw.star_record(near, body)["flagged"])
        self.assertFalse(jw.star_record([{**s, "core": s["core"] - 0.03} for s in near], body)["flagged"])
        wide = [{**s, "core": c} for s, c in zip(near, (0.5, 1.0, 0.6, 0.9, 0.75, 0.75), strict=True)]
        self.assertFalse(jw.star_record(wide, body)["flagged"])
        self.assertIsNone(jw.star_record(near[:4], body)["flagged"])
        self.assertIsNone(jw.star_record([], body)["flagged"])

    def test_signal_over_noise_is_the_height(self) -> None:
        import po175_width_after as after

        total = jw.load_sums("low")[f"body/{jw.BRIGHTEST}"]
        found = after.parts(total)
        self.assertAlmostEqual(found["signal"] / found["noise"], found["height"])
        faint, bright = ({**found, "signal": found["signal"] * k} for k in (0.5, 1.5))
        light = after.light_of(found, {1.0: [faint], 2.0: [bright]})
        self.assertAlmostEqual(light["light"], 1.5)
        self.assertFalse(after.light_of(bright, {1.0: [faint], 2.0: [found]})["inside_the_planted_range"])
        alike = after.over_planted(found, [found, {**found, "whole": 0.0}])
        self.assertEqual((alike["height"], alike["signal"], alike["planted_whole"]), (1.0, 1.0, 1))

    def test_the_wing_reading_changes_the_star_alone(self) -> None:
        import po175_width_explore as explore

        cube, track, light = np.zeros((2, 3, 3)), np.zeros((2, 2)), np.ones((2, 1, 2))
        planted: list[tuple[Any, ...]] = []

        def plant(*given: Any) -> Any:
            planted.append(given)
            return given[0]

        sums = jw.load_sums("low")[f"body/{jw.BRIGHTEST}"]
        strip = mock.Mock(times=np.arange(2.0))
        with (
            mock.patch.object(bw, "cut", return_value=(cube, track, light)),
            mock.patch.object(bw, "plant", side_effect=plant),
            mock.patch.object(bw, "sums", return_value=sums),
        ):
            found = explore.Wing(strip, 0.9, 0.7)((1, 2))
        body = jw.bodies()[jw.BRIGHTEST[3:]]
        self.assertEqual(
            [p[2:] for p in planted], [(body.light, 0.0, body.core, body.share), (body.light, 0.0, 0.9, 0.7)]
        )
        self.assertTrue(all(p[0] is cube and p[1] is light for p in planted))
        self.assertEqual(found[0], found[1])

    def test_the_sector_is_marked_before_its_pixels_and_read_once(self) -> None:
        jw.bodies()
        with tempfile.TemporaryDirectory() as name, mock.patch.object(jw, "OUT", Path(name)):
            out = Path(name)
            with self.assertRaises(SystemExit):
                jw.read_cmd(out)
            (out / "rehearsal.json").write_text("{}")
            seen: list[bool] = []
            asked: list[dict] = []

            def fake(strip: bw.Strip, moves: dict[str, list[None]]) -> dict[str, np.ndarray]:
                seen.append((out / "opened-59").exists())
                asked.append(moves)
                return {n: np.ones((len(m), 1, 2, 5)) for n, m in moves.items()}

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
            self.assertEqual(seen, [True, True])
            self.assertEqual(list(asked[0]), [jw.BRIGHTEST[3:]])
            self.assertEqual(len(asked[0][jw.BRIGHTEST[3:]]), bw.PLACES)
            self.assertEqual(asked[1], {n: [None] for n in jw.BODIES})
            self.assertEqual(len(asked), 2)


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

            around = f"planted/{jw.BRIGHTEST}"
            low = {f"body/59:{n}": body(ours, f"59:{n}") for n in jw.BODIES} | {around: ours[around]}
            bw.save_sums(out / "sums-59-low.npz", low)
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

    def test_the_height_of_the_others_does_not_silence_their_contradiction(self) -> None:
        with mock.patch.object(jw, "call_of", return_value="stands"):
            with mock.patch.object(bw, "verdict_of", return_value="reverses"):
                self.assertEqual(self.judge()["verdict"], "undecided")
            with mock.patch.object(bw, "verdict_of", return_value="undecided"):
                self.assertEqual(self.judge()["verdict"], "stands")

    def test_bodies_without_a_reading_leave_the_stack(self) -> None:
        found = self.judge((jw.BRIGHTEST,))
        self.assertEqual(found["bodies"], list(jw.rest(jw.ORDER)))
        self.assertEqual(found["all"], found["without_2003_VS2"])
        self.assertEqual(self.judge(jw.ORDER)["verdict"], "no reading")


if __name__ == "__main__":
    unittest.main()
