"""Batched shuffle modes of search3: one preparation per core, and outputs equal to single-mode runs.

The CPU path runs search_cmd on a synthetic field of 96 bins: the real loader, WCS slice, V4 background up to its box
median, matched filter, score images, trial enumeration, shuffle, GpuStack on CPU tensors, empirical null, peak lists
and writers. Only the Triton engine and the box median, which need CUDA, take CPU stand-ins.
"""

from __future__ import annotations

import collections
import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import threading
import unittest
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import blind_search_ccd as ccd  # noqa: E402
from astropy.wcs import WCS  # noqa: E402

# GpuStack builds its tensors with torch, which the pinned CI environment does not install.
HAS_TORCH = importlib.util.find_spec("torch") is not None

BINS = 96
# Pixels of 84 arcsec keep the parallax shifts of the 96 bins within 11 pixels; core (2, 2) of 16-pixel cores then has
# margins of 14 pixels on every side.
PIXEL_ARCSEC = 84.0
COLUMNS, ROWS = (45, 106), (1, 62)
CORE_I, CORE_J = 2, 2
MODES = ("cd9", "cds9", "cd21")
DETECTOR, VARIANT = "stage3", "V4"
FILES = (f"core-{CORE_I}-{CORE_J}.tsv", f"shells-core-{CORE_I}-{CORE_J}.tsv", f"core-{CORE_I}-{CORE_J}.npz")


def noise(shape: tuple[int, ...], salt: float) -> np.ndarray:
    """Reproducible values in (-1, 1) from a sine hash, with no random generator."""
    index = np.arange(int(np.prod(shape)), dtype=np.float64).reshape(shape)
    return np.modf(np.sin(index * 12.9898 + salt * 78.233) * 43758.5453)[0]


def tess_position(jd: np.ndarray) -> np.ndarray:
    """A circular orbit of 1 au about the Sun, inclined 23.44 degrees, 2 pi per 365.25 days."""
    angle = 2.0 * np.pi * (jd - 1830.0) / 365.25 + 1.0
    tilt = np.radians(23.44)
    return np.stack([np.cos(angle), np.sin(angle) * np.cos(tilt), np.sin(angle) * np.sin(tilt)], axis=1)


