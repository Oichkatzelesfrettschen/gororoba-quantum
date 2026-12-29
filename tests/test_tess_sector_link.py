"""The two-sector linker: its orbit steps, its limits and its retained control."""

import csv
from pathlib import Path

import numpy as np
import pytest
from gororoba_quantum.tess import sector_link
from numpy.testing import assert_allclose as close
from numpy.testing import assert_equal as equal

RECORD = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/sector-linking"


def state(peri: float, bend: float, tilt: float) -> tuple[np.ndarray, np.ndarray]:
    """At perihelion, on the line of nodes, tilted to the ecliptic."""
    speed = np.sqrt(sector_link.GM * (1 + bend) / peri)
    flat = np.array([0.0, np.cos(np.radians(tilt)), np.sin(np.radians(tilt))])
    turn = np.radians(23.4392911)
    up = np.array([[1, 0, 0], [0, np.cos(turn), -np.sin(turn)], [0, np.sin(turn), np.cos(turn)]])
    return np.array([[peri, 0.0, 0.0]]), speed * (up @ flat)[None]


@pytest.mark.parametrize("bend", [0.0, 0.3, 0.85])
@pytest.mark.parametrize("days", [-1470.0, 27.0, 1470.0])
def test_an_orbit_keeps_its_energy_and_spin_and_returns(bend: float, days: float) -> None:
    r, v = state(20.0, bend, 10.0)
    dt = np.array([days])
    a, b = sector_link.propagate(r, v, dt)
    energy = [(w * w).sum() / 2 - sector_link.GM / np.linalg.norm(p) for p, w in ((r, v), (a, b))]
    close(energy[1], energy[0], rtol=1e-10)
    close(np.cross(a, b), np.cross(r, v), rtol=1e-10, atol=1e-14)
    back, speed = sector_link.propagate(a, b, -dt)
    close(back, r, atol=1e-9)
    close(speed, v, atol=1e-12)
    close(sector_link.lambert(r, a, dt), v, atol=1e-12)


def test_a_circle_turns_at_its_own_rate() -> None:
    r, v = state(40.0, 0.0, 0.0)
    a, _ = sector_link.propagate(r, v, np.array([1000.0]))
    angle = np.arccos((a @ r[0])[0] / 1600.0)
    close(angle, 1000.0 * np.sqrt(sector_link.GM / 40.0**3), rtol=1e-9)


@pytest.mark.parametrize(
    ("peri", "bend", "tilt", "good"),
    [(16, 0.0, 0, True), (14, 0.0, 0, False), (16, 0.89, 0, True), (16, 0.91, 0, False), (16, 0.2, 59, True)]
    + [(16, 0.2, 61, False), (16, 0.2, 179, False), (16, 1.01, 0, False)],
)
def test_the_limits_of_an_allowed_orbit(peri: float, bend: float, tilt: float, good: bool) -> None:
    equal(bool(sector_link.allowed(*state(peri, bend, tilt))[0]), good)


def test_a_body_links_with_itself_and_its_orbit_comes_back() -> None:
    def sector(middle: float) -> sector_link.Sector:
        times = middle + np.array([-12.0, -6.0, 0.0, 6.0, 12.0])
        turn = 2 * np.pi * times / 365.25
        return sector_link.Sector(times, np.stack([np.cos(turn), 0.917 * np.sin(turn), 0.398 * np.sin(turn)], -1))

    both = (sector(0.0), sector(1095.0))
    r, v = state(38.0, 0.12, 8.0)
    lines, rates = [], []
    for s in both:
        away = np.array([38.0])
        for _ in range(6):
            place, speed = sector_link.propagate(r, v, np.array([s.times[2]]) - away / sector_link.LIGHT)
            away = np.linalg.norm(place - s.observer[2], axis=-1)
        track = sector_link.seen(place, speed, s, away)
        lines.append(track[0, 2])
        rates.append(sector_link.motion(track, s)[0])
        if s is both[0]:
            first = away[0]
    u, m = np.stack(lines)[None], np.concatenate(rates)[None]
    chi, x = sector_link.link(u, m, 1.0, both)
    close(chi[0], 0.0, atol=1e-6)
    close(1 / x[0, 0], first, atol=1e-3)
    equal(sector_link.link(u, m + [[0, 40.0, 0, -40.0]], 1.0, both)[0][0] > 100, True)


def test_the_retained_counts_follow_from_their_shares() -> None:
    with (RECORD / "links.tsv").open() as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    equal(len(rows), 18)
    for row in rows:
        equal(row["share"], f"{int(row['linked']) / int(row['count']):.2e}")
    equal({int(r["count"]) for r in rows if r["pairs"] == "two false peaks"}, {62500})
