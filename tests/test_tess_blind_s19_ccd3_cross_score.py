"""Synthetic-world tests of the CCD 3 cross-sector scorer: tracks, family, covering, null exclusion and statistics."""

from __future__ import annotations

import dataclasses
import json
import math
import pickle
import sys
import tempfile
import unittest
import unittest.mock
from importlib.util import find_spec
from pathlib import Path

import numpy as np
import pytest
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_cross_score as cs  # noqa: E402
import blind_s19_ccd3_prefilter_check as prefilter_check  # noqa: E402

T19, T59, T73 = 1790.0, 2780.0, 3180.0
SHAPES = {"59-1-4": (300, 500), "73-1-3": (300, 500)}
SPACE4 = cs.Space("test", ((36.25, 36.35),), 0.03, 0.0, False, True, {59: ("59-1-4",), 73: ("73-1-3",)}, {}, "euclid")
SPACE6 = cs.Space("test6", ((33.0, 37.0),), 0.5, 0.5, True, False, {59: ("59-1-4",), 73: ("73-1-3",)}, {}, "euclid")


def earth_table():
    """Hourly heliocentric ICRF positions of a TESS-like satellite: 1 au circle plus a 13.7 day wobble."""
    jd = np.arange(T19 - 40.0, T73 + 40.0, 1.0 / 24.0)
    a, w = 2.0 * np.pi * jd / 365.25, 2.0 * np.pi * jd / 13.7
    pos = np.stack([np.cos(a) + 3e-4 * np.cos(w), np.sin(a) + 3e-4 * np.sin(w), 1e-4 * np.sin(w)], axis=1)
    return jd, pos


def tan_wcs(ra, dec, crpix, rotation=0.3):
    scale = 21.0 / 3600.0
    c, s = np.cos(rotation), np.sin(rotation)
    w = WCS(naxis=2)
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    w.wcs.crval = [ra, dec]
    w.wcs.crpix = list(crpix)
    w.wcs.cd = np.array([[-c, s], [s, c]]) * scale
    return w


def wcs_text(w):
    return w.to_header_string(relax=True)


