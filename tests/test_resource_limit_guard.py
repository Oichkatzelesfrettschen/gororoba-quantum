"""The guard of tests/conftest.py that fails a test phase or an import that ends with a changed resource limit.

It compares the limits at the end of each phase, so a change that the same phase undoes passes.

Each case runs pytest in a subprocess with the conftest loaded as a plugin, so the guard runs through pytest's own hook
dispatch. The limit lowered is the soft or the hard RLIMIT_NOFILE of the subprocess, which dies with it. The shell sets
its soft value to 256 first, so the hard value can fall alone.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent

LOWER = """
import resource

import pytest


def lower() -> None:
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    resource.setrlimit(resource.RLIMIT_NOFILE, (soft - 1, hard))
"""

# One offender a phase, each followed by a test that keeps its limits: it passes only if the guard reports one change
# once.
PHASES = (
    LOWER
    + """

@pytest.fixture
def lowered_in_setup() -> None:
    lower()


@pytest.fixture
def lowered_in_teardown():
    yield
    lower()


def test_setup(lowered_in_setup) -> None:
    pass


def test_after_setup() -> None:
    pass


def test_call() -> None:
    lower()


def test_after_call() -> None:
    pass


def test_teardown(lowered_in_teardown) -> None:
    pass


def test_after_teardown() -> None:
    pass


@pytest.mark.xfail(reason="an expected failure")
def test_xfail() -> None:
    lower()
    raise ValueError("expected")


def test_after_xfail() -> None:
    pass


def test_own_failure() -> None:
    lower()
    raise ValueError("the test's own failure")
"""
)


def run_probe(directory: Path, source: str) -> tuple[int, str]:
    (directory / "pytest.ini").write_text("[pytest]\n")
    (directory / "test_probe.py").write_text(source)
    command = [sys.executable, "-B", "-m", "pytest", "--disable-plugin-autoload", "-p", "conftest"]
    command += ["-p", "no:cacheprovider", "-p", "no:xdist", "-rA", "test_probe.py"]
    command = ["sh", "-c", 'ulimit -S -n 256 && exec "$@"', "sh", *command]
    environment = dict(os.environ, PYTHONPATH=str(TESTS), COLUMNS="200")
    environment.pop("PYTEST_ADDOPTS", None)
    done = subprocess.run(command, cwd=directory, env=environment, capture_output=True, text=True, check=False)
    return done.returncode, done.stdout + done.stderr


def test_the_guard_fails_the_test_and_phase_that_changed_a_limit_once(tmp_path: Path) -> None:
    status, output = run_probe(tmp_path, PHASES)
    outcomes = set(re.findall(r"^(PASSED|FAILED|ERROR|XFAIL|XPASS|SKIPPED) test_probe\.py::(\w+)", output, re.M))
    expected = {
        ("ERROR", "test_setup"),
        ("PASSED", "test_after_setup"),
        ("FAILED", "test_call"),
        ("PASSED", "test_after_call"),
        ("PASSED", "test_teardown"),
        ("ERROR", "test_teardown"),
        ("PASSED", "test_after_teardown"),
        ("FAILED", "test_xfail"),
        ("PASSED", "test_after_xfail"),
        ("FAILED", "test_own_failure"),
    }
    if status != 1 or outcomes != expected:
        raise AssertionError(f"status {status}, outcomes {sorted(outcomes)}:\n{output}")
    reports = {
        ("test_setup", "setup"),
        ("test_call", "call"),
        ("test_teardown", "teardown"),
        ("test_xfail", "call"),
        ("test_own_failure", "call"),
    }
    named = set(re.findall(r"test_probe\.py::(\w+) \((\w+)\) leaves changed resource limits", output))
    if named != reports or "RLIMIT_NOFILE" not in output:
        raise AssertionError(f"the guard named {sorted(named)}:\n{output}")
    if "ValueError: the test's own failure" not in output:
        raise AssertionError(f"the guard hides the failure of the test:\n{output}")


def test_the_guard_fails_the_module_that_changes_a_limit_at_import(tmp_path: Path) -> None:
    status, output = run_probe(tmp_path, LOWER + "\n\nlower()\n\n\ndef test_nothing() -> None:\n    pass\n")
    if status == 0 or "test_probe.py (collection) leaves changed resource limits" not in output:
        raise AssertionError(f"status {status}:\n{output}")


def test_the_guard_keeps_the_import_error_of_that_module(tmp_path: Path) -> None:
    status, output = run_probe(tmp_path, LOWER + '\n\nlower()\nraise ValueError("the import\'s own failure")\n')
    if status == 0 or "the import's own failure" not in output or "leaves changed resource limits" not in output:
        raise AssertionError(f"status {status}:\n{output}")


def test_the_guard_reports_a_lowered_hard_limit(tmp_path: Path) -> None:
    source = LOWER.replace("(soft - 1, hard)", "(soft, hard - 1)")
    source += "\n\ndef test_hard() -> None:\n    lower()\n\n\ndef test_after() -> None:\n    pass\n"
    status, output = run_probe(tmp_path, source)
    outcomes = set(re.findall(r"^(PASSED|FAILED) test_probe\.py::(\w+)", output, re.M))
    if status != 1 or outcomes != {("FAILED", "test_hard"), ("PASSED", "test_after")} or "RLIMIT_NOFILE" not in output:
        raise AssertionError(f"status {status}, outcomes {sorted(outcomes)}:\n{output}")
