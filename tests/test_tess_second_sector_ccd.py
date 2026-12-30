"""The band reader against bin_frames, the join of bands, and the rule of the depth check (second_sector_ccd)."""

from __future__ import annotations

import csv
import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import second_sector_ccd as second  # noqa: E402
import tess_ffi_strips as strips  # noqa: E402

from tess.ffi_field import bin_frames  # noqa: E402

COLUMNS, ROWS = (3, 14), (1, 12)
TIMES = [0.0, 0.05, 0.1, 0.40, 0.42, 0.44]
QUALITY = [0, 0, 2048, 0, 0, 0]


def archive(folder: Path) -> dict[str, Path]:
    """Six small images: one is flagged, one pixel saturates in one image, and no two pixels are alike."""
    header = fits.Header()
    header["CTYPE1"], header["CTYPE2"] = "RA---TAN", "DEC--TAN"
    header["CRPIX1"], header["CRPIX2"], header["CRVAL1"], header["CRVAL2"] = 8.0, 6.0, 80.0, 25.0
    header["CDELT1"], header["CDELT2"] = -0.0058, 0.0058
    out = {}
    for k, (t, q) in enumerate(zip(TIMES, QUALITY, strict=True)):
        image = (np.arange(12 * 16).reshape(12, 16) * 0.37 + 11.3 * k + 1.0).astype(np.float32)
        if k == 4:
            image[7, 5] = 9.0e4
        hdu = fits.ImageHDU(image, header=header.copy())
        hdu.header["TSTART"], hdu.header["TSTOP"], hdu.header["DQUALITY"] = t - 0.01, t + 0.01, q
        path = folder / f"image{k}.fits"
        fits.HDUList([fits.PrimaryHDU(), hdu]).writeto(path)
        out[path.name] = path
    return out


