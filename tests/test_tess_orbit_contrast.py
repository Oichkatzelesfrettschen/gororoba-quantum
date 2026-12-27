"""Tests of the orbit contrast of blind-search peaks."""

from __future__ import annotations

import gzip
import math
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/evidence/tess-tglc-star-model/orbit-split-contrast"
sys.path.insert(0, str(FOLDER))

import numpy as np  # noqa: E402
import orbit_contrast as oc  # noqa: E402
import orbit_noise as on  # noqa: E402
import reversed_neighbor as rn  # noqa: E402

HEADER = (
    "core\trank\tstatistic\tvalue\tcolumn\trow\tdelta_au\tv_east_au_day\tv_north_au_day\tother\torbit1\torbit2\tshare1"
)


def peak(
    value: float, column: int, row: int, delta: float, o1: float, o2: float, share: float, statistic: str = "snr"
) -> str:
    robust = math.sqrt(share) * o1 + math.sqrt(1.0 - share) * o2
    cells = (
        "0,0",
        "1",
        statistic,
        f"{value:.4f}",
        column,
        row,
        f"{delta:.3f}",
        "0",
        "0",
        f"{robust:.4f}",
        f"{o1:.4f}",
        f"{o2:.4f}",
        f"{share:.4f}",
    )
    return "\t".join(map(str, cells))


