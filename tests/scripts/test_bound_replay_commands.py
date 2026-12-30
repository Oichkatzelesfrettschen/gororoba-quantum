"""Bounded checks of the scripts whose record replays run on demand from test files that a record binds by sha256."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import qi_tuna_destination_prefix as prefix

ROOT = Path(__file__).resolve().parents[2]


def run(script: str, *args: str) -> int:
    command = [sys.executable, *args[:-2], str(ROOT / "scripts" / script), *args[-2:]]
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False).returncode


@pytest.mark.parametrize(
    "script", ["qi_tuna_joint_algebra.py", "qi_tuna_joint_response.py", "qi_tuna_early_label_maps.py"]
)
def test_a_written_record_checks_and_is_neither_replaced_nor_accepted_when_changed(script: str, tmp_path: Path) -> None:
    written = tmp_path / "record.json"
    if run(script, "--out", str(written)) != 0:
        raise AssertionError("no record was written")
    first = written.read_bytes()
    if [run(script, "--check", str(written)), run(script, "-O", "--check", str(written))] != [0, 0]:
        raise AssertionError("a written record fails its own check")
    if run(script, "--out", str(written)) == 0 or written.read_bytes() != first:
        raise AssertionError("an existing record was replaced")
    record = json.loads(first)
    for changed in (first + b" ", json.dumps({**record, "cases": {}}, indent=2, sort_keys=True).encode() + b"\n"):
        written.write_bytes(changed)
        if run(script, "--check", str(written)) == 0:
            raise AssertionError("a changed record passed the check")


def test_an_incomplete_acquisition_keeps_its_refusal_and_its_counts() -> None:
    held = ROOT / "results/quantum_inspire/runs/2026-10-27T194754Z-tuna-destination-response"
    primary, counts = prefix.analyze(held), prefix.replay(held)
    if (
        primary["outcome"] != "implementation route unavailable"
        or counts["statistical_acceptance_admitted"] is not False
    ):
        raise AssertionError((primary["outcome"], counts["statistical_acceptance_admitted"]))
    if counts["primary_case_outcome"] != primary["outcome"] or counts["shots_total"] != 4096 * len(counts["jobs"]):
        raise AssertionError((counts["primary_case_outcome"], counts["shots_total"], len(counts["jobs"])))
