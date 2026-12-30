"""Seed-free test of the cross-sector family's neighbor rule: a partner within the radius on the masked bins counts."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_cross_data as cd  # noqa: E402

BINS = 12


def tracks_with_partners() -> tuple[list[np.ndarray], list[np.ndarray], np.ndarray]:
    """Four members in two pairs. Partners differ by 0.5 px on bins 0 to 10 and by 3 px on bin 11, which the members'
    masks leave out (the member is far off the cutout there)."""
    base = np.zeros((4, BINS, 2))
    base[2:] += 100.0
    base[:, :, 1] += np.arange(BINS)[None, :]
    track = base.copy()
    track[1, :, 0] += 0.5
    track[3, :, 0] += 0.5
    track[1, 11, 0] += 2.5
    track[3, 11, 0] += 2.5
    mask = np.ones((4, BINS), bool)
    mask[:, 11] = False
    return [track.astype(np.float32)], [mask], np.array([1, 0, 3, 2])


class NeighbourRuleTest(unittest.TestCase):
    def test_search_alone_misses_a_partner_that_drifts_on_an_unmasked_anchor_bin(self):
        xy, masks, _ = tracks_with_partners()
        anchors = [np.array([0, 5, 11])]
        self.assertFalse(cd.neighbour_ok(xy, masks, anchors).any())

    def test_partner_test_settles_it_on_the_masked_bins(self):
        xy, masks, partner = tracks_with_partners()
        anchors = [np.array([0, 5, 11])]
        self.assertTrue(cd.neighbour_ok(xy, masks, anchors, partner=partner).all())

    def test_partner_beyond_the_radius_on_a_masked_bin_fails(self):
        xy, masks, partner = tracks_with_partners()
        xy[0][1, 4, 0] += 2.0
        xy[0][3, 4, 0] += 2.0
        anchors = [np.array([0, 5, 11])]
        self.assertFalse(cd.neighbour_ok(xy, masks, anchors, partner=partner).any())

    def test_a_member_is_never_its_own_partner(self):
        xy, masks, _ = tracks_with_partners()
        anchors = [np.array([0, 5, 11])]
        self.assertFalse(cd.neighbour_ok(xy, masks, anchors, partner=np.arange(4)).any())


class PartnerPoolTest(unittest.TestCase):
    def test_chunked_partner_test_matches_one_chunk(self) -> None:
        xy = [(0.6 * np.sin(0.7 * np.arange(90) + k)).reshape(9, 5, 2).astype(np.float32) for k in range(2)]
        masks = [np.ones((9, 5), bool) for _ in range(2)]
        partner = np.array([1, 0, 3, 2, 5, 4, 7, 6, 8])
        whole = cd.partner_ok(xy, masks, partner, chunk=9)
        np.testing.assert_array_equal(cd.partner_ok(xy, masks, partner, chunk=2), whole)
        self.assertFalse(whole[8])


def synthetic_frame(directory: Path, candidate: cd.Candidate) -> tuple[cd.Frame, tuple[np.ndarray, np.ndarray]]:
    """A frame on 25 days of three-hour bins, with TESS on a circle of 1 au in the equatorial plane."""
    from astropy.wcs import WCS

    times = 1816.0 + (np.arange(200) + 0.5) / 8.0
    np.save(directory / "time.npy", times)
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs.wcs.crval = [40.0, 30.0]
    wcs.wcs.crpix = [100.0, 100.0]
    wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]
    jd = np.arange(1800.0, 1860.0, 1.0 / 24.0)
    phase = 2.0 * np.pi * jd / 365.25
    table = (jd, np.stack([np.cos(phase), np.sin(phase), np.zeros_like(phase)], axis=1))
    return cd.Frame(directory, wcs, (0, 0), table, candidate), table


def worst_separation_px(frame: cd.Frame, table: tuple[np.ndarray, np.ndarray], distances: list[float]) -> float:
    """The largest angle, in pixels, between the sector 19 sky tracks of zero-offset members at DISTANCES and the
    first of them, from the two-body paths and the TESS positions alone."""
    times = np.load(frame_times(frame))
    params = np.array([[d, 0.0, 0.0, 0.0] for d in distances])
    r0, v0 = frame.states(params)
    path = cd.kepler(r0, v0, times - frame.t0) - cd.tess_at(table, times)[None, :, :]
    unit = path / np.linalg.norm(path, axis=2, keepdims=True)
    angle = np.arccos(np.clip(np.sum(unit * unit[:1], axis=2), -1.0, 1.0))
    return float(np.max(angle)) * cd.ARCSEC_PER_RAD / cd.PIXEL_ARCSEC


def frame_times(frame: cd.Frame) -> Path:
    return Path(frame.times_path)


class CandidateRegistryTest(unittest.TestCase):
    def test_the_first_candidate_keeps_its_recorded_values(self) -> None:
        first = cd.CANDIDATES[cd.DEFAULT_CANDIDATE]
        self.assertEqual(first.keys, ("59-1-4", "73-1-4", "73-1-3", "19-1-4"))
        self.assertEqual(first.lattice, ("59-1-4", "73-1-4"))
        self.assertEqual((first.pixel, first.delta_au), ((117.0, 1901.0), 33.0))
        self.assertEqual((first.v_east, first.v_north), (3.498489e-03, 1.345573e-04))
        self.assertEqual((first.distance_range, first.scale_rate), ((31.5, 34.65), False))
        np.testing.assert_array_equal(
            first.unit_check, np.array([[(33.0 - 0.5 * sum((31.5, 34.65))) / (0.5 * (34.65 - 31.5)), 0, 0, 0]])
        )

    def test_every_key_of_a_candidate_has_a_box_and_every_sector_19_key_its_frames(self) -> None:
        for candidate in cd.CANDIDATES.values():
            for key in candidate.keys:
                self.assertIn(key, cd.TARGETS)
            self.assertIn(candidate.anchor, cd.S19_FRAMES)
            self.assertLessEqual(set(candidate.lattice), set(candidate.later))
            lo, hi = candidate.distance_range
            self.assertTrue(lo < candidate.delta_au < hi)

    def test_the_sector_20_box_is_the_family_extent_with_its_margin(self) -> None:
        self.assertEqual(cd.target_box("20-3-4"), (20, 3, 4, (1706, 1831), (1845, 1921)))
        self.assertEqual(cd.target_box("19-3-2"), (19, 3, 2, (86, 341), (1793, 2048)))


class ScaledRateTest(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.directory = Path(self.scratch.name)
        self.wide = cd.CANDIDATES["cam3-ccd2-0,7"]

    def test_scaled_members_share_the_sector_19_track_and_unscaled_ones_leave_it(self) -> None:
        scaled, table = synthetic_frame(self.directory, self.wide)
        fixed, _ = synthetic_frame(self.directory, self.wide._replace(scale_rate=False))
        for end in self.wide.distance_range:
            distances = [self.wide.delta_au, end]
            self.assertLess(worst_separation_px(scaled, table, distances), 0.75)
            self.assertGreater(worst_separation_px(fixed, table, distances), 2.5)

    def test_the_scaled_rate_uses_the_mean_velocity_of_tess_and_no_other(self) -> None:
        scaled, table = synthetic_frame(self.directory, self.wide)
        distances = [self.wide.delta_au, self.wide.distance_range[1]]
        kept = worst_separation_px(scaled, table, distances)
        east, north = scaled.tess_east, scaled.tess_north
        for factor in (0.85, 1.15):
            scaled.tess_east, scaled.tess_north = factor * east, factor * north
            self.assertGreater(worst_separation_px(scaled, table, distances), 2.0 * kept)

    def test_the_peak_distance_takes_the_peak_velocity_under_either_rule(self) -> None:
        params = np.array([[self.wide.delta_au, 0.0, 0.0, 0.0]])
        scaled, _ = synthetic_frame(self.directory, self.wide)
        fixed, _ = synthetic_frame(self.directory, self.wide._replace(scale_rate=False))
        np.testing.assert_allclose(scaled.states(params)[1], fixed.states(params)[1], rtol=0, atol=1e-18)

    def test_bound_distances_bracket_the_peak_and_end_inside_the_scan(self) -> None:
        frame, _ = synthetic_frame(self.directory, self.wide)
        d0 = self.wide.delta_au
        bound = frame.bound_distances(0.5 * d0, 2.0 * d0)
        self.assertTrue(0.5 * d0 < bound.min() < d0 < bound.max() < 2.0 * d0)
        some = frame.bound_distances(0.5 * d0, 2.0 * d0, every=False)
        self.assertTrue(some.min() < bound.min() and bound.max() < some.max())
        self.assertTrue(set(bound) <= set(some))
        for distance, sign in ((float(bound.min()), -1.0), (float(bound.max()), 1.0)):
            for inside in (True, False):
                d = distance - sign * 0.2 if inside else distance + sign * 0.2
                worst = -np.inf
                for a in (-0.5, 0.5):
                    for b in (-0.5, 0.5):
                        r0, v0 = frame.states(np.array([[d, a, b, 0.0]]))
                        worst = max(worst, 0.5 * float(v0[0] @ v0[0]) - cd.GM_SUN / float(np.linalg.norm(r0[0])))
                self.assertEqual(worst < 0, inside, (d, worst))


class OneRequestTest(unittest.TestCase):
    def test_a_tile_request_carries_its_own_size(self) -> None:
        import tempfile
        from unittest import mock

        seen: list[str] = []

        def refuse(url: str, path: Path) -> tuple[str, int]:
            seen.append(url)
            raise RuntimeError("no network in a test")

        with tempfile.TemporaryDirectory() as scratch, mock.patch.object(cd, "download", refuse):
            for item in (
                (Path(scratch), "20-3-4", 10.0, 80.0, 1706, 1845, 126, 77),
                (Path(scratch), "59-1-4", 10.0, 80.0, 1, 1),
            ):
                with self.assertRaises(RuntimeError):
                    cd.fetch_tile(item)
        self.assertIn("y=77&x=126", seen[0])
        self.assertIn("sector=20", seen[0])
        self.assertIn("y=84&x=84", seen[1])

    def test_a_default_tile_records_no_size_and_a_sized_tile_records_its_own(self) -> None:
        import tempfile
        import zipfile
        from unittest import mock

        from astropy.io import fits

        shapes = {"59-1-4": (84, 84), "20-3-4": (126, 77)}
        made: list[str] = []

        def archive(url: str, path: Path) -> tuple[str, int]:
            key = "20-3-4" if "sector=20" in url else "59-1-4"
            sector, camera, ccd = cd.TARGETS[key][:3]
            member = path.with_suffix(".fits")
            header = fits.Header({"SECTOR": sector, "CAMERA": camera, "CCD": ccd})
            fits.PrimaryHDU(header=header).writeto(member)
            with zipfile.ZipFile(path, "w") as z:
                z.write(member, f"{key}.fits")
            member.unlink()
            made.append(key)
            return "0" * 64, path.stat().st_size

        def binned(member: Path) -> dict[str, object]:
            wide, high = shapes[member.stem]
            return {
                "mean": np.zeros((2, high, wide), np.float32),
                "cadence": np.zeros(2, np.int64),
                "t_first": 0.0,
                "frames": 2,
                "accepted": 2,
                "corner": [1, 1],
                "wcs": "",
            }

        with (
            tempfile.TemporaryDirectory() as scratch,
            mock.patch.object(cd, "download", archive),
            mock.patch.object(cd, "bin_tile", binned),
            mock.patch.object(cd, "trash", lambda path: Path(path).unlink()),
        ):
            root = Path(scratch)
            default = cd.fetch_tile((root, "59-1-4", 10.0, 80.0, 1, 1))
            sized = cd.fetch_tile((root, "20-3-4", 10.0, 80.0, 1706, 1845, 126, 77))
            kept = json.loads((root / "_tiles" / "59-1-4" / "c1r1.json").read_text())
        self.assertEqual(made, ["59-1-4", "20-3-4"])
        self.assertNotIn("size", default)
        self.assertNotIn("size", kept)
        self.assertGreater(default["archive_bytes"], 0)
        self.assertEqual(sized["size"], [126, 77])

    def test_one_request_makes_the_cutout_even_when_its_corner_is_a_pixel_off(self) -> None:
        import json
        import tempfile
        from unittest import mock

        from astropy.wcs import WCS

        wcs = WCS(naxis=2)
        wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        wcs.wcs.crval = [17.0, 86.0]
        wcs.wcs.crpix = [63.0, 38.0]
        wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]
        calls: list[tuple] = []

        def tile(item: tuple) -> dict:
            calls.append(item)
            root, key, _, _, col, row, nx, ny = item
            (root / "_tiles" / key).mkdir(parents=True)
            mean = np.arange(3 * ny * nx, dtype=np.float32).reshape(3, ny, nx)
            np.savez(root / "_tiles" / key / f"c{col}r{row}.npz", mean=mean)
            return {
                "corner": [col + 1, row - 1],
                "wcs": wcs.to_header_string(),
                "size": [nx, ny],
                "t_first": 1842.5,
                "frames": 30,
                "accepted": 24,
                "archive_bytes": 1234,
            }

        with (
            tempfile.TemporaryDirectory() as scratch,
            mock.patch.object(cd, "fetch_tile", tile),
            mock.patch.object(cd, "pixel_center_sky", lambda *_: (17.0, 86.0)),
        ):
            root = Path(scratch)
            cd.fetch_cmd(root, "20-3-4")
            origin = json.loads((root / "20-3-4" / "origin.json").read_text())
            fetch = json.loads((root / "20-3-4" / "provenance.json").read_text())["fetch"]
            cube = np.load(root / "20-3-4" / "cube.npy")
            times = np.load(root / "20-3-4" / "time.npy")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][4:], (1706, 1845, 126, 77))
        self.assertEqual((origin["column0"], origin["row0"]), (1707, 1844))
        self.assertEqual(cube.shape, (3, 77, 126))
        self.assertEqual((fetch["requests"], fetch["download_bytes"]), (1, 1234))
        self.assertLess(fetch["wcs_fit_max_residual_px"], 0.01)
        np.testing.assert_allclose(times, 1842.5 + (np.arange(3) + 0.5) / 8.0)

    def test_one_request_refuses_a_box_over_the_area_limit_and_a_short_return(self) -> None:
        import tempfile
        from unittest import mock

        calls: list[tuple] = []

        def short(item: tuple) -> dict:
            calls.append(item)
            root, key, _, _, col, row, nx, ny = item
            (root / "_tiles" / key).mkdir(parents=True)
            np.savez(root / "_tiles" / key / f"c{col}r{row}.npz", mean=np.zeros((3, ny, 84), dtype=np.float32))
            return {"corner": [col, row], "wcs": "", "t_first": 1842.5, "frames": 30, "accepted": 24}

        self.assertLessEqual(126 * 77, cd.AREA_LIMIT_PX)
        with (
            tempfile.TemporaryDirectory() as scratch,
            mock.patch.object(cd, "fetch_tile", short),
            mock.patch.object(cd, "pixel_center_sky", lambda *_: (17.0, 86.0)),
        ):
            root = Path(scratch)
            with self.assertRaisesRegex(SystemExit, "returned 84 by 77 px for a request of 126 by 77"):
                cd.fetch_cmd(root, "20-3-4")
            self.assertEqual(len(calls), 1)
            self.assertFalse((root / "20-3-4" / "cube.npy").exists())
            with (
                mock.patch.object(cd, "AREA_LIMIT_PX", 9000),
                self.assertRaisesRegex(SystemExit, "exceeds the 9000 px"),
            ):
                cd.fetch_cmd(root, "20-3-4")
            self.assertEqual(len(calls), 1)


class StandInTest(unittest.TestCase):
    def test_retained_projection_changes_the_pixels_but_preserves_the_bundle(self) -> None:
        import tempfile
        from unittest import mock

        import blind_s19_cross_standin as s

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            key = s.CANDIDATES[s.DEFAULT_CANDIDATE].anchor
            directory = root / key
            directory.mkdir()
            cube = np.arange(2 * 80 * 140).reshape(2, 80, 140)
            np.save(directory / "cube.npy", cube)
            np.save(directory / "time.npy", [1.0, 2.0])
            (directory / "origin.json").write_text('{"column0":7,"row0":5}')
            params = np.array([[40.0, 1, 2, 3], [44.0, 4, 5, 6]])
            path = directory / "family.npz"

            def save(ids):
                np.savez(path, member=ids, params=params)
                family = {
                    "master_members": 10,
                    "t0_btjd": 1.5,
                    "span_days": 1.0,
                    "sha256": {key: cd.sha256_file(path)},
                    "per_directory": {key: {"members": 2}},
                }
                (directory / "provenance.json").write_text(json.dumps({"family": family}))

            save([9, 9])
            with self.assertRaisesRegex(ValueError, "invalid"):
                s.retained_family(directory, 1.5, 1.0)
            save([10, 0])
            with self.assertRaisesRegex(ValueError, "invalid"):
                s.retained_family(directory, 1.5, 1.0)
            save([9, 3])
            with self.assertRaisesRegex(ValueError, "epoch"):
                s.retained_family(directory, 1.25, 1.0)
            xy = np.array([[[69.0, 4], [70, 5]], [[70, 4], [71, 5]]])
            with (
                mock.patch.object(s, "setup", return_value=(mock.Mock(t0=1.5, span=1.0), {key: None}, None)),
                mock.patch.object(s, "tracks", return_value=(xy,)),
                mock.patch.object(s, "horizons_table", return_value=(None, None, None)),
                mock.patch.object(s, "sector_tracks", return_value=xy) as project,
            ):
                out = root / "run"
                args = ["sector", tmp, tmp, str(out), "1", "20", "10", "12", "--retained"]
                for extra in ("--retained", "--grid=1,1,1,1", "--column-offset=8", "--column-offset=-8"):
                    with self.assertRaises(SystemExit):
                        s.main([*args, extra])
                with mock.patch.object(s, "setup", return_value=(mock.Mock(t0=1.5, span=2.0), {key: None}, None)):
                    with self.assertRaisesRegex(ValueError, "span"):
                        s.main([*args, "--column-offset=2"])
                project.assert_not_called()
                s.main([*args, "--column-offset=2"])
                np.testing.assert_array_equal(project.call_args.args[1], params)
                np.testing.assert_array_equal(np.load(out / "cube.npy"), cube[:, 1:78, 9:135])
                self.assertEqual(json.loads((out / "origin.json").read_text()), {"column0": 16, "row0": 6})
                with np.load(out / "family.npz") as z:
                    np.testing.assert_array_equal(z["member"], [9, 3])
                    np.testing.assert_array_equal(z["pixels"], s.centered(xy))
                with self.assertRaises(FileExistsError):
                    s.main(args)
                path.write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "family"):
                    s.retained_family(directory, 1.5, 1.0)

    def test_a_stand_in_family_is_moved_as_one_to_the_window_center(self) -> None:
        import blind_s19_cross_standin as standin

        grid = standin.unit_grid((3, 2))
        self.assertEqual(grid.shape, (6, 2))
        self.assertEqual(sorted(map(tuple, grid.tolist()))[0], (-1.0, -1.0))
        self.assertEqual(sorted(map(tuple, grid.tolist()))[-1], (1.0, 1.0))
        tracks = np.array([[[200.0, 900.0], [210.0, 902.0]], [[201.0, 903.0], [212.0, 905.0]]])
        moved = standin.centered(tracks)
        self.assertAlmostEqual(float(np.median(moved[..., 0])), standin.COLUMNS // 2, places=4)
        self.assertAlmostEqual(float(np.median(moved[..., 1])), standin.ROWS // 2, places=4)
        # One rigid move: every difference between two positions stays as it was.
        np.testing.assert_allclose(moved - moved[0, 0], tracks - tracks[0, 0], atol=1e-4)
        self.assertEqual(standin.ROWS * standin.COLUMNS, 9702)


if __name__ == "__main__":
    unittest.main()
