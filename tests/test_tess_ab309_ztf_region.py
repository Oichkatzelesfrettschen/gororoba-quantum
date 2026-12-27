"""Synthetic tests of the (2015 AB309) ZTF region search: scores, mask, veto, night nulls, family, fetch and replay."""

from __future__ import annotations

import json
import sys
import threading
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
    out = route_mod.analyze(grid, maps, rel, 0.0, v, 5.0, 5.0, armed=True)
    require(out["set_aside_track"] == sources[0])
    require([p["track"] for p in out["places_after_veto"]] == sources[1:])
    require(all(p["vetting_passed"] for p in out["places_after_veto"]) and out["largest_left"] <= 5.0)


def test_night_permutations_repeat_and_move_whole_nights():
    frames = [frame(float(i), night=f"2018010{n}") for i, n in enumerate((1, 1, 1, 2, 2, 3, 4, 4))]
    grid = grid_of(frames, half=(5, 5))
    seed = region.null_seed()
    perms = route_mod.night_perms(grid, seed, n=20)
    rng = np.random.default_rng(region.null_seed())
    for p in perms:
        nights = [grid.NIGHTS[j] for j in rng.permutation(len(grid.NIGHTS))]
        require([str(grid.NIGHT[p[members][0]]) for members in grid.MEMBERS] == nights)
    require(all((a == b).all() for a, b in zip(perms, route_mod.night_perms(grid, seed, n=20), strict=True)))
    for p in perms:
        taken = [{str(grid.NIGHT[j]) for j in p[members]} for members in grid.MEMBERS]
        require(all(len(t) == 1 for t in taken) and sorted(t.pop() for t in taken) == grid.NIGHTS)


def test_the_frames_of_a_night_take_the_source_night_in_order():
    frames = [frame(float(i), night=f"2018010{n}") for i, n in enumerate((1, 1, 1, 2, 2, 3, 4, 4))]
    grid = grid_of(frames, half=(5, 5))
    # Indexed by the source night, then by the frame count of the night that takes its places.
    expected = {
        "20180101": {3: [0, 1, 2], 2: [0, 1], 1: [0]},
        "20180102": {3: [3, 4, 3], 2: [3, 4], 1: [3]},
        "20180103": {3: [5, 5, 5], 2: [5, 5], 1: [5]},
        "20180104": {3: [6, 7, 6], 2: [6, 7], 1: [6]},
    }
    cycled = False
    for p in route_mod.night_perms(grid, region.null_seed(), n=20):
        for members in grid.MEMBERS:
            source = str(grid.NIGHT[p[members[0]]])
            require(p[members].tolist() == expected[source][len(members)])
            cycled = cycled or (len(members) == 3 and source in ("20180102", "20180104"))
    require(cycled)


def control_table():
    """Controls with distinct maxima: the even translates hold both the smallest and the largest value."""
    ctl = {k: {"max": 5.0 + 0.01 * i, "share_tracks_with_weight": 1.0} for i, k in enumerate(route_mod.ODD)}
    even = [k for k in route_mod.KS if k not in route_mod.ODD]
    ctl.update({k: {"max": 9.0 if k == even[0] else 1.0, "share_tracks_with_weight": 1.0} for k in even})
    return ctl


def test_the_threshold_is_the_largest_maximum_of_the_odd_translates():
    threshold, odd, admitted = region.threshold_of(control_table())
    require(threshold == 5.0 + 0.01 * 13 and min(odd) == 5.0 and len(odd) == 14 and admitted == route_mod.KS)


def test_the_threshold_needs_every_odd_translate_admitted():
    ctl = control_table()
    even = next(k for k in route_mod.KS if k not in route_mod.ODD)
    ctl[even]["share_tracks_with_weight"] = 0.89
    threshold, odd, admitted = region.threshold_of(ctl)
    require(len(odd) == 14 and even not in admitted)
    ctl[route_mod.ODD[0]]["share_tracks_with_weight"] = 0.89
    with pytest.raises(ValueError, match="13 of 14 odd translates"):
        region.threshold_of(ctl)


