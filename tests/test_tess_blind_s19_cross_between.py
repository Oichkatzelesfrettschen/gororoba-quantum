"""Card-free tests of the between-member tracks of the forced cross-sector read."""

from __future__ import annotations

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
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_cross_between as cb  # noqa: E402
import blind_s19_cross_standin as standin  # noqa: E402

COUNTS = (3, 2, 2, 2)
DRAW = ROOT / "docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json"


def linear_family() -> np.ndarray:
    """Members whose tracks are linear in the four grid terms: 3 bins of (x, y)."""
    unit = (standin.unit_grid(COUNTS) + 1) / 2
    x = 10 * unit[:, :1] + 3 * unit[:, 1:2] + np.arange(3)
    y = 5 * unit[:, 2:3] - 2 * unit[:, 3:4] * np.arange(3)
    return np.stack([x, y], -1)


class BetweenTest(unittest.TestCase):
    def test_a_linear_family_gives_its_own_track_at_any_point(self) -> None:
        point = np.array([0.8, 0.25, 0.5, 0.75])
        track = cb.between_track(linear_family(), COUNTS, point)
        np.testing.assert_allclose(track[:, 0], 8 + 0.75 + np.arange(3))
        np.testing.assert_allclose(track[:, 1], 2.5 - 1.5 * np.arange(3))

    def test_a_corner_gives_the_member_there(self) -> None:
        family = linear_family()
        np.testing.assert_allclose(cb.between_track(family, COUNTS, np.ones(4)), family[-1])
        np.testing.assert_allclose(cb.between_track(family, COUNTS, np.zeros(4)), family[0])

    def test_the_nearest_member_and_its_distances(self) -> None:
        family = linear_family()
        track = family[5] + np.array([[0.3, 0.4], [0.0, 0.0], [0.0, 0.0]])
        family[2] = np.nan
        member, gap, widest = cb.nearest(family, track)
        self.assertEqual(member, 5)
        self.assertAlmostEqual(gap, (0.25 / 3) ** 0.5)
        self.assertAlmostEqual(widest, 0.5)

    def test_a_grid_that_does_not_hold_the_members_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as held:
            path = Path(held) / "standin.json"
            path.write_text(json.dumps({"mode": "anchor", "members": 126}))
            self.assertEqual(cb.grid_of(Path(held)), standin.ANCHOR_GRID)
            path.write_text(json.dumps({"mode": "anchor", "members": 675}))
            with self.assertRaises(ValueError):
                cb.grid_of(Path(held))

    def test_midpoint_reads_each_member_at_its_own_place_and_at_a_displaced_one(self) -> None:
        # stand-ins for the card: each score is the place it was read at
        size = len(cb.cross.INJECT_PLACES)
        centers = np.stack([100.0 + np.arange(size), 200.0 + np.arange(size)], 1)
        held: dict[str, Any] = {
            "load_dir": lambda _: {"cube": None},
            "spaced_members": lambda _, count: range(count),
            "trial_scores": lambda *_: ([(0, range(size))], None, None, centers, None),
            "bundle_exclusion": lambda *_: None,
            "interior": lambda z: z,
            "member_places": lambda _, at: at,
            "low_rank": lambda at, _: (at[0], at[1], 1),
        }
        with tempfile.TemporaryDirectory() as out, mock.patch.multiple(cb.cross, **held):
            cb.midpoint_cmd(Path("case"), Path(out))
            rows = [r.split("\t") for r in (Path(out) / "case-midpoint.tsv").read_text().splitlines()[1:]]
        want = [
            [name, m, dx, dy, 100 + m + dx, 200 + m + dy]
            for name in ("forward", "reverse")
            for m, place in enumerate(cb.cross.INJECT_PLACES)
            for dx, dy in ((0, 0), place)
        ]
        self.assertEqual([[r[0], *(float(x) for x in r[1:6])] for r in rows], want)

    def test_between_injects_the_track_and_its_nearest_member_at_one_place(self) -> None:
        family = linear_family()
        held: dict[str, Any] = {
            "load_dir": lambda _: {"cube": None, "pixels": family},
            "gaussian_inject": lambda _, body, flux: body[0] * flux,
            "bundle_places": lambda _, cube: (cube, None, None),
            "place_p_value": lambda best, *_: (best[0, 0], best[0, 1], 1),
        }
        with tempfile.TemporaryDirectory() as name, mock.patch.multiple(cb.cross, **held):
            case = Path(name) / "case"
            case.mkdir()
            (case / "standin.json").write_text(json.dumps({"mode": "anchor", "members": 24, "grid": COUNTS}))
            seed = json.loads(DRAW.read_text())["values"][2]
            cb.between_cmd(case, Path(name), 2.0, seed, "a retained draw")
            text = (Path(name) / "case-between-2.tsv").read_text().splitlines()[1:]
        self.assertEqual(len(text), len(cb.cross.INJECT_PLACES))
        points = np.random.default_rng(seed).uniform(size=(len(text), 4))
        for line, place, point in zip(text, cb.cross.INJECT_PLACES, points, strict=True):
            row = [float(x) for x in line.split("\t")]
            track = cb.between_track(family, COUNTS, point)
            member = cb.nearest(family, track)[0]
            self.assertEqual(row[:3], [*place, member])
            np.testing.assert_allclose(row[5:7], (track[0] + place) * 2, atol=1e-4)
            np.testing.assert_allclose(row[7:9], (family[member][0] + place) * 2, atol=1e-4)

    def test_a_report_refuses_a_place_without_a_rank(self) -> None:
        held = Path(cb.__file__).parent / "blind-s19-cam3-ccd2/between-members"
        with tempfile.TemporaryDirectory() as name:
            for path in held.glob("*.tsv"):
                (Path(name) / path.name).write_text(path.read_text())
            broken = Path(name) / "sector20-row5-midpoint.tsv"
            lines = broken.read_text().splitlines()
            cells = lines[2].split("\t")
            cells[4:] = ["nan", "nan", "0"]
            broken.write_text("\n".join([*lines[:2], "\t".join(cells), *lines[3:]]) + "\n")
            with self.assertRaises(ValueError):
                cb.report(Path(name))

    def test_a_report_counts_the_reads_of_its_tables(self) -> None:
        between = "score_between\tscore_member\tgap_px\tp_between\tp_member\n" + "4.5\t5\t0.25\t0.001\t0.9\n"
        between += "4\t5\t0.5\t0.001\t0.9\n2.5\t5\t1.5\t0.5\t0.001\n"
        midpoint = "direction\tdx\tdy\tp_low\n" + "".join(
            f"{way}\t0\t0\t{own}\n{way}\t0\t0\t0.3\n{way}\t0\t0\t1\n{way}\t1\t0\t0.04\n{way}\t0\t1\t0.9\n{way}\t1\t1\t0.8\n"
            for way, own in (("forward", 0.5), ("reverse", 0.99))
        )
        with tempfile.TemporaryDirectory() as name:
            for case in cb.STANDINS:
                (Path(name) / f"{case}-midpoint.tsv").write_text(midpoint)
                for flux in cb.FLUXES:
                    (Path(name) / f"{case}-between-{flux:g}.tsv").write_text(between)
            text = cb.report(Path(name))
        cases, tables = len(cb.STANDINS), len(cb.FLUXES) * (len(cb.STANDINS) - 1)
        self.assertEqual(text.count("score ratio 0.8000 (0.500 to 0.900), gap 0.500 px (largest 1.500)"), cases - 1)
        for line in (
            f"all pairs: {2 * tables} and {tables} at p at or below {cb.cross.ALPHA}",
            f"forward: {cases} of {3 * cases} displaced ranks at or below 0.05",
            f"reverse {next(iter(cb.STANDINS))}: own place, median rank 0.990 (0.300 to 1.000)",
            f"own-place medians between 0.05 and 0.95: {cases} of {2 * cases}",
        ):
            self.assertIn(line, text.splitlines())

    @pytest.mark.audit
    def test_the_retained_summary_follows_from_its_tables(self) -> None:
        out = Path(cb.__file__).parent / "blind-s19-cam3-ccd2/between-members"
        self.assertEqual(cb.report(out), (out / "summary.txt").read_text())


if __name__ == "__main__":
    unittest.main()
