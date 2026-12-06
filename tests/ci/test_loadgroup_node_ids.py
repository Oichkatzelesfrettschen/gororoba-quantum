"""--dist loadgroup keeps an xdist_group on one worker (issue 1011).

Under pytest 9.2.0 with pytest-xdist 3.8.0 the group suffix never reached the node ID, so a grouped module spread
over every worker; tests/conftest.py's LoadGroupNodeIds restores it. The check runs the four-test probe module on
two workers and reads which worker ran each test.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PROBE = "tests/ci/loadgroup/test_grouped_probe.py"


def test_a_group_runs_on_one_worker_with_the_suffixed_node_id() -> None:
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-n", "2", "--dist", "loadgroup", "-v", "-rA", "-p", "no:cacheprovider", PROBE],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(result.stdout + result.stderr)
    ran = re.findall(r"\[(gw\d+)\][^\n]*PASSED[^\n]*?(test_member\[\d\]@loadgroup_probe)", result.stdout)
    ran += re.findall(r"(test_member\[\d\]@loadgroup_probe)[^\n]*PASSED[^\n]*?\[(gw\d+)\]", result.stdout)
    if len(ran) != 4:
        pytest.fail(f"expected four suffixed probe tests, found {len(ran)}:\n{result.stdout}")
    workers = {pair[0] if pair[0].startswith("gw") else pair[1] for pair in ran}
    # The -rA summary rebuilds each ID from its NodeId fields; a suffix parsed into the params adds a "]".
    if "@loadgroup_probe]" in result.stdout:
        pytest.fail(f"a suffixed ID lost its structure:\n{result.stdout}")
    if len(workers) != 1:
        pytest.fail(f"the group ran on {sorted(workers)}:\n{result.stdout}")