def test_distinct_drops_tracks_within_10_arcsec_of_a_listed_one():
    rel = np.zeros((3, 2, 2))
    rel[:, :, 0] = np.array([0.0, 5.0, 15.0])[:, None] / route_mod.SCALE
    found, above = region.distinct(None, rel, np.array([9.0, 8.0, 7.0]), 6.0)
    require(found == [(0, 9.0), (2, 7.0)] and above == 3)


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


@pytest.mark.parametrize(
    "url",
    [
        "https://irsa.ipac.caltech.edu.example.org/data",
        "https://irsa.ipac.caltech.edu@example.org/data",
        "http://irsa.ipac.caltech.edu/data",
        "https://irsa.ipac.caltech.edu:8443/data",
    ],
)
def test_a_url_that_only_starts_like_a_named_service_is_refused(tmp_path, url):
    opener = Opener()
    with pytest.raises(RuntimeError, match="named services"):
        region.Fetcher(tmp_path, opener, floor=0).get("a", url)
    require(opener.calls == 0)
    handler = next(h for h in region.OPENER.handlers if isinstance(h, region.SameHosts))
    with pytest.raises(RuntimeError, match="redirect"):
        handler.redirect_request(urllib.request.Request(region.HOSTS[0]), None, 302, "Found", {}, url)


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


def test_bilinear_weights_follow_the_position_in_both_kernels():
    grid = grid_of([frame(0.0), frame(2.0), frame(4.0)], half=(5, 5))
    yy, xx = np.mgrid[0 : grid.NY, 0 : grid.NX].astype(np.float32)
    fw = np.stack([yy] * 3)
    w = np.stack([1 + 0.1 * xx + 0.2 * yy] * 3).astype(np.float32)
    # The first track reads x = 3.25, y = 3.75 in every frame; the second lies 7.8 px away and is the vetoed one.
    rel = np.array([[[-1.75, -1.25]] * 3, [[4.0, 4.0]] * 3], np.float32)
    maps = (fw, w, None, np.ones(3))
    expected = 3 * 3.75 / np.sqrt(3 * (1 + 0.325 + 0.75))
    plain = route_mod.scores(grid, maps, rel, 0.0, tracks=[0])
    vetoed = route_mod.veto_scores(grid, maps, rel, 0.0, [1], armed=True)
    require(abs(float(plain[0]) - expected) < 1e-6 and abs(float(vetoed[0]) - expected) < 1e-6)


def test_the_veto_kernel_clips_a_sample_over_five_sigma():
    grid = grid_of([frame(0.0), frame(2.0), frame(4.0)], half=(5, 5))
    fw = np.stack([np.full((grid.NY, grid.NX), v, np.float32) for v in (2.0, 3.0, 40.0)])
    rel = np.array([[[0.0, 0.0]] * 3, [[5.0, 5.0]] * 3], np.float32)
    got = route_mod.veto_scores(
        grid, (fw, np.ones_like(fw), None, np.array([1.0, 1.0, 0.4])), rel, 0.0, [1], armed=True
    )
    require(abs(float(got[0]) - 5.0 / np.sqrt(2.0)) < 1e-6)


def test_a_track_under_0_8_of_the_weight_has_no_score():
    grid = grid_of([frame(0.0), frame(2.0), frame(4.0)], half=(5, 5))
    fw = np.ones((3, grid.NY, grid.NX), np.float32)
    rel = np.array([[[0.0, 0.0], [0.0, 0.0], [50.0, 0.0]]], np.float32)
    got = route_mod.scores(grid, (fw, np.ones_like(fw), None, np.ones(3)), rel, 0.0, tracks=[0])
    require(float(got[0]) == -np.inf)


