"""Session setup for the behavioral suite.

Modules under ci/, gororoba_quantum/ and scripts/ import their siblings by
bare name (``import run_gates``), as they do when run as scripts, so the
three directories lead sys.path; no basename repeats across them.

``-n auto`` sizes the xdist pool by parallel.workers(): the affinity and cgroup
quota bound, capped by GOROROBA_WORKERS, which ci/run_gates.py sets to the
gate's allocation for a ``"workers": "all"`` gate, and by AUTO_WORKER_CAP. Each test process then runs
in one slot (GOROROBA_WORKERS=1), the environment of the ordinary gates the
tests replace, so a test's own pools never multiply the outer allocation.
"""

from __future__ import annotations

import importlib.util
import os
import platform
import resource
import subprocess
import sys
from collections.abc import Callable, Generator, Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ci"))
sys.path.insert(1, str(ROOT / "gororoba_quantum"))
sys.path.insert(2, str(ROOT / "scripts"))

import runner_profile  # noqa: E402

import math_sources  # noqa: E402
import parallel  # noqa: E402

PLATFORM = f"{sys.platform}-{platform.machine()}"


def _platform_expectations() -> tuple[dict[str, tuple[frozenset[str], str]], frozenset[str]]:
    """EXPECTED and RUNNER_IMAGE of tests/platform_expectations.py, loaded by path: --import-mode=importlib keeps
    tests/ off sys.path."""
    spec = importlib.util.spec_from_file_location(
        "platform_expectations", Path(__file__).with_name("platform_expectations.py")
    )
    if spec is None or spec.loader is None:
        raise ImportError("tests/platform_expectations.py has no loader")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.EXPECTED, module.RUNNER_IMAGE


EXPECTED, RUNNER_IMAGE = _platform_expectations()

# Tests that replay a whole retained result, in files whose bytes a retained record binds by sha256: a decorator would
# change those bytes, so the audit mark comes from here.
TUNA = "tests/scripts/test_qi_tuna"
BOUND_REPLAYS = frozenset(
    {
        f"{TUNA}_destination_prefix.py::test_retained_deadline_prefix_replays",
        f"{TUNA}_early_label_maps.py::test_each_retained_map_score_matches_scalar_reconstruction",
        f"{TUNA}_early_label_maps.py::test_record_replay_rejects_mutation_and_existing_output",
        f"{TUNA}_joint_algebra.py::test_retained_package_analysis_is_exact_and_exclusive",
        f"{TUNA}_joint_response.py::test_all_retained_parities_distances_and_uncertainty_replay_independently",
        f"{TUNA}_joint_response.py::test_retained_replay_checks_exact_bytes_and_refuses_overwrite",
        f"{TUNA}_qualification.py::test_retained_hardware_refusal_replays",
        "tests/scripts/test_cataldo_growth_times.py::test_rows_of_the_printed_values_equal_the_record",
    }
)


# 32 workers on a 32-thread host slowed the two tglc fit_cube timing tests from 2 s to 32 s against a 10 s budget
# through CPU contention alone; 8 workers keep a timing test's own cores free.
AUTO_WORKER_CAP = 8


