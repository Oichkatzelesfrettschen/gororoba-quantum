"""The behavioral suite's gates partition tests/: each test module runs on exactly one of them.

core-615 runs pytest over tests/ and ignores the paths its sibling gates run, so a new test module joins
core-615 until a measurement moves it. Each core-behavior-NN gate runs a list of paths that core-615
ignores, and no path appears on two gates; the in-process CLI modules are the ignored paths whose
group gates tests/ci/test_self_test_gates.py checks.
"""

from __future__ import annotations

import re
import runpy
import shlex
from pathlib import Path

import manifest
import pytest

pytestmark = pytest.mark.audit

ROOT = Path(__file__).resolve().parents[2]
PREFIX = '"$PYTHON" -B -W error -m pytest -n auto --dist loadgroup --durations=15 '
GROUPED = ("tests/test_cli_self_tests.py", "tests/test_cli_record_checks.py")
SPLIT = re.compile(r"core-behavior-\d\d")
IMAGE_PREFIX = '"$PYTHON" -B -W error -m pytest -p no:cacheprovider --durations=15 -m runner_image '
DESELECT = ["-m", "not runner_image"]


def gates() -> dict[str, dict[str, str]]:
    return {gate["name"]: gate for gate in manifest.gates(ROOT)}


def arguments(gate: dict[str, str]) -> list[str]:
    if not gate["cmd"].startswith(PREFIX) or gate.get("workers") != "all" or gate["cwd"] != ".":
        raise AssertionError(f"{gate['name']}: a behavioral gate runs {PREFIX!r} from the root on all workers")
    return shlex.split(gate["cmd"][len(PREFIX) :])


def module_paths(target: str) -> set[str]:
    path = ROOT / target
    if path.is_dir():
        return {str(p.relative_to(ROOT)) for p in path.rglob("test_*.py")}
    if not path.is_file() or not path.name.startswith("test_"):
        raise AssertionError(f"{target} is not a test module or directory")
    return {target}


def test_split_gates_run_exactly_what_core_615_ignores() -> None:
    manifest = gates()
    suite = arguments(manifest["core-615"])
    if suite[:2] != DESELECT:
        raise AssertionError(f"core-615 deselects the runner-image tests: {suite[:2]}")
    suite = suite[2:]
    if suite[-1] != "tests" or not all(arg.startswith("--ignore=") for arg in suite[:-1]):
        raise AssertionError(f"core-615 runs tests/ with --ignore paths only: {suite}")
    ignored = [arg.removeprefix("--ignore=") for arg in suite[:-1]]
    if not set(GROUPED) <= set(ignored):
        raise AssertionError(f"core-615 must ignore {GROUPED}")
    owners: dict[str, list[str]] = {}
    for name, gate in manifest.items():
        if SPLIT.fullmatch(name) is None:
            continue
        targets = arguments(gate)
        if not targets or any(target.startswith("-") for target in targets):
            raise AssertionError(f"{name}: a split gate names only test paths: {targets}")
        for target in targets:
            owners.setdefault(target, []).append(name)
    shared = {target: names for target, names in owners.items() if len(names) > 1}
    if shared:
        raise AssertionError(f"paths on more than one split gate: {shared}")
    if set(owners) != set(ignored) - set(GROUPED):
        raise AssertionError(
            f"core-615 ignores {sorted(set(ignored) - set(GROUPED) - set(owners))} that no split gate runs; "
            f"split gates run {sorted(set(owners) - set(ignored))} that core-615 also runs"
        )
    # Overlapping targets (a directory and a module inside it) would run a module twice.
    seen: dict[str, str] = {}
    for target in [*GROUPED, *owners]:
        for module in module_paths(target):
            if module in seen:
                raise AssertionError(f"{module} runs under both {seen[module]} and {target}")
            seen[module] = target


def test_the_image_gate_runs_exactly_what_core_615_deselects() -> None:
    manifest = gates()
    command = shlex.split(manifest["core-runner-image-tests"]["cmd"])
    if command[:4] != ["sh", "ci/runner_image.sh", "sh", "-c"] or not command[4].startswith(IMAGE_PREFIX):
        raise AssertionError(f"the gate runs pytest inside the runner image: {command}")
    files = shlex.split(command[4][len(IMAGE_PREFIX) :])
    listed = runpy.run_path(str(ROOT / "tests" / "platform_expectations.py"))["RUNNER_IMAGE"]
    if files != sorted({nodeid.partition("::")[0] for nodeid in listed}):
        raise AssertionError(f"the image gate and RUNNER_IMAGE name different files: {files}")
    ignored = {arg.removeprefix("--ignore=") for arg in arguments(manifest["core-615"])[2:-1]}
    if ignored & set(files):
        raise AssertionError(f"core-615 ignores the unmarked tests of {sorted(ignored & set(files))}")
