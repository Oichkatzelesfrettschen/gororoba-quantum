from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/tess-tglc-star-model"
sys.path.insert(0, str(EVIDENCE))

import fs4_v2_scale_check as check  # noqa: E402


class Fs4V2ScaleCheck(unittest.TestCase):
    def test_the_control_separates_a_core_free_sample_from_a_core_driven_one(self) -> None:
        self.assertEqual(check.evaluate(*check.synthetic(core_matters=False))["p_core"], "holds")
        self.assertEqual(check.evaluate(*check.synthetic(core_matters=True))["p_core"], "against")

    def test_the_retained_tables_give_the_committed_record(self) -> None:
        result = check.evaluate(check.read(check.FORCED), {ccd: check.read(path) for ccd, path in check.FLUX.items()})
        committed = json.loads((EVIDENCE / "fs4-v2-scale-check.json").read_text())
        self.assertEqual(result, committed)
        self.assertEqual(committed["p_core"], "holds")
        self.assertTrue(committed["v1_deep_inside_registered_range"])


if __name__ == "__main__":
    unittest.main()
