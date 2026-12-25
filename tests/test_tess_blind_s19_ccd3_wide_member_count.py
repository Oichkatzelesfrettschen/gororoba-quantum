"""Wide member count: an all-coarse plane counts its one lattice point once, and the plane limit holds before the
product is built."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_wide_member_count as mc  # noqa: E402


def all_coarse(admitted: bool) -> tuple[float, float, int, int]:
    def admit(frame, sky, ref, params, device):
        return np.full(len(params), admitted)

    world = SimpleNamespace(frame=SimpleNamespace(params_from_unit=lambda slab, u: u), sky19=None)
    coarse, fine = np.array([0, 1]), np.array([], dtype=int)
    with unittest.mock.patch.object(mc.cs, "admit", admit):
        x = np.zeros((10, 0))
        return mc.plane_count(world, 1, np.eye(2), None, coarse, fine, (0, 0), np.array([0.5, 0.5]), x, "cpu")


class AllCoarsePlane(unittest.TestCase):
    def test_admitted_point_counts_once(self):
        self.assertEqual(all_coarse(True), (1.0, 0.0, 10, 10))

    def test_rejected_point_counts_zero(self):
        self.assertEqual(all_coarse(False), (0.0, 0.0, 10, 0))


def cuda_ready() -> bool:
    try:
        import torch
    except ImportError:
        return False
    return torch.cuda.is_available() and shutil.which("nvcc") is not None


@unittest.skipUnless(cuda_ready(), "needs torch with CUDA and nvcc")
class GeometryAdmission(unittest.TestCase):
    def test_geometry_kernel_admits_as_cs_admit(self):
        spec = importlib.util.spec_from_file_location(
            "scorer_tests", ROOT / "tests/test_tess_blind_s19_ccd3_cross_score.py"
        )
        if spec is None or spec.loader is None:
            self.fail("the scorer tests cannot be loaded")
        scorer_tests = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(scorer_tests)
        w = scorer_tests.World()
        cs = mc.cs
        u = cs.halton(300, 4) * np.linspace(0.02, 1.0, 300)[:, None]
        P = w.frame.params_from_unit(0, u)
        P[7] = np.nan
        ref = w.sky19.track(w.frame, cs.reference_params(w.frame), "cuda")[0]
        with tempfile.TemporaryDirectory() as lib:
            source = ROOT / "docs/evidence/tess-tglc-star-model/wide-fused-unit/geometry.cu"
            build = ["nvcc", "-O3", "-arch=native", "-shared", "-Xcompiler", "-fPIC", "-allow-unsupported-compiler"]
            subprocess.run([*build, "-o", f"{lib}/libgeometry.so", str(source)], check=True)
            got = mc.geometry_admit(Path(lib), "cuda")(w.frame, w.sky19, ref, P, "cuda", chunk=64)
            guarded = mc.geometry_admit(Path(lib), "cuda", 0.01)(w.frame, w.sky19, ref, P, "cuda", chunk=64)
        want = cs.admit(w.frame, w.sky19, ref, P, "cuda")
        np.testing.assert_array_equal(got, want)
        self.assertTrue(want.any() and not want.all())
        np.testing.assert_array_equal(guarded, want)

    def test_guard_flags_every_member_near_the_threshold(self):
        import blind_s19_ccd3_wide_fused_unit as fu
        import torch

        spec = importlib.util.spec_from_file_location(
            "scorer_tests", ROOT / "tests/test_tess_blind_s19_ccd3_cross_score.py"
        )
        if spec is None or spec.loader is None:
            self.fail("the scorer tests cannot be loaded")
        scorer_tests = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(scorer_tests)
        w = scorer_tests.World()
        cs = mc.cs
        P = w.frame.params_from_unit(0, cs.halton(300, 4) * np.linspace(0.02, 1.0, 300)[:, None])
        ref = w.sky19.track(w.frame, cs.reference_params(w.frame), "cuda")[0]
        w.sky19.torch_track(w.frame, P[:1], "cuda")
        Pt = torch.as_tensor(P, device="cuda")
        ref_t = torch.as_tensor(np.asarray(ref, np.float64), device="cuda")
        guard = 0.01
        with tempfile.TemporaryDirectory() as lib:
            source = ROOT / "docs/evidence/tess-tglc-star-model/wide-fused-unit/geometry.cu"
            build = ["nvcc", "-O3", "-arch=native", "-shared", "-Xcompiler", "-fPIC", "-allow-unsupported-compiler"]
            subprocess.run([*build, "-o", f"{lib}/libgeometry.so", str(source)], check=True)
            gt = fu.GeometryTracker(fu.load_geometry(Path(lib)), w.sky19.tracker)
            w64 = gt.run(w.frame, Pt, ref_t).cpu().numpy()
            # A threshold placed on one member's own float64 distance puts that member inside every guard band.
            threshold = float(np.sort(w64[np.isfinite(w64) & (w64 < 1e30)])[len(w64) // 2])
            with unittest.mock.patch.object(cs, "ADMIT_PX", threshold):
                w32, flagged = gt.run32(w.frame, Pt, ref_t, guard)
                wg, _ = gt.run_guarded(w.frame, Pt, ref_t, guard)
            xy64 = gt.run(w.frame, Pt)
            xyg, _ = gt.run_guarded(w.frame, Pt, None, guard)
        flagged, w32 = flagged.cpu().numpy(), w32.cpu().numpy()
        self.assertTrue(flagged.any() and not flagged.all())
        # The guard tests the float32 distance, so it covers every member within guard less the float32 error of the
        # float64 threshold crossing; with that error under half the guard, the inner half band is always flagged.
        finite = np.isfinite(w64) & (w64 < 1e30) & ~flagged
        self.assertLess(float(np.abs(w32[finite] - w64[finite]).max()), guard / 2)
        self.assertTrue(flagged[np.abs(w64 - threshold) < guard / 2].all())
        np.testing.assert_array_equal(wg.cpu().numpy() <= threshold, w64 <= threshold)
        np.testing.assert_array_equal(torch.round(xyg).cpu().numpy(), torch.round(xy64).cpu().numpy())

    def test_an_overflowing_distance_reruns_in_float64(self):
        # A reference coordinate of 1e20 px overflows dx * dx in float32 for every member.
        import blind_s19_ccd3_wide_fused_unit as fu
        import torch

        spec = importlib.util.spec_from_file_location(
            "scorer_tests", ROOT / "tests/test_tess_blind_s19_ccd3_cross_score.py"
        )
        if spec is None or spec.loader is None:
            self.fail("the scorer tests cannot be loaded")
        scorer_tests = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(scorer_tests)
        w = scorer_tests.World()
        cs = mc.cs
        P = w.frame.params_from_unit(0, cs.halton(64, 4) * np.linspace(0.02, 1.0, 64)[:, None])
        ref = np.array(w.sky19.track(w.frame, cs.reference_params(w.frame), "cuda")[0], np.float64)
        ref[0, 0] = 1e20
        w.sky19.torch_track(w.frame, P[:1], "cuda")
        Pt = torch.as_tensor(P, device="cuda")
        ref_t = torch.as_tensor(ref, device="cuda")
        with tempfile.TemporaryDirectory() as lib:
            source = ROOT / "docs/evidence/tess-tglc-star-model/wide-fused-unit/geometry.cu"
            build = ["nvcc", "-O3", "-arch=native", "-shared", "-Xcompiler", "-fPIC", "-allow-unsupported-compiler"]
            subprocess.run([*build, "-o", f"{lib}/libgeometry.so", str(source)], check=True)
            gt = fu.GeometryTracker(fu.load_geometry(Path(lib)), w.sky19.tracker)
            w64 = gt.run(w.frame, Pt, ref_t).cpu().numpy()
            wg, flagged = gt.run_guarded(w.frame, Pt, ref_t, 0.01)
        self.assertTrue(flagged.cpu().numpy().all())
        np.testing.assert_array_equal(wg.cpu().numpy(), w64)


def torch_ready() -> bool:
    return importlib.util.find_spec("torch") is not None


@unittest.skipUnless(torch_ready(), "needs torch")
class RowIntervals(unittest.TestCase):
    def test_rows_find_every_single_cell_prefilter_pass(self):
        import blind_s19_ccd3_wide_fused_unit as fu

        # ANU QRNG draw docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json, index 520.
        rng = np.random.default_rng(34378)
        dims, nb, radius = 4, 5, 1.5
        gen = 0.12 * np.eye(dims) + 0.02 * rng.standard_normal((dims, dims))
        response = rng.standard_normal((dims, 2 * nb))
        offset = 0.4 * rng.standard_normal(2 * nb)
        lat = mc.cs.Lattice(gen, np.array([-9, -8, -10, -7]), np.array([19, 17, 21, 15]))
        cells, _, counts = fu.row_intervals(lat, (None, offset, response), radius, row_axis=1, tile=3)
        n = lat.decode(np.arange(lat.total))
        resp = (gen.T @ response).reshape(dims, -1)
        d = (n.astype(float) @ resp).reshape(-1, nb, 2) + offset.reshape(1, nb, 2)
        want = (np.abs(n @ gen.T) <= 1.0 + 1e-12).all(1) & (np.linalg.norm(d, axis=2) <= radius).all(1)
        self.assertTrue(0 < want.sum() < lat.total and counts["tiles_kept"] < counts["tiles"])
        np.testing.assert_array_equal(np.sort(lat.encode(cells.numpy())), np.flatnonzero(want))


class RowIntervalsNearTangent(unittest.TestCase):
    @unittest.skipUnless(torch_ready(), "needs torch")
    def test_a_tangent_row_keeps_its_boundary_cell(self):
        # On the row n1 = 0 the bin moves by g = 1.25 * 2**-26 px a cell, and the cell n0 = -1 lands exactly on the
        # radius; the unpadded discriminant of that row rounds below zero.
        import blind_s19_ccd3_wide_fused_unit as fu

        g = 1.25 * 2.0**-26
        gen = np.diag([0.5, 0.5])
        response = np.array([[2.0 * g, 0.0], [0.0, 0.0]])
        offset = np.array([g, 1.5])
        lat = mc.cs.Lattice(gen, np.array([-3, -1]), np.array([7, 3]))
        cells, _, _ = fu.row_intervals(lat, (None, offset, response), 1.5, row_axis=0, tile=2)
        n = lat.decode(np.arange(lat.total))
        d = (n.astype(float) @ (gen.T @ response)).reshape(-1, 1, 2) + offset.reshape(1, 1, 2)
        want = (np.abs(n @ gen.T) <= 1.0 + 1e-12).all(1) & (np.linalg.norm(d, axis=2) <= 1.5).all(1)
        self.assertTrue(want.any())
        np.testing.assert_array_equal(np.sort(lat.encode(cells.numpy())), np.flatnonzero(want))


def brute_cells(lat, offset, response, radius):
    n = lat.decode(np.arange(lat.total))
    d = (n.astype(float) @ (lat.gen.T @ response)).reshape(len(n), -1, 2) + offset.reshape(1, -1, 2)
    keep = (np.abs(n @ lat.gen.T) <= 1.0 + 1e-12).all(1) & (np.linalg.norm(d, axis=2) <= radius).all(1)
    return np.flatnonzero(keep)


class RowIntervalsBounds(unittest.TestCase):
    @unittest.skipUnless(torch_ready(), "needs torch")
    def test_a_tile_on_the_cube_face_keeps_its_cells(self):
        # 3 g rounds to the cube bound while the tile's center-and-half bound rounds just past it.
        import blind_s19_ccd3_wide_fused_unit as fu

        g = (1.0 + 1e-12) / 3.0
        lat = mc.cs.Lattice(np.diag([0.5, g]), np.array([-1, 3]), np.array([3, 2]))
        offset, response = np.zeros(2), np.zeros((2, 2))
        cells, _, _ = fu.row_intervals(lat, (None, offset, response), 1.0, row_axis=0, tile=2)
        want = brute_cells(lat, offset, response, 1.0)
        self.assertEqual(len(want), 3)
        np.testing.assert_array_equal(np.sort(lat.encode(cells.numpy())), want)

    @unittest.skipUnless(torch_ready(), "needs torch")
    def test_degenerate_rows_match_the_scan(self):
        # A bin with no response along the row axis (qa == 0) and a cube row with no row-axis term (gen_row == 0).
        import blind_s19_ccd3_wide_fused_unit as fu

        # ANU QRNG draw docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json, index 521.
        rng = np.random.default_rng(19732)
        gen = 0.12 * np.eye(3) + 0.02 * rng.standard_normal((3, 3))
        gen[1, 0] = 0.0
        lat = mc.cs.Lattice(gen, np.array([-9, -8, -9]), np.array([19, 17, 19]))
        response = np.linalg.solve(gen.T, rng.standard_normal((3, 6)))
        response[:, 0:2] = np.linalg.solve(gen.T, np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]))
        offset = 0.4 * rng.standard_normal(6)
        cells, _, counts = fu.row_intervals(lat, (None, offset, response), 1.2, row_axis=0, tile=3)
        want = brute_cells(lat, offset, response, 1.2)
        self.assertTrue(len(want) > 0)
        np.testing.assert_array_equal(np.sort(lat.encode(cells.numpy())), want)


class PlaneLimit(unittest.TestCase):
    def test_a_slab_without_finite_generators_stops_the_count(self):
        sky = SimpleNamespace(track=lambda frame, P, device: np.zeros((1, 2, 2)))
        strips = {59: ("a",), 73: ("b",)}
        world = SimpleNamespace(
            frame=None, sky19=sky, space=SimpleNamespace(strips=strips), skies={"a": None, "b": None}
        )
        gen = np.full((2, 2), np.nan)
        with (
            unittest.mock.patch.object(mc.cs, "reference_params", return_value=None),
            unittest.mock.patch.object(mc.cs, "generators", return_value=(gen, np.ones(2), np.ones(2))),
            self.assertRaisesRegex(SystemExit, "not finite"),
        ):
            mc.slab_count(world, 0, 8.0, 10, None, 256, lambda *a: None)

    def test_count_checked_before_the_product(self):
        # 2,000,001 planes a side on three axes: the product would not fit in memory.
        with self.assertRaisesRegex(ValueError, "exceed 256"):
            mc.plane_values(np.full(3, 1e6), np.arange(3), 256)

    def test_planes_within_the_limit(self):
        self.assertEqual(mc.plane_values(np.array([1.4, 0.6]), np.arange(2), 256), [(-1, 0), (0, 0), (1, 0)])
