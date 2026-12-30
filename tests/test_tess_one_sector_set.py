"""The places in sector 19 that a peak of sector 45 allows (one_sector_set), against the linker and two-body orbits."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import one_sector_set as one  # noqa: E402
import sector_link_control as control  # noqa: E402

from tess import sector_link  # noqa: E402


def made(distance: float, across: tuple[float, float], along: float) -> tuple[np.ndarray, ...]:
    """Direction and motion in both sectors of a body put on an orbit in sector 45, by the propagator alone."""
    held = one.sectors()
    line = control.unit(np.array([84.0]), np.array([32.0]))
    east, north = sector_link.frame(line)
    near = np.array([distance])
    r = held[1].observer[2] + distance * line
    v = across[0] * east + across[1] * north + along * line
    rate = sector_link.motion(sector_link.seen(r, v, held[1], near), held[1])
    then, motion = one.then(r, v, near, held)
    return line[0], rate[0], then[0], motion[0]


class SetTest(unittest.TestCase):
    def test_the_true_place_and_motion_fit_and_the_linker_agrees(self) -> None:
        for distance, across, along in ((47.0, (0.0024, 0.0002), 0.0003), (31.0, (0.0029, -0.0004), -0.0005)):
            line, rate, then, motion = made(distance, across, along)
            n = one.nodes(line, rate, one.sectors())
            self.assertLess(one.least(n, then[None], motion[None])[0], 0.3)
            u, m = np.stack([then, line])[None], np.concatenate([motion, rate])[None]
            with np.errstate(all="ignore"):
                self.assertLess(sector_link.link(u, m, control.HAN, one.sectors())[0][0], 0.3)

    def test_a_wrong_motion_in_sector_19_does_not_fit(self) -> None:
        line, rate, then, motion = made(47.0, (0.0024, 0.0002), 0.0003)
        n = one.nodes(line, rate, one.sectors())
        self.assertGreater(one.least(n, then[None], motion[None] + [0.0, 6.0])[0], control.LEVEL)

    def test_a_place_across_the_motion_is_out_of_the_set(self) -> None:
        line, rate, then, _ = made(47.0, (0.0024, 0.0002), 0.0003)
        n = one.nodes(line, rate, one.sectors())
        far = control.moved(then, np.array([[0.0, 8000.0]]))
        self.assertGreater(one.least(n, far)[0], control.LEVEL)

    def test_the_far_side_of_the_sky_is_no_place(self) -> None:
        line, rate, then, _ = made(47.0, (0.0024, 0.0002), 0.0003)
        n = one.nodes(line, rate, one.sectors())
        self.assertFalse(np.isfinite(one.least(n, -then[None])[0]))

    def test_a_far_and_a_near_orbit_are_reached_and_an_unbound_motion_is_refused(self) -> None:
        for distance, across in ((300.0, 0.0009), (19.0, 0.0039)):
            line, rate, then, _ = made(distance, (across, 0.0), 0.0)
            self.assertLess(one.least(one.nodes(line, rate, one.sectors()), then[None])[0], 0.3)
        with self.assertRaises(SystemExit):
            one.nodes(line, rate + 900.0, one.sectors())

    def test_a_place_that_only_a_forbidden_orbit_reaches_is_out_of_the_set(self) -> None:
        line, rate, then, _ = made(47.0, (0.0024, 0.0002), 0.0003)
        n = one.nodes(line, rate, one.sectors())
        barred = n._replace(v=n.v * 0.0)  # at rest: perihelion at the Sun, whatever the error
        self.assertFalse(np.isfinite(one.least(barred._replace(by=n.by * 0.0), then[None])[0]))

    def test_a_part_of_the_planted_errors_is_refused(self) -> None:
        whole = control.table

        def short(path: Path) -> list[dict[str, str]]:
            return whole(path)[:5] if path.name == "planted.tsv" else whole(path)

        with mock.patch.object(control, "table", short), self.assertRaises(SystemExit):
            one.reading()

    def test_the_corners_of_a_ccd_hold_its_middle(self) -> None:
        line, rate, _, _ = made(47.0, (0.0024, 0.0002), 0.0003)
        n = one.nodes(line, rate, one.sectors())
        middle = one.sky19("ccd4", np.array([1068.0]), np.array([1024.0]))
        there = n._replace(place=np.repeat(one.plane(middle, n.base), len(n.x), 0))
        self.assertEqual(one.on_ccd(there, "ccd4"), 1.0)
        self.assertEqual(one.on_ccd(there, "ccd3"), 0.0)


if __name__ == "__main__":
    unittest.main()
