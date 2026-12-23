from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from typing import cast

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/tess-tglc-star-model"
sys.path.insert(0, str(EVIDENCE))

import fs4_v2_scale_check as check  # noqa: E402


class Fs4V2ScaleCheck(unittest.TestCase):
    def test_the_control_separates_a_core_free_sample_from_a_core_driven_one(self) -> None:
        self.assertEqual(check.evaluate(*check.synthetic(core_matters=False))["p_core"], "holds")
        self.assertEqual(check.evaluate(*check.synthetic(core_matters=True))["p_core"], "against")

    def test_the_reading_is_the_stated_truth_table(self) -> None:
        self.assertEqual(check.reading(True, True), "holds")
        self.assertEqual(check.reading(False, False), "against")
        self.assertEqual(check.reading(True, False), "mixed")
        self.assertEqual(check.reading(False, True), "mixed")

    def test_a_core_under_two_copies_and_a_blank_peak_are_counted(self) -> None:
        forced, flux = check.synthetic(core_matters=False)
        flux["4"] = [r for r in flux["4"] if not (r["column"] == "45" and r["factor_of_WD81_flux"] == "2.0")]
        flux["3"][2]["peak_score"] = ""
        result = check.evaluate(forced, flux)
        ccd4 = cast(dict[str, object], result["ccd4"])
        ccd3 = cast(dict[str, object], result["ccd3"])
        self.assertEqual(ccd4["cores_under_two_copies"], 1)
        self.assertEqual(ccd4["scored_without_core_response"], 1)
        self.assertEqual(ccd4["fit_without_core_response"], 1)
        self.assertEqual(ccd3["blank_peaks"], 1)
        self.assertEqual(ccd3["cores_under_two_copies"], 1)

    def test_a_ccd_with_no_scored_body_is_refused(self) -> None:
        forced, flux = check.synthetic(core_matters=False)
        with self.assertRaises(ValueError):
            check.evaluate([r for r in forced if r["ccd"] != "3"], flux)

    def test_the_retained_tables_give_the_committed_record(self) -> None:
        result = check.evaluate(check.read(check.FORCED), {ccd: check.read(path) for ccd, path in check.FLUX.items()})
        committed = json.loads((EVIDENCE / "fs4-v2-scale-check.json").read_text())
        self.assertEqual(result, committed)
        self.assertEqual(committed["p_core"], "holds")
        self.assertTrue(committed["v1_deep_inside_registered_range"])


if __name__ == "__main__":
    unittest.main()