def test_frames_without_a_usable_pixel_are_refused_by_both_scores():
    grid = grid_of([frame(0.0), frame(2.0), frame(4.0)], half=(5, 5))
    fw = np.ones((3, grid.NY, grid.NX), np.float32)
    rel = np.zeros((2, 3, 2), np.float32)
    empty = (fw, np.zeros_like(fw), None, np.zeros(3))
    for read in (
        lambda: route_mod.scores(grid, empty, rel, 0.0, tracks=[0]),
        lambda: route_mod.scores(grid, empty, rel, 3.0),
        lambda: route_mod.veto_scores(grid, empty, rel, 0.0, [1], armed=True),
    ):
        try:
            read()
        except ValueError as error:
            require("usable pixel" in str(error))
        else:
            raise AssertionError("frames without a usable pixel were scored")


def test_vetting_drops_the_clipped_and_the_vetoed_frames():
    grid, maps, rel, sources = synthetic_pass()
    pos = rel[sources[0]] + grid.base()
    require(route_mod.vet(grid, maps, pos)["frames_used"] == grid.NF)
    drop = np.arange(grid.NF) == 0
    require(route_mod.vet(grid, maps, pos, drop=drop)["frames_used"] == grid.NF - 1)
    x, y = np.floor(pos[1]).astype(int)
    maps[0][1, y : y + 2, x : x + 2] = 50.0
    require(route_mod.vet(grid, maps, pos)["frames_used"] == grid.NF - 1)


def test_each_vetting_line_can_fail_the_verdict():
    good = dict.fromkeys(("without_two_largest_frames", "without_largest_night"), 9.0)
    good |= dict.fromkeys(("first_half_by_date", "second_half_by_date", "g_only", "r_only"), 1.0)
    good |= {"gaia_within_2arcsec_in_five_largest_frames": [], "share_of_weighted_sum_under_3_references": 0.1}
    require(route_mod.passes(good, 5.0))
    bad = {"without_two_largest_frames": 4.0, "without_largest_night": None, "first_half_by_date": -1.0}
    bad |= {"second_half_by_date": 0.0, "g_only": None, "r_only": -1.0}
    bad |= {"gaia_within_2arcsec_in_five_largest_frames": [{}], "share_of_weighted_sum_under_3_references": 0.7}
    for key, value in bad.items():
        require(not route_mod.passes(good | {key: value}, 5.0))


def test_largest_left_at_the_place_limit_is_taken_after_the_last_listed_place():
    grid, maps, rel, sources = synthetic_pass()
    v = route_mod.scores(grid, maps, rel, 0.0, tracks=np.arange(len(rel)))
    out = route_mod.analyze(grid, maps, rel, 0.0, v, 5.0, 5.0, armed=True, limit=1)
    require([p["track"] for p in out["places_after_veto"]] == sources[1:2])
    left = route_mod.veto_scores(grid, maps, rel, 0.0, sources[:2], armed=True).max()
    require(out["largest_left"] == float(left) and 5.0 < left < out["places_after_veto"][0]["value"])


def test_the_untranslated_veto_needs_the_arming_argument():
    grid, maps, rel, sources = synthetic_pass()
    with pytest.raises(ValueError, match="only when armed"):
        route_mod.veto_scores(grid, maps, rel, 0.0, sources[:1], armed=False)


def test_replay_refuses_without_the_arming_flag(tmp_path, monkeypatch, capsys):
    def touched(*_, **__):
        raise AssertionError("pixels were reached")

    monkeypatch.setattr(region, "run_replay", touched)
    for extra in ([], ["--check"]):
        require(region.main(["replay", str(tmp_path / "data"), str(tmp_path / "out"), *extra]) == 2)
        require("without --arm-region (rules.md)" in capsys.readouterr().err)
    require(not (tmp_path / "out").exists())


def test_fetch_refuses_a_name_that_leaves_its_directory(tmp_path):
    opener = Opener()
    fetcher = region.Fetcher(tmp_path / "out", opener, floor=0)
    for name in ("../../escaped", "..", ".", "a/..", str(tmp_path / "absolute")):
        with pytest.raises(RuntimeError, match="leaves fetch"):
            fetcher.get(name, region.HOSTS[0] + "x")
    require(opener.calls == 0 and not list(tmp_path.iterdir()))