class Contrast(unittest.TestCase):
    def test_a_constant_source_has_no_contrast_and_a_one_orbit_peak_has_all_of_it(self) -> None:
        for share in (0.3, 0.5, 0.62):
            amplitude = 9.0
            row = {
                "orbit1": str(amplitude * math.sqrt(share)),
                "orbit2": str(amplitude * math.sqrt(1 - share)),
                "share1": str(share),
            }
            self.assertAlmostEqual(oc.contrast(row), 0.0, places=12)
            row["robust"] = str(amplitude)
            self.assertLess(oc.identity_gap(row), 1e-12)
        one = {"orbit1": "8.0", "orbit2": "0.0", "share1": "0.5", "robust": str(8.0 * math.sqrt(0.5))}
        self.assertAlmostEqual(oc.contrast(one), 8.0 * math.sqrt(0.5), places=12)
        self.assertLess(oc.identity_gap(one), 1e-12)

    def test_the_kolmogorov_smirnov_statistic_of_equal_and_of_disjoint_samples(self) -> None:
        a = [k / 50 for k in range(50)]
        d, p = oc.kolmogorov_smirnov(a, a)
        self.assertEqual(d, 0.0)
        self.assertEqual(p, 1.0)
        d, p = oc.kolmogorov_smirnov(a, [v + 10.0 for v in a])
        self.assertEqual(d, 1.0)
        self.assertLess(p, 1e-9)
        d, _ = oc.kolmogorov_smirnov([0.0, 1.0, 2.0, 3.0], [1.5, 2.5])
        self.assertAlmostEqual(d, 0.5)

    def write(self, folder: Path) -> None:
        reverse = [
            peak(6.0, 10, 10, 80.0, 4.0, 4.5, 0.5),
            peak(5.4, 30, 30, 33.0, 4.0, 3.0, 0.5),
            peak(9.0, 50, 50, 33.0, 6.0, 6.0, 0.5, "robust"),
        ]
        forward = [peak(5.6, 70, 70, 33.0, 5.0, 2.0, 0.4)]
        grid7 = [
            peak(7.0, 101, 100, 33.0, 5.0, 5.0, 0.5),
            peak(6.5, 100, 101, 33.0, 4.0, 5.0, 0.5),
            peak(5.2, 200, 200, 45.0, 3.5, 3.6, 0.5),
            peak(8.0, 300, 300, 33.0, 6.0, 5.0, 0.5),
        ]
        for mode, body in (("reverse", reverse), ("forward", forward), ("grid7", grid7)):
            with gzip.open(folder / f"peaks-{mode}.tsv.gz", "wt") as handle:
                handle.write("\n".join([HEADER, *body]) + "\n")
        (folder / "injections-grid7.tsv").write_text("column\trow\n100\t100\n200\t200\n400\t400\n")

    def test_the_null_scale_is_the_robust_score_over_its_snr(self) -> None:
        self.assertEqual(oc.null_scale({"robust": "9.0", "snr": "6.0"}), 1.5)

    def test_the_kolmogorov_smirnov_p_of_two_samples_a_fifth_apart(self) -> None:
        # 50 against 50 at D = 0.2: lambda = (5 + 0.12 + 0.11 / 5) 0.2 = 1.0284, where the survival function of the
        # Kolmogorov distribution is 0.240792; without the small-sample term it is 0.270000, and its first term
        # alone gives 0.241215.
        d, p = oc.kolmogorov_smirnov([float(k) for k in range(50)], [k + 9.5 for k in range(50)])
        self.assertAlmostEqual(d, 0.2, places=12)
        self.assertAlmostEqual(p, 0.240792, places=6)

    def test_extract_keeps_the_snr_rows_over_the_floor_and_the_best_row_near_each_injection(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            self.write(folder)
            lines = [line.split("\t") for line in oc.extract(folder).splitlines()]
            self.assertEqual(tuple(lines[0]), oc.PEAK_COLUMNS)
            self.assertEqual(
                [(line[0], line[2]) for line in lines[1:]],
                [("reverse", "6.0000"), ("forward", "5.6000"), ("injection", "7.0000")],
            )

    def test_the_table_refuses_rows_whose_robust_score_is_not_its_orbit_parts(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            rows = [
                dict(
                    zip(
                        oc.PEAK_COLUMNS,
                        ("reverse", "0,0", "6.0", "1", "1", "80.0", "6.5000", "4.0", "4.5", "0.5"),
                        strict=True,
                    )
                )
            ]
            (folder / "peaks-x.tsv").write_text("\t".join(oc.PEAK_COLUMNS) + "\n" + "\t".join(rows[0].values()) + "\n")
            with self.assertRaisesRegex(SystemExit, "differs from its orbit parts"):
                oc.table(folder)


class Noise(unittest.TestCase):
    def cube(self, gain: float) -> tuple[np.ndarray, int]:
        """48 bins in each orbit; every value fills an odd and an even bin, so the odd-even split is balanced."""
        half = np.repeat(np.sin(np.arange(24.0)), 2)
        series = np.concatenate([gain * half, half])
        pixel = 1.0 + np.arange(6.0).reshape(2, 3)
        return series[:, None, None] * pixel[None], 48

    def test_a_first_orbit_of_larger_noise_gives_its_variance_share_and_a_balanced_control(self) -> None:
        cube, split = self.cube(1.2)
        bins = np.arange(cube.shape[0])
        d = on.asymmetry(cube, bins < split, bins >= split)
        np.testing.assert_allclose(d, (1.44 - 1.0) / (1.44 + 1.0), rtol=1e-12)
        np.testing.assert_allclose(on.asymmetry(cube, bins % 2 == 1, bins % 2 == 0), 0.0, atol=1e-12)
        cells = on.core_cells(cube, split)
        self.assertEqual(cells[:3], ("6", "48", "48"))
        self.assertEqual(cells[3:], ("+0.1803", "0.0000", "+0.0000", "0.0000"))

    def test_a_pixel_short_of_bins_or_without_spread_is_left_out(self) -> None:
        cube, split = self.cube(1.0)
        cube[: split - on.MIN_BINS + 1, 0, 0] = np.nan
        cube[:, 1, 2] = 3.0
        bins = np.arange(cube.shape[0])
        self.assertEqual(on.asymmetry(cube, bins < split, bins >= split).size, 4)
        # A pixel with MIN_BINS finite bins in an orbit is kept.
        cube[: split - on.MIN_BINS, 0, 1] = np.nan
        self.assertEqual(on.asymmetry(cube, bins < split, bins >= split).size, 4)
        cube[split - on.MIN_BINS, 0, 1] = np.nan
        self.assertEqual(on.asymmetry(cube, bins < split, bins >= split).size, 3)


class Neighbor(unittest.TestCase):
    def test_a_peak_has_a_neighbor_at_the_radius_and_not_beyond_it(self) -> None:
        cells = rn.Cells([(100.0, 100.0, 6.0), (500.0, 19.9, 6.0)])
        self.assertTrue(cells.within((103.0, 100.0, 7.0), 3.0))
        self.assertFalse(cells.within((103.1, 100.0, 7.0), 3.0))
        # A neighbor across a cell edge is found: the cells are 10 px wide and the peak lies at 19.9.
        self.assertTrue(cells.within((500.0, 20.5, 7.0), 3.0))
        self.assertTrue(cells.within((506.0, 27.9, 7.0), 10.0))
        self.assertFalse(cells.within((506.0, 28.0, 7.0), 10.0))
        self.assertEqual(rn.nearest((0.0, 0.0, 0.0), [(3.0, 4.0, 6.0), (30.0, 40.0, 9.0)]), (5.0, (3.0, 4.0, 6.0)))

    def test_the_share_of_places_drawn_evenly(self) -> None:
        self.assertEqual(rn.share_if_even(0, 10.0), 0.0)
        self.assertAlmostEqual(rn.share_if_even(361, 10.0), 0.0267, places=4)

    def test_the_tables_of_a_small_folder(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch)
            lines = ["\t".join(oc.PEAK_COLUMNS)]
            for name, snr, column, row in (
                ("forward", 7.0, 100, 100),
                ("forward", 6.0, 900, 900),
                ("reverse", 6.5, 102, 100),
                ("reverse", 6.4, 1500, 300),
                ("injection", 8.0, 1507, 300),
                ("injection", 8.0, 40, 1900),
            ):
                lines.append(f"{name}\t0,0\t{snr}\t{column}\t{row}\t45.0\t9.0\t6.0\t6.0\t0.5")
            (folder / "peaks-one.tsv").write_text("\n".join(lines) + "\n")
            found = rn.tables(folder)
        rows = {tuple(r.split("\t")[1:3]): r.split("\t")[3:6] for r in found["neighbor.tsv"].splitlines()[1:]}
        self.assertEqual(rows["forward", "3"], ["2", "1", "0.5000"])
        self.assertEqual(rows["forward, snr 6.2 and more", "10"], ["1", "1", "1.0000"])
        self.assertEqual(rows["forward, snr under 6.2", "10"], ["1", "0", "0.0000"])
        self.assertEqual(rows["injection", "3"], ["2", "0", "0.0000"])
        self.assertEqual(rows["injection", "10"], ["2", "1", "0.5000"])
        self.assertEqual(rows["reverse", "3"], ["2", "1", "0.5000"])
        # The largest reversed peak has a forward neighbor; without it the largest is the second.
        self.assertEqual(
            found["neighbor-threshold.tsv"].splitlines()[1].split("\t"), ["one", "3", "6.500", "6.400", "1"]
        )
        self.assertEqual(found["neighbor-bodies.tsv"].count("\n"), 1)

    def test_a_shift_or_another_table_removes_the_shared_place_and_finds_a_displaced_one(self) -> None:
        pools = {
            "one": ([(100.0, 100.0, 7.0), (900.0, 900.0, 6.0)], [(102.0, 100.0, 6.5), (860.0, 900.0, 6.4)]),
            "two": ([(300.0, 300.0, 6.0)], [(905.0, 900.0, 6.0)]),
        }
        rows = {(r[0], r[1], r[2], r[3]): r[4:] for r in rn.control_rows(pools)}
        self.assertEqual(len(rows), 2 * len(rn.RADII) * (1 + len(rn.SHIFTS) + 1))
        self.assertEqual(rows["one", "3", "one", "0,0"], ("2", "1", "0.5000"))
        # The reversed peak 40 px short of the second forward peak reaches it under the shift of +40 alone.
        self.assertEqual(rows["one", "3", "one", "40,0"], ("2", "1", "0.5000"))
        self.assertEqual(rows["one", "10", "one", "-40,0"], ("2", "0", "0.0000"))
        self.assertEqual(rows["one", "10", "one", "0,40"], ("2", "0", "0.0000"))
        self.assertEqual(rows["one", "10", "two", "0,0"], ("2", "1", "0.5000"))
        self.assertEqual(rows["one", "3", "two", "0,0"], ("2", "0", "0.0000"))
        self.assertEqual(rows["two", "10", "one", "0,0"], ("1", "0", "0.0000"))


@pytest.mark.audit
class RetainedNeighbors(unittest.TestCase):
    def test_the_retained_neighbor_tables_are_the_recomputation(self) -> None:
        for name, text in rn.tables(FOLDER / "tables").items():
            self.assertEqual((FOLDER / "tables" / name).read_text(), text, name)


@pytest.mark.audit
class RetainedContrast(unittest.TestCase):
    def test_the_retained_table_is_the_recomputation(self) -> None:
        self.assertEqual((FOLDER / "tables" / "contrast.tsv").read_text(), oc.table(FOLDER / "tables"))


if __name__ == "__main__":
    unittest.main()
