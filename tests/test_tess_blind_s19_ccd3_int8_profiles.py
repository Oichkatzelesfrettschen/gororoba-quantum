"""Tests of the profile reader behind the 8-bit residency record: its two conditions can fail."""

import contextlib
import copy
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/tess-tglc-star-model"
sys.path.insert(0, str(EVIDENCE))

import blind_s19_ccd3_int8_profiles as profiles  # noqa: E402

RETAINED = EVIDENCE / "blind-s19-ccd3-int8-l2-residency-profiles-rtx4070ti.json"
CSV_FILES = EVIDENCE / "blind-s19-ccd3-int8-l2-residency-profiles"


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

    def test_csv_files_give_the_counters_they_hold(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            for name, profile in self.data.items():
                lines = ["==PROF== a line of the tool", '"ID","Kernel Name","Metric Name","Metric Unit","Metric Value"']
                lines += [
                    f'"0","{profile["kernel"]}","{metric}","{entry["unit"]}","{entry["value"]:,}"'
                    for metric, entry in profile["metrics"].items()
                ]
                (Path(d) / f"p{name}.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertEqual(profiles.main([d, str(Path(d) / "out.json")]), 0)
            got = json.loads((Path(d) / "out.json").read_text(encoding="utf-8"))
            for name, profile in self.data.items():
                digest = hashlib.sha256((Path(d) / f"p{name}.csv").read_bytes()).hexdigest()
                self.assertEqual(got[name], {**profile, "csv_sha256": digest})
            again = Path(d) / "p1500-2048.csv"
            again.write_text(again.read_text(encoding="utf-8") + lines[-1] + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "appears twice"):
                profiles.read_profile(again)

    @pytest.mark.audit
    def test_the_csv_files_give_the_retained_counters(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            out = Path(d) / "out.json"
            self.assertEqual(profiles.main([str(CSV_FILES), str(out)]), 0)
            self.assertEqual(out.read_bytes(), RETAINED.read_bytes())

    def test_more_dram_bytes_at_either_clock_or_a_second_kernel_fail(self):
        for name, metric, large in (("1500", 1, 8_992_640_128), ("2600", 0, 5_949_617_664)):
            more = copy.deepcopy(self.data)
            more[f"{name}-2048"]["metrics"][profiles.DRAM[metric]]["value"] = 0.26 * large / 64
            self.assertEqual(self.verdict(more), 1)
        other = copy.deepcopy(self.data)
        other["1500-2048"]["kernel"] += " variant"
        self.assertEqual(self.verdict(other), 1)

    def test_an_input_that_is_no_profile_set_raises(self):
        dram = self.data["2600-2048"]["metrics"][profiles.DRAM[0]]
        for key, value in (("value", float("nan")), ("value", 0.0), ("value", -1e9), ("unit", "Gbyte")):
            bad = copy.deepcopy(self.data)
            bad["2600-2048"]["metrics"][profiles.DRAM[0]] = {**dram, key: value}
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.verdict(bad)
        unnamed = {k: {**p, "kernel": ""} for k, p in self.data.items()}
        copied = {**self.data, "2600-2048": self.data["1500-2048"]}
        relocked = {**self.data, "2600-2048": {**self.data["1500-2048"], "csv_sha256": "0"}}
        partial = {k: p for k, p in self.data.items() if k != "1500-8192"}
        for bad in (unnamed, copied, relocked, partial):
            with self.assertRaises(ValueError):
                self.verdict(bad)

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