class BandTest(unittest.TestCase):
    def setUp(self) -> None:
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.folder = Path(held.name)
        self.images = archive(self.folder)
        self.out = self.folder / "out"
        self.reads = 0
        for name, value in (("SCIENCE_COLUMNS", COLUMNS), ("SCIENCE_ROWS", ROWS)):
            patch = mock.patch.object(second, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def fetch(self, url: str, start: int, end: int, attempts: int = 5) -> bytes:
        self.reads += 1
        return self.images[url.rsplit("/", 1)[1]].read_bytes()[start : end + 1]

    def frames(self) -> None:
        with (
            mock.patch.object(strips, "list_keys", return_value=sorted(self.images, reverse=True)),
            mock.patch.object(strips, "read_range", self.fetch),
        ):
            second.frames_cmd(self.out, 2)

    def test_joined_bands_equal_the_whole_images_binned_at_once(self) -> None:
        self.frames()
        for band in ((1, 5), (6, 12)):
            second.band_cmd(self.out, *band, 2, self.fetch)
        second.join_cmd(self.out, self.folder / "joined")
        bin_frames(list(self.images.values()), self.folder / "whole", columns=COLUMNS, rows=ROWS)
        for name in ("flux.npy", "saturated.npy", "time.npy"):
            whole, joined = (np.load(self.folder / d / name) for d in ("whole", "joined"))
            np.testing.assert_array_equal(whole, joined)
        self.assertTrue(np.load(self.folder / "joined" / "saturated.npy").any())
        for name in ("bins.json", "wcs.txt"):
            self.assertEqual((self.folder / "whole" / name).read_text(), (self.folder / "joined" / name).read_text())

    def test_a_finished_bin_is_not_read_again(self) -> None:
        self.frames()
        second.band_cmd(self.out, 1, 5, 1, self.fetch)
        (self.out / "band-1-5" / "parts" / "b001.npz").unlink()
        self.reads = 0
        second.band_cmd(self.out, 1, 5, 1, self.fetch)
        self.assertEqual(self.reads, 3)

    def test_bands_with_a_gap_do_not_join(self) -> None:
        self.frames()
        for band in ((1, 5), (7, 12)):
            second.band_cmd(self.out, *band, 1, self.fetch)
        with self.assertRaises(SystemExit):
            second.join_cmd(self.out, self.folder / "joined")

    def test_a_flagged_image_keeps_its_row_and_enters_no_bin(self) -> None:
        self.frames()
        with gzip.open(self.out / "frames.tsv.gz", "rt") as handle:
            self.assertEqual(len(list(csv.DictReader(handle, delimiter="\t"))), 6)
        keys, _, _, label = second.frames(self.out)
        self.assertNotIn("image2.fits", keys)
        self.assertEqual(label.tolist(), [0, 0, 1, 1, 1])
        self.assertEqual(json.loads((self.out / "frames.json").read_text())["accepted"], 5)


class RuleTest(unittest.TestCase):
    def test_the_magnitude_and_distance_come_from_their_own_columns(self) -> None:
        row = ["2459540.7", "", "", "82.1", "32.6", "19.716", "n.a.", "35.916", "-3.2", ""]
        with mock.patch.object(second, "horizons", return_value=[row, row, row]):
            track = second.track_of("84922;", np.array([1.0, 2.0]))
        self.assertEqual((track["V"], track["au"], track["sky"][0]), (19.716, 35.916, [82.1, 32.6]))

    def test_the_first_two_bodies_decide_when_they_agree(self) -> None:
        self.assertEqual(second.verdict([(12.0, 1.0), (9.0, 1.0)], 1), "read the CCD")
        self.assertEqual(second.verdict([(7.2, 1.0), (3.0, 1.0)], 1), "stop")

    def test_a_failed_backward_path_voids_its_body(self) -> None:
        self.assertEqual(second.verdict([(13.95, 4.0), (10.43, 0.57)], 1), "read the next body")
        self.assertEqual(second.verdict([(13.95, 3.99), (10.43, 0.57)], 1), "read the CCD")
        self.assertEqual(second.verdict([(13.95, 4.0), (10.43, 5.0)], 1), "stop")

    def test_the_trial_paths_of_the_pool_are_those_of_one_loop(self) -> None:
        import sector_link_lists as lists

        held = json.loads((lists.OUT / "field.json").read_text())
        times, tess, place = np.array(held["times"]), np.array(held["tess"]), np.array([600, 1200])
        about = (lists.header(lists.OUT / "wcs.txt"), times, tess, float(times[2]), tess[2], place)
        with mock.patch.object(second.parallel, "ordered_map", side_effect=lambda f, items, **_: [f(d) for d in items]):
            alone = second.lattice_of(*about)
        self.assertGreater(len(alone), 1000)
        self.assertTrue(np.array_equal(np.stack(alone), np.stack(second.lattice_of(*about))))

    def test_a_shared_cache_keeps_the_answers_of_two_epochs_apart(self) -> None:
        import known_bodies_ccd as known

        def answer(url: str) -> bytes:
            ra = "82.1" if "2459538.1033" in url else "77.2"
            head = " Date__(TT)__HR:MN, , ,R.A.___(ICRF), DEC____(ICRF),   APmag,  S-brt,  r,  rdot, delta, deldot,"
            row = f" 2021-Nov-19, , , {ra}, 32.6, 19.7, n.a., 36.1, 0.1, 35.9, 0.2,"
            return json.dumps({"result": f"TESS (spacecraft) (-95)\n{head}\n$$SOE\n{row}\n$$EOE"}).encode()

        asked = mock.Mock(get=mock.Mock(side_effect=answer))
        with tempfile.TemporaryDirectory() as cache:
            for _ in range(2):
                for day, ra in ((1828.636, "77.2"), (2538.1033, "82.1")):
                    with mock.patch.object(known, "T0_JD_TDB", 2457000.0 + day):
                        self.assertEqual(known.horizons("84922;", cache, asked)[0], ra)
        self.assertEqual(asked.get.call_count, 2)

    def test_a_split_reads_the_third(self) -> None:
        self.assertEqual(second.verdict([(12.0, 1.0), (3.0, 1.0)], 1), "read the next body")
        self.assertEqual(second.verdict([(12.0, 1.0), (3.0, 1.0), (8.0, 1.0)], 0), "read the CCD")
        self.assertEqual(second.verdict([(12.0, 1.0), (3.0, 1.0), (7.2, 1.0)], 0), "stop")

    def test_joined_tiles_take_each_pixel_from_the_nearer_tile(self) -> None:
        width = 2 * second.STEP + second.TILE
        whole = np.arange(width, dtype=float)
        tiles = [np.tile(whole[k * second.STEP :][: second.TILE] + 1000 * k, (1, 2, 1)) for k in range(3)]
        got = second.joined(tiles)[0, 0]
        middles = [k * second.STEP + (second.TILE - 1) / 2 for k in range(3)]
        nearest = np.argmin(np.abs(whole[:, None] - middles), axis=1)
        np.testing.assert_array_equal(got, whole + 1000 * nearest)

    def test_tiles_stay_on_the_science_pixels(self) -> None:
        self.assertEqual(second.columns_of(3, 60.0, 45, 2092)[0], 45)
        self.assertEqual(second.columns_of(3, 2090.0, 45, 2092)[-1] + second.TILE - 1, 2092)


if __name__ == "__main__":
    unittest.main()