# Optional: a session with -p no:xdist has no specification for this hook.
@pytest.hookimpl(optionalhook=True)
def pytest_xdist_auto_num_workers(config: pytest.Config) -> int:
    return min(AUTO_WORKER_CAP, parallel.workers())


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Mark each test tests/platform_expectations.py lists for this platform as a strict expected failure, each of
    BOUND_REPLAYS as an audit test and each of its RUNNER_IMAGE as an audit test with runner_image.

    The hook runs before -k and -m deselect anything, so a listed ID whose file is gone, or was collected without that
    test (renamed, removed or mistyped), stops the session instead of losing its marker in silence. A file named with
    a single test (an argument holding "::") is collected in part and skips the second check."""
    collected = {item.nodeid for item in items}
    partial = {Path(str(argument).partition("::")[0]).name for argument in config.args if "::" in str(argument)}
    files = {name for nodeid in collected if Path(name := nodeid.partition("::")[0]).name not in partial}
    lists = (("platform_expectations.py", {*EXPECTED, *RUNNER_IMAGE}), ("conftest.py", BOUND_REPLAYS))
    for source, names in lists:
        listed = {name: name.partition("::")[0] for name in names if name not in collected}
        stale = sorted(name for name, file in listed.items() if file in files or not (ROOT / file).is_file())
        if stale:
            raise pytest.UsageError(f"tests/{source} names tests that do not exist: {stale}")
    for item in items:
        expected = EXPECTED.get(item.nodeid)
        if expected is not None and PLATFORM in expected[0]:
            item.add_marker(pytest.mark.xfail(strict=True, reason=f"{PLATFORM}: {expected[1]}"))
        if item.nodeid in BOUND_REPLAYS:
            item.add_marker(pytest.mark.audit)
        if item.nodeid in RUNNER_IMAGE:
            item.add_marker(pytest.mark.runner_image)
            item.add_marker(pytest.mark.audit)


def pytest_configure(config: pytest.Config) -> None:
    # xdist resolves -n auto before configure, so the pool size reads the
    # caller's cap and the workers it spawns inherit the one-slot setting.
    os.environ["GOROROBA_WORKERS"] = "1"
    create_perceval_data_directory()


def create_perceval_data_directory() -> None:
    """Create Perceval's persistent-data directory before xdist spawns its workers.

    perceval.utils.persistent_data.PersistentData tests os.path.exists and then calls os.makedirs on import, and
    reports the FileExistsError of a worker that loses that race as a UserWarning, which filterwarnings = error
    turns into a failure. A directory that already exists leaves every worker's import nothing to create. Importing
    perceval also creates the sub-directory perceval.runtime.legacy.job_group.JGRP_DIR_NAME the same way, so it is
    created here too.
    """
    configured = os.environ.get("PCVL_PERSISTENT_PATH")
    if configured:
        root = Path(configured)
    else:
        try:
            from platformdirs import PlatformDirs
        except ImportError:
            return  # without platformdirs no Perceval is installed to import
        root = Path(PlatformDirs("perceval-quandela", "quandela").user_data_dir)
    (root / "job_group").mkdir(parents=True, exist_ok=True)


LIMITS = {name: getattr(resource, name) for name in dir(resource) if name.startswith("RLIMIT_")}


def _limits() -> dict[str, tuple[int, int]]:
    return {name: resource.getrlimit(number) for name, number in LIMITS.items()}


# The limits of this process before pytest imports a test module, then as of the last change the guard reported.
_held_limits = _limits()


def _limit_change(subject: str) -> str | None:
    """The message naming subject when the limits differ from the held ones, which then become the held ones, so that
    one change is reported once.

    A lowered hard limit outlives its test, and no unprivileged process can raise it, so each later test of the same
    worker runs under it: a cap on the address space fails their allocations, far from its cause."""
    global _held_limits
    now = _limits()
    changed = {name: (_held_limits[name], value) for name, value in now.items() if value != _held_limits[name]}
    _held_limits = now
    if not changed:
        return None
    return f"{subject} leaves changed resource limits, (soft, hard) before and now: {changed}"


@pytest.fixture(scope="session")
def gnu_time() -> None:
    """Skip a test that runs a program under /usr/bin/time -v where GNU time (package time) is not installed."""
    program = "/usr/bin/time"
    if (
        not Path(program).exists()
        or subprocess.run([program, "-v", "true"], capture_output=True, check=False).returncode
    ):
        pytest.skip(f"{program} does not take -v (GNU time is not installed)")


@pytest.hookimpl(wrapper=True)
def pytest_make_collect_report(
    collector: pytest.Collector,
) -> Generator[None, pytest.CollectReport, pytest.CollectReport]:
    """Fail the collection of the module whose import changes a resource limit."""
    report = yield
    message = _limit_change(f"{collector.nodeid} (collection)")
    if message is not None:
        report.longrepr = f"{report.longrepr}\n{message}" if report.failed else message
        report.outcome = "failed"
    return report


# The call phase of a test outside the audit marker targets this many seconds
# and fails only past CALL_BUDGET_TOLERANCE times it, so hosted-runner jitter
# around the target never fails a pull request. The hosted pull-request runner
# measures about twice the build host's time. GOROROBA_TEST_CALL_SECONDS
# replaces the target on a contended host; 0 lifts the bound. A CI job that
# ran ci/runner_profile.py scales the target by its runner's speed factor,
# since hosted runners of one label differ in per-core speed by up to twice.
CALL_BUDGET_SECONDS = float(os.environ.get("GOROROBA_TEST_CALL_SECONDS", "10")) * runner_profile.speed_factor(
    os.environ.get("GOROROBA_RUNNER_CALIBRATION_SECONDS")
)
CALL_BUDGET_TOLERANCE = 1.5


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[None]
) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    """Fail a call over its time budget, and the phase of a test that ends with a changed resource limit of its process.

    The verdict is set on the report, so it covers setup, call and teardown, and an xfail mark does not absorb it."""
    report = yield
    if (
        call.when == "call"
        and report.passed
        and CALL_BUDGET_SECONDS > 0
        and call.duration > CALL_BUDGET_SECONDS * CALL_BUDGET_TOLERANCE
        and item.get_closest_marker("audit") is None
    ):
        report.outcome = "failed"
        report.longrepr = (
            f"{item.nodeid} took {call.duration:.2f} s, over {CALL_BUDGET_TOLERANCE:g} times the"
            f" {CALL_BUDGET_SECONDS:.1f} s pull-request budget:"
            " shrink its input or mark it audit with a small unmarked counterpart"
        )
    message = _limit_change(f"{item.nodeid} ({call.when})")
    if message is not None:
        if report.failed:
            report.sections.append(("resource limits", message))
        else:
            report.outcome = "failed"
            report.longrepr = message
            if hasattr(report, "wasxfail"):
                del report.wasxfail
    return report


class PoolSpy:
    """What a test with forced_pool ran through parallel.ordered_map: the (callable class, item count) of each map
    and the pool sizes that were requested from the executor."""

    def __init__(self) -> None:
        self.maps: list[tuple[str, int]] = []
        self.pools: list[int] = []


@pytest.fixture
def forced_pool(monkeypatch: pytest.MonkeyPatch) -> PoolSpy:
    """Send every parallel.ordered_map through the spawned process pool, whatever its size.

    Each test runs in one CPU slot (pytest_configure sets GOROROBA_WORKERS=1) and the committed pathion series are
    below parallel.MIN_PARALLEL_ITEMS, so their maps run inline. This fixture reports two workers and passes
    min_items=1 to the real ordered_map, which pickles the callable and its items and runs the chunks in spawned
    workers; the returned PoolSpy records the maps and pool requests so a test can require that the pool ran."""
    spy = PoolSpy()
    real_map = parallel.ordered_map
    real_executor = parallel._executor

    def ordered_map(function: Callable[[Any], Any], items: Sequence[Any], min_items: int = 1) -> list[Any]:
        spy.maps.append((type(function).__name__, len(items)))
        return real_map(function, items, min_items=1)

    def executor(count: int) -> ProcessPoolExecutor:
        spy.pools.append(count)
        return real_executor(count)

    monkeypatch.setattr(parallel, "workers", lambda: 2)
    monkeypatch.setattr(parallel, "ordered_map", ordered_map)
    monkeypatch.setattr(parallel, "_executor", executor)
    return spy


@pytest.fixture
def math_source() -> Callable[[str], Path]:
    """The path of a Rocq source of gororoba-math (``NAME.v`` of rocq/quantum) at the commit of ci/gororoba_math.pin.

    A test that reads it runs on demand (``audit``), since the pull-request suite reaches no other repository. An
    unset GOROROBA_MATH skips the test unless GOROROBA_MATH_REQUIRED=1; a checkout off the pin fails it.
    """

    def resolve(name: str) -> Path:
        required = os.environ.get(math_sources.REQUIRED_VARIABLE) == "1"
        if not os.environ.get(math_sources.ENVIRONMENT_VARIABLE) and not required:
            pytest.skip(f"{math_sources.ENVIRONMENT_VARIABLE} is unset")
        try:
            math = math_sources.checkout(os.environ, ROOT)
            return math_sources.resolve_reference(math_sources.reference_for(name), math, ROOT)
        except math_sources.MathSourcesError as error:
            pytest.fail(str(error))

    return resolve
