"""One-unit prefetch of search3 preparations: sequential outputs, and the next core prepared during scoring.

The CPU path of tests/test_tess_search3_batched_modes.py runs search_cmd on a synthetic field of 96 bins; the handshakes
below use threading events, so no assertion depends on a timing.
"""

from __future__ import annotations

import contextlib
import io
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

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_tess_search3_batched_modes import DETECTOR, HAS_TORCH, VARIANT, build_field, ccd, cpu_path  # noqa: E402

CORES = [(1, 1), (1, 2), (2, 2)]
MODES = "cd9,cds9"
WAIT = 20.0


def core_files(folder: Path, i: int, j: int) -> dict[str, bytes]:
    """The files of one core: TSV bytes, and the bit pattern of each npz array (the zip container stores times)."""
    files = {name: (folder / name).read_bytes() for name in (f"core-{i}-{j}.tsv", f"shells-core-{i}-{j}.tsv")}
    with np.load(folder / f"core-{i}-{j}.npz") as arrays:
        for key in sorted(arrays.files):
            files[f"{key}.npy"] = arrays[key].tobytes()
    return files


class Trace:
    """Events of the preparations and the scoring calls, in the order they happened, with a handshake per core."""

    def __init__(self) -> None:
        self.log: list[tuple[str, tuple[int, int]]] = []
        self.lock = threading.Lock()
        self.prepared = {core: threading.Event() for core in CORES}
        self.started = {core: threading.Event() for core in CORES}
        self.saw_next_start: dict[tuple[int, int], bool] = {}

    def add(self, kind: str, core: tuple[int, int]) -> None:
        with self.lock:
            self.log.append((kind, core))

    def at(self, kind: str, core: tuple[int, int]) -> int:
        return self.log.index((kind, core))


