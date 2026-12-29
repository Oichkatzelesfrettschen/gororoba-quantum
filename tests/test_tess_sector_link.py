"""The two-sector linker: its orbit steps, its limits and its retained control."""

import csv
import sys
from pathlib import Path

import numpy as np
import pytest
from gororoba_quantum.tess import sector_link
from numpy.testing import assert_allclose as close
from numpy.testing import assert_equal as equal
from scipy.integrate import solve_ivp

RECORD = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/sector-linking"
sys.path.insert(0, str(RECORD.parent))

import sector_link_control as control  # noqa: E402
import sector_link_lambert as second_code  # noqa: E402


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


@pytest.mark.parametrize(("peri", "bend", "tilt"), [(15.5, 0.0, 0.0), (30.0, 0.5, 40.0), (60.0, 0.85, 59.0)])
def test_the_steps_match_a_numerical_integration(peri: float, bend: float, tilt: float) -> None:
    r, v = state(peri, bend, tilt)

    def pull(_: float, y: np.ndarray) -> np.ndarray:
        return np.r_[y[3:], -sector_link.GM * y[:3] / np.linalg.norm(y[:3]) ** 3]

    done = solve_ivp(pull, (0.0, 1470.0), np.r_[r[0], v[0]], method="DOP853", rtol=1e-12, atol=1e-14)
    a, b = sector_link.propagate(r, v, np.array([1470.0]))
    close(a[0], done.y[:3, -1], atol=1e-9)
    close(b[0], done.y[3:, -1], atol=1e-12)


def test_a_straight_line_on_the_plane_of_the_middle_gives_its_own_rate() -> None:
    sector = sector_link.Sector(np.array([-12.0, -5.0, 0.0, 6.0, 12.0]), np.zeros((5, 3)))
    base = np.array([0.36, 0.48, 0.8])
    east, north = sector_link.frame(base)
    track = base + sector.times[:, None] * (0.01 * east - 0.02 * north)
    track = track / np.linalg.norm(track, axis=-1, keepdims=True)
    close(sector_link.motion(track, sector), np.array([0.01, -0.02]) * sector_link.AS)


# arcsec a day; without the light time the first is 0.0016, and without the mass of the planets the others are 0.0035
# and 0.0043
@pytest.mark.parametrize(("other", "least"), [("20", 0.0001), ("59", 0.003), ("73", 0.0035)])
def test_the_motions_match_the_horizons_tracks(other: str, least: float) -> None:
    # the retained tracks hold the distances, so the model has no free number left
    _, lines, rates = control.known()
    k = list(control.MIDDLE).index(other)
    both = (control.sectors()["19"], control.sectors()[other])
    u = np.stack([lines[:, 0], lines[:, k]], 1)
    got = sector_link.motions(control.true_orbit(other), u, both)
    close(got, np.concatenate([rates[:, 0], rates[:, k]], 1), atol=least)

    # the starts hold radial speeds, without which a body near the bound speed lies 34 arcsec a day from them
    fast = np.array([[1 / 30.0, -0.9 * np.sqrt(2 * sector_link.GM / 30.0)]] * 5)
    measured = sector_link.motions(fast, u[:5], both)
    equal(bool((sector_link.reach(u[:5], measured, both) < 20).all()), True)


@pytest.mark.parametrize("arc", second_code.ARCS)
def test_the_lambert_step_gives_the_known_orbits_at_the_limits(arc: float) -> None:
    r, v = second_code.limits()
    near = np.linalg.norm(r, axis=1) < sector_link.FAR
    r, v = r[near][::7], v[near][::7]
    # half of them run backward, since the search also tries places whose short way round is retrograde
    v[1::2] *= -1
    end = np.array([second_code.integrated((a, b, arc)) for a, b in zip(r, v, strict=True)])
    equal(bool((second_code.apart(sector_link.lambert(r, end, np.full(len(r), arc)), v) < 1e-10).all()), True)


def test_pairs_whose_search_crosses_unbound_arcs_still_link() -> None:
    # sampled same-body pairs of sector 20 that a step without unbound orbits loses
    picks = 23 * np.array([114, 167, 298, 309, 331])
    lines, rates = control.same_body("20")
    both = (control.sectors()["19"], control.sectors()["20"])
    with np.errstate(all="ignore"):
        chi, _ = sector_link.link(lines[picks], rates[picks], control.HAN, both)
    equal(bool((chi < control.LEVEL).all()), True)