class World:
    """A sector 19 field, two later strips and the table, built so the reference orbit crosses the strips' centers."""

    def __init__(self, space=SPACE4):
        self.space = space
        self.table = earth_table()
        self.times19 = T19 + np.arange(40) * (25.0 / 39.0) - 12.5
        w19 = tan_wcs(68.56, 33.6, (1433.0, 1998.0))
        self.frame = cs.Frame(space, self.times19, w19, self.table)
        ref = self.frame.params_from_unit(0, np.zeros((1, space.dims)))
        ref[0, 5] = 0.0
        self.skies = {}
        self.wcs = {}
        self.wcs19 = w19
        self.times = {}
        for key, t_mid, sector in (("59-1-4", T59, 59), ("73-1-3", T73, 73)):
            times = t_mid + np.arange(48) * 0.5 - 12.0
            r0, v0 = self.frame.states(ref)
            body = cs.cd.kepler(r0, v0, times - self.frame.t0)[0]
            path = body[len(times) // 2] - cs.cd.tess_at(self.table, times)[len(times) // 2]
            ra, dec = np.degrees(np.arctan2(path[1], path[0])), np.degrees(np.arcsin(path[2] / np.linalg.norm(path)))
            ny, nx = SHAPES[key]
            w = tan_wcs(ra, dec, (nx / 2.0 + 1.0, ny / 2.0 + 1.0), rotation=0.2 if sector == 59 else 3.34)
            self.times[key] = times
            self.wcs[key] = w
            self.skies[key] = cs.Sky(key, sector, times, w, (ny, nx), self.table, origin=(45, 1000))
        self.sky19 = cs.Sky("19", 19, self.times19, w19, (2048, 2048), self.table)


def write_world(tmp: Path, world: World, noise_seed: int):
    """Strip directories, the sector 19 field and the Horizons table on disk, as the fetch tools leave them."""
    rng = np.random.default_rng(noise_seed)
    root, binned, out = tmp / "strips", tmp / "binned", tmp / "out"
    for d in (root, binned, out):
        d.mkdir()
    for key, sky in world.skies.items():
        d = root / key
        d.mkdir()
        np.save(d / "cube.npy", (100.0 + rng.standard_normal((len(sky.times), *sky.shape))).astype(np.float32))
        np.save(d / "time.npy", sky.times)
        (d / "wcs.txt").write_text(wcs_text(world.wcs[key]))
        (d / "origin.json").write_text(
            json.dumps({"sector": sky.sector, "camera": 1, "ccd": 3, "column0": 45, "row0": 1000})
        )
        (d / "provenance.json").write_text("{}")
    np.save(binned / "time.npy", world.times19)
    (binned / "wcs.txt").write_text(wcs_text(world.wcs19))
    arrays = {}
    for s in (19, 59, 73):
        arrays[f"jd{s}"], arrays[f"vec{s}"] = world.table
    np.savez(out / "horizons.npz", **arrays)
    (out / "horizons.json").write_text("{}")
    return root, binned, out


class TrackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World()

    def test_reference_member_lands_on_the_peak_pixel(self):
        w = self.world
        P = w.frame.params_from_unit(0, np.zeros((1, 4)))
        ref = np.array([[w.frame.span * 0 + 36.3, 0, 0, 0, 0, 0.0]])
        track = w.sky19.track_numpy(w.frame, ref)
        mid = len(w.times19) // 2
        self.assertLess(abs(track[0, :, 0].mean() - (cs.CANDIDATE_PIXEL[0] - 1.0)), 5.0)
        self.assertEqual(P.shape, (1, 6))
        self.assertTrue(np.all(np.isfinite(track)) and mid > 0)

    def test_unit_round_trip(self):
        for space in (SPACE4, SPACE6):
            frame = World(space).frame
            u = cs.halton(50, space.dims)
            back = frame.unit_from_params(0, frame.params_from_unit(0, u))
            self.assertLess(float(np.abs(back - u).max()), 1e-9)

    def test_torch_tracks_match_numpy(self):
        try:
            import torch
        except ImportError:
            self.skipTest("torch is not installed")
        w = self.world
        P = w.frame.params_from_unit(0, cs.halton(200, 4))
        for key in w.skies:
            sky = w.skies[key]
            a = sky.track_numpy(w.frame, P)
            b = sky.track(w.frame, P, device="cpu")
            self.assertLess(float(np.abs(a - b).max()), 1e-3)
            if torch.cuda.is_available():
                c = sky.track(w.frame, P, device="cuda")
                self.assertLess(float(np.abs(a - c).max()), 1e-3)

    def test_device_admission_equals_the_host_reduction(self):
        try:
            import torch
        except ImportError:
            self.skipTest("torch is not installed")
        w = self.world
        devices = ["cpu"] + (["cuda"] if torch.cuda.is_available() else [])
        u = cs.halton(300, 4) * np.linspace(0.02, 1.0, 300)[:, None]
        P = w.frame.params_from_unit(0, u)
        P[7] = np.nan
        for device in devices:
            with self.subTest(device=device):
                ref = w.sky19.track(w.frame, cs.reference_params(w.frame), device)[0]
                t = cs.to_numpy(w.sky19.torch_track(w.frame, P, device))
                want = (np.linalg.norm(t - ref[None], axis=2).max(axis=1) <= cs.ADMIT_PX) & np.isfinite(P).all(axis=1)
                got = cs.admit(w.frame, w.sky19, ref, P, device, chunk=64)
                np.testing.assert_array_equal(got, want)
                self.assertTrue(want.any() and not want.all())


class ScorerMaskTest(unittest.TestCase):
    """Scorer.base and Scorer.scores on a synthetic stack: uncovered bins read nothing, covered bins stay on their own
    row and bin, and the torch branch equals numpy."""

    @classmethod
    def setUpClass(cls):
        cls.sky = World().skies["59-1-4"]
        ny, nx = cls.sky.shape
        cls.nb = len(cls.sky.times)
        k = np.arange(cls.nb * ny * nx, dtype=np.float64)
        uw = np.stack([np.sin(0.37 * k) + np.cos(0.011 * k), 1.0 + 0.5 * np.sin(0.0173 * k)], axis=1)
        cls.uw = uw.astype(np.float32)

    def track(self, uncovered=()):
        bins = np.arange(self.nb)
        xy = np.stack([150.0 + 0.5 * bins, 150.0 + 0.25 * bins], axis=1)[None].copy()
        for b in uncovered:
            xy[0, b] = (-500.0, 120.0)
        return xy

    def edge_uw(self, value):
        """The stack with large u on the edge pixels that a clamped off-strip bin would read."""
        ny, nx = self.sky.shape
        uw = self.uw.copy().reshape(self.nb, ny, nx, 2)
        uw[:, :, 0, 0] = value
        uw[:, 0, :, 0] = value
        return uw.reshape(-1, 2)

    def test_uncovered_bin_carrying_large_u_changes_no_score(self):
        xy = self.track(uncovered=range(0, 8))
        self.assertFalse(bool(self.sky.on_strip(xy)[0, :8].any()))
        shifts = [(0, 0), (-9, 5), (20, -30)]
        low = cs.Scorer(self.sky, self.edge_uw(0.0))
        high = cs.Scorer(self.sky, self.edge_uw(1.0e6))
        a, b = low.scores(low.base(xy), shifts), high.scores(high.base(xy), shifts)
        self.assertTrue(np.isfinite(a).all())
        np.testing.assert_array_equal(a, b)

    def test_covered_bins_at_the_margin_stay_on_their_row_and_bin(self):
        ny, nx = self.sky.shape
        m, top = cs.STRIP_MARGIN, cs.NULL_MAX_PX
        sc = cs.Scorer(self.sky, self.uw)
        cube = self.uw.reshape(self.nb, ny, nx, 2)
        bins = np.arange(self.nb)
        for x0, y0 in ((m, m), (nx - 1 - m, ny - 1 - m), (m, ny - 1 - m), (nx - 1 - m, m)):
            xy = np.stack([np.full(self.nb, float(x0)), np.full(self.nb, float(y0))], 1)[None]
            self.assertTrue(bool(self.sky.tested(xy)[0]))
            shifts = [(dx, dy) for dx in (-top, 0, top) for dy in (-top, 0, top)]
            got = sc.scores(sc.base(xy), shifts)[0]
            for j, (dx, dy) in enumerate(shifts):
                g = cube[bins, y0 + dy, x0 + dx]
                want = g[:, 0].sum() / (np.sqrt(sc.kappa) * np.sqrt(g[:, 1].sum()))
                np.testing.assert_allclose(got[j], want, rtol=1e-5)

    def test_scores_at_the_coverage_boundary_are_finite(self):
        self.assertEqual(cs.MIN_COVERAGE, 0.5)
        need = int(np.ceil(0.5 * self.nb))
        sc = cs.Scorer(self.sky, self.uw)
        xy = self.track(uncovered=range(0, self.nb - need))
        self.assertEqual(int(self.sky.on_strip(xy).sum()), need)
        self.assertTrue(np.isfinite(sc.scores(sc.base(xy), [(0, 0), (5, 5)])).all())
        less = self.track(uncovered=range(0, self.nb - need + 1))
        self.assertTrue(np.isnan(sc.scores(sc.base(less), [(0, 0)])).all())

    def test_scores_without_coverage_are_nan(self):
        xy = self.track(uncovered=range(0, self.nb // 2 + 1))
        sc = cs.Scorer(self.sky, self.uw)
        self.assertEqual(int(self.sky.on_strip(xy).sum()), self.nb - self.nb // 2 - 1)
        self.assertTrue(np.isnan(sc.scores(sc.base(xy), [(0, 0), (5, 5)])).all())
        full = self.track()
        self.assertTrue(np.isfinite(sc.scores(sc.base(full), [(0, 0)])).all())

    def test_torch_scores_equal_numpy(self):
        try:
            import torch  # noqa: F401
        except ImportError:
            self.skipTest("torch is not installed")
        xy = np.concatenate([self.track(), self.track(uncovered=(0, 1, 2))])
        shifts = [(0, 0), (7, -3), (-12, 9)]
        a = cs.Scorer(self.sky, self.edge_uw(50.0))
        b = cs.Scorer(self.sky, self.edge_uw(50.0), device="cpu")
        np.testing.assert_allclose(b.scores(b.base(xy), shifts), a.scores(a.base(xy), shifts), atol=1e-6, rtol=1e-6)


class StatisticsTest(unittest.TestCase):
    def test_joint_admits_only_members_finite_in_both_sectors_and_scales(self):
        z59 = np.array([2.0, np.nan, 3.0, np.nan])
        z73 = np.array([4.0, 5.0, np.nan, np.nan])
        j = cs.joint(z59, z73)
        np.testing.assert_allclose(j[0], 6.0 / np.sqrt(2.0))
        self.assertTrue(np.isnan(j[1:]).all())

    def test_single_returns_the_one_sector_members(self):
        z59 = np.array([2.0, np.nan, 3.0, np.nan])
        z73 = np.array([4.0, 5.0, np.nan, np.nan])
        s59, s73 = cs.single(z59, z73)
        np.testing.assert_array_equal(s59, [np.nan, np.nan, 3.0, np.nan])
        np.testing.assert_array_equal(s73, [np.nan, 5.0, np.nan, np.nan])

    def test_p_value_counts_the_finite_realizations(self):
        maxima = np.array([1.0, np.nan, 3.0, np.nan, 0.5])
        self.assertAlmostEqual(cs.p_value(2.0, maxima), 2.0 / 4.0)
        self.assertAlmostEqual(cs.p_value(9.0, maxima), 1.0 / 4.0)

    def test_parse_seed_refuses_a_literal_and_a_non_qrng_string(self):
        for text in ("12345", "seed:1", "draw-2026-12-21T200802Z.json#3", ""):
            with self.assertRaises(SystemExit):
                cs.parse_seed(text)
        value, spelled, tag = cs.parse_seed(DRAW + "#3")
        self.assertEqual(spelled, DRAW + "#3")
        self.assertTrue(tag.endswith("-3"))


class InfeasibleTest(unittest.TestCase):
    def tangential_row(self, frame, factor):
        """A parameter row whose eastward speed is factor times the escape speed at its radius (north speed kept)."""
        P = frame.params_from_unit(0, np.zeros((1, frame.space.dims)))
        P[0, 5] = 0.0
        r = np.linalg.norm(frame.tess0 + P[0, 0] * frame.line_of_sight(P)[0])
        ve, vn = frame.tangential(P)
        target = np.sqrt(max((factor * np.sqrt(2.0 * cs.GM_SUN / r)) ** 2 - vn[0] ** 2, 0.0))
        step = (cs.PIXEL_ARCSEC / cs.ARCSEC_PER_RAD) * P[0, 0] / frame.span
        P[0, 1] += (target - ve[0]) / step
        return P

    def test_radial_limit_is_nan_above_the_speed_limit(self):
        bound, wide = World(SPACE4).frame, World(SPACE6).frame
        self.assertTrue(np.isfinite(wide.radial_limit(self.tangential_row(wide, 1.5))).all())
        self.assertTrue(np.isnan(wide.radial_limit(self.tangential_row(wide, 2.5))).all())
        self.assertTrue(np.isnan(bound.radial_limit(self.tangential_row(bound, 1.5))).all())
        self.assertTrue(np.isfinite(bound.radial_limit(self.tangential_row(bound, 0.5))).all())

    def test_a_slab_whose_members_are_all_infeasible_raises(self):
        w = World(SPACE4)
        later = [w.skies["59-1-4"], w.skies["73-1-3"]]
        none = lambda self, slab, u: np.full((len(u), 6), np.nan)  # noqa: E731
        with unittest.mock.patch.object(cs.Frame, "params_from_unit", none):
            with self.assertRaises(cs.InfeasibleSlab):
                cs.generators(w.frame, 0, later)

    def test_family_command_skips_an_infeasible_slab(self):
        w = World(SPACE4)
        cs.SPACES["test"] = SPACE4
        try:
            with tempfile.TemporaryDirectory() as tmp:
                root, binned, out = write_world(Path(tmp), w, 5)
                raiser = unittest.mock.Mock(side_effect=cs.InfeasibleSlab("all"))
                with unittest.mock.patch.object(cs, "generators", raiser):
                    summary = cs.family_cmd(
                        root, binned, "test", out, log=lambda *a: None, fetch=False, samples=100, orbits=5
                    )
            self.assertEqual(summary["members_total"], 0)
            self.assertTrue(summary["slabs"][0]["infeasible"])
        finally:
            cs.SPACES.pop("test", None)


class InfeasibleCenterTest(unittest.TestCase):
    """A slab whose center exceeds the speed limit while part of its cube is feasible and admitted."""

    @classmethod
    def setUpClass(cls):
        w = World(SPACE6)
        space = dataclasses.replace(SPACE6, slabs=((45.0, 55.0),))
        cls.frame, cls.sky19, cls.later = cs.Frame(space, w.times19, w.wcs19, w.table), w.sky19, list(w.skies.values())
        cls.ref = cls.sky19.track(cls.frame, cs.reference_params(cls.frame))[0]

    def test_the_model_is_finite_and_drops_no_admitted_point(self):
        row = prefilter_check.check_slab(self.frame, 0, self.sky19, self.ref, self.later, 20000)
        self.assertFalse(row["center_feasible"])
        self.assertGreater(row["admitted"], 200)
        self.assertEqual(row["dropped_by_prefilter"], 0)
        self.assertLess(row["largest_affine_error_px"], cs.PREFILTER_SLACK_PX)

    def test_enumeration_matches_the_unfiltered_admission(self):
        u = cs.halton(4000, 6)
        P = self.frame.params_from_unit(0, u)
        start = u[np.flatnonzero(cs.admit(self.frame, self.sky19, self.ref, P))[0]]
        gen, _, _ = cs.generators(self.frame, 0, self.later)
        corner = np.round(np.linalg.solve(gen, start)).astype(np.int64) - 1
        lat = cs.Lattice(gen, corner, np.full(6, 4))
        keys = np.arange(lat.total)
        unit = lat.unit(lat.decode(keys))
        inside = (np.abs(unit) <= 1.0 + 1e-12).all(axis=1)
        exact = inside & cs.admit(self.frame, self.sky19, self.ref, self.frame.params_from_unit(0, unit))
        found = cs.enumerate_slab(self.frame, 0, lat, self.sky19, self.ref, None, lambda *a: None)[1]
        self.assertGreater(int(exact.sum()), 0)
        self.assertLess(int(exact.sum()), lat.total)
        np.testing.assert_array_equal(found, keys[exact])

    def test_admitted_points_without_a_lattice_count_as_lost(self):
        args = (self.frame, 0, self.sky19, self.ref, self.later, 2000)
        self.assertEqual(prefilter_check.lost_points([prefilter_check.check_slab(*args)]), 0)
        for effect in (
            {"side_effect": cs.InfeasibleSlab("all")},
            {"return_value": (np.full((6, 6), np.nan), None, None)},
        ):
            with unittest.mock.patch.object(cs, "generators", **effect):
                row = prefilter_check.check_slab(*args)
            self.assertGreater(row["admitted"], 0)
            self.assertEqual(prefilter_check.lost_points([row]), row["admitted"])

    def test_the_cpu_path_maps_every_slab_and_a_device_runs_them_in_turn(self):
        slabs = range(len(cs.SPACES["wide"].slabs))
        self.assertIs(pickle.loads(pickle.dumps(prefilter_check.slab_row)), prefilter_check.slab_row)
        with (
            unittest.mock.patch.object(prefilter_check, "slab_row", side_effect=lambda task: task) as row,
            unittest.mock.patch.object(prefilter_check.parallel, "ordered_map", return_value=["mapped"]) as mapped,
        ):
            self.assertEqual(prefilter_check.slab_rows(Path("s"), Path("w"), "wide", 10), ["mapped"])
            tasks = [(Path("s"), Path("w"), "wide", 10, None, s) for s in slabs]
            mapped.assert_called_once_with(row, tasks, min_items=2)
            row.assert_not_called()
            tasks = [(Path("s"), Path("w"), "wide", 10, "cuda", s) for s in slabs]
            self.assertEqual(prefilter_check.slab_rows(Path("s"), Path("w"), "wide", 10, "cuda"), tasks)
            self.assertEqual(mapped.call_count, 1)

    def test_a_lattice_without_finite_generators_raises(self):
        gen = np.eye(6)
        gen[0, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "not finite"):
            cs.lattice_for(gen, cs.halton(4, 6))
        with self.assertRaisesRegex(ValueError, "not finite"):
            cs.Lattice(gen, np.zeros(6), np.ones(6))

    def test_a_non_finite_model_raises(self):
        sky = unittest.mock.Mock(times=self.sky19.times)
        sky.track.side_effect = lambda frame, P, device: np.full((len(P), len(self.sky19.times), 2), np.nan)
        with self.assertRaisesRegex(ValueError, "not finite"):
            cs.enumerate_slab(self.frame, 0, None, sky, self.ref, None, lambda *a: None)


class FamilyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.world = World(SPACE4)
        cs.SPACES["test"] = SPACE4
        cls.root, cls.binned, cls.out = write_world(Path(cls.tmp.name), cls.world, 11)
        cls.summary = cs.family_cmd(
            cls.root, cls.binned, "test", cls.out, log=lambda *a: None, fetch=False, samples=4000, orbits=60
        )

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
        cs.SPACES.pop("test", None)

    def test_family_summary(self):
        s = self.summary
        print(json.dumps({k: s[k] for k in ("members_total", "covering", "seconds")}, indent=1))
        print({k: v for k, v in s["slabs"][0].items() if k not in ("generators",)})
        self.assertGreater(s["members_total"], 0)


class SelectionTest(unittest.TestCase):
    def test_sixty_four_pixel_rule_marks_a_member_untested(self):
        sky = World().skies["59-1-4"]
        ny, nx = sky.shape
        bins = 10
        inside = np.tile(np.array([250.0, 150.0]), (bins, 1))
        edge = inside.copy()
        edge[5, 0] = 20.0
        gone = np.full((bins, 2), -500.0)
        flags = sky.tested(np.stack([inside, edge, gone]))
        self.assertEqual(flags.tolist(), [True, False, False])

    def test_null_offsets_follow_the_record_metric(self):
        self.assertEqual(len(cs.valid_offsets("euclid")), 12660)
        self.assertEqual(len(cs.valid_offsets("chebyshev")), 16416)

    def test_leave_one_out_is_exchangeable(self):
        rng = np.random.default_rng(np.random.SeedSequence(entropy=cs.qrng_seeds.resolve(DRAW + "#3")[0]))
        X = rng.standard_normal((4000, 12))
        z = cs.loo_normalize(X)
        ranks = z.argmax(axis=1)
        counts = np.bincount(ranks, minlength=12) / len(ranks)
        self.assertLess(float(np.abs(counts - 1.0 / 12).max()), 0.03)


DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json"


def noise_ranks(batch):
    """Recreate the synthetic geometry in spawned workers. Two groups bound simultaneous cubes."""
    ps = []
    with (
        unittest.mock.patch.object(cs, "MODES", 4),
        unittest.mock.patch.object(cs, "torch_device", lambda: None),
        unittest.mock.patch.dict(cs.SPACES, test=SPACE4),
    ):
        world = World(SPACE4)
        ref = DRAW + "#6"
        tag = cs.parse_seed(ref)[2]
        for noise in batch:
            with tempfile.TemporaryDirectory() as tmp:
                root, binned, out = write_world(Path(tmp), world, noise)
                cs.family_cmd(root, binned, "test", out, log=lambda *a: None, fetch=False, samples=1500, orbits=20)
                meta = cs.null_cmd(root, out, ref, count=19, log=lambda *a: None)
                observed, member = meta["data"]["J"]
                with np.load(cs.null_directory(out, tag) / "maxima.npz") as data:
                    maxima = data["J"]
                if (
                    min(member) < 0
                    or not np.isfinite(observed)
                    or maxima.shape != (19,)
                    or not np.isfinite(maxima).all()
                ):
                    raise ValueError("incomplete pure noise trial")
                p = (1 + int(np.count_nonzero(maxima >= observed))) / (1 + len(maxima))
                if cs.score_cmd(root, out, ref)["p"] != p:
                    raise ValueError("joint rank differs from the full score")
                ps.append(p)
    return ps


class ScoreTest(unittest.TestCase):
    """End to end on a synthetic world, on the numpy path: injection recovery, uniform p under pure noise, exclusion."""

    @classmethod
    def setUpClass(cls):
        cls.patches = [
            unittest.mock.patch.object(cs, "MODES", 4),
            unittest.mock.patch.object(cs, "torch_device", lambda: None),
        ]
        for p in cls.patches:
            p.start()
        cs.SPACES["test"] = SPACE4
        cls.world = World(SPACE4)

    @classmethod
    def tearDownClass(cls):
        for p in cls.patches:
            p.stop()
        cs.SPACES.pop("test", None)

    def build(self, tmp, noise, inject=None, flux=0.0):
        root, binned, out = write_world(Path(tmp), self.world, noise)
        cs.family_cmd(root, binned, "test", out, log=lambda *a: None, fetch=False, samples=1500, orbits=20)
        return root, binned, out

    @pytest.mark.audit
    def test_injection_is_the_largest_j_and_p_is_small(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, binned, out = self.build(tmp, 5)
            family = cs.Family(out)
            s = family.slabs[0]
            both = np.flatnonzero(np.asarray(s["codes"]) == 5)
            row = int(both[len(both) // 2]) if len(both) else len(s["params"]) // 2
            P = np.asarray(s["params"][row : row + 1])
            world = cs.World(root, None, SPACE4, out, fetch=False)
            import blind_s19_cross_search as xs

            for key, strip in world.strips.items():
                track = strip.sky.track(world.frame, P)[0]
                cube = xs.gaussian_inject(np.load(root / key / "cube.npy"), track[None], 6.0, cs.KERNEL_SIGMA_PX)
                np.save(root / key / "cube.npy", cube)
            meta = cs.null_cmd(root, out, DRAW + "#4", count=40, log=lambda *a: None)
            score = cs.score_cmd(root, out, DRAW + "#4")
            self.assertEqual(score["member"], meta["data"]["J"][1])
            found = np.asarray(s["params"][score["member"][1] : score["member"][1] + 1])
            for strip in world.strips.values():
                a = strip.sky.track(world.frame, P)[0]
                b = strip.sky.track(world.frame, found)[0]
                self.assertLess(float(np.linalg.norm(a - b, axis=1).max()), 2.5)
            self.assertAlmostEqual(score["p"], 1.0 / 41.0)
            self.assertEqual(meta["rejected_fraction"], meta["rejected_pairs"] / (40 + meta["rejected_pairs"]))

    def test_outcome_needs_999_finite_realizations_and_every_condition(self):
        pct, point = {59: 1.0, 73: 1.0}, {59: True, 73: True}
        self.assertEqual(cs.outcome_class(0.001, 2.0, 2.0, pct, point, 999), "discovery")
        self.assertEqual(cs.outcome_class(0.001, 2.0, 2.0, pct, point, 998), "follow-up target")
        self.assertEqual(cs.outcome_class(0.001, 2.0, 0.5, pct, point, 1000), "follow-up target")
        self.assertEqual(cs.outcome_class(0.001, 2.0, -2.0, {59: 1.0, 73: -3.0}, point, 1000), "follow-up target")
        self.assertEqual(cs.outcome_class(0.001, 2.0, 2.0, pct, {59: True, 73: False}, 1000), "follow-up target")
        self.assertEqual(cs.outcome_class(0.002, 2.0, 2.0, pct, point, 1000), "follow-up target")
        self.assertEqual(cs.outcome_class(0.0101, 9.0, 9.0, pct, point, 1000), "noise")

    def test_p_value_skips_unfinished_realizations(self):
        maxima = np.array([1.0, 2.0, np.nan, 3.0, np.nan])
        self.assertAlmostEqual(cs.p_value(2.5, maxima), 2.0 / 4.0)
        self.assertEqual(int(np.count_nonzero(np.isfinite(maxima))), 3)

    @pytest.mark.audit
    def test_pure_noise_p_values_are_uniform(self):
        from scipy.stats import kstest

        import parallel

        ref = cs.qrng_seeds.resolve(DRAW + "#5")[0]
        trials = list(map(int, np.random.SeedSequence(ref).generate_state(32)[:20]))
        groups = parallel.ordered_map(noise_ranks, [trials[:10], trials[10:]], min_items=2)
        ps = groups[0] + groups[1]
        self.assertEqual(len(ps), 20)

        # p takes the values k / 20; with 20 draws a Kolmogorov-Smirnov distance above 0.35 rejects
        # uniformity at about 1e-2.
        stat = kstest(np.array(ps) - 0.5 / 20.0, "uniform").statistic
        self.assertLess(stat, 0.35, ps)

    @pytest.mark.audit
    def test_member_shards_merge_to_the_single_pass(self):
        chunks = cs.Family.chunks
        with (
            tempfile.TemporaryDirectory() as tmp,
            unittest.mock.patch.object(cs.Family, "chunks", lambda self, size=97: chunks(self, size)),
        ):
            root, binned, out = self.build(tmp, 7)
            self.assertGreater(sum(1 for _ in cs.Family(out).chunks()), 2)
            one = cs.null_cmd(root, out, DRAW + "#7", count=12, log=lambda *a: None)
            ref = dict(np.load(cs.null_directory(out, "2026-12-21T200802Z-7") / "maxima.npz"))
            for i in range(3):
                cs.null_cmd(root, out, DRAW + "#7", count=12, log=lambda *a: None, shard=(i, 3))
            merged = cs.null_merge_cmd(out, DRAW + "#7", 3)
            z = np.load(cs.null_directory(out, "2026-12-21T200802Z-7") / "maxima.npz")
            for k in ref:
                np.testing.assert_array_equal(z[k], ref[k], err_msg=k)
            self.assertEqual(merged["data"], json.loads(json.dumps(one["data"])))

    def test_merge_keeps_the_largest_shard_maximum_with_its_location(self):
        with tempfile.TemporaryDirectory() as tmp:
            fam = Path(tmp)
            out = cs.null_directory(fam, "2026-12-21T200802Z-8")
            out.mkdir()
            offsets = np.arange(12).reshape(3, 4)
            values = {0: [1.0, np.nan, 5.0], 1: [2.0, 3.0, np.nan]}
            for i, v in values.items():
                sfx = cs.shard_suffix((i, 2))
                np.save(out / f"offsets{sfx}.npy", offsets)
                arrays = {k: np.array(v) + (0.0 if k == "J" else 10.0) for k in cs.STATS}
                where = {f"where_{k}": np.full((3, 2), i) for k in cs.STATS}
                np.savez(out / f"maxima{sfx}.npz", at_max=np.full((3, 2), float(i)), **arrays, **where)
                data = {k: [float(i), [0, i]] for k in cs.STATS}
                meta = {"seed": DRAW + "#8", "shard": [i, 2], "seconds": 1.0, "device": "numpy", "data": data}
                (out / f"meta{sfx}.json").write_text(json.dumps(meta))
            merged = cs.null_merge_cmd(fam, DRAW + "#8", 2)
            z = np.load(out / "maxima.npz")
            np.testing.assert_array_equal(z["J"], [2.0, 3.0, 5.0])
            np.testing.assert_array_equal(z["where_J"][:, 0], [1, 1, 0])
            np.testing.assert_array_equal(z["at_max"][:, 0], [1.0, 1.0, 0.0])
            self.assertEqual(merged["data"]["J"], [1.0, [0, 1]])
            np.save(out / f"offsets{cs.shard_suffix((1, 2))}.npy", offsets + 1)
            with self.assertRaises(SystemExit):
                cs.null_merge_cmd(fam, DRAW + "#8", 2)

    def test_exclusion_rejects_a_constructed_carrying_pair(self):
        """Tracks affine in the lattice coordinates, three of them shifting a track rigidly: moving a member by that
        lattice displacement is a carrying pair, and an offset no displacement reproduces is not."""
        with tempfile.TemporaryDirectory() as tmp:
            root, binned, out = self.build(tmp, 7)
            family = cs.Family(out)
            world = cs.World(root, None, SPACE4, out, fetch=False)
            lat = family.slabs[0]["lat"]
            shift = {
                59: np.array([[0.0, 0.0], [3.0, -2.0], [-1.0, 4.0], [0.0, 0.0]]),
                73: np.array([[0.0, 0.0], [-2.0, 3.0], [5.0, -1.0], [0.0, 0.0]]),
            }
            wiggle = np.array([[1.0, 0.5], [0.0, 0.0], [0.0, 0.0], [-0.3, 1.0]])

            def affine(sky, fr, P, device=None):
                n = fr.unit_from_params(0, np.asarray(P)) @ lat.inverse.T
                t = (np.arange(len(sky.times)) - 24.0)[None, :, None]
                varying = 0.1 * t * (n[:, 0, None, None] * wiggle[0] + n[:, 3, None, None] * wiggle[3])
                return np.array([250.0, 150.0]) + varying + (n @ shift[sky.sector])[:, None, :]

            with unittest.mock.patch.object(cs.Sky, "track", affine):
                excl = cs.Exclusion(world, family, None, bases_per_slab=8)
                delta = np.array([0, 2, -1, 0])
                keys_all = family.slabs[0]["keys"]
                chosen = None
                for e in excl.entries:
                    keys = lat.encode((e["n"] + delta)[None, :])
                    pos = np.searchsorted(keys_all, keys)
                    if pos[0] < len(keys_all) and keys_all[pos[0]] == keys[0]:
                        chosen = e
                        break
                self.assertIsNotNone(chosen, "a base with a member partner")
                excl.entries = [chosen]
                o = [(delta[:, None] * shift[s]).sum(0).astype(int) for s in (59, 73)]
                self.assertTrue(excl.carries(o[0], o[1]))
                self.assertFalse(excl.carries(np.array([4000, -3300]), np.array([-4500, 2200])))


class GuardTest(unittest.TestCase):
    """Edge cases of the injection, covering and score commands, on the numpy path of the synthetic world."""

    TAG = "2026-12-21T200802Z-4"

    @classmethod
    def setUpClass(cls):
        cls.patches = [
            unittest.mock.patch.object(cs, "MODES", 4),
            unittest.mock.patch.object(cs, "torch_device", lambda: None),
        ]
        for p in cls.patches:
            p.start()
        cs.SPACES["test"] = SPACE4
        cls.world = World(SPACE4)
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out, _ = cls.build(Path(cls.tmp.name), 5)
        null = cs.null_directory(cls.out, cls.TAG)
        null.mkdir()
        np.save(null / "offsets.npy", np.array([[20, 15, -18, 22], [-25, 30, 12, -9], [9, -40, 33, 17]]))
        np.savez(
            null / "maxima.npz",
            J=np.linspace(0.5, 3.0, 6),
            S59only=np.linspace(0.4, 2.5, 6),
            S73only=np.full(6, np.nan),
            at_max=np.zeros((6, 2)),
        )

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
        for p in cls.patches:
            p.stop()
        cs.SPACES.pop("test", None)

    @classmethod
    def build(cls, tmp, noise):
        root, binned, out = write_world(Path(tmp), cls.world, noise)
        summary = cs.family_cmd(root, binned, "test", out, log=lambda *a: None, fetch=False, samples=1500, orbits=20)
        return root, out, summary

    def inject(self, count=3):
        cs.inject_cmd(self.root, self.out, DRAW + "#4", 6.0, count, log=lambda *a: None)
        path = self.out / f"injections-pixel-6-{self.TAG}.tsv"
        return path, [r.split("\t") for r in path.read_text().splitlines()[1:]]

    def test_injection_trials_dispatch_through_the_parallel_map_in_order(self):
        import pickle

        import parallel

        calls = []

        def spy(function, items, min_items=64):
            calls.append(len(items))
            function = pickle.loads(pickle.dumps(function))
            return [function(item) for item in items]

        stub = lambda self, task: f"{task[0]}\t{task[1][0, 0]:.3f}\n"  # noqa: E731
        with (
            unittest.mock.patch.object(parallel, "ordered_map", spy),
            unittest.mock.patch.object(cs.InjectTrial, "__call__", stub),
        ):
            _, rows = self.inject()
        self.assertEqual(calls, [len(rows)])
        self.assertGreater(len(rows), 1)
        distances = [float(r[1]) for r in rows]
        self.assertEqual(distances, sorted(distances))

    @pytest.mark.audit
    def test_injection_rows_match_across_the_process_pool_and_a_serial_loop(self):
        import parallel

        real = parallel.ordered_map
        pooled = lambda function, items, min_items=64: real(function, items, min_items=1)  # noqa: E731
        serial = lambda function, items, min_items=64: [function(item) for item in items]  # noqa: E731
        with unittest.mock.patch.dict("os.environ", {"GOROROBA_WORKERS": "2"}):
            with unittest.mock.patch.object(parallel, "ordered_map", pooled):
                path, _ = self.inject(2)
                first = path.read_bytes()
            with unittest.mock.patch.object(parallel, "ordered_map", serial):
                path, _ = self.inject(2)
        self.assertEqual(first, path.read_bytes())

    def test_a_slab_without_members_keeps_its_test_orbits_in_the_covering(self):
        no_tested = lambda world, P, device=None: (np.zeros(len(P), bool), np.zeros(len(P), bool))  # noqa: E731
        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.object(cs, "scorable_flags", no_tested):
            _, _, summary = self.build(Path(tmp), 5)
        self.assertEqual(summary["members_total"], 0)
        self.assertGreater(summary["test_orbits"]["count"], 0)
        for key, q in summary["covering"].items():
            self.assertGreater(q["orbits"], 0, key)
            self.assertEqual(q["without_member"], q["orbits"], key)
            self.assertFalse(q["meets"], key)

    def test_injection_without_candidates_emits_a_non_recovery_row(self):
        def none(world, params, orbits, keys, device):
            return [np.empty(0, np.int64) for _ in orbits]

        with unittest.mock.patch.object(cs, "injection_candidates", none):
            _, rows = self.inject(2)
        self.assertGreater(len(rows), 0)
        for r in rows:
            self.assertEqual(r[2:], ["nan", "1", "nan", "nan", "0", "nan", "nan"])

    def test_injection_with_no_member_near_the_orbit_emits_a_non_recovery_row(self):
        with unittest.mock.patch.object(cs, "NEAR_PX", -1.0):
            _, rows = self.inject(2)
        self.assertGreater(len(rows), 0)
        for r in rows:
            self.assertEqual(r[2:5], ["nan", "1", "nan"])
            self.assertEqual(r[6], "0")

    def test_injection_in_a_slab_without_members_emits_a_non_recovery_row(self):
        no_tested = lambda world, P, device=None: (np.zeros(len(P), bool), np.zeros(len(P), bool))  # noqa: E731
        with tempfile.TemporaryDirectory() as tmp:
            with unittest.mock.patch.object(cs, "scorable_flags", no_tested):
                root, out, summary = self.build(Path(tmp), 5)
            self.assertEqual(summary["members_total"], 0)
            null = cs.null_directory(out, self.TAG)
            null.mkdir()
            source = cs.null_directory(self.out, self.TAG)
            for name in ("offsets.npy", "maxima.npz"):
                (null / name).write_bytes((source / name).read_bytes())
            cs.inject_cmd(root, out, DRAW + "#4", 6.0, 3, log=lambda *a: None)
            rows = [r.split("\t") for r in (out / f"injections-pixel-6-{self.TAG}.tsv").read_text().splitlines()[1:]]
        stub = lambda self, task: f"{task[0]}\t{task[1][0, 0]:.3f}\tscored\n"  # noqa: E731
        with unittest.mock.patch.object(cs.InjectTrial, "__call__", stub):
            _, populated = self.inject(3)
        # The same world draws the same test orbits, so every pick of the populated family has its row here.
        self.assertEqual([r[:2] for r in rows], [r[:2] for r in populated])
        self.assertGreater(len(rows), 0)
        for r in rows:
            self.assertEqual(r[2:], ["nan", "1", "nan", "nan", "0", "nan", "nan"])

    def test_injection_rows_keep_pick_order_across_memberless_and_populated_slabs(self):
        import pickle

        import parallel

        cut = 36.30
        real = cs.Frame.slab_of

        def split(frame, d):
            # Orbits beyond the cut read as a slab the family lacks, so one run mixes both paths.
            return np.where(np.asarray(d) > cut, 1, real(frame, d))

        def spy(function, items, min_items=64):
            function = pickle.loads(pickle.dumps(function))
            return [function(item) for item in items]

        stub = lambda self, task: f"{task[0]}\t{task[1][0, 0]:.3f}\tscored\n"  # noqa: E731
        with unittest.mock.patch.object(cs.InjectTrial, "__call__", stub):
            _, everywhere = self.inject(8)
        with (
            unittest.mock.patch.object(cs.Frame, "slab_of", split),
            unittest.mock.patch.object(parallel, "ordered_map", spy),
            unittest.mock.patch.object(cs.InjectTrial, "__call__", stub),
        ):
            _, rows = self.inject(8)
        self.assertEqual([r[:2] for r in rows], [r[:2] for r in everywhere])
        distances = [float(r[1]) for r in rows]
        self.assertEqual(distances, sorted(distances))
        kinds = {float(r[1]) > cut for r in rows}
        self.assertEqual(kinds, {False, True})
        for r in rows:
            if float(r[1]) > cut:
                self.assertEqual(r[2:], ["nan", "1", "nan", "nan", "0", "nan", "nan"])
            else:
                self.assertEqual(r[2:], ["scored"])

    def test_covering_by_slab_accounts_for_every_test_orbit(self):
        summary = json.loads((self.out / "family.json").read_text())
        by_slab = summary["covering_by_slab"]
        self.assertEqual(sum(s["test_orbits"] for s in by_slab), summary["test_orbits"]["count"])
        self.assertEqual(sum(s["members"] for s in by_slab), summary["members_total"])
        for key, q in summary["covering"].items():
            self.assertEqual(sum(s["on_strip"][key] for s in by_slab), q.get("orbits", 0), key)

    def test_test_orbits_of_an_infeasible_slab_count_as_uncovered_and_are_named(self):
        def infeasible(frame, slab, later, device):
            raise cs.InfeasibleSlab(f"slab {slab}: no probe has a feasible radial velocity")

        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.object(cs, "generators", infeasible):
            _, _, summary = self.build(Path(tmp), 5)
        (census,) = summary["covering_by_slab"]
        self.assertTrue(census["infeasible"])
        self.assertGreater(census["test_orbits"], 0)
        for key, q in summary["covering"].items():
            self.assertEqual(census["on_strip"][key], q["orbits"], key)
            self.assertEqual(q["without_member"], q["orbits"], key)

    def test_a_finite_quantile_stays_finite_beside_an_infinite_distance(self):
        q = cs.quantiles([*range(10), math.inf])
        self.assertEqual((q["median_px"], q["p90_px"], q["without_member"]), (5.0, 9.0, 1))
        self.assertEqual(cs.quantiles([*range(9), math.inf, math.inf])["p90_px"], math.inf)
        for d in ([1e300, math.inf], [0.0, 1e305, math.inf]):
            self.assertEqual(cs.quantiles(d)["p90_px"], math.inf, d)
        self.assertEqual(cs.quantiles([0.0, 1e305, math.inf])["median_px"], 1e305)
        for bad in ([-math.inf, 0.0, 1.0], [-1.0, 2.0]):
            with self.assertRaises(ValueError):
                cs.quantiles(bad)
        q = cs.quantiles([0.0, 1.0, math.nan])
        self.assertEqual((q["p90_px"], q["without_member"], q["meets"]), (math.inf, 1, False))
        finite = np.linspace(0.0, 3.0, 17)
        q = cs.quantiles(finite)
        self.assertEqual((q["median_px"], q["p90_px"]), (float(np.median(finite)), float(np.quantile(finite, 0.9))))

    def test_score_without_a_joint_maximum_reports_the_secondary_statistics_only(self):
        null = cs.null_directory(self.out, self.TAG)
        data = {"J": [-float("inf"), [-1, -1]], "S59only": [1.5, [0, 3]], "S73only": [-float("inf"), [-1, -1]]}
        meta = {"seed": DRAW + "#4", "shard": [0, 1], "seconds": 1.0, "device": "numpy", "data": data}
        (null / "meta.json").write_text(json.dumps(meta))
        result = cs.score_cmd(self.root, self.out, DRAW + "#4")
        for key in ("J", "p", "member", "params", "S59", "S73", "stamp_width", "point_like", "outcome"):
            self.assertIsNone(result[key], key)
        self.assertEqual(result["realizations"], 6)
        self.assertEqual(result["secondary"]["S59only"]["member"], [0, 3])
        self.assertAlmostEqual(result["secondary"]["S59only"]["p"], 4.0 / 7.0)
        self.assertIsNone(result["secondary"]["S73only"]["p"])


if __name__ == "__main__":
    unittest.main()


def test_injection_scan_matches_full_oracle_with_remote_best_and_partial_support():
    class Sky:
        times = np.arange(9)
        tess = np.zeros((9, 3))

        def track(self, frame, params, device):
            return params[:, self.times, :]

        def torch_track(self, frame, params, device):
            import torch

            return torch.as_tensor(params[:, self.times, :], device=device)

        def on_strip(self, xy):
            return xy[..., 0] >= 0

    sky = Sky()
    world = unittest.mock.Mock(skies={"a": sky, "b": sky})
    bodies = np.zeros((2, 9, 2))
    bodies[0, [0, 3, 6, 8], 0] = -10
    bodies[1, :, 0] = 1
    tracks = np.zeros((45, 9, 2))
    tracks[:, :, 0] = 4
    tracks[1, :, 0] = 2
    tracks[42, :, 0] = 0
    tracks[43, :, 0] = 0
    tracks[43, 4, 0] = 2.01
    rows = cs.injection_candidates(world, tracks, bodies, {59: "a", 73: "b"}, None, chunk=7)
    if find_spec("torch"):
        on_device = cs.injection_candidates(world, tracks, bodies, {59: "a", 73: "b"}, "cpu", chunk=7)
        for one, other in zip(rows, on_device, strict=True):
            np.testing.assert_array_equal(one, other)
    for body, pos in zip(bodies, rows, strict=True):
        cover = body[:, 0] >= 0
        expected = np.flatnonzero((np.abs(tracks[:, cover, 0] - body[cover, 0]) <= 2).all(1))
        np.testing.assert_array_equal(pos[cs.near_mask(sky, body, tracks[pos], 2)], expected)
    lat = cs.Lattice(np.eye(1), [0], [45])
    local, found = cs.neighbor_candidates(lat, np.zeros((1, 1)), np.arange(45), radius=2)
    np.testing.assert_equal(42 in local[found], False)
    exact = rows[0][cs.near_mask(sky, bodies[0], tracks[rows[0]], 2)]
    np.testing.assert_array_equal(exact, [1, 42])
    np.testing.assert_equal(exact[np.argmax(-tracks[exact, 4, 0])], 42)


def test_shape_interval_does_not_mix_membership_rules(tmp_path):
    header = "orbit\tp\tsigma59\tsigma73\n"
    for flux in (0.68, 0.91):
        (tmp_path / f"injections-{flux:g}-test.tsv").write_text(header + f"{int(flux * 100)}\t0.001\t1\t2\n")
    np.testing.assert_equal(cs.shape_interval(tmp_path, "narrow", "test")[59], (1, 1))
    (tmp_path / "injections-pixel-0.68-test.tsv").write_text(header + "2717\t0.001\t3\t4\n")
    np.testing.assert_equal(cs.shape_interval(tmp_path, "narrow", "test"), {59: None, 73: None})
    (tmp_path / "injections-pixel-0.91-test.tsv").write_text(header + "2717\t0.001\t3\t4\n")
    np.testing.assert_equal(cs.shape_interval(tmp_path, "narrow", "test"), {59: None, 73: None})
    (tmp_path / "injections-pixel-0.91-test.tsv").write_text(header + "2956\t0.001\tnan\t4\n")
    np.testing.assert_equal(cs.shape_interval(tmp_path, "narrow", "test"), {59: None, 73: (4, 4)})


def test_injection_screen_rejects_invalid_epochs():
    for t in (np.array([]), np.array([0, 2, 1]), np.array([1.0, np.nan]), np.array([0, 0])):
        sky = unittest.mock.Mock(times=t)
        world = unittest.mock.Mock(skies={"k": sky})
        with np.testing.assert_raises_regex(ValueError, "epoch"):
            cs.injection_candidates(world, np.zeros((1, 6)), np.zeros((1, 6)), {59: "k"}, None)


def test_joint_members_across_slab_boundary():
    slabs = [
        {"params": np.array([[36.299], [36.298]]), "codes": np.array([5, 6], np.uint8)},
        {"params": np.array([[36.301], [36.302]]), "codes": np.array([5, 9], np.uint8)},
    ]
    world = unittest.mock.Mock()
    world.space.strips = {59: ("a", "b"), 73: ("c", "d")}
    group = np.array([[36.3001]])
    with unittest.mock.patch.object(cs, "injection_candidates", return_value=[np.arange(2)]):
        result = cs.injection_neighborhoods(world, slabs, group, {59: "a", 73: "c"}, None)
    np.testing.assert_array_equal(result[0][0][:, 0], [36.299, 36.301])
    np.testing.assert_array_equal(result[0][1], [5, 5])


def test_absolute_deviations_use_partition_without_mutating_samples():
    from tess import blind_search

    panel = np.abs(np.arange(-36, 36, dtype=float)).reshape(6, 3, 4)
    panel[:4, 0] = 0.0
    panel[-1] = np.nan
    before = panel.tobytes()
    expected = np.nanmedian(panel, axis=0)
    with unittest.mock.patch.object(np, "nanmedian", side_effect=AssertionError("finite deviations")):
        actual = blind_search._time_median(panel)
    if actual.tobytes() != expected.tobytes() or before != panel.tobytes():
        raise AssertionError("median or input drift")


def test_negative_zero_keeps_reference_partition():
    from tess import blind_search

    panel = np.array([-1.0, -0.0, 0.0, 0.0, 1.0, np.nan])[:, None, None]
    expected = np.nanmedian(panel, axis=0)
    with unittest.mock.patch.object(np, "nanmedian", wraps=np.nanmedian) as reference:
        actual = blind_search._time_median(panel)
    reference.assert_called_once_with(panel, axis=0)
    if actual.tobytes() != expected.tobytes():
        raise AssertionError("signed zero drift")