@unittest.skipUnless(HAS_TORCH, "needs torch for GpuStack on CPU tensors")
class PrefetchedCores(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.binned, self.source = build_field(self.root)
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.calls = stack.enter_context(cpu_path())
        self.trace = Trace()

    def fresh_out(self, name: str) -> Path:
        shutil.copytree(self.source, self.root / name)
        return self.root / name

    def run_search(self, out: Path, mode: str, cores: list[tuple[int, int]], prefetch: bool) -> str:
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            ccd.search_cmd(self.binned, out, mode, cores, DETECTOR, VARIANT, prefetch=prefetch)
        return shown.getvalue()

    @contextlib.contextmanager
    def spies(
        self,
        *,
        on_score: Callable[[tuple[int, int]], None] = lambda core: None,
        prepare_error: tuple[int, int] | None = None,
    ) -> Iterator[Trace]:
        real_prepare, real_search = ccd.prepare_core, ccd.search_prepared
        trace = self.trace

        def prepare(binned: Any, out: Any, mode: str, i: int, j: int, *args: Any) -> Any:
            trace.add("prep_start", (i, j))
            trace.started[(i, j)].set()
            try:
                if prepare_error == (i, j):
                    raise RuntimeError("preparation failed")
                return real_prepare(binned, out, mode, i, j, *args)
            finally:
                trace.add("prep_end", (i, j))
                trace.prepared[(i, j)].set()

        def search(prep: Any, out: Any, mode: str, i: int, j: int, *args: Any) -> Any:
            trace.add("score_start", (i, j))
            on_score((i, j))
            try:
                return real_search(prep, out, mode, i, j, *args)
            finally:
                trace.add("score_end", (i, j))

        with mock.patch.object(ccd, "prepare_core", prepare), mock.patch.object(ccd, "search_prepared", search):
            yield trace

    def wait_for_next(self, wait: float, cores: list[tuple[int, int]]) -> Callable[[tuple[int, int]], None]:
        """A scoring step that holds core k until core k + 1 of cores starts preparing, or until wait seconds pass."""

        def hold(core: tuple[int, int]) -> None:
            at = cores.index(core)
            if at + 1 < len(cores):
                self.trace.saw_next_start[core] = self.trace.started[cores[at + 1]].wait(wait)

        return hold

    def test_prefetch_files_equal_the_sequential_files_byte_for_byte(self) -> None:
        sequential, prefetched = self.fresh_out("sequential"), self.fresh_out("prefetched")
        pair = CORES[:2]
        seq_log = self.run_search(sequential, MODES, pair, prefetch=False)
        pre_log = self.run_search(prefetched, MODES, pair, prefetch=True)
        rows = 0
        for mode in MODES.split(","):
            for i, j in pair:
                a = core_files(ccd.search_folder(sequential, mode, DETECTOR, VARIANT), i, j)
                b = core_files(ccd.search_folder(prefetched, mode, DETECTOR, VARIANT), i, j)
                self.assertEqual(a.keys(), b.keys())
                for name in a:
                    self.assertTrue(a[name] == b[name], (mode, i, j, name))
                rows += a[f"core-{i}-{j}.tsv"].count(b"\n")
        self.assertGreater(rows, 20)
        self.assertEqual(len(seq_log.splitlines()), len(pre_log.splitlines()))
        self.assertEqual(self.calls["prepare_core"], 2 * len(pair))

    def test_a_repeated_core_is_prepared_and_written_once_with_prefetch(self) -> None:
        once, repeated = self.fresh_out("once"), self.fresh_out("repeated")
        first, second = CORES[:2]
        self.run_search(once, "cd9", [first, second], prefetch=True)
        prepared = self.calls["prepare_core"]
        self.run_search(repeated, "cd9", [first, first, second, first], prefetch=True)
        self.assertEqual(prepared, 2)
        self.assertEqual(self.calls["prepare_core"] - prepared, 2)
        for i, j in (first, second):
            a = core_files(ccd.search_folder(once, "cd9", DETECTOR, VARIANT), i, j)
            b = core_files(ccd.search_folder(repeated, "cd9", DETECTOR, VARIANT), i, j)
            self.assertEqual(a, b, (i, j))

    def test_the_byte_comparison_rejects_another_mode(self) -> None:
        a, b = self.fresh_out("a"), self.fresh_out("b")
        self.run_search(a, "cd9", CORES[:1], prefetch=True)
        self.run_search(b, "cds9", CORES[:1], prefetch=True)
        i, j = CORES[0]
        left = core_files(ccd.search_folder(a, "cd9", DETECTOR, VARIANT), i, j)
        right = core_files(ccd.search_folder(b, "cds9", DETECTOR, VARIANT), i, j)
        self.assertNotEqual(left, right)

    def test_the_next_core_prepares_while_the_current_core_scores(self) -> None:
        out = self.fresh_out("overlap")
        pair = CORES[:2]
        with self.spies(on_score=self.wait_for_next(WAIT, pair)) as trace:
            self.run_search(out, "cd9", pair, prefetch=True)
        self.assertEqual(trace.saw_next_start, {pair[0]: True})
        self.assertLess(trace.at("prep_start", pair[1]), trace.at("score_end", pair[0]))

    def test_a_sequential_run_fails_the_same_handshake(self) -> None:
        out = self.fresh_out("sequential")
        pair = CORES[:2]
        with self.spies(on_score=self.wait_for_next(0.5, pair)) as trace:
            self.run_search(out, "cd9", pair, prefetch=False)
        self.assertEqual(trace.saw_next_start, {pair[0]: False})
        self.assertGreater(trace.at("prep_start", pair[1]), trace.at("score_end", pair[0]))

    def test_the_worker_holds_one_finished_preparation(self) -> None:
        out = self.fresh_out("bounded")
        first, second, third = CORES
        outstanding: list[bool] = []

        def hold(core: tuple[int, int]) -> None:
            if core == first:
                # Core 2 is prepared and waits; the worker must not start core 3 until core 2 is taken.
                self.assertTrue(self.trace.prepared[second].wait(WAIT))
                # A worker free to run ahead starts core 3 as soon as core 2 is done; 2 s covers a loaded runner.
                outstanding.append(self.trace.started[third].wait(2.0))

        with self.spies(on_score=hold) as trace:
            self.run_search(out, "cd9", CORES, prefetch=True)
        self.assertEqual(outstanding, [False])
        self.assertGreater(trace.at("prep_start", third), trace.at("score_end", first))

    def test_a_failed_preparation_raises_when_its_core_is_taken_and_leaves_no_worker(self) -> None:
        out = self.fresh_out("failed")
        with self.spies(prepare_error=CORES[1]) as trace, self.assertRaisesRegex(RuntimeError, "preparation failed"):
            self.run_search(out, "cd9", CORES, prefetch=True)
        first = CORES[0]
        folder = ccd.search_folder(out, "cd9", DETECTOR, VARIANT)
        self.assertTrue((folder / f"core-{first[0]}-{first[1]}.tsv").exists())
        self.assertFalse((folder / f"core-{CORES[1][0]}-{CORES[1][1]}.tsv").exists())
        self.assertNotIn(("prep_start", CORES[2]), trace.log)
        self.assertEqual([t.name for t in threading.enumerate() if t.name.startswith("prepare")], [])

    def test_a_failed_scoring_stops_the_worker_before_the_next_core(self) -> None:
        out = self.fresh_out("score-failed")

        def fail(core: tuple[int, int]) -> None:
            if core == CORES[0]:
                raise RuntimeError("scoring failed")

        with self.spies(on_score=fail) as trace, self.assertRaisesRegex(RuntimeError, "scoring failed"):
            self.run_search(out, "cd9", CORES, prefetch=True)
        self.assertNotIn(("prep_start", CORES[2]), trace.log)
        self.assertEqual([t.name for t in threading.enumerate() if t.name.startswith("prepare")], [])

    def test_the_cli_takes_core_pairs_and_the_prefetch_flag(self) -> None:
        seen: list[tuple[Any, bool, bool]] = []

        def fake(
            binned: Any, out: Any, mode: Any, cores: Any, detector: Any, variant: Any, prefetch: bool, batch_wcs: bool
        ) -> None:
            seen.append((cores, prefetch, batch_wcs))

        everything = [(i, j) for j in range(8) for i in range(8)]
        for argv, cores, prefetch in (
            (["search3", "B", "O", "cd9", "1", "1", "--prefetch"], [(1, 1)], True),
            (["search3", "B", "O", "cd9", "1", "1", "1", "2", "2", "2"], [(1, 1), (1, 2), (2, 2)], False),
            (["search3", "B", "O", "cd9", "--prefetch", "--batch-wcs"], everything, True),
        ):
            with mock.patch.object(ccd, "search_cmd", fake), mock.patch.object(ccd.sys, "argv", ["x", *argv]):
                ccd.main()
            self.assertEqual(seen[-1], (cores, prefetch, "--batch-wcs" in argv), argv)
        for argv in (
            ["search3", "B", "O", "cd9", "1"],
            ["bin", "A", "B", "--prefetch"],
            ["bin", "A", "B", "--batch-wcs"],
        ):
            with mock.patch.object(ccd.sys, "argv", ["x", *argv]), self.assertRaises(SystemExit):
                ccd.main()


if __name__ == "__main__":
    unittest.main()
