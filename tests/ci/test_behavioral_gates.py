"""The behavioral suite's gates partition tests/: each test runs on exactly one of them.

core-615 runs pytest over tests/ and ignores the paths its sibling gates run, so a new test module joins
core-615 until a measurement moves it. The tests that the conftest marks runner_image leave core-615 for
core-runner-image-tests, and the other tests of their modules stay. Each core-behavior-NN gate runs a
list of paths that core-615 ignores, and no path appears on two gates; the in-process CLI modules are
the ignored paths whose group gates tests/ci/test_self_test_gates.py checks.
"""

from __future__ import annotations

import re
import runpy
import shlex
import subprocess
import sys
from pathlib import Path

import manifest
import pytest

pytestmark = pytest.mark.audit

ROOT = Path(__file__).resolve().parents[2]
# The call-time budget belongs to the pull-request lane: on a loaded host it would fail these on-demand gates by itself.
PREFIX = 'GOROROBA_TEST_CALL_SECONDS=0 "$PYTHON" -B -W error -m pytest -n auto --dist loadgroup --durations=15 '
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


def listed_image_tests() -> frozenset[str]:
    return runpy.run_path(str(ROOT / "tests" / "platform_expectations.py"))["RUNNER_IMAGE"]


def check_image_gate(manifest: dict[str, dict[str, str]], listed: frozenset[str]) -> None:
    """Fail unless the image gate runs the files of listed from the root and core-615 leaves them their other tests."""
    gate = manifest["core-runner-image-tests"]
    command = shlex.split(gate["cmd"])
    if gate["cwd"] != "." or len(command) != 5:
        raise AssertionError(f"the gate is one command run from the root: {gate['cwd']!r}, {command}")
    if command[:4] != ["sh", "ci/runner_image.sh", "sh", "-c"] or not command[4].startswith(IMAGE_PREFIX):
        raise AssertionError(f"the gate runs pytest inside the runner image: {command}")
    files = shlex.split(command[4][len(IMAGE_PREFIX) :])
    if files != sorted({nodeid.partition("::")[0] for nodeid in listed}):
        raise AssertionError(f"the image gate and RUNNER_IMAGE name different files: {files}")
    targets = [arg.removeprefix("--ignore=") for arg in arguments(manifest["core-615"])[2:-1]]
    ignored = {module for target in targets for module in module_paths(target)}
    if ignored & set(files):
        raise AssertionError(f"core-615 ignores the unmarked tests of {sorted(ignored & set(files))}")
    for name, other in manifest.items():
        if name in ("core-615", "core-runner-image-tests"):
            continue
        if reaches_image_tests(other["cmd"], files):
            raise AssertionError(f"{name} runs tests that belong to the image gate or to core-615")


def reaches_image_tests(command: str, files: list[str]) -> bool:
    """Whether a pytest command names a file of files, selects the runner-image mark, or runs a directory that holds one
    without a marker expression that leaves the mark or the audit mark of these tests out."""
    words = re.split(r"[\s'\"]+", command)
    if any(file in command for file in files) or re.search(
        r"-m\s*['\"]?[^'\"]*(?<!not )\brunner_image\b(?!\.)", command
    ):
        return True
    left_out = re.search(r"-m\s*(['\"])not (audit|runner_image)( and not \w+)*\1", command)
    if "pytest" not in words or left_out:
        return False
    options = {word.removeprefix("--ignore=").rstrip("/") for word in words if word.startswith("--ignore=")}
    targets = {word.partition("::")[0].removeprefix("./").rstrip("/") for word in words[words.index("pytest") + 1 :]}
    targets = {word for word in targets if word == "." or word == "tests" or word.startswith("tests/")} or {"."}
    kept = [file for file in files if not options & {str(parent) for parent in Path(file).parents}]
    return any(target == "." or Path(target) in Path(file).parents for target in targets for file in kept)


def image_tests_in_workflows(root: Path, listed: frozenset[str]) -> list[str]:
    """The workflows and lane scripts with a line that reaches a test of listed. A marker expression held in a variable
    is read where the script assigns it."""
    files = sorted({nodeid.partition("::")[0] for nodeid in listed})
    workflows = root / ".github" / "workflows"
    found = []
    for lane in [*sorted((*workflows.glob("*.yml"), *workflows.glob("*.yaml"))), root / "ci" / "pr_checks.sh"]:
        text = lane.read_text(encoding="utf-8").replace("\\\n", " ")
        held = re.findall(r"\bdeselect=(\S.*)", text)
        for line in text.splitlines():
            if line.lstrip().startswith(("#", "- name:", "name:")):
                continue
            commands = [line.replace('"$deselect"', value) for value in held] or [line]
            if any(reaches_image_tests(command, files) for command in commands):
                found.append(lane.name)
                break
    return found


