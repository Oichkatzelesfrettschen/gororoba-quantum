"""Synthetic tests of the (2015 AB309) ZTF region search: scores, mask, veto, night nulls, family, fetch and replay."""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pytest
from astropy.io import fits
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ab309_ztf_family as family  # noqa: E402
import ab309_ztf_region as region  # noqa: E402
import ab309_ztf_route as route_mod  # noqa: E402

CENTER = [70.0, 30.0]


def require(holds):
    if not holds:
        raise AssertionError


def frame(t, filtercode="zr", night="20180101"):
    return {"t": t, "center": CENTER, "filtercode": filtercode, "seeing": 2.0, "filefracday": night + "000000"}


def grid_of(frames, half, tiles=None):
    nom = np.tile(CENTER, (len(frames), 1))
    ell = np.tile([10.0, 2.0, 0.0, 0.0, 0.0], (len(frames), 1))
    far = np.full((len(frames), 2), 5000.0)
    return route_mod.Grid(frames, nom, ell, old_box=(far, far + 1.0), tiles=tiles, half=half)


def test_score_of_one_track_equals_the_hand_value():
    grid = grid_of([frame(0.0), frame(2.0), frame(4.0)], half=(5, 5))
    ny, nx = grid.NY, grid.NX
    yy, xx = np.mgrid[0:ny, 0:nx].astype(np.float32)
    fw = np.stack([xx, yy, np.full((ny, nx), 40.0, np.float32)])
    w = np.stack([np.ones((ny, nx)), np.full((ny, nx), 4.0), np.ones((ny, nx))]).astype(np.float32)
    rel = np.array([[[-1.75, 0.5], [0.25, -1.5], [0.0, 0.0]]], np.float32)
    maps = (fw, w, None, np.ones(3))
    # Frame 0 reads x = 3.25 with weight 1, frame 1 reads y = 3.5 with weight 4; frame 2 is over the 5 sigma clip,
    # which leaves a weight of 5 against the 2.4 that 0.8 of three median weights asks.
    got = route_mod.scores(grid, maps, rel, 0.0, tracks=[0])
    require(abs(float(got[0]) - 6.75 / np.sqrt(5.0)) < 1e-6)
    with pytest.raises(ValueError, match="zero offset"):
        route_mod.scores(grid, maps, rel, 0.0)


def write_tile(path):
    wcs = WCS(naxis=2)
    wcs.wcs.crpix, wcs.wcs.crval = [101.0, 101.0], CENTER
    wcs.wcs.cd = np.array([[-2.8e-4, 0.0], [0.0, 2.8e-4]])
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    header = wcs.to_header()
    header["MAGZP"] = 25.0
    y, x = np.mgrid[0:200, 0:200]
    fits.PrimaryHDU(((7 * x + 13 * y) % 11).astype(np.float32), header).writeto(path)


def test_a_masked_pixel_is_hidden(tmp_path):
    write_tile(tmp_path / "tile.fits")
    grid = grid_of([frame(0.0)], half=(40, 40), tiles=[[tmp_path / "tile.fits"]])
    route = route_mod.Route(grid, np.zeros((1, 1, 2), np.float32))
    mask = route.mask[0]
    require(mask[40, 40] and not mask[2, 2])
    out, have = route.resample(0)
    require(np.isnan(out[mask]).all() and np.isfinite(out[~mask]).all() and have[mask].all())


class Stop(Exception):
    pass


@pytest.mark.parametrize("armed", [True, False])
def test_only_the_armed_read_clears_the_mask_before_resampling(tmp_path, monkeypatch, armed):
    seen = []

    class Recorder:
        def __init__(self, grid, rel):
            self.mask = np.ones((2, 3, 3), bool)

        def process(self, **_):
            seen.append(int(self.mask.sum()))
            raise Stop

    monkeypatch.setattr(region, "load_grid", lambda task: None)
    monkeypatch.setattr(region, "load_rel", lambda task: None)
    monkeypatch.setattr(region, "family_y", lambda task: np.zeros((3, 4)))
    monkeypatch.setattr(region, "sources", lambda *_: (None, None))
    monkeypatch.setattr(route_mod, "Route", Recorder)
    task = region.Task(tmp_path / "data", tmp_path / "out")
    (task.data / "work").mkdir(parents=True)
    np.save(task.data / "work" / "psf.npy", np.zeros(1))
    with pytest.raises(Stop):
        region.run_read(task, armed, named=0)
    require(seen == [0 if armed else 18])


