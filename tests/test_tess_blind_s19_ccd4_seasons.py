"""The other-season test carries an orbit correctly, keeps its null apart from the body, and finds a planted source."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))

import blind_s19_ccd4_seasons as seasons  # noqa: E402


def require(condition):
    if not condition:
        raise AssertionError


def circular(radius=35.0, inclination=0.3):
    speed = math.sqrt(seasons.GM / radius)
    return np.array([radius, 0, 0, 0, speed * math.cos(inclination), speed * math.sin(inclination)])


def test_a_circular_orbit_keeps_its_radius_and_period():
    state = circular()
    period = 2 * math.pi * math.sqrt(35.0**3 / seasons.GM)
    places = seasons.kepler(state[:3], state[3:], np.array([0.0, period / 4, period]))
    require(np.linalg.norm(places, axis=1) == pytest.approx(35.0, abs=1e-8))
    require(places[2] == pytest.approx(state[:3], abs=1e-6))
    require(places[1][0] == pytest.approx(0.0, abs=1e-6))


def test_an_eccentric_orbit_matches_direct_integration():
    state = np.array([30.0, 5.0, -3.0, -0.0006, 0.0027, 0.0009])
    r, v, step = state[:3].copy(), state[3:].copy(), 1.0
    pull = -seasons.GM * r / np.linalg.norm(r) ** 3
    for _ in range(3000):
        v = v + 0.5 * step * pull
        r = r + step * v
        pull = -seasons.GM * r / np.linalg.norm(r) ** 3
        v = v + 0.5 * step * pull
    require(seasons.kepler(state[:3], state[3:], np.array([3000.0]))[0] == pytest.approx(r, abs=1e-6))
    back = seasons.kepler(state[:3], state[3:], np.array([-700.0, 700.0]))
    require(np.linalg.norm(back[0] - back[1]) > 1.0)


def test_an_unbound_orbit_is_refused():
    state = circular()
    with pytest.raises(ValueError, match="not bound"):
        seasons.kepler(state[:3], 2 * state[3:], np.array([1.0]))


def test_elements_of_a_circular_orbit():
    a, e, _, q = seasons.elements(circular())
    require(a == pytest.approx(35.0))
    require(e == pytest.approx(0.0, abs=1e-9))
    require(q == pytest.approx(35.0))


def strip(length=60.0, count=400, nights=12):
    along = np.linspace(-length, length, count)
    turn = np.linspace(0.38, 0.52, nights)
    return along[:, None, None] * np.stack([np.cos(turn), np.sin(turn)], -1)[None]


def test_null_cells_leave_out_shifts_along_the_strip():
    cells = seasons.null_cells([strip()])
    shifts = seasons.shifts()
    at = {tuple(s): bool(c) for s, c in zip(shifts, cells, strict=True)}
    require(not at[0.0, 0.0])
    require(not at[96.0, 48.0])
    require(at[-48.0, 96.0])


def planted(tmp_path, flux):
    rng, half, offsets = np.random.default_rng(16219), 280, strip().astype(np.float32)
    axis = np.arange(-half, half + 1)
    store = {"cells": seasons.null_cells([offsets])}
    for season in seasons.SEASONS:
        top = rng.normal(size=(12, axis.size, axis.size)).astype(np.float32)
        for k in range(12):
            x, y = offsets[230, k]
            top[k] += flux * np.exp(-((axis[None] - x) ** 2 + (axis[:, None] - y) ** 2) / 4.0)
        store |= {f"{season}_top": top, f"{season}_weight": np.ones_like(top), f"{season}_offsets": offsets}
    np.savez(tmp_path / "seasons-maps.npz", **store)


def test_a_planted_source_is_found_and_the_home_cell_can_stay_closed(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(seasons, "load_orbits", lambda: np.tile(circular(), (400, 1)))
    planted(tmp_path, 3.0)
    seasons.search_stage(tmp_path, None, False)
    require("home cell withheld" in capsys.readouterr().out)
    require("home" not in {r["kind"] for r in seasons.read_cells(tmp_path)})
    seasons.search_stage(tmp_path, None, True)
    require("confirmed in other seasons" in capsys.readouterr().out)
    home = next(r for r in seasons.read_cells(tmp_path) if r["kind"] == "home")
    require(abs(int(home["orbit"]) - 230) <= 4)


def test_cells_without_weight_leave_the_null_and_are_named(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(seasons, "load_orbits", lambda: np.tile(circular(), (400, 1)))
    planted(tmp_path, 0.0)
    store = dict(np.load(tmp_path / "seasons-maps.npz"))
    shift = next(s for s, clear in zip(seasons.shifts(), store["cells"], strict=True) if clear)
    for season in seasons.SEASONS:
        weight = store[f"{season}_weight"]
        for bare in (np.zeros(2), shift):
            at = np.round(store[f"{season}_offsets"] + bare).astype(int) + weight.shape[1] // 2
            for k in range(len(weight)):
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        weight[k, at[:, k, 1] + dy, at[:, k, 0] + dx] = 0.0
    np.savez(tmp_path / "seasons-maps.npz", **store)
    seasons.search_stage(tmp_path, None, True)
    require("home cell uncovered" in capsys.readouterr().out)
    rows = seasons.read_cells(tmp_path)
    bare = {(float(r["shift_x"]), float(r["shift_y"])) for r in rows if r["kind"] == "uncovered"}
    require(bare == {(0.0, 0.0), tuple(shift)})
    require(all(float(r["S"]) > 0 for r in rows if r["kind"] == "null"))


def test_noise_reads_not_seen(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(seasons, "load_orbits", lambda: np.tile(circular(), (400, 1)))
    planted(tmp_path, 0.0)
    seasons.search_stage(tmp_path, None, True)
    require("confirmed" not in capsys.readouterr().out.replace("not confirmed", ""))


@pytest.mark.parametrize(
    ("s", "chance", "each", "words"),
    [
        (5.0, 1e-9, [4, 4], "not seen"),
        (9.0, 1e-9, [8, 1], "above the null, not confirmed"),
        (9.0, 1e-9, [6, 6], "confirmed in other seasons"),
    ],
)
def test_reading(s, chance, each, words):
    require(seasons.reading(s, 6.0, chance, each) == words)


def test_donors_leave_out_the_walker_and_reach_all_others():
    rng = np.random.default_rng(seasons.seed(seasons.SAMPLER))
    pairs = [seasons.donors(rng, 5, 2) for _ in range(400)]
    require(all(a != b and 2 not in (a, b) for a, b in pairs))
    require({v for p in pairs for v in p} == {0, 1, 3, 4})


def test_a_trial_without_weight_has_no_reading():
    s = seasons.ratio(np.array([3.0, 0.0]), np.array([4.0, 0.0]))
    require(s[0] == 1.5 and s[1] == -np.inf)


def test_near_parabolic_orbits_come_back_where_newton_steps_alone_diverge():
    for fraction, degrees in ((0.99, 145), (0.999, 0), (0.999, 35), (0.9999, 160)):
        angle, speed = np.radians(degrees), fraction * np.sqrt(2 * seasons.GM / 0.5)
        start = np.array([0.5, 0.0, 0.0])
        velocity = speed * np.array([np.cos(angle), np.sin(angle), 0.0])
        semimajor = 1 / (2 / 0.5 - speed**2 / seasons.GM)
        period = 2 * np.pi * np.sqrt(semimajor**3 / seasons.GM)
        times = np.array([-0.7, -0.1, 0.2, 0.9]) * period
        here, there = seasons.kepler(start, velocity, times), seasons.kepler(start, velocity, times + period)
        require(np.abs(here - there).max() < 1e-6 * semimajor)
        # The areal speed fixes the plane and the energy fixes the distance, whatever the solver did.
        require(np.linalg.norm(here, axis=1).max() < 2 * semimajor)


def test_many_periods_small_orbits_and_no_times():
    def orbit(axis, eccentricity):
        start = np.array([axis * (1 - eccentricity), 0.0, 0.0])
        speed = np.sqrt(seasons.GM / axis * (1 + eccentricity) / (1 - eccentricity))
        # The period of the rounded state: ten million periods magnify the difference from the ideal one.
        inverse = 2 / start[0] - speed * speed / seasons.GM
        return start, np.array([0.0, speed, 0.0]), 2 * np.pi / np.sqrt(seasons.GM * inverse**3)

    def quarter(axis, eccentricity):
        """The place a quarter period after the nearest point, by Kepler's equation."""
        anomaly = brentq(lambda e: e - eccentricity * np.sin(e) - np.pi / 2, 0, np.pi, xtol=1e-15)
        across = np.sqrt(1 - eccentricity**2) * np.sin(anomaly)
        return axis * np.array([np.cos(anomaly) - eccentricity, across, 0.0])

    for axis, eccentricity, periods, miss in ((1e-14, 0.5, 0, 1e-10), (39.0, 0.1, 0, 1e-10), (1.0, 0.99999, 1e7, 1e-7)):
        start, velocity, period = orbit(axis, eccentricity)
        place = seasons.kepler(start, velocity, np.array([(periods + 0.25) * period]))[0]
        require(np.allclose(place, quarter(axis, eccentricity), rtol=0, atol=miss * axis))
    require(seasons.kepler(start, velocity, np.array([])).shape == (0, 3))


def test_the_bisection_agrees_with_the_newton_steps():
    times = np.linspace(-0.5, 0.5, 41)
    for eccentricity in (0.0, 0.1, 0.9, 0.99999):
        r = 39.0 * (1 - eccentricity)
        k, alpha = np.sqrt(seasons.GM), 1 / 39.0
        period = 2 * np.pi / (k * alpha**1.5)
        x = seasons.bracketed(r, k, 0.0, alpha, times * period)
        turned = x * np.sqrt(alpha)
        require(np.allclose(turned - eccentricity * np.sin(turned), 2 * np.pi * times, atol=1e-13))
