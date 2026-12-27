"""Bounded checks of the carryover screen record: its self-test and a replay of one cell."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from types import ModuleType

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


if __name__ == "__main__":
    unittest.main()
