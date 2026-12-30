"""The line selection of line_cut.py and the readers of archive_search.py, on built inputs."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "signed-field-control"))
import archive_search as arch  # noqa: E402
import line_cut  # noqa: E402


def maps_file(path: Path, name: str = "Ha-6564") -> None:
    flux = np.zeros((25, 2, 2))
    flux[23, 0, 0], flux[24, 0, 1], flux[16, 1, 0] = 5.0, 4.0, 4.0
    mask = np.zeros(flux.shape, int)
    mask[16, 1, 0] = 1
    head = fits.Header({"C24": name, "C25": "NII-6585", "C17": "OIII-5008"})
    found = [
        fits.ImageHDU(flux, head, "EMLINE_GFLUX"),
        fits.ImageHDU(np.ones(flux.shape), None, "EMLINE_GFLUX_IVAR"),
        fits.ImageHDU(mask, None, "EMLINE_GFLUX_MASK"),
    ]
    fits.HDUList([fits.PrimaryHDU(), *found]).writeto(path)


class LineTest(unittest.TestCase):
    def test_each_line_reads_its_own_channel_and_a_masked_flux_detects_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            maps_file(Path(name) / "a.fits")
            with mock.patch.object(line_cut.sf, "MAPS_ROOT", Path(name)):
                snr = line_cut.line_snr("a.fits")
        self.assertEqual(snr["Ha-6564"].tolist(), [[5.0, 0.0], [0.0, 0.0]])
        self.assertEqual(snr["NII-6585"].tolist(), [[0.0, 4.0], [0.0, 0.0]])
        self.assertFalse(snr["OIII-5008"].any())

    def test_a_moved_channel_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            maps_file(Path(name) / "a.fits", "Hb-4862")
            with mock.patch.object(line_cut.sf, "MAPS_ROOT", Path(name)), self.assertRaises(ValueError):
                line_cut.line_snr("a.fits")


class ArchiveTest(unittest.TestCase):
    def test_an_error_page_is_no_empty_answer(self) -> None:
        for count in (arch.csv_counts, arch.votable_counts, arch.koa_counts, arch.smoka_counts):
            with self.assertRaises(ValueError):
                count("<html>service unavailable</html>")

    def test_counts(self) -> None:
        self.assertEqual(arch.csv_counts("instrument,n\nMUSE,12\nKMOS,3\n"), {"MUSE": 12, "KMOS": 3})
        self.assertEqual(arch.csv_counts("instrument,n\n"), {})
        self.assertEqual(arch.koa_counts("n\n0\n"), {})
        self.assertEqual(
            arch.smoka_counts("FRAMEID DATE_OBS\nFCSA00010896 2002\nK3DA0001 2003\n"), {"FCS": 1, "K3D": 1}
        )
        self.assertEqual(arch.smoka_counts("<p>No matching frame were found.</p>"), {})


if __name__ == "__main__":
    unittest.main()
