"""Bounded checks of the carryover screen record: its self-test, a replay of one cell, and pass rates derived apart
from the simulation."""

from __future__ import annotations

import importlib.util
import json
import math
import sys
import unittest
from pathlib import Path
from types import ModuleType

from scipy.stats import binom, norm

ROOT = Path(__file__).resolve().parents[2]


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("msq_screen_null", ROOT / "scripts/msq_screen_null.py")
    if spec is None or spec.loader is None:
        raise ImportError("msq_screen_null")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


screen = _load()


class MsqScreenNullTest(unittest.TestCase):
    def test_self_test(self) -> None:
        screen.self_test()

    def test_the_persistence_null_cell_replays_the_record(self) -> None:
        record = json.loads((ROOT / "docs/evidence/measurement_sequence/screen-null.json").read_text(encoding="utf-8"))
        index = [cell["cell"] for cell in record["cells"]].index("persistence_null")
        self.assertEqual(screen.evaluate((index, 0, screen.CARRIER, True)), record["cells"][index])

    def test_persistence_rates_equal_the_exact_binomial_sums(self) -> None:
        """A bound below 0.1 means P(X <= held) < level for X ~ Bin(failures, 0.1); the sum runs over the failures."""
        record = json.loads((ROOT / "docs/evidence/measurement_sequence/screen-null.json").read_text(encoding="utf-8"))
        passed = {cell["cell"]: cell["passed"] for cell in record["cells"]}
        shots, level = 6 * 5600, 0.05 / 32
        for name, persistence in (("persistence_null", 0.1), ("persistence_healthy", 0.022)):
            rate = 0.0
            for failures in range(500, 850):
                held = -1
                while binom.cdf(held + 1, failures, 0.1) < level:
                    held += 1
                rate += binom.pmf(failures, shots, 0.02) * binom.cdf(held, failures, persistence)
            error = math.sqrt(max(rate * (1 - rate), 1e-6) / 20000)
            self.assertLess(abs(passed[name] / 20000 - rate), 4 * error, name)

    def test_healthy_reader_rates_follow_the_normal_law(self) -> None:
        """The estimate is normal about 0.0006 with the error of a pooled difference over three blocks."""
        record = json.loads((ROOT / "docs/evidence/measurement_sequence/screen-null.json").read_text(encoding="utf-8"))
        passed = {cell["cell"]: cell["passed"] for cell in record["cells"]}
        z = norm.isf(0.05 / 32)
        for readers in (12, 24):
            information = 0.0
            for m in (0.47, 0.31, 0.18):
                gain = (m - 0.0073) * (1 - m - 0.005) / (m * (1 - m))
                p = 0.006 + 0.0006 * gain * m
                information += gain**2 * 5600 * readers / 3 * m * (1 - m) / (p * (1 - p))
            error = 1 / math.sqrt(information)
            for amplitude in (1.59, 2.31):
                room = 0.0047 / amplitude - z * error
                rate = norm.cdf((room - 0.0006) / error) - norm.cdf((-room - 0.0006) / error) if room > 0 else 0.0
                self.assertLess(abs(passed[f"reader_{readers}_A{amplitude}_healthy"] / 20000 - rate), 0.08)


if __name__ == "__main__":
    unittest.main()