def literal_image_marks(tests: Path) -> list[str]:
    """The files under tests, other than its conftest.py, that write the runner-image mark themselves."""
    return sorted(
        str(path.relative_to(tests))
        for path in tests.rglob("*.py")
        if path != tests / "conftest.py" and re.search(r"mark\s*\.\s*runner_image", path.read_text(encoding="utf-8"))
    )


def test_the_image_gate_runs_exactly_what_core_615_deselects() -> None:
    check_image_gate(gates(), listed_image_tests())


@pytest.mark.parametrize(
    "tail",
    (
        "tests/scripts/test_belenos_suppression_case.py",
        "-m runner_image tests",
        "-m audit tests",
        "tests",
        "./tests/",
        "tests/scripts",
        "-q",
        "-m 'not audit or audit' tests",
    ),
)
def test_a_second_gate_for_the_image_tests_fails(tail: str) -> None:
    manifest = gates()
    manifest["core-999"] = {"name": "core-999", "cwd": ".", "cmd": f'"$PYTHON" -B -m pytest {tail}'}
    with pytest.raises(AssertionError, match="core-999 runs tests"):
        check_image_gate(manifest, listed_image_tests())


@pytest.mark.parametrize("tail", ("-m 'not audit' tests", "-m 'not runner_image' tests", "tests/ci"))
def test_a_second_gate_that_leaves_the_image_tests_out_passes(tail: str) -> None:
    manifest = gates()
    manifest["core-999"] = {"name": "core-999", "cwd": ".", "cmd": f'"$PYTHON" -B -m pytest {tail}'}
    check_image_gate(manifest, listed_image_tests())


def test_no_workflow_names_an_image_test(tmp_path: Path) -> None:
    listed = listed_image_tests()
    if found := image_tests_in_workflows(ROOT, listed):
        raise AssertionError(f"these lanes run image tests outside the image: {found}")
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / "ci").mkdir()
    (tmp_path / "ci" / "pr_checks.sh").write_text("", encoding="utf-8")
    planted = min(listed).partition("::")[0]
    lane = tmp_path / ".github" / "workflows" / "planted.yaml"
    for tail in (planted, "-m runner_image tests", "-m audit tests", "tests"):
        lane.write_text(f"run: pytest {tail}\n", encoding="utf-8")
        if image_tests_in_workflows(tmp_path, listed) != ["planted.yaml"]:
            raise AssertionError(f"a planted lane passed: {tail}")


def test_an_image_test_under_an_ignored_directory_fails() -> None:
    manifest, listed = gates(), listed_image_tests() | {"tests/ci/test_pins.py::test_resolve_current"}
    gate = manifest["core-runner-image-tests"]
    command = shlex.split(gate["cmd"])
    files = sorted({nodeid.partition("::")[0] for nodeid in listed})
    command[4] = IMAGE_PREFIX + shlex.join(files)
    manifest["core-runner-image-tests"] = dict(gate, cmd=shlex.join(command))
    with pytest.raises(AssertionError, match="core-615 ignores"):
        check_image_gate(manifest, listed)


@pytest.mark.parametrize("field, value", (("cwd", "scripts"), ("cmd", " extra_argument")))
def test_a_changed_image_gate_command_fails(field: str, value: str) -> None:
    manifest = gates()
    gate = manifest["core-runner-image-tests"]
    changed = gate["cmd"] + value if field == "cmd" else value
    manifest["core-runner-image-tests"] = dict(gate, **{field: changed})
    with pytest.raises(AssertionError, match="one command run from the root"):
        check_image_gate(manifest, listed_image_tests())


def test_the_image_tests_are_audit_tests() -> None:
    listed = listed_image_tests()
    command = [sys.executable, "-B", "-m", "pytest", "--collect-only", "-q", "-p", "no:xdist"]
    command += ["-m", "runner_image and audit", *sorted({nodeid.partition("::")[0] for nodeid in listed})]
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    collected = {line for line in done.stdout.splitlines() if "::" in line}
    if done.returncode != 0 or collected != listed:
        raise AssertionError(f"not audit tests: {sorted(listed - collected)}\n{done.stdout}{done.stderr}")


def test_only_conftest_writes_the_image_mark(tmp_path: Path) -> None:
    if found := literal_image_marks(ROOT / "tests"):
        raise AssertionError(f"RUNNER_IMAGE of tests/platform_expectations.py names these tests instead: {found}")
    (tmp_path / "test_planted.py").write_text("@pytest.mark." + "runner_image\n", encoding="utf-8")
    if literal_image_marks(tmp_path) != ["test_planted.py"]:
        raise AssertionError("a planted mark passed")
