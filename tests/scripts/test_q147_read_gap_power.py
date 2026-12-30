"""Bounded checks of the q147 read-gap power record: its self-test, a replay of one cell, and the slope of the simulated
chain from its transition matrix."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from types import ModuleType

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("q147_read_gap_power", ROOT / "scripts/q147_read_gap_power.py")
    if spec is None or spec.loader is None:
        raise ImportError("q147_read_gap_power")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


power = _load()


class Q147ReadGapPowerTest(unittest.TestCase):
    def test_self_test(self) -> None:
        power.self_test()

    def test_one_two_read_cell_replays_the_record(self) -> None:
        record = json.loads((ROOT / "docs/evidence/q147-read-gap/power.json").read_text(encoding="utf-8"))
        index = list(power.CELLS).index("w_q147_ringdown")
        self.assertEqual(json.loads(json.dumps(power.evaluate((index, "w_q147_ringdown")))), record["cells"][index])

    def test_the_chain_has_the_slope_of_its_transition_matrix(self) -> None:
        """The second eigenvalue of the two-state chain sets the slope: +q (1 - f), or -q (1 - f) behind an x."""
        c, e10, m = 0.985, 0.005, 0.075
        p = (m - e10) / c
        q = 0.69 * m * (1 - m) / (c * c * p * (1 - p))
        f = p * (1 - q) / (1 - p * q)
        hold = {False: (f, f + q * (1 - f)), True: (f + q * (1 - f), f)}
        for flipped, (from_ground, from_excited) in hold.items():
            occupied = from_ground / (1 + from_ground - from_excited)
            mean = e10 + c * occupied
            slope = c * c * occupied * (1 - occupied) / (mean * (1 - mean)) * (from_excited - from_ground)
            reads = power.chain(
                np.random.default_rng([power.SEED, 99, int(flipped)]), power.CELLS["b_q58_level1"], 32.0, flipped
            )
            reads = reads.astype(np.float64)
            centered = reads - mean
            slopes = (centered[:, 1:] * centered[:, :-1]).mean(axis=1) / (mean * (1 - mean))
            error = slopes.std(ddof=1) / np.sqrt(len(slopes))
            self.assertLess(abs(reads.mean() - mean), 1e-3)
            self.assertLess(abs(slopes.mean() - slope), 5 * error)
            if not flipped:
                # The label 0.69 is the slope before the refill f; open item 5 of the case names the gap.
                self.assertGreater(0.69 - slope, 0.01)


if __name__ == "__main__":
    unittest.main()
