"""Tests of the register-held orbit scan: its indices against plain loops, and its bits against the PyTorch form."""

from __future__ import annotations

import dataclasses
import functools
import importlib.util
import sys
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for folder in ("gororoba_quantum", "docs/evidence/tess-tglc-star-model"):
    sys.path.insert(0, str(ROOT / folder))

from tess import orbit_scan  # noqa: E402

GRID = orbit_scan.Grid(half=32, window=50.0, epoch=100.0, group_days=6.0, group_rate=0.32, coarse=4)
TIMES = np.array([52.3, 53.3, 58.1, 75.2, 99.9, 100.4, 104.0, 126.3, 149.6])
RATES = np.arange(-10, 11) * 0.09


FREE_BYTES = 1 << 30  # of card memory, several times what the grids here take


def card_reason() -> str | None:
    """Why the card cannot run these tests now, or None."""
    try:
        import torch
    except ImportError:
        return "no torch"
    if not torch.cuda.is_available():
        return "no CUDA card on this host"
    try:
        free = torch.cuda.mem_get_info()[0]
    except RuntimeError as error:  # a context of its own takes some 300 MB, which a full card refuses
        return f"the card gives this process no memory: {str(error).splitlines()[0]}"
    if free < FREE_BYTES:
        return f"other processes leave {free >> 20} MiB of the card free, and these tests ask for {FREE_BYTES >> 20}"
    return None


def on_card(test: Callable[[Any], None]) -> Callable[[Any], None]:
    """Skip a test, with the reason, when the card is absent or another process holds its memory, at the start or by
    the time the test asks for some."""

    @functools.wraps(test)
    def run(self: Any) -> None:
        if reason := card_reason():
            raise unittest.SkipTest(reason)
        import torch

        try:
            test(self)
        except torch.OutOfMemoryError as error:
            raise unittest.SkipTest(f"the card ran out of memory: {str(error).splitlines()[0]}") from error

    return run


@unittest.skipIf(importlib.util.find_spec("torch") is None, "no torch")
class FullCard(unittest.TestCase):
    def outcome(self, free: int, error: Exception | None) -> str:
        import torch

        def test(self: Any) -> None:
            if error:
                raise error

        with (
            mock.patch.object(torch.cuda, "is_available", return_value=True),
            mock.patch.object(torch.cuda, "mem_get_info", return_value=(free, 1 << 34)),
        ):
            try:
                on_card(test)(self)
            except unittest.SkipTest as skipped:
                return str(skipped)
        return "ran"

    def test_a_card_that_others_fill_skips_with_the_reason(self) -> None:
        import torch

        self.assertEqual(self.outcome(FREE_BYTES, None), "ran")
        self.assertIn("leave 200 MiB", self.outcome(200 << 20, None))
        self.assertIn("ran out of memory", self.outcome(FREE_BYTES, torch.OutOfMemoryError("tried to allocate")))

    def test_a_wrong_value_is_no_skip(self) -> None:
        with self.assertRaises(AssertionError):
            self.outcome(FREE_BYTES, AssertionError("a wrong value"))

    def test_a_card_that_refuses_a_context_skips(self) -> None:
        import torch

        with (
            mock.patch.object(torch.cuda, "is_available", return_value=True),
            mock.patch.object(torch.cuda, "mem_get_info", side_effect=RuntimeError("CUDA error: out of memory")),
        ):
            self.assertIn("no memory", card_reason() or "")