PLANNED = {"filefracday": "20180101000000", "field": "609", "ccdid": "1", "qid": "2", "filtercode": "zr", "part": 0}


@pytest.mark.parametrize("key", sorted(region.PLAN_FIELDS))
def test_a_hostile_archive_field_is_refused(key):
    entry = PLANNED | {"center": CENTER, "size": [60.0, 60.0]}
    require(region.cutout_name(entry) == "cut-20180101000000-1-2-p0" and "000609_zr_c01" in region.cutout_url(entry))
    for hostile in ("../../evil", "1?x=2", ""):
        for build in (region.cutout_name, region.cutout_url):
            with pytest.raises(RuntimeError, match="refused"):
                build(entry | {key: hostile})


def planning_task(root, filtercode):
    """One frame whose own quadrant and one neighbor both cover the strip."""
    task = region.Task(root / "data", root / "out")
    for d in (task.data / "work", task.old / "fetch" / "meta-0"):
        d.mkdir(parents=True)
    np.savez(task.data / "work" / "geom.npz", nom=np.array([CENTER]))
    np.save(task.data / "work" / "ellipse.npy", np.array([[500.0, 5.0, 0.0]]))
    key = {name: PLANNED[name] for name in ("filefracday", "field", "ccdid", "qid")}
    (task.old / "manifest.json").write_text(json.dumps([key | {"center": CENTER, "bytes": 1}]))
    corners = ((69.0, 29.0), (71.0, 29.0), (71.0, 31.0), (69.0, 31.0))
    row = key | {"filtercode": filtercode}
    for i, (ra, dec) in enumerate(corners, 1):
        row |= {f"ra{i}": str(ra), f"dec{i}": str(dec)}
    (task.old / "fetch" / "meta-0" / "data").write_text(",".join(row) + "\n" + ",".join(row.values()) + "\n")
    return task


def test_plan_refuses_a_hostile_table_field_before_writing(tmp_path):
    task = planning_task(tmp_path / "good", "zr")
    region.run_plan(task)
    require(json.loads((task.out / "work" / "plan.json").read_text()))
    task = planning_task(tmp_path / "bad", "../zr")
    with pytest.raises(RuntimeError, match="filtercode refused"):
        region.run_plan(task)
    require(not (task.out / "work" / "plan.json").exists())


def test_fetch_applies_the_response_limit(tmp_path):
    fetcher = region.Fetcher(tmp_path, Opener(), cap=10_000, floor=0)
    with pytest.raises(RuntimeError, match="over its limit"):
        fetcher.get("a", region.HOSTS[0] + "x", limit=50)
    require(not (tmp_path / "fetch" / "a" / "data").exists() and fetcher.used == 51)


def test_two_reads_in_flight_stay_under_the_byte_cap(tmp_path):
    asked, second = [], threading.Event()

    class Held(Answer):
        def read(self, limit):
            asked.append(limit)
            if len(asked) == 1:
                second.wait(10)
            else:
                second.set()
            return self.body[:limit]

    class Two(Opener):
        def open(self, request, timeout):
            return Held(bytes(100))

    fetcher = region.Fetcher(tmp_path, Two(), cap=250, floor=0)
    failed = []

    def get(name):
        try:
            fetcher.get(name, region.HOSTS[0] + "x", limit=200)
        except RuntimeError as error:
            failed.append(str(error))

    workers = [threading.Thread(target=get, args=(name,)) for name in ("a", "b")]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(20)
    require(second.is_set() and sum(asked) <= 250 and fetcher.used <= 250 and fetcher.reserved == 0)
    require(len(failed) == 1 and "over its limit" in failed[0])


