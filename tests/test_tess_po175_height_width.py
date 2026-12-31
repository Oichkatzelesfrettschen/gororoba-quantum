"""The joint score of peak height and width: its places, its cutoffs, its counts and its guards."""

import json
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
import po175_height_width as hw  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_sector86_null as s86  # noqa: E402

VALUES = json.loads((ROOT / "docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json").read_text())["values"]


def row(cx: int, flux: float, height: float, width: float, passes: int, **more: Any) -> dict[str, Any]:
    head = {"strip": "low", "cx": float(cx), "cy": 0.0, "flux": flux, "blur": hw.STAR_CORE if flux else 0.0}
    head |= {"px": 1.0, "py": 1.0, "failed": 0.0, "mean": 0.01 * (cx % 7), "sd": 1.0 + 0.01 * (cx % 5)}
    return {**head, "height": height, "width": width, "gx": 1.0, "gy": 1.0, "edge": 0.0, "passes": passes, **more}


def synthetic(maps: int, narrower: float, shift: float = 0.0) -> list[dict[str, Any]]:
    """Maps on a square field whose planted peaks are narrower than chance ones by the given px, at like heights; the
    map rule follows the height less the shift, as ranks do.  Every source is there as a star and as a Gaussian."""
    rng = np.random.default_rng(VALUES[2])
    side = int(np.sqrt(maps))
    rows = []
    for k in range(maps):
        bare, planted = 2.8 + 0.5 * rng.standard_normal(), 3.6 + 0.6 * rng.standard_normal()
        width = 1.0 + 0.15 * rng.standard_normal(2)
        flux = hw.FLUXES[k % 2]
        at: dict[str, Any] = {"cy": 24.0 * (k // side)}
        source = (planted + shift, width[1] - narrower, int(planted > 3.5))
        rows.append(row(24 * (k % side), 0.0, bare + shift, width[0], int(bare > 3.5), **at))
        rows.append(row(24 * (k % side), flux, *source, **at))
        rows.append(row(24 * (k % side), 0.74 * flux, *source, blur=0.8, **at))
    return rows


def stars(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in rows if r["blur"] in (0.0, hw.STAR_CORE)]


class PlacesTest(unittest.TestCase):
    def test_lists_match_their_digests(self) -> None:
        kept = {band: len(hw.load_places(band)) for band in hw.BANDS}
        self.assertEqual(kept, {"old": 507, "low": 4372, "high": 836})

    def test_no_place_of_a_new_band_reads_an_old_row(self) -> None:
        for band in hw.NEW:
            first, last = hw.BANDS[band]
            rows = [s86.BOX_CORNER[1] + y for _, y in hw.load_places(band)]
            self.assertGreaterEqual(min(rows), first)
            self.assertLessEqual(max(rows) + 63, last)

    def test_a_body_on_the_track_removes_the_place_and_a_far_one_does_not(self) -> None:
        track = np.stack([np.linspace(28.7, 128.0, 152), np.linspace(30.4, 32.7, 152)], 1)
        box = s86.Box(np.arange(152.0), track, (64, 128))
        middle = np.asarray(s86.BOX_CORNER) + track.mean(0)
        path = middle + np.stack([np.linspace(-50, 50, 200), np.zeros(200)], 1)
        self.assertTrue(hw.body_near((0, 0), box, path))
        self.assertTrue(hw.body_near((0, 36), box, path))
        self.assertFalse(hw.body_near((0, 48), box, path))
        # The far end of a longer path reaches a place that the shorter one leaves.
        self.assertFalse(hw.body_near((192, 0), box, path))
        self.assertTrue(hw.body_near((192, 0), box, middle + 3 * (path - middle)))

    def test_paths_cover_the_sector_and_hold_the_target(self) -> None:
        paths = hw.body_paths()
        self.assertEqual(len(paths), 17)
        # 2018 PO175 itself runs along rows 1593 to 1596.
        self.assertTrue(any(abs(p[:, 1].mean() - 1595) < 2 and np.ptp(p[:, 0]) > 95 for p in paths))


class ScoreTest(unittest.TestCase):
    def test_cutoff_recovers_the_wanted_weight(self) -> None:
        planted = np.array([1.0, 5.0, 3.0, -np.inf])
        self.assertEqual(hw.cutoff(planted, np.ones(4), 2), 3.0)
        self.assertEqual(hw.cutoff(planted, np.array([1.0, 2.0, 1.0, 1.0]), 2), 5.0)
        self.assertEqual(hw.cutoff(planted, np.ones(4), 4), -np.inf)

    def test_weight_follows_the_width_and_vanishes_without_it(self) -> None:
        self.assertGreater(hw.width_weight(hw.table(stars(synthetic(1500, 0.2)))), 1.0)
        self.assertLess(abs(hw.width_weight(hw.table(stars(synthetic(1500, 0.0))))), 0.6)

    def test_a_peak_away_from_the_source_or_at_the_edge_is_no_recovery(self) -> None:
        rows = [row(0, 0.0, 9.0, 0.8, 1, edge=1.0), row(0, 0.9, 9.0, 0.8, 1, gx=-3.0)]
        found = hw.shares(hw.table(rows), 2.0, {"height": 3.5, "joint": 2.0}, np.ones(1))
        self.assertEqual(found, {rule: [0.0, 0.0] for rule in hw.RULES})

    def test_a_failed_reading_counts_against_the_joint_score_alone(self) -> None:
        rows = [*stars(synthetic(4, 0.2)), row(999, 0.0, 0.0, 0.0, 0, failed=1.0), row(999, 0.9, 9.0, 0.8, 1)]
        held = hw.table(rows)
        self.assertEqual((held.failed, held.places), (1, 5))
        never = {"height": 99.0, "joint": 99.0}
        found = hw.shares(held, 2.0, never, np.ones(5))
        self.assertEqual((found["height"], found["joint"]), ([0.0, 0.0], [0.2, 0.0]))


class VerdictTest(unittest.TestCase):
    def judged(self, rows: list[dict[str, Any]], old: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            hw.mn.write_rows(out / "read-old.tsv.gz", old or rows)
            hw.mn.write_rows(out / "read-low.tsv.gz", rows)
            listed = sorted({(int(r["cx"]), int(r["cy"])) for r in rows})
            (out / "opened-low").write_text(hw.digest(listed))
            places = mock.patch.object(hw, "load_places", return_value=listed)
            with mock.patch.object(hw, "OUT", out), mock.patch.object(hw, "RESAMPLES", 200), places:
                ps.write_json(out / "score.json", hw.fit_record())
                return hw.verdict_record(("low",))

    def test_lower_with_a_real_difference_and_not_shown_without(self) -> None:
        found = self.judged(synthetic(1600, 0.3))
        self.assertEqual(found["verdict"], "lower")
        self.assertTrue(found["star"]["cutoff_carries"])
        self.assertEqual(self.judged(synthetic(1600, 0.0))["verdict"], "not shown")

    def test_a_drift_of_the_heights_stops_the_cutoff_and_keeps_the_verdict(self) -> None:
        found = self.judged(synthetic(1600, 0.3, shift=-0.6), synthetic(1600, 0.3))
        self.assertEqual(found["verdict"], "lower")
        self.assertFalse(found["star"]["cutoff_carries"])

    def test_blocks_of_whole_columns_and_rows(self) -> None:
        held = hw.table(stars(synthetic(1600, 0.0)))
        for column in ("cx", "cy"):
            held.bare[column] = held.bare[column] - 500.0
        counts = {name: int(hw.blocks(held, size).max()) + 1 for name, size in hw.BLOCKS.items()}
        self.assertEqual(counts, {"squares": 16, "columns": 4, "rows": 4})

    def test_draws_without_a_false_pass_of_the_map_rule_keep_finite_intervals(self) -> None:
        rows = [{**r, "passes": 0} if r["flux"] == 0 else r for r in synthetic(400, 0.0)]
        with mock.patch.object(hw, "RESAMPLES", 200):
            found = hw.arm_record(stars(rows), {"weight": 2.0, "cutoffs": {"height": 3.0, "joint": 1.0}}, VALUES[3])
        self.assertFalse(found["beats_map_rule"])
        json.dumps(found, allow_nan=False)

    def test_a_missing_place_stops_the_verdict(self) -> None:
        rows = synthetic(100, 0.2)
        with tempfile.TemporaryDirectory() as name, mock.patch.object(hw, "OUT", Path(name)):
            hw.mn.write_rows(Path(name) / "read-low.tsv.gz", rows[3:])
            listed = sorted({(int(r["cx"]), int(r["cy"])) for r in rows})
            with (
                mock.patch.object(hw, "load_places", return_value=listed),
                self.assertRaisesRegex(ValueError, "other places"),
            ):
                hw.kinds(("low",))

    def test_enough_failed_places_undo_the_verdict(self) -> None:
        few, many = synthetic(1600, 0.3), synthetic(1600, 0.3)
        for rows, count in ((few, 2), (many, 200)):
            for r in rows[: 3 * count]:
                r["failed"] = 1.0
        old = synthetic(1600, 0.3)
        self.assertEqual(self.judged(few, old)["verdict"], "lower")
        self.assertEqual(self.judged(many, old)["verdict"], "not shown")


class GuardTest(unittest.TestCase):
    def test_a_table_is_written_once_and_only_from_its_own_strip(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(hw, "OUT", Path(name)):
            strip = Path(name)
            with self.assertRaisesRegex(SystemExit, "not fixed"):
                hw.read_cmd(strip, strip, "high")
            (strip / "read-high.tsv.gz").write_bytes(b"")
            with self.assertRaisesRegex(SystemExit, "written once"):
                hw.read_cmd(strip, strip, "high")
            held = {"sector": 86, "camera": 1, "ccd": 4, "rows": [1718, 2048], "columns": [45, 2092], **hw.FRAMES}
            (strip / "provenance.json").write_text(json.dumps(held))
            (strip / "origin.json").write_text(json.dumps({"column0": 45, "row0": 1718}))
            np.save(strip / "cube.npy", np.zeros((1, 331, 2048), np.float32))
            hw.gate_strip(strip, "high")
            with self.assertRaisesRegex(SystemExit, "another one"):
                hw.gate_strip(strip, "low")
            np.save(strip / "cube.npy", np.zeros((1, 330, 2048), np.float32))
            with self.assertRaisesRegex(SystemExit, "size"):
                hw.gate_strip(strip, "high")

    def test_an_open_band_is_not_opened_again_and_holds_the_score(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(hw, "OUT", Path(name)):
            (Path(name) / "score.json").write_text("{}")
            (Path(name) / "opened-low").write_text("")
            for command in ("fit", "places"):
                with self.assertRaisesRegex(SystemExit, "stay as they are"):
                    hw.main([command])
            quiet = [mock.patch.object(hw, "gate_strip"), mock.patch.object(hw.s86, "load_strip")]
            quiet += [mock.patch.object(hw.s86, "load_box", return_value=(None, None, None))]
            with quiet[0], quiet[1], quiet[2], mock.patch.object(hw, "load_places", return_value=[(0, 0)]):
                with self.assertRaises(FileExistsError):
                    hw.read_cmd(Path(name), Path(name), "low")

    def test_the_mark_stands_when_the_strip_fails_to_load(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(hw, "OUT", Path(name)):
            (Path(name) / "score.json").write_text("{}")
            with (
                mock.patch.object(hw, "gate_strip"),
                mock.patch.object(hw.s86, "load_box", return_value=(None, None, None)),
                mock.patch.object(hw.s86, "load_strip", side_effect=ValueError("another strip")),
                mock.patch.object(hw, "load_places", return_value=[(0, 0)]),
                self.assertRaisesRegex(ValueError, "another strip"),
            ):
                hw.read_cmd(Path(name), Path(name), "low")
            self.assertEqual((Path(name) / "opened-low").read_text().strip(), hw.digest([(0, 0)]))

    def test_a_list_changed_after_the_opening_stops_the_verdict(self) -> None:
        rows = synthetic(100, 0.2)
        listed = sorted({(int(r["cx"]), int(r["cy"])) for r in rows})
        with tempfile.TemporaryDirectory() as name, mock.patch.object(hw, "OUT", Path(name)):
            hw.mn.write_rows(Path(name) / "read-low.tsv.gz", rows)
            (Path(name) / "opened-low").write_text(hw.digest(listed[1:]))
            with (
                mock.patch.object(hw, "load_places", return_value=listed),
                self.assertRaisesRegex(ValueError, "another list"),
            ):
                hw.kinds(("low",))

    def test_seeds_are_the_registered_ones(self) -> None:
        draw = "qrng:docs/evidence/anu_qrng/draw-2026-12-29T193521Z.json"
        self.assertEqual(hw.SEEDS, {"blocks": f"{draw}#5", "noise": f"{draw}#6"})

    @pytest.mark.audit
    def test_retained_records(self) -> None:
        hw.check_cmd()

    def test_retained_counts_follow_from_the_tables(self) -> None:
        """Every field of the verdict from the tables, but for the ends of the intervals, which the audit test draws
        again.  The conditions follow from the retained ends."""
        stored = json.loads((hw.OUT / "verdict.json").read_text())
        with mock.patch.object(hw, "RESAMPLES", 2):
            found = json.loads(json.dumps(hw.mn.finite(hw.verdict_record())))
        drawn = ("intervals", "beats_map_rule", "beats_height", "cutoff_carries")
        for arm in ("star", "gaussian"):
            kept = stored[arm]
            shapes = kept["intervals"].values()

            def upper(kind: str, rule: str, shapes: Any = shapes) -> float:
                return max(shape[kind][f"joint_over_{rule}"][1] for shape in shapes)

            lost = min(shape["frozen"]["joint_recovery_less_map_rule"][0] for shape in shapes)
            self.assertEqual(kept["beats_map_rule"], upper("matched", "map_rule") < 1)
            self.assertEqual(kept["beats_height"], upper("matched", "height") < 1)
            self.assertEqual(kept["cutoff_carries"], upper("frozen", "map_rule") < 1 and lost > -hw.RECOVERY_LOSS)
            for key in drawn:
                del found[arm][key]
        lower = stored["star"]["beats_map_rule"] and stored["star"]["beats_height"]
        self.assertEqual(stored["verdict"], "lower" if lower else "not shown")
        for record in (found, stored):
            del record["verdict"]
        for arm in ("star", "gaussian"):
            for key in drawn:
                del stored[arm][key]
        ps.compare(found, stored, "verdict", ps.TABLE_TOLERANCE)
        for name, again in (("noise", hw.noise_record), ("descriptive", hw.descriptive_record)):
            ps.compare(again(), json.loads((hw.OUT / f"{name}.json").read_text()), name, ps.TABLE_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
