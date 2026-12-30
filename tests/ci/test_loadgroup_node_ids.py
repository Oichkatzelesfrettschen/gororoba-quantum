"""--dist loadgroup keeps an xdist_group on one worker (issue 1011).

pytest-xdist 3.8.0 wrote the group into the node ID, which pytest 9.2.0 no longer reads, so a grouped module spread
over every worker. From 3.9.0 a worker sends the group names beside the IDs. The check runs the four-test probe
module on two workers and reads which worker ran each test.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PROBE = "tests/ci/loadgroup/test_grouped_probe.py"


def test_a_group_runs_on_one_worker() -> None:
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-n", "2", "--dist", "loadgroup", "-v", "-p", "no:cacheprovider", PROBE],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(result.stdout + result.stderr)
    ran = re.findall(r"\[(gw\d+)\][^\n]*PASSED[^\n]*?(test_member\[\d\])", result.stdout)
    ran += re.findall(r"(test_member\[\d\])[^\n]*PASSED[^\n]*?\[(gw\d+)\]", result.stdout)
    if len(ran) != 4:
        pytest.fail(f"expected four probe tests, found {len(ran)}:\n{result.stdout}")
    workers = {pair[0] if pair[0].startswith("gw") else pair[1] for pair in ran}
    if len(workers) != 1:
        pytest.fail(f"the group ran on {sorted(workers)}:\n{result.stdout}")