def test_a_body_that_is_not_fits_is_not_kept_and_is_fetched_again(tmp_path):
    task = region.Task(tmp_path / "data", tmp_path / "out")
    (task.data / "work").mkdir(parents=True)
    np.savez(task.data / "work" / "geom.npz", nom=np.array([CENTER]))
    (task.data / "work" / "plan.json").write_text(json.dumps([PLANNED | {"center": CENTER, "size": [60.0, 60.0]}]))
    answers = {f"vec-{k}": "" for k in [*family.GM, "399"]}
    answers["gaia-wide-00"] = "ra,dec,phot_g_mean_mag\n70.0,30.0,15.0\n"
    for name, text in answers.items():
        (task.data / "fetch" / name).mkdir(parents=True)
        (task.data / "fetch" / name / "data").write_text(text)
    bodies = [b"<html>error</html>", b"<html>error</html>", b"SIMPLE  = T"]

    class Served(Opener):
        def open(self, request, timeout):
            self.calls += 1
            return Answer(bodies[self.calls - 1])

    opener = Served()
    final = task.out / "fetch" / region.cutout_name(PLANNED) / "data"
    for _ in range(2):
        with pytest.raises(RuntimeError, match="content check"):
            region.run_fetch(task, region.Fetcher(task.out, opener, floor=0), pause=lambda _: None)
        require(not final.exists())
    region.run_fetch(task, region.Fetcher(task.out, opener, floor=0), pause=lambda _: None)
    require(opener.calls == 3 and final.read_bytes() == bodies[2])


def test_the_places_grid_needs_no_plan(tmp_path):
    task = planning_task(tmp_path, "zr")
    man = [frame(0.0)]
    (task.old / "manifest.json").write_text(json.dumps(man))
    (task.old / "work").mkdir()
    np.save(task.old / "work" / "family-offsets.npy", np.zeros((2, 1, 2), np.float32))
    require(region.load_grid(task, images=False).NF == 1 and not task.path("work/plan.json").exists())


def test_replay_check_fails_on_a_changed_retained_value(tmp_path):
    read = {
        "threshold": 5.0,
        "night_null": {"max": 5.4, "q50": 4.5},
        "analysis": {"maximum": 16.6, "track": 3, "largest_left": 4.9, "places_after_veto": []},
        "peak_memory_GB": 7.0,
    }
    masked = {"threshold": 5.1, "positive_control": {"statistic": 16.6, "track": 3}}
    task = region.Task(tmp_path / "data", tmp_path / "out")

    def checked(change, masked_change=0.0):
        kept = json.loads(json.dumps(read))
        kept["analysis"]["maximum"] += change
        (tmp_path / "read-region.json").write_text(json.dumps(kept))
        clean = masked | {"threshold": masked["threshold"] + masked_change}
        (tmp_path / "clean.json").write_text(json.dumps(clean))
        return region.run_replay(task, True, retained=tmp_path, compute=lambda _: (masked, read))

    require(checked(0.0) == 0 and checked(5e-4) == 0 and checked(2e-3) == 1 and checked(0.0, 2e-3) == 1)


def test_the_family_comparison_holds_the_places_to_its_tolerance(tmp_path):
    places = np.array([[[0.0078125, -992.889], [3.5, 120.25]], [[-0.5, 64.0], [1e-3, 7.0]]], np.float32)
    old, new = tmp_path / "old.npy", tmp_path / "new.npy"
    np.save(old, places)
    np.save(new, places)
    require(region.compare_family(new, old) is None)
    require(region.FAMILY_TOLERANCE == 1e-3)
    # A place moved by half the tolerance agrees; by twice the tolerance it is named with its track.
    for index in ((0, 0, 0), (0, 0, 1), (1, 1, 1)):
        for step, agrees in ((5e-4, True), (-5e-4, True), (2e-3, False), (-2e-3, False)):
            moved = places.copy()
            moved[index] += np.float32(step)
            np.save(new, moved)
            found = region.compare_family(new, old)
            require((found is None) if agrees else found.startswith(f"track {index[0]}: largest difference"))
    moved = places.copy()
    moved[1, 0, 0] = np.nan
    np.save(new, moved)
    require(region.compare_family(new, old).startswith("track 1:"))
    np.save(new, places[:1])
    require(region.compare_family(new, old).startswith("shape"))
