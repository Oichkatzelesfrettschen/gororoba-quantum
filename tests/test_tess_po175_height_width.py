"""The joint score of peak height and width: its places, its cutoffs, its counts and its guards."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import po175_height_width as hw  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_sector86_null as s86  # noqa: E402

OUT = ROOT / "docs/evidence/tess-tglc-star-model/blind-s19-ccd3/po175-height-width"
VALUES = json.loads((ROOT / "docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json").read_text())["values"]


def row(cx: int, flux: float, height: float, width: float, passes: int, **more: Any) -> dict[str, Any]:
    head = {"strip": "low", "cx": float(cx), "cy": 0.0, "flux": flux, "blur": 0.8, "px": 1.0, "py": 1.0, "failed": 0.0}
    read = {
        "height": height,
        "width": width,
        "gx": 1.0,
        "gy": 1.0,
        "edge": 0.0,
        "passes": passes,
        "mean": 0.01 * (cx % 7),
        "sd": 1.0 + 0.01 * (cx % 5),
    }
    return {**head, **read, **more}


def synthetic(maps: int, narrower: float) -> list[dict[str, Any]]:
    """Maps whose planted peaks are narrower than chance ones by the given px, at like heights."""
    rng = np.random.default_rng(VALUES[2])
    rows = []
    for k in range(maps):
        bare, planted = 2.8 + 0.5 * rng.standard_normal(), 3.6 + 0.6 * rng.standard_normal()
        width = 1.0 + 0.15 * rng.standard_normal(2)
        rows.append(row(24 * k, 0.0, bare, width[0], int(bare > 3.5)))
        rows.append(row(24 * k, 0.7 if k % 2 else 0.9, planted, width[1] - narrower, int(planted > 3.5)))
    return rows


class PlacesTest(unittest.TestCase):
    def test_lists_match_their_digests(self) -> None:
        kept = {band: len(hw.load_places(OUT, band)) for band in hw.BANDS}
        self.assertEqual(kept, {"old": 478, "low": 4009, "high": 760})

    def test_no_place_of_a_new_band_reads_an_old_row(self) -> None:
        for band in hw.NEW:
            first, last = hw.BANDS[band]
            rows = [s86.BOX_CORNER[1] + y for _, y in hw.load_places(OUT, band)]
            self.assertGreaterEqual(min(rows), first)
            self.assertLessEqual(max(rows) + 63, last)

    def test_a_body_on_the_track_removes_the_place_and_a_far_one_does_not(self) -> None:
        track = np.stack([np.linspace(28.7, 128.0, 152), np.linspace(30.4, 32.7, 152)], 1)
        box = s86.Box(np.arange(152.0), track, (64, 128))
        column, line = np.asarray(s86.BOX_CORNER) + track.mean(0)
        body = {"delta_au": "38.9", "column": str(column), "row": str(line)}
        self.assertTrue(hw.body_near((0, 0), box, body))
        self.assertFalse(hw.body_near((0, 240), box, body))
        # A body at a third of the distance covers three times the path.
        self.assertFalse(hw.body_near((216, 0), box, body))
        self.assertTrue(hw.body_near((216, 0), box, {**body, "delta_au": "13"}))


class ScoreTest(unittest.TestCase):
    def test_cutoff_recovers_the_wanted_weight(self) -> None:
        planted = np.array([1.0, 5.0, 3.0, -np.inf])
        self.assertEqual(hw.cutoff(planted, np.ones(4), 2), 3.0)
        self.assertEqual(hw.cutoff(planted, np.array([1.0, 2.0, 1.0, 1.0]), 2), 5.0)
        self.assertEqual(hw.cutoff(planted, np.ones(4), 4), -np.inf)

    def test_weight_follows_the_width_and_vanishes_without_it(self) -> None:
        self.assertGreater(hw.width_weight(hw.table(synthetic(1500, 0.2))), 1.0)
        self.assertLess(abs(hw.width_weight(hw.table(synthetic(1500, 0.0)))), 0.6)

    def test_a_peak_away_from_the_source_or_at_the_edge_is_no_recovery(self) -> None:
        rows = [row(0, 0.0, 9.0, 0.8, 1, edge=1.0), row(0, 0.7, 9.0, 0.8, 1, gx=-3.0)]
        found = hw.shares(hw.table(rows), 2.0, {"height": 3.5, "joint": 2.0}, np.ones(1))
        self.assertEqual(found, {rule: [0.0, 0.0] for rule in hw.RULES})

    def test_a_failed_reading_leaves_every_rule(self) -> None:
        rows = [*synthetic(4, 0.2), row(999, 0.0, 0.0, 0.0, 0, failed=1.0), row(999, 0.7, 9.0, 0.8, 1)]
        held = hw.table(rows)
        self.assertEqual((held.failed, held.places, len(held.bare["height"])), (1, 5, 4))


class VerdictTest(unittest.TestCase):
    def judged(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            hw.mn.write_rows(out / "read-old.tsv.gz", rows)
            hw.mn.write_rows(out / "read-low.tsv.gz", rows)
            ps.write_json(out / "score.json", hw.fit_record(out))
            kept, hw.RESAMPLES = hw.RESAMPLES, 200
            try:
                return hw.verdict_record(out, ("low",), VALUES[3], "qrng:docs/evidence/anu_qrng/x.json#3")
            finally:
                hw.RESAMPLES = kept

    def test_lower_with_a_real_difference_and_not_shown_without(self) -> None:
        self.assertEqual(self.judged(synthetic(1500, 0.3))["verdict"], "lower")
        self.assertEqual(self.judged(synthetic(1500, 0.0))["verdict"], "not shown")

    def test_withheld_when_places_fail(self) -> None:
        rows = synthetic(600, 0.3)
        for r in rows[:40]:
            r["failed"] = 1.0
        self.assertEqual(self.judged(rows)["verdict"], "withheld")


class RecordTest(unittest.TestCase):
    def test_retained_records(self) -> None:
        hw.check_cmd(OUT)

    def test_a_band_is_read_once_and_only_from_its_own_strip(self) -> None:
        with self.assertRaisesRegex(SystemExit, "read once"):
            hw.read_cmd(OUT, OUT, OUT, "old", ())
        with tempfile.TemporaryDirectory() as name:
            held = {"sector": 86, "camera": 1, "ccd": 4, "rows": [1, 1469], "columns": [45, 2092], **hw.FRAMES}
            (Path(name) / "provenance.json").write_text(json.dumps(held))
            hw.gate_strip(Path(name), "low")
            with self.assertRaisesRegex(SystemExit, "another one"):
                hw.gate_strip(Path(name), "high")


if __name__ == "__main__":
    unittest.main()
