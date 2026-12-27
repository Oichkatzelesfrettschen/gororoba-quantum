"""Bounded checks of the q147 read-gap power record: its self-test and a replay of one cell."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from types import ModuleType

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


if __name__ == "__main__":
    unittest.main()
