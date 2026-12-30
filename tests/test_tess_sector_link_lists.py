"""Linking the lists of sectors 19 and 45 (sector_link_lists): two bodies, the two scatters and the list builder."""

from __future__ import annotations

import gzip
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import sector_link_control as control  # noqa: E402
import sector_link_lists as lists  # noqa: E402

from tess import sector_link  # noqa: E402

# Right ascension, declination and distance from TESS in sectors 19 and 45, from the two known-bodies.tsv:
# 84922 (2003 VS2) and 19521 Chaos.
BODIES = (
    ((81.541172345, 33.129210547, 35.7285793824), (86.111802555, 32.595889141, 35.9174208958)),
    ((84.835709011, 30.566689653, 40.2917697479), (88.637239582, 31.088995859, 40.3638593831)),
)


class LinkTest(unittest.TestCase):
    def test_each_body_links_to_itself_and_to_no_other(self) -> None:
        held = lists.observer()
        both = (held["19"], held["45"])
        u = np.stack([control.unit(*np.array([b[k][:2] for b in BODIES]).T) for k in (0, 1)], 1)
        far = np.array([[b[k][2] for k in (0, 1)] for b in BODIES])
        moved = both[1].observer[2] - both[0].observer[2]
        speed = (far[:, 1] - far[:, 0] + (u.sum(1) @ moved) / 2) / (both[1].times[2] - both[0].times[2])
        rates = sector_link.motions(np.stack([1 / far[:, 0], speed], 1), u, both)
        rates = rates + np.array([0.4, -0.4, 0.4, -0.4])
        chi = lists.crossed((u[:, 0], rates[:, :2]), (u[:, 1], rates[:, 2:]))
        self.assertTrue((np.diag(chi) < 1).all(), chi)
        self.assertTrue((chi[~np.eye(2, dtype=bool)] > control.LEVEL).all(), chi)

    def test_the_own_scatter_is_the_narrower_cut(self) -> None:
        ratio = (lists.own_scatter() / control.HAN) ** 2
        chi = np.array([0.99, 1.01]) * control.LEVEL * ratio
        self.assertEqual(lists.counts(chi), (2, 1))

    def test_a_list_holds_the_highest_normalized_peaks_of_each_pass(self) -> None:
        columns = ("statistic", *lists.KEEP)
        with tempfile.TemporaryDirectory() as held:
            folder = Path(held)
            for mode, lift in (("forward", 0.0), ("reverse", 0.5)):
                rows = [["snr", 100 + k, 200, 5 + lift + k / 1000, 40.0, 0.0, 0.0] for k in range(control.TOP + 5)]
                rows.append(["robust", 1, 1, 99.0, 40.0, 0.0, 0.0])
                with gzip.open(folder / f"peaks-{mode}.tsv.gz", "wt") as handle:
                    handle.write("\n".join("\t".join(map(str, r)) for r in [columns, *rows]) + "\n")
            got = lists.top(folder, "sector45", lists.header(lists.OUT / "wcs.txt"))
        self.assertEqual([r["pass"] for r in got].count("forward"), control.TOP)
        self.assertEqual(len(got), 2 * control.TOP)
        self.assertEqual(got[0]["column"], str(100 + control.TOP + 4))
        self.assertNotIn("99.0", {r["value"] for r in got})

    def test_a_body_is_named_within_two_pixels(self) -> None:
        bodies = [{"name": "a", "column": "10", "row": "10"}, {"name": "b", "column": "50", "row": "50"}]
        self.assertEqual(lists.body_near({"column": "11", "row": "11"}, bodies), "a")
        self.assertEqual(lists.body_near({"column": "13", "row": "10"}, bodies), "-")


if __name__ == "__main__":
    unittest.main()