def synthetic_pass():
    """Eight frames on four nights with three sources on family tracks: the maps, the family and the source tracks."""
    frames = [frame(10.0 * (i // 2) + 0.01 * i, "zg" if i % 2 else "zr", f"2018010{i // 2 + 1}") for i in range(8)]
    grid = grid_of(frames, half=(60, 30))
    starts = [(x, y, v) for y in range(-24, 25, 4) for x in range(-40, 21, 4) for v in (0.0, 1.0, 2.0)]
    step = np.arange(grid.NF, dtype=np.float32)
    rel = np.array([np.stack([x + v * step, np.full(grid.NF, y)], 1) for x, y, v in starts], np.float32)
    sources = [starts.index(s) for s in ((-28, -16, 1.0), (0, 0, 2.0), (-32, 16, 0.0))]
    yy, xx = np.mgrid[0 : grid.NY, 0 : grid.NX]
    fw = np.zeros((grid.NF, grid.NY, grid.NX), np.float32)
    base = grid.base()
    for track, amplitude in zip(sources, (4.5, 4.0, 3.5), strict=True):
        for i in range(grid.NF):
            x, y = rel[track, i] + base[i]
            fw[i] += amplitude * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2).astype(np.float32)
    w = np.ones_like(fw)
    have = np.full((grid.NF, (grid.NY * grid.NX + 7) // 8), 255, np.uint8)
    return grid, (fw, w, have, np.ones(grid.NF)), rel, sources


def test_the_veto_lists_each_source_once_and_no_place_off_a_source():
    grid, maps, rel, sources = synthetic_pass()
    v = route_mod.scores(grid, maps, rel, 0.0, tracks=np.arange(len(rel)))
    out = route_mod.analyze(grid, maps, rel, 0.0, v, 5.0, 5.0)
    require(out["set_aside_track"] == sources[0])
    require([p["track"] for p in out["places_after_veto"]] == sources[1:])
    require(all(p["vetting_passed"] for p in out["places_after_veto"]) and out["largest_left"] <= 5.0)


def test_night_permutations_repeat_and_move_whole_nights():
    frames = [frame(float(i), night=f"2018010{n}") for i, n in enumerate((1, 1, 1, 2, 2, 3, 4, 4))]
    grid = grid_of(frames, half=(5, 5))
    seed = region.null_seed()
    perms = route_mod.night_perms(grid, seed, n=20)
    require(all((a == b).all() for a, b in zip(perms, route_mod.night_perms(grid, seed, n=20), strict=True)))
    require(any((a != b).any() for a, b in zip(perms, route_mod.night_perms(grid, seed + 1, n=20), strict=True)))
    for p in perms:
        taken = [{str(grid.NIGHT[j]) for j in p[members]} for members in grid.MEMBERS]
        require(all(len(t) == 1 for t in taken) and sorted(t.pop() for t in taken) == grid.NIGHTS)


def test_the_family_covers_the_domain_within_its_radius():
    deriv = np.zeros((6, 2, 2))
    for k, size in enumerate((2.0, 1.6, 1.3, 1.1)):
        deriv[k].flat[k] = size
    modes = family.Modes(deriv)
    radius = 0.7
    y, _, _ = modes.members(np.eye(family.K) * np.sqrt(2.0), radius)
    for surface in (False, True):
        orbits = (family.ball(1500, surface) @ modes.U[:, : family.K]) * modes.p
        miss = max(modes.maxnorm(o - y).min() for o in orbits)
        require(miss <= radius + 1e-9)


def test_read_refuses_without_the_arming_flag(tmp_path, monkeypatch):
    def touched(*_, **__):
        raise AssertionError("pixels were reached")

    monkeypatch.setattr(region, "run_read", touched)
    require(region.main(["read", str(tmp_path / "data"), str(tmp_path / "out")]) == 2)


class Answer:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self, limit):
        return self.body[:limit]


class Opener:
    def __init__(self):
        self.calls = 0

    def open(self, request, timeout):
        self.calls += 1
        return Answer(bytes(100))


def test_fetch_refuses_a_redirect_off_the_allow_list(tmp_path):
    require(region.Fetcher(tmp_path).opener is region.OPENER)
    handler = next(h for h in region.OPENER.handlers if isinstance(h, region.SameHosts))
    request = urllib.request.Request(region.HOSTS[0])
    with pytest.raises(RuntimeError, match="redirect"):
        handler.redirect_request(request, None, 302, "Found", {}, "https://example.org/data")
    with pytest.raises(RuntimeError, match="named services"):
        region.Fetcher(tmp_path, Opener(), floor=0).get("a", "https://example.org/data")


def test_fetch_stops_at_the_byte_cap(tmp_path):
    opener = Opener()
    fetcher = region.Fetcher(tmp_path, opener, cap=250, floor=0)
    url = region.HOSTS[0] + "x"
    fetcher.get("a", url)
    fetcher.get("b", url)
    with pytest.raises(RuntimeError, match="over its limit"):
        fetcher.get("c", url)
    with pytest.raises(RuntimeError, match="byte cap"):
        fetcher.get("d", url)
    require(opener.calls == 3 and fetcher.used <= 250 and not (tmp_path / "fetch" / "c" / "data").exists())


def test_replay_check_fails_on_a_changed_retained_value(tmp_path):
    read = {
        "threshold": 5.0,
        "night_null": {"max": 5.4, "q50": 4.5},
        "analysis": {"maximum": 16.6, "track": 3, "largest_left": 4.9, "places_after_veto": []},
        "peak_memory_GB": 7.0,
    }
    masked = {"threshold": 5.1, "positive_control": {"statistic": 16.6, "track": 3}}
    task = region.Task(tmp_path / "data", tmp_path / "out")

    def checked(change):
        kept = json.loads(json.dumps(read))
        kept["analysis"]["maximum"] += change
        (tmp_path / "read-region.json").write_text(json.dumps(kept))
        (tmp_path / "clean.json").write_text(json.dumps(masked))
        return region.run_replay(task, True, retained=tmp_path, compute=lambda _: (masked, read))

    require(checked(0.0) == 0 and checked(5e-4) == 0 and checked(2e-3) == 1)