def build_field(
    root: Path,
    *,
    bins: int = BINS,
    columns: tuple[int, int] = COLUMNS,
    rows: tuple[int, int] = ROWS,
    spacing: float = 0.125,
    pixel_arcsec: float = PIXEL_ARCSEC,
    region: tuple[int, int, int, int] | None = None,
) -> tuple[Path, Path]:
    """BINNED and OUT of a field of bins bins spaced by spacing days: two orbits split by a half-day gap, a TAN frame
    of pixel_arcsec pixels centered on the line of sight TESS looks along, and the 23 by 23 ePSF grid of one tile.
    mosaic.npy is filled in full, or only in region = (row0, row1, column0, column1) of the cube arrays, for a field
    too large to fill."""
    binned, out = root / "binned", root / "out"
    (out / str(ccd.SECTOR)).mkdir(parents=True)
    binned.mkdir()
    nx, ny = columns[1] - columns[0] + 1, rows[1] - rows[0] + 1
    k = np.arange(bins)
    times = 1830.0 + spacing * k + 0.5 * (k >= bins // 2)
    t0 = 0.5 * (times[0] + times[-1])
    jd = 1828.0 + np.arange(int(times[-1] - 1828.0 + 3) * 24 + 1) / 24.0
    table = [
        f"{2457000.0 + t:.6f}, A.D. 2019-Dec-01 00:00:00.0000, {x:.10f}, {y:.10f}, {z:.10f}, 0, 0, 0,"
        for t, (x, y, z) in zip(jd, tess_position(jd), strict=True)
    ]
    vectors = {"result": "header\n$$SOE\n" + "\n".join(table) + "\n$$EOE\nfooter"}
    (out / str(ccd.SECTOR) / "tess-vectors.json").write_text(json.dumps(vectors))
    sight = tess_position(np.array([t0]))[0]
    frame = WCS(naxis=2)
    frame.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    frame.wcs.crval = [
        float(np.degrees(np.arctan2(sight[1], sight[0])) % 360.0),
        float(np.degrees(np.arcsin(sight[2]))),
    ]
    frame.wcs.crpix = [columns[0] + nx / 2, rows[0] + ny / 2]
    frame.wcs.cdelt = [-pixel_arcsec / 3600.0, pixel_arcsec / 3600.0]
    (binned / "wcs.txt").write_text(frame.to_header_string())
    (binned / "bins.json").write_text(json.dumps({"columns": list(columns), "rows": list(rows)}))
    np.save(binned / "time.npy", times)
    y0, y1, x0, x1 = region or (0, ny, 0, nx)
    cube = np.lib.format.open_memmap(out / "mosaic.npy", "w+", np.float32, (bins, ny, nx))
    cube[:, y0:y1, x0:x1] = (
        100.0 + 0.3 * np.sin(0.4 * k)[:, None, None] + noise((bins, y1 - y0, x1 - x0), 1.0)
    ).astype(np.float32)
    cube.flush()
    del cube
    axis = (np.arange(23) - 11) / 2.0
    grid = np.exp(-0.5 * (axis[:, None] ** 2 + axis[None, :] ** 2))
    np.save(out / "grids.npy", (grid / grid.sum())[None])
    (out / "tiles.json").write_text(json.dumps([{"left": columns[0], "bottom": rows[0], "k": 0}]))
    return binned, out


def cpu_search(gpu: Any, shifts: list[np.ndarray], window: tuple[int, ...], kappa: float, min_cover: float, **kw: Any):
    """The maps of fused_search from one CPU stack per track, with torch_search's first-maximum updates."""
    y0, y1, x0, x1 = window
    shape = (y1 - y0, x1 - x0)
    shell_of = kw.get("shell_of")
    shell_ids = np.zeros(len(shifts), dtype=int) if shell_of is None else np.asarray(shell_of)
    names = ("robust", "plain", "trial_r", "trial_p", "plain_at_r", "robust_at_p", "orbit1", "orbit2", "share_r")
    maps = {name: np.full(shape, np.nan) for name in names}
    maps["robust"][:] = maps["plain"][:] = -np.inf
    maps["trial_r"][:] = maps["trial_p"][:] = -1
    shell = {name: np.full((ccd.SHELLS, *shape), np.nan) for name in ("orbit1", "orbit2", "share")}
    shell["robust"] = np.full((ccd.SHELLS, *shape), -np.inf)
    shell["trial"] = np.full((ccd.SHELLS, *shape), -1.0)
    for index, track in enumerate(shifts):
        acc = gpu.stack(track[:, 0], track[:, 1]).numpy().astype(np.float64)[:, :, y0:y1, x0:x1]
        total = acc.sum(0)
        ok = (total[3] >= min_cover) & (total[2] > 0)
        root = np.sqrt(np.where(ok, total[2], 1.0))
        robust = np.where(ok, total[0] / (np.sqrt(kappa) * root), -np.inf)
        plain = np.where(ok, total[1] / root, -np.inf)
        orbit = acc[:, 0] / (np.sqrt(kappa) * np.sqrt(np.maximum(acc[:, 2], 1e-30)))
        share = acc[0, 2] / np.maximum(total[2], 1e-30)
        better = robust > maps["robust"]
        for name, value in (("plain_at_r", plain), ("share_r", share)):
            maps[name] = np.where(better, value, maps[name])
        for slot in (0, 1):
            maps[f"orbit{slot + 1}"] = np.where(better, orbit[slot], maps[f"orbit{slot + 1}"])
        maps["trial_r"] = np.where(better, index, maps["trial_r"])
        maps["robust"] = np.where(better, robust, maps["robust"])
        hit = robust > shell["robust"][shell_ids[index]]
        top = shell_ids[index]
        for name, value in (("orbit1", orbit[0]), ("orbit2", orbit[1]), ("share", share), ("robust", robust)):
            shell[name][top] = np.where(hit, value, shell[name][top])
        shell["trial"][top] = np.where(hit, index, shell["trial"][top])
        better = plain > maps["plain"]
        maps["robust_at_p"] = np.where(better, robust, maps["robust_at_p"])
        maps["trial_p"] = np.where(better, index, maps["trial_p"])
        maps["plain"] = np.where(better, plain, maps["plain"])
    named: dict[str, np.ndarray] = {name: value.astype(np.float32) for name, value in maps.items()}
    for name in ("trial_r", "trial_p"):
        named[name] = maps[name].astype(np.int32)
    named.update({f"shell_{name}": value.astype(np.float32) for name, value in shell.items()})
    named["shell_trial"] = shell["trial"].astype(np.int32)
    return named


def median_box(residual: np.ndarray, half: int) -> np.ndarray:
    """The CPU stand-in of box_median_subtract: each bin's median over its finite pixels subtracted, NaN kept."""
    out = residual.copy()
    for t, frame in enumerate(residual):
        finite = frame[np.isfinite(frame)]
        if finite.size:
            out[t] = frame - np.median(finite)
    return out


class CpuStack(ccd.GpuStack):
    device = "cpu"


@contextlib.contextmanager
def cpu_path() -> Iterator[collections.Counter[str]]:
    """The CPU path of search_cmd on the 96-bin field, with a call count of each stage that a core or a mode runs."""
    calls: collections.Counter[str] = collections.Counter()
    real_velocity_grid, real_clean_cube = ccd.velocity_grid, ccd.clean_cube
    # The prefetch worker and the scoring thread both count, and += on a Counter is a read-modify-write.
    lock = threading.Lock()

    def counted(name: str, function: Callable[..., Any]) -> Callable[..., Any]:
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            with lock:
                calls[name] += 1
            return function(*args, **kwargs)

        return wrapper

    def counted_stack(*args: Any, **kwargs: Any) -> CpuStack:
        with lock:
            calls["GpuStack"] += 1
        return CpuStack(*args, **kwargs)

    with contextlib.ExitStack() as stack:
        for name, value in (("CORE", 16), ("MARGIN_COLUMNS", 14), ("MARGIN_ROWS", 14), ("CCD", 4), ("ENGINE", "fused")):
            stack.enter_context(mock.patch.object(ccd, name, value))
        stack.enter_context(
            mock.patch.object(ccd, "velocity_grid", lambda n0, delta, span: real_velocity_grid(n0, delta, span)[::97])
        )
        stack.enter_context(mock.patch.object(ccd, "box_median_subtract", median_box))
        stack.enter_context(mock.patch.object(ccd, "fused_search", cpu_search))
        stack.enter_context(mock.patch.object(ccd, "GpuStack", counted_stack))
        for name in ("matched_filter", "empirical_null", "apply_cd_shuffle", "prepare_core"):
            stack.enter_context(mock.patch.object(ccd, name, counted(name, getattr(ccd, name))))
        # V4 cleans on the GPU through gpu_clean_cube, which takes clean_cube's arguments and, at the 3-day window,
        # returns its arrays; the stand-in runs the CPU function and counts under its name.
        stack.enter_context(mock.patch.object(ccd, "gpu_clean_cube", counted("clean_cube", real_clean_cube)))
        stack.enter_context(mock.patch.object(ccd, "clean_cube", counted("clean_cube", real_clean_cube)))
        yield calls


def read_table(path: Path) -> tuple[list[str], list[list[str]]]:
    lines = path.read_text().splitlines()
    return lines[0].split("\t"), [line.split("\t") for line in lines[1:]]


@unittest.skipUnless(HAS_TORCH, "needs torch for GpuStack on CPU tensors")
class BatchedModes(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.binned, self.source = build_field(self.root)
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.calls = stack.enter_context(cpu_path())

    def fresh_out(self, name: str) -> Path:
        shutil.copytree(self.source, self.root / name)
        return self.root / name

    def run_modes(self, out: Path, mode: str) -> collections.Counter[str]:
        self.calls.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            ccd.search_cmd(self.binned, out, mode, [(CORE_I, CORE_J)], DETECTOR, VARIANT)
        return collections.Counter(self.calls)

    def folder(self, out: Path, mode: str) -> Path:
        return ccd.search_folder(out, mode, DETECTOR, VARIANT)

    def assert_same_files(self, a: Path, b: Path) -> int:
        """Every npz array equal in dtype, shape and bytes, every table cell equal as text; the peak rows compared."""
        rows = 0
        for name in FILES:
            if name.endswith(".npz"):
                with np.load(a / name) as left, np.load(b / name) as right:
                    self.assertEqual(sorted(left.files), sorted(right.files))
                    for key in left.files:
                        self.assertEqual((left[key].dtype, left[key].shape), (right[key].dtype, right[key].shape), key)
                        self.assertEqual(left[key].tobytes(), right[key].tobytes(), (name, key))
                continue
            (head_a, table_a), (head_b, table_b) = read_table(a / name), read_table(b / name)
            self.assertEqual(head_a, head_b, name)
            self.assertEqual(len(table_a), len(table_b), name)
            for row_a, row_b in zip(table_a, table_b, strict=True):
                for column, x, y in zip(head_a, row_a, row_b, strict=True):
                    self.assertEqual(x, y, (name, column))
            rows += len(table_a)
        return rows

    def test_batched_outputs_equal_single_mode_outputs_and_the_preparation_runs_once(self) -> None:
        batch_out = self.fresh_out("batch")
        batch = self.run_modes(batch_out, ",".join(MODES))
        single: collections.Counter[str] = collections.Counter()
        for mode in MODES:
            single_out = self.fresh_out(f"single-{mode}")
            single += self.run_modes(single_out, mode)
            self.assertGreater(self.assert_same_files(self.folder(batch_out, mode), self.folder(single_out, mode)), 20)
        self.assertEqual(batch["prepare_core"], 1)
        self.assertEqual(batch["clean_cube"], 1)
        self.assertEqual(batch["matched_filter"], 1)
        self.assertEqual((single["prepare_core"], single["clean_cube"], single["matched_filter"]), (3, 3, 3))
        for stage in ("GpuStack", "empirical_null", "apply_cd_shuffle"):
            self.assertEqual((batch[stage], single[stage]), (3, 3), stage)

    def test_the_comparison_rejects_a_different_mode(self) -> None:
        batch_out, other_out = self.fresh_out("batch"), self.fresh_out("other")
        self.run_modes(batch_out, "cd9")
        self.run_modes(other_out, "cds9")
        with self.assertRaises(AssertionError):
            self.assert_same_files(self.folder(batch_out, "cd9"), self.folder(other_out, "cds9"))

    def test_modes_with_different_preparations_prepare_separately(self) -> None:
        batch_out = self.fresh_out("batch")
        batch = self.run_modes(batch_out, "cd9,reverse,cds9")
        self.assertEqual((batch["prepare_core"], batch["clean_cube"], batch["GpuStack"]), (2, 2, 3))
        for mode in ("cd9", "reverse", "cds9"):
            single_out = self.fresh_out(f"single-{mode}")
            self.run_modes(single_out, mode)
            self.assert_same_files(self.folder(batch_out, mode), self.folder(single_out, mode))

    def test_a_finished_mode_is_skipped_in_a_later_batch(self) -> None:
        out = self.fresh_out("resume")
        self.run_modes(out, "cd9")
        done = (self.folder(out, "cd9") / f"core-{CORE_I}-{CORE_J}.tsv").stat().st_mtime_ns
        later = self.run_modes(out, "cd9,cds9")
        self.assertEqual((later["prepare_core"], later["GpuStack"]), (1, 1))
        self.assertEqual((self.folder(out, "cd9") / f"core-{CORE_I}-{CORE_J}.tsv").stat().st_mtime_ns, done)
        self.assertTrue((self.folder(out, "cds9") / f"core-{CORE_I}-{CORE_J}.tsv").exists())
        self.assertEqual(sum(self.run_modes(out, "cd9,cds9").values()), 0)

    def test_an_unusable_unit_stops_the_batch_before_any_work(self) -> None:
        out = self.fresh_out("refused")
        with self.assertRaises(SystemExit):
            self.run_modes(out, "cd9,cd200")
        self.assertEqual(sum(self.calls.values()), 0)
        self.assertFalse(self.folder(out, "cd9").exists())

    def test_the_shuffles_leave_the_prepared_images_unchanged(self) -> None:
        out = self.fresh_out("prepared")
        with contextlib.redirect_stdout(io.StringIO()):
            prep = ccd.prepare_core(self.binned, out, "forward", CORE_I, CORE_J, DETECTOR, VARIANT)
            before = [prep.u.copy(), prep.f.copy(), prep.w.copy()]
            for mode in MODES:
                ccd.search_prepared(prep, out, mode, CORE_I, CORE_J, DETECTOR, VARIANT)
        for kept, image in zip(before, (prep.u, prep.f, prep.w), strict=True):
            self.assertEqual((kept.dtype, kept.shape, kept.tobytes()), (image.dtype, image.shape, image.tobytes()))
        self.assertGreater(float(np.abs(before[0]).max()), 0.0)

    def test_search_core_keeps_its_signature_and_returns_the_track_count(self) -> None:
        out = self.fresh_out("core")
        with contextlib.redirect_stdout(io.StringIO()):
            count = ccd.search_core(self.binned, out, "cd9", CORE_I, CORE_J, detector=DETECTOR, variant=VARIANT)
            prep = ccd.prepare_core(self.binned, out, "forward", CORE_I, CORE_J, DETECTOR, VARIANT)
        self.assertEqual(count, len(prep.trials))
        self.assertGreater(count, 10)


class OrderControlImages(unittest.TestCase):
    def test_controls_hand_their_images_to_the_stack(self) -> None:
        """The images each mode gives GpuStack, which stops the run there, so the check needs no torch."""

        class Stop(Exception):
            pass

        given: dict[str, tuple[np.ndarray, ...]] = {}
        with tempfile.TemporaryDirectory() as name, cpu_path():
            binned, out = build_field(Path(name))
            for mode in ("forward", "flip", "reverse", "revd37"):

                def stack(*args: Any, mode: str = mode, **kwargs: Any) -> None:
                    given[mode] = tuple(np.array(x) for x in args[:3])
                    raise Stop

                with mock.patch.object(ccd, "GpuStack", stack), self.assertRaises(Stop):
                    ccd.search_cmd(binned, out, mode, [(CORE_I, CORE_J)], DETECTOR, VARIANT)
        self.assertFalse(np.allclose(given["forward"][0], given["forward"][0][::-1]))
        # Unit 37 loses bins 64 to 95 of 96, which the reversed pass holds at positions 0 to 31.
        for ahead, flipped, back, dropped in zip(*(given[m] for m in given), strict=True):
            np.testing.assert_array_equal(flipped, ahead[::-1])
            np.testing.assert_allclose(back, ahead[::-1], rtol=0, atol=1e-9)
            np.testing.assert_array_equal(dropped[32:], back[32:])
            self.assertEqual(np.count_nonzero(dropped[:32]), 0)
            self.assertGreater(np.count_nonzero(back[:32]), 0)


class ModeArguments(unittest.TestCase):
    def test_a_comma_list_splits_and_a_bad_list_is_refused(self) -> None:
        self.assertEqual(ccd.split_modes("cd9,cds9,cd37"), ["cd9", "cds9", "cd37"])
        self.assertEqual(ccd.split_modes("forward"), ["forward"])
        for spec in ("cd9,cd9", "cd9,", ",cd9", "cd0", "cd9,bogus", ""):
            with self.assertRaises(SystemExit, msg=spec):
                ccd.split_modes(spec)

    def test_forward_and_the_shuffles_share_a_key_and_every_other_mode_has_its_own(self) -> None:
        keys = {mode: ccd.preparation_key(mode) for mode in ("forward", "cd9", "cds127", "reverse", "inject", "grid7")}
        self.assertEqual({keys["forward"], keys["cd9"], keys["cds127"]}, {"forward"})
        self.assertEqual([keys[m] for m in ("reverse", "inject", "grid7")], ["reverse", "inject", "grid7"])

    def test_cd_unit(self) -> None:
        self.assertEqual(
            (ccd.cd_unit("cd9"), ccd.cd_unit("cds37"), ccd.cd_unit("forward")), ((9, False), (37, True), None)
        )


if __name__ == "__main__":
    unittest.main()
