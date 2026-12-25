"""Tests of the profile reader behind the 8-bit residency record: its two conditions can fail."""

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/tess-tglc-star-model"
sys.path.insert(0, str(EVIDENCE))

import blind_s19_ccd3_int8_profiles as profiles  # noqa: E402

RETAINED = EVIDENCE / "blind-s19-ccd3-int8-l2-residency-profiles-rtx4070ti.json"


class ResidencyConditions(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(RETAINED.read_text(encoding="utf-8"))

    def verdict(self, data):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            path = Path(d) / "profiles.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return profiles.main([str(path)])

    def test_the_retained_profiles_meet_both_conditions(self):
        self.assertEqual(self.verdict(self.data), 0)

    def test_more_dram_bytes_or_a_second_kernel_fail(self):
        more = copy.deepcopy(self.data)
        more["2600-2048"]["metrics"][profiles.DRAM[0]]["value"] = 0.26 * 5_949_617_664 / 64
        self.assertEqual(self.verdict(more), 1)
        other = copy.deepcopy(self.data)
        other["1500-2048"]["kernel"] = "another kernel"
        self.assertEqual(self.verdict(other), 1)

    def test_a_file_with_two_launches_or_none_raises(self):
        head = '"ID","Kernel Name","Metric Name","Metric Unit","Metric Value"\n'
        for body in ("", '"0","k","m","byte","1,024"\n"1","k","m","byte","2"\n'):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "p.csv"
                path.write_text("==PROF== note\n" + head + body, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "expected 1"):
                    profiles.read_profile(path)


if __name__ == "__main__":
    unittest.main()
