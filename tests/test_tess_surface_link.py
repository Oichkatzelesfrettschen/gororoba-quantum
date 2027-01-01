"""Reading two score surfaces along the orbits through two places (surface_link_read)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"), str(ROOT / "tests")]
import one_sector_set as one  # noqa: E402
import peak_trace  # noqa: E402
import sector_link_control as control  # noqa: E402
import surface_link  # noqa: E402
import surface_link_read as reading  # noqa: E402
import test_tess_one_sector_set as made_bodies  # noqa: E402

HALF = peak_trace.HALF


def hill(top: float, east: float = 0.0, north: float = 0.0) -> np.ndarray:
    """A surface with its highest score at a motion of (east, north) arcsec a day from the peak."""
    y, x = np.mgrid[-HALF : HALF + 1, -HALF : HALF + 1].astype(float)
    return np.asarray(top - 0.05 * ((x - east) ** 2 + (y - north) ** 2))


class NullTest(unittest.TestCase):
    def test_the_scales_by_shell_come_from_the_paths_of_the_search_and_the_surfaces_from_each_path_once(self) -> None:
        with (
            tempfile.TemporaryDirectory() as held,
            mock.patch.multiple(
                surface_link,
                aim=mock.DEFAULT,
                linked_work=mock.DEFAULT,
                listed=mock.Mock(return_value=[]),
                ccd=mock.Mock(**{"prepare_core.return_value": "as searched"}),
                once_each=mock.Mock(return_value="each once"),
                shell_scales=mock.Mock(return_value="scales"),
                faces_of=mock.Mock(return_value={"value": np.zeros(0)}),
            ),
        ):
            surface_link.passes("45", Path(held), Path(held), Path(held), [(0, 0)])
            self.assertEqual({c.args[0] for c in surface_link.shell_scales.call_args_list}, {"as searched"})
            self.assertEqual(
                {(c.args[0], c.args[3]) for c in surface_link.faces_of.call_args_list}, {("each once", "scales")}
            )


class SurfaceTest(unittest.TestCase):
    def test_many_surfaces_read_as_one_does(self) -> None:
        k = np.arange(3 * 25 * 25).reshape(3, 25, 25)
        faces = np.sin(k * 1.7) + 0.01 * k
        shifts = np.array([[-12.0, 12.0], [12.0, -12.0], [0.0, 0.0], [3.25, -7.5], [-0.4, 11.9]])
        which = np.array([0, 1, 2, 1, 0])
        got = reading.read_many(faces, which, shifts)
        for value, at, shift in zip(got, which, shifts, strict=True):
            self.assertAlmostEqual(value, float(peak_trace.read_at(faces[at], shift[None])[0]), places=12)
        swapped = reading.read_many(faces, which, shifts[:, ::-1])
        self.assertGreater(np.abs(swapped - got).max(), 0.1)

    def test_a_pair_on_one_orbit_loses_nothing_and_another_place_has_no_orbit(self) -> None:
        line, rate, then, motion = made_bodies.made(47.0, (0.0024, 0.0002), 0.0003)
        lines, rates = np.stack([then, then, -then]), np.stack([motion] * 3)
        faces = np.stack([hill(6.0), hill(6.0, 4.0, 0.0), hill(6.0)])
        loss, chi = reading.across(line, rate, hill(7.0), (lines, rates, faces), one.sectors())
        # The orbits are nodes apart. An error of d arcsec a day on one axis costs a surface up to 0.05 d in score, read
        # between its squares, so a chi-square c costs the squares of 6 and 7 at most 0.1 (6 + 7) sqrt(2 c) HAN.
        self.assertLess(chi[0], 0.3)
        self.assertLess(loss[0], 0.1 * 13 * np.sqrt(2 * chi[0]) * control.HAN)
        fixed = 6.0**2 - faces[1, HALF, HALF] ** 2
        self.assertGreater(loss[1], -1e-9)
        self.assertLess(loss[1], fixed + loss[0])
        self.assertAlmostEqual(chi[1], chi[0], places=12)
        self.assertTrue(np.isinf(loss[2]) and np.isinf(chi[2]))

    def test_the_wide_nodes_hold_the_orbit_of_the_linker(self) -> None:
        line, rate, then, motion = made_bodies.made(31.0, (0.0029, -0.0004), -0.0005)
        held = one.sectors()
        n = reading.wide_nodes(line, rate, held)
        if n is None:
            self.fail("no node allows the orbit")
        near, wide = (
            one.least(one.nodes(line, rate, held), then[None], motion[None]),
            one.least(n, then[None], motion[None]),
        )
        self.assertLess(abs(near[0] - wide[0]), 0.1)


class RolledTest(unittest.TestCase):
    def test_every_motion_leaves_its_place_and_keeps_its_pass(self) -> None:
        lines, rates, faces = reading.listed("ccd4")
        places, moved, turned = reading.rolled("ccd4")
        depth = reading.DEPTH["ccd4"]
        self.assertIs(places, lines)
        np.testing.assert_array_equal(moved[0], rates[reading.ROLL])
        np.testing.assert_array_equal(moved[depth - 1], rates[reading.ROLL - 1])
        np.testing.assert_array_equal(turned[depth], faces[depth + reading.ROLL])
        self.assertFalse((turned == faces).all((1, 2)).any())
        for part in (slice(0, depth), slice(depth, None)):
            np.testing.assert_array_equal(np.sort(moved[part], 0), np.sort(rates[part], 0))


class ErrorTest(unittest.TestCase):
    def test_the_error_of_a_table_counts_its_bodies_and_not_its_pairs(self) -> None:
        rows, columns = np.sin(np.arange(12.0)), 2 * np.cos(np.arange(9.0))
        gap = rows[:, None] + columns
        expected = np.sqrt(rows.var(ddof=1) / 12 + columns.var(ddof=1) / 9)
        self.assertAlmostEqual(reading.error_of(gap), float(expected), places=12)
        self.assertGreater(reading.error_of(gap), 2 * gap.std() / np.sqrt(gap.size))


class PairingTest(unittest.TestCase):
    def test_a_pair_belongs_to_the_passes_of_its_two_peaks(self) -> None:
        first, second = reading.DEPTH["ccd4"], reading.DEPTH["45"]
        held = {"first": np.array([0, first, first + 9]), "second": np.array([0, 5, second + 300])}
        self.assertEqual(reading.pairing(held, "forward", "forward").tolist(), [True, False, False])
        self.assertEqual(reading.pairing(held, "reverse", "forward").tolist(), [False, True, False])
        self.assertEqual(reading.pairing(held, "reverse", "reverse").tolist(), [False, False, True])
        self.assertFalse(reading.pairing(held, "reverse", "reverse", 250).any())


if __name__ == "__main__":
    unittest.main()