@pytest.mark.parametrize("pair", [5980, 7080])
def test_an_allowed_orbit_beside_a_refused_minimum_is_found(pair: int) -> None:
    # 27 days apart the least chi-square belongs to an orbit the limits refuse, and an allowed one lies under the level
    names, lines, rates = control.known()
    errors = np.array(
        [[float(r[c]) for c in ("d_column", "d_row", "d_east", "d_north")] for r in control.table(control.ERRORS)]
    )
    i, e = divmod(pair, len(errors))
    first, second = errors[e], errors[(e + control.SHIFT) % len(errors)]
    within = np.mod(pair * control.EVEN, 1.0) - 0.5
    u = np.stack(
        [
            control.moved(lines[i, 0], (first[:2] + within[:2]) * control.PIXEL),
            control.moved(lines[i, 1], (second[:2] + within[2:]) * control.PIXEL),
        ]
    )
    m = np.r_[rates[i, 0] + first[2:], rates[i, 1] + second[2:]]
    both = (control.sectors()["19"], control.sectors()["20"])
    chi, x = sector_link.link(u[None], m[None], control.HAN, both)
    equal(chi[0] < 0.5, True)
    r, v, *_ = sector_link.orbit(x, u[None], both)
    equal(bool(sector_link.allowed(r, v)[0]), True)


@pytest.mark.parametrize("shift", [control.SHIFT, *control.OTHER_SHIFTS])
def test_the_second_sector_takes_the_error_so_many_places_down_the_list(shift: int) -> None:
    errors, (_, _, rates) = control.planted(), control.known()
    got = control.same_body("59", shift)[1].reshape(len(rates), len(errors), 4)
    close(got[3, 10], np.concatenate([rates[3, 0] + errors[10, 2:], rates[3, 2] + errors[10 + shift, 2:]]))
    still = control.same_body("59", shift, motion=False)[1].reshape(len(rates), len(errors), 4)
    close(still[3, 10], np.concatenate([rates[3, 0], rates[3, 2]]))


@pytest.mark.parametrize("peri", [15.5, 38.0, 300.0])
def test_a_body_links_with_itself_and_its_orbit_comes_back(peri: float) -> None:
    def sector(middle: float) -> sector_link.Sector:
        times = middle + np.array([-12.0, -6.0, 0.0, 6.0, 12.0])
        turn = 2 * np.pi * times / 365.25
        return sector_link.Sector(times, np.stack([np.cos(turn), 0.917 * np.sin(turn), 0.398 * np.sin(turn)], -1))

    both = (sector(0.0), sector(1095.0))
    r, v = state(peri, 0.12, 8.0)
    lines, rates, away = [], [], np.array([peri])
    for s in both:
        for _ in range(6):
            place, speed = sector_link.propagate(r, v, np.array([s.times[2]]) - away / sector_link.LIGHT)
            away = np.linalg.norm(place - s.observer[2], axis=-1)
        track = sector_link.seen(place, speed, s, away)
        lines.append((track[0, 2], away[0]))
        rates.append(sector_link.motion(track, s)[0])
    u, m = np.stack([a for a, _ in lines])[None], np.concatenate(rates)[None]
    chi, x = sector_link.link(u, m, 1.0, both)
    close(chi[0], 0.0, atol=1e-6)
    close(1 / x[0, 0], lines[0][1], rtol=1e-3)
    off = m + [[0.0, 1.0, 0.0, -1.0]]
    close(sector_link.link(u, off, 2.0, both)[0], sector_link.link(u, off, 1.0, both)[0] / 4, rtol=1e-3)
    equal(sector_link.link(u, m + [[0, 40.0, 0, -40.0]], 1.0, both)[0][0] > 100, True)
    equal(sector_link.reach(u, m, both)[0] < control.REACH, True)
    equal(sector_link.reach(u, m + 1000.0, both)[0] > control.REACH, True)


def test_the_retained_counts_follow_from_their_shares() -> None:
    with (RECORD / "links.tsv").open() as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    equal(len(rows), 36)
    for row in rows:
        equal(row["share"], f"{int(row['linked']) / int(row['count']):.2e}")
    equal({int(r["count"]) for r in rows if r["pairs"] == "two false peaks"}, {62500})
    for other in control.PAIRS:
        held = {(r["pairs"], int(r["count"])) for r in rows if r["sector"] == other}
        equal(held, {(kind, len(lines)) for kind, (lines, _) in control.pair_sets(other)[0].items()})