class Scan(unittest.TestCase):
    def test_the_plan_holds_what_plain_loops_give(self) -> None:
        p = orbit_scan.plan(TIMES, RATES, GRID)
        self.assertEqual(p.groups, [[0, 1, 2], [3], [4, 5, 6], [7], [8]])
        span = p.lag.shape[1] // 2
        for g, group in enumerate(p.groups):
            middle = float(TIMES[group].mean())
            for u, rate in enumerate(RATES):
                self.assertEqual(p.east[u], round(rate / GRID.group_rate) + span)
                self.assertEqual(p.fine[g, u], round(p.reach + rate * (middle - GRID.epoch)))
                self.assertEqual(p.rough[g, u], round((p.reach + rate * (middle - GRID.epoch)) / GRID.coarse))
            for k in group:
                for b in range(2 * span + 1):
                    self.assertEqual(p.lag[k, b], (b - span) * GRID.group_rate * (TIMES[k] - middle))

    def test_the_spans_hold_every_cell_a_rate_reads_and_no_more_than_the_table(self) -> None:
        p, extent = orbit_scan.plan(TIMES, RATES, GRID), 2 * GRID.half
        for a in np.unique(p.east):
            rows = np.flatnonzero(p.east == a)
            seen = orbit_scan.spans(p.fine, extent, p.east, rows, p.lag.shape[1])
            for g in range(len(p.groups)):
                for u, b in enumerate(p.east):
                    self.assertLessEqual(seen[g, b, 0], p.fine[g, u])
                    self.assertGreaterEqual(seen[g, b, 1], p.fine[g, u] + extent)
                for v in rows:
                    self.assertLessEqual(seen[g, 0, 2], p.fine[g, v])
                    self.assertGreaterEqual(seen[g, 0, 3], p.fine[g, v] + extent)
            self.assertGreaterEqual(seen.min(), 0)
            self.assertLessEqual(seen.max(), extent + 2 * p.reach)

    @on_card
    def test_the_card_gives_the_bits_of_the_pytorch_form(self) -> None:
        import blind_s19_ccd3_ztf_stack as stack

        # a fixed field without a random generator: products of incommensurate waves
        half, k = 32 + 49 + 12, np.arange(len(TIMES))[:, None, None]
        y, x = np.mgrid[-half : half + 1, -half : half + 1]
        top = (np.sin(1.7 * x + 0.3 * k) * np.cos(2.3 * y - k) * 9.0).astype(np.float32)
        weight = (1.0 + 0.5 * np.sin(0.05 * x + k) * np.cos(0.04 * y)).astype(np.float32)
        weight[:, :, : half + 20] = 0.0  # no rate brings the leftmost positions into weight
        offsets = np.stack([np.outer(np.sin(0.02 * (TIMES - 100.0) + c), [3.0, -2.0]) for c in range(4)])
        with mock.patch.multiple(stack, HALF=32, T0=100.0, GROUP_DAYS=6.0, GROUP_RATE=0.32, COARSE=4, WINDOW=50.0):
            best, argument = stack.scan(top, weight, TIMES, offsets, RATES)
        found = orbit_scan.scan(top, weight, TIMES, offsets, RATES, GRID)
        self.assertTrue(np.isfinite(best).any())
        self.assertFalse(np.isfinite(best).all())
        np.testing.assert_array_equal(found[0], best)
        np.testing.assert_array_equal(found[1], argument)

    @on_card
    def test_a_grid_cut_by_an_even_number_of_blocks_has_the_bits_of_the_whole_one(self) -> None:
        # single nights on the reference path itself put the first index of the weight halfway between two blocks
        times, offsets = np.array([52.0, 75.0, 100.0, 126.0]), np.zeros((1, 4, 2))
        differ = 0
        for half in range(93, 97):
            y, x = np.mgrid[-half : half + 1, -half : half + 1]
            top = np.stack([np.sin(1.7 * x + k) * np.cos(2.3 * y - k) for k in range(4)]).astype(np.float32)
            weight = np.stack([1.0 + (x > 0) + (y > 3 * k) for k in range(4)]).astype(np.float32)
            whole = orbit_scan.scan(top, weight, times, offsets, RATES, GRID)
            for cut, same in ((8, True), (4, False)):
                part = orbit_scan.scan(top, weight, times, offsets, RATES, dataclasses.replace(GRID, half=32 - cut))
                for a, b in zip(whole, part, strict=True):
                    if same:
                        np.testing.assert_array_equal(a[cut:-cut, cut:-cut], b)
                    else:
                        differ += int((a[cut:-cut, cut:-cut] != b).sum())
        self.assertGreater(differ, 0)

    @on_card
    def test_it_refuses_what_its_indices_cannot_hold(self) -> None:
        field = np.ones((len(TIMES), 187, 187), np.float32)
        for rates, grid, count in (
            (RATES[::-1], GRID, 1),
            (RATES, dataclasses.replace(GRID, half=33), 1),
            (RATES, GRID, 2**31 // len(RATES) ** 2 + 1),
            (RATES, dataclasses.replace(GRID, half=44), 1),
        ):
            offsets = np.broadcast_to(np.zeros(2), (count, len(TIMES), 2))
            with self.assertRaises(ValueError):
                orbit_scan.scan(field, field, TIMES, offsets, rates, grid)


if __name__ == "__main__":
    unittest.main()
