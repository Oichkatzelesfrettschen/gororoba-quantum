"""Run the on-demand gates listed in ci/gates.json, keep-going (ci/manifest.py reads the file).

Each gate declares a shell command, working directory and measured duration.
Execution shares detected affinity/cgroup CPU slots across concurrent gates:
ordinary gates reserve one, and gates marked workers: all reserve the available
allocation for their inner pool. Explicit caller caps bound every inner pool.
Native library threads default to one. Every gate runs despite earlier failures;
completions and failure tails print immediately, resource/timing records name
the actual allocation, and any failed gate makes the run exit nonzero.

``--device GPU`` exports GOROROBA_AER_DEVICE=GPU to every gate, so the
replays that simulate run on the local GPU while CI's runners, which carry
no GPU, keep the CPU. A gate that passes on one device and fails on the
other exposes a device-dependent result.

``--max-seconds S`` keeps the gates whose measured seconds are at most S,
the fast gates ci/premerge_gates.py runs on a merge result.

A gate's optional ``requires`` list names the toolchains its live path
needs beyond the repository interpreter; ``qi`` is the Quantum Inspire stack
under $QI_PYTHON (gororoba_quantum/qi_stack.py), ``singular`` is Singular
4.4 on PATH and ``gororoba-math`` is the checkout $GOROROBA_MATH names at the
commit of ci/gororoba_math.pin (gororoba_quantum/math_sources.py). Every run includes such a gate,
which replays its retained record (qi) or skips (singular, by its GOROROBA_SINGULAR_REQUIRED guard; gororoba-math,
by the runner itself while GOROROBA_MATH is unset) where the
toolchain is absent. A caller that exports the variable REQUIREMENTS names for
the toolchain (GOROROBA_QI_REQUIRED=1, GOROROBA_SINGULAR_REQUIRED=1 or
GOROROBA_MATH_REQUIRED=1) makes each such gate take its live path or fail.
A gororoba-math gate runs with its working directory inside a shadow root
whose proofs/ holds the digest-checked sources that retained records cite (a source no record cites is
not read), so a retained ledger row ``proofs/NAME.v`` resolves; a checkout off the pin or a cited source whose
bytes differ from the retained digest fails the gate.

A gate that left its replay unrun says so by exit status 77 after a last output line
that begins ``skipped:`` and gives the reason. The runner prints SKIP for it,
counts it apart from the passes in the summary and the timings, and lists the
skipped names. A run with a failure exits 1; a run that passes nothing and
skips at least one gate exits 77; every other run exits 0. Only a gate that
declares ``requires`` may skip: status 77 from any other gate, without a
``skipped: REASON`` line, or under the caller's REQUIRED variable is a failure.

A gate without a ``runtime`` runs under $PYTHON, which pins.resolve_current
chooses: an explicit $PYTHON as named, else the running interpreter when it
holds every pin of requirements.txt and ci/requirements-ci.txt, else the
host environment ci/build_host_envs.sh builds. A gate's ``runtime`` names a
historical producer environment; its command runs under that runtime's
interpreter (pins.REPLAY_RUNTIMES). The interpreter comes from
``--replay-python PATH``, else REPLAY_PYTHON, and must hold every pin of
ci/requirements-replay.txt. With neither, the running interpreter serves
when it holds every pin, then the runtime's host environment, unless
GOROROBA_PINS_REQUIRED=1, which CI sets. One line per runtime before the
first gate names the choice, and a selection with an unresolved runtime
runs no gate and exits 2 with that reason, since its gates would fail on
the interpreter rather than on the tree.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from collections.abc import Iterator
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
from typing import Any

import manifest
import pins

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import math_sources  # noqa: E402
import parallel  # noqa: E402

TAIL_LINES = 40
# Each named toolchain and the variable that makes its absence a gate failure when the caller exports it.
REQUIREMENTS = {
    "qi": "GOROROBA_QI_REQUIRED",
    "singular": "GOROROBA_SINGULAR_REQUIRED",
    "gororoba-math": math_sources.REQUIRED_VARIABLE,
}
# The exit status by which a gate that declares `requires` reports that it left its replay unrun (automake's skip
# status); a gate may run cheaper checks first, so a skip says the replay is missing and nothing about those.
SKIP_STATUS = 77
# The prefix of the line by which a skipping gate states its reason; the runner accepts no skip without it.
SKIP_PREFIX = "skipped:"
REPLAY_INTERPRETERS = {runtime: variable for runtime, (variable, _pins) in pins.REPLAY_RUNTIMES.items()}
# The numeric stack a gate's interpreter loads under the gate environment: the CPU model, numpy's enabled dispatch
# targets, and each OpenBLAS that numpy and scipy.linalg load with the core it selected: the native numeric path a
# gate computed on, which names its identity (docs/design/native-numeric-replay.md).
NUMERIC_STACK_PROBE = """
import json, os, numpy, scipy.linalg, threadpoolctl
from numpy._core._multiarray_umath import __cpu_dispatch__, __cpu_features__
try:
    with open("/proc/cpuinfo") as handle:
        info = handle.read().splitlines()
except OSError:
    info = []
model = next((line.split(":", 1)[1].strip() for line in info if line.startswith("model name")), "unknown")
flags = next((line.split(":", 1)[1].split() for line in info if line.startswith("flags")), [])
blas = [
    {"library": os.path.basename(item["filepath"]), "version": item.get("version"), "core": item.get("architecture")}
    for item in threadpoolctl.threadpool_info()
    if item.get("internal_api") == "openblas"
]
print(json.dumps({
    "cpu": model,
    "avx512f": "avx512f" in flags,
    "numpy_dispatch": [name for name in __cpu_dispatch__ if __cpu_features__.get(name)],
    "openblas": blas,
}, sort_keys=True))
"""
# Each collector owns exactly one shell tree, so parallel gates cannot mix
# their RUSAGE_CHILDREN counters. POSIX Python supplies the platform binding.
RESOURCE_COLLECTOR = """
import json
import resource
import subprocess
import sys
from pathlib import Path

completed = subprocess.run(sys.argv[2:], check=False)
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
rss_kib = usage.ru_maxrss / 1024 if sys.platform == "darwin" else usage.ru_maxrss
Path(sys.argv[1]).write_text(json.dumps({
    "user_seconds": usage.ru_utime,
    "system_seconds": usage.ru_stime,
    "max_rss_kib": int(rss_kib),
}))
sys.exit(completed.returncode if completed.returncode >= 0 else 128 - completed.returncode)
"""


def _cpus() -> int:
    return parallel.available_cpus()


def _run(gate: dict[str, Any], environment: dict[str, str], root: Path) -> tuple[dict[str, Any], int, float, str]:
    start = time.monotonic()
    environment = dict(environment)
    environment.setdefault("GOROROBA_WORKERS", "1")
    if runtime := gate.get("runtime"):
        variable = REPLAY_INTERPRETERS[runtime]
        if not environment.get(variable):
            return gate, 127, 0.0, f"historical runtime {runtime} requires {variable}"
        environment = dict(environment, PYTHON=environment[variable])
    try:
        with TemporaryDirectory(prefix="ci-gate-resources-") as temporary:
            resource_file = Path(temporary) / "usage.json"
            gate_root = root
            if "gororoba-math" in gate.get("requires", ()):
                if not environment.get(math_sources.ENVIRONMENT_VARIABLE):
                    return gate, SKIP_STATUS, 0.0, f"skipped: {math_sources.ENVIRONMENT_VARIABLE} is unset"
                try:
                    math = math_sources.checkout(environment, root)
                    gate_root = math_sources.shadow_root(Path(temporary) / "root", math, root)
                except math_sources.MathSourcesError as error:
                    return gate, 1, time.monotonic() - start, f"gororoba-math sources: {error}"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-c",
                    RESOURCE_COLLECTOR,
                    str(resource_file),
                    "sh",
                    "-c",
                    f"set -eu\n{gate['cmd']}",
                ],
                cwd=gate_root / gate["cwd"],
                env=environment,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                encoding="utf-8",
                errors="backslashreplace",
                check=False,
            )
            resources = json.loads(resource_file.read_text())
            resources["workers"] = int(environment["GOROROBA_WORKERS"])
            measured = dict(gate, resources=resources)
    except OSError as error:
        return gate, 127, time.monotonic() - start, f"gate could not start: {error}"
    except ValueError as error:
        return gate, 127, time.monotonic() - start, f"gate resource record is invalid: {error}"
    return measured, completed.returncode, time.monotonic() - start, completed.stdout


def skip_reason(output: str) -> str | None:
    """The last nonblank output line when it states a skip with a reason (`skipped: REASON`), else None."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    if not lines or not lines[-1].startswith(SKIP_PREFIX) or not lines[-1][len(SKIP_PREFIX) :].strip():
        return None
    return lines[-1]


def verdict(gate: dict[str, Any], status: int, output: str, environment: dict[str, str]) -> str:
    """PASS for status 0; SKIP for the skip status of a gate that declares `requires`, ends its output with a
    `skipped: REASON` line and has none of its toolchains required by the caller; FAIL otherwise.

    A caller that exports the variable REQUIREMENTS names for one of the gate's toolchains asked for the live
    path, so a skip under it is a failure whatever the gate's own guard did."""
    if status == 0:
        return "PASS"
    required = any(environment.get(REQUIREMENTS[name]) == "1" for name in gate.get("requires", ()))
    if status == SKIP_STATUS and gate.get("requires") and not required and skip_reason(output) is not None:
        return "SKIP"
    return "FAIL"


def allocated_workers(gate: dict[str, Any], capacity: int, caller_cap: str | None = None) -> int:
    """Bound inner concurrency by detected slots and the caller's explicit cap."""
    limit = min(capacity, int(caller_cap)) if caller_cap is not None else capacity
    requested = gate.get("workers", caller_cap or "1")
    workers = limit if requested == "all" else min(limit, int(requested))
    if workers < 1:
        raise ValueError(f"{gate['name']}: workers must be positive")
    return workers


def select(root: Path, max_seconds: float | None = None) -> list[dict[str, Any]]:
    """The gates of the tree at root in file order, limited to measured seconds."""
    gates = manifest.gates(root)
    for gate in gates:
        if gate.get("runtime") is not None and gate["runtime"] not in REPLAY_INTERPRETERS:
            raise SystemExit(f"{gate['name']}: unregistered historical runtime")
        workers = gate.get("workers", 1)
        if workers != "all" and (isinstance(workers, bool) or not isinstance(workers, int) or workers < 1):
            raise SystemExit(f"{gate['name']}: workers must be a positive integer or all")
        if "requires" not in gate:
            continue
        named = gate["requires"]
        valid = isinstance(named, list) and all(isinstance(name, str) for name in named)
        if not valid or not named or set(named) - REQUIREMENTS.keys() or len(set(named)) < len(named):
            raise SystemExit(f"{gate['name']}: requires must be a nonempty list of distinct {sorted(REQUIREMENTS)}")
    if max_seconds is not None:
        gates = [gate for gate in gates if float(gate.get("seconds", 10.0)) <= max_seconds]
    return gates


def environment_for(device: str | None) -> dict[str, str]:
    environment = dict(os.environ)
    if device:
        environment["GOROROBA_AER_DEVICE"] = device
    environment.setdefault("PYTHON", sys.executable)
    retained_tunables = []
    tls_capacity = 4096
    for entry in environment.get("GLIBC_TUNABLES", "").split(":"):
        name, separator, value = entry.partition("=")
        if name == "glibc.rtld.optional_static_tls" and separator:
            try:
                tls_capacity = max(tls_capacity, int(value))
            except ValueError:
                pass
        elif entry:
            retained_tunables.append(entry)
    retained_tunables.append(f"glibc.rtld.optional_static_tls={tls_capacity}")
    environment["GLIBC_TUNABLES"] = ":".join(retained_tunables)
    for variable in (
        "OPENBLAS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "BLIS_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "RAYON_NUM_THREADS",
        "QISKIT_NUM_PROCS",
    ):
        environment.setdefault(variable, "1")
    # OpenBLAS and numpy select their kernels from the running CPU: a gate computes on its native numeric path, and
    # the numeric-stack probe records which path that was (docs/design/native-numeric-replay.md).
    return environment


def numeric_stack(interpreter: str, environment: dict[str, str]) -> str:
    """One JSON line describing the CPU and the numpy and OpenBLAS paths the interpreter loads under environment."""
    try:
        done = subprocess.run(
            [interpreter, "-B", "-c", NUMERIC_STACK_PROBE],
            env=environment,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable ({exc})"
    if done.returncode != 0:
        tail = (done.stderr.strip().splitlines() or ["no output"])[-1]
        return f"unavailable (exit {done.returncode}: {tail})"
    return done.stdout.strip()


def run_all(
    gates: list[dict[str, Any]], environment: dict[str, str], root: Path
) -> Iterator[tuple[dict[str, Any], int, float, str]]:
    """Share detected CPU slots across independent gates and their process pools."""
    if any("ci/runner_image.sh" in gate["cmd"] for gate in gates):
        # A setup that fails leaves the install to the gate, which reports it.
        subprocess.run(["sh", "ci/runner_image_setup.sh"], cwd=root, env=environment, check=False)
    capacity = _cpus()
    pending = list(gates)
    active: dict[Future[tuple[dict[str, Any], int, float, str]], int] = {}
    available = capacity
    with ThreadPoolExecutor(max_workers=capacity) as pool:
        while pending or active:
            for gate in list(pending):
                workers = allocated_workers(gate, capacity, environment.get("GOROROBA_WORKERS"))
                if workers > available:
                    continue
                child_environment = dict(environment, GOROROBA_WORKERS=str(workers))
                active[pool.submit(_run, gate, child_environment, root)] = workers
                available -= workers
                pending.remove(gate)
            completed, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in completed:
                available += active.pop(future)
                yield future.result()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="print the selected gates without running them")
    parser.add_argument(
        "--device",
        choices=("CPU", "GPU"),
        help="Aer device for every gate (GOROROBA_AER_DEVICE); unset keeps the environment's, CPU by default",
    )
    parser.add_argument("--max-seconds", type=float, help="only gates whose measured seconds are at most this")
    parser.add_argument(
        "--gates",
        help="comma-separated gate names; a registered case gate matches by its own or its parent's name",
    )
    parser.add_argument("--timings", type=Path, help="write measured gate durations and run wall time as JSON")
    parser.add_argument(
        "--logs",
        type=Path,
        help="directory for the whole output of each failing gate, one file a gate; a new temporary one by default",
    )
    parser.add_argument(
        "--replay-python",
        help="interpreter for historical-runtime gates; it must hold every pin of ci/requirements-replay.txt",
    )
    arguments = parser.parse_args(argv)
    gates = select(ROOT, arguments.max_seconds)
    selected = manifest.expand_cases(ROOT, gates)
    if arguments.gates is not None:
        named = {name for name in arguments.gates.split(",") if name}
        selected = [gate for gate in selected if gate["name"] in named or gate.get("parent") in named]
    if arguments.list:
        for gate in selected:
            print(f"{gate['name']}\t{gate['cwd']}\t{gate['cmd']}")
        return 0
    for gate in selected:
        name = gate["name"]
        if name in ("", ".", "..") or Path(name).name != name or "\0" in name or len(f"{name}.log".encode()) > 255:
            parser.error(f"gate name {name!r} is no plain file name, so it cannot name a log")
    if arguments.logs is not None:
        try:
            arguments.logs.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            parser.error(f"--logs {arguments.logs} is no directory: {error}")
        for gate in selected:
            log = arguments.logs / f"{gate['name']}.log"
            kept = log.exists()
            try:
                log.open("ab").close()
                if not kept:
                    log.unlink()
            except OSError as error:
                parser.error(f"--logs cannot hold {log.name}: {error}")
    # _run gives each historical gate its runtime's interpreter as $PYTHON, so the current runtime
    # resolves only when a selected gate runs under it.
    primary = sys.executable
    # The shared host-environment lock spans interpreter resolution and every gate, so a rebuild of the host
    # environments cannot swap packages under the verdict; the descriptor stays open until the process exits.
    pins.hold_host_envs(os.environ)
    if any(not gate.get("runtime") for gate in selected):
        resolved, reason = pins.resolve_current(os.environ, sys.executable, ROOT)
        print(f"current runtime: {reason}", flush=True)
        if resolved is None:
            return 2
        primary = resolved
    environment = environment_for(arguments.device)
    environment["PYTHON"] = primary
    print(f"numeric stack: {numeric_stack(primary, environment)}", flush=True)
    unresolved = []
    for runtime in sorted({gate["runtime"] for gate in selected if gate.get("runtime")}):
        interpreter, reason = pins.resolve_replay(runtime, arguments.replay_python, environment, primary)
        print(f"historical runtime {runtime}: {reason}", flush=True)
        variable = REPLAY_INTERPRETERS[runtime]
        if interpreter is None:
            unresolved.append(runtime)
        else:
            environment[variable] = interpreter
    if unresolved:
        return 2
    failures = []
    skipped = []
    started = time.monotonic()
    timings = []
    for gate, status, seconds, output in run_all(selected, environment, ROOT):
        label = verdict(gate, status, output, environment)
        timings.append(
            {
                "name": gate["name"],
                "status": status,
                "verdict": label,
                "seconds": seconds,
                "estimated_seconds": gate.get("seconds"),
                "resources": gate.get("resources"),
                "runtime": gate.get("runtime", "current"),
            }
        )
        print(f"{label} {gate['name']} {seconds:7.1f}s  {gate['cmd'][:100]}", flush=True)
        if label == "SKIP":
            skipped.append(gate["name"])
            print(f"     {gate['name']}: {skip_reason(output)}", flush=True)
        elif label == "FAIL":
            failures.append((gate, status, output))
            tail = "\n".join(output.splitlines()[-TAIL_LINES:])
            print(f"\n=== {gate['name']} exit {status} in {gate['cwd']}\n{gate['cmd']}\n{tail}", flush=True)
            try:
                if arguments.logs is None:
                    arguments.logs = Path(mkdtemp(prefix="ci-gate-logs-"))
                log = arguments.logs / f"{gate['name']}.log"
                log.write_text(output, encoding="utf-8", errors="backslashreplace")
            except OSError as error:
                # A disk that fills during the run costs this log alone: the later gates and the summary still print.
                print(f"whole output of {gate['name']} is lost: {error}", flush=True)
            else:
                print(f"whole output of {gate['name']}: {log}", flush=True)
    if arguments.timings is not None:
        arguments.timings.parent.mkdir(parents=True, exist_ok=True)
        arguments.timings.write_text(
            json.dumps(
                {
                    "schema": "gororoba-gate-timings-v1",
                    "wall_seconds": time.monotonic() - started,
                    "cpu_capacity": _cpus(),
                    "gates": sorted(timings, key=lambda row: str(row["name"])),
                },
                indent=2,
            )
            + "\n"
        )
    passed = len(selected) - len(failures) - len(skipped)
    device = environment.get("GOROROBA_AER_DEVICE", "CPU")
    summary = f"{passed} passed, {len(skipped)} skipped, {len(failures)} failed of {len(selected)} gates"
    print(f"\n{summary} on {device}")
    if skipped:
        print(f"skipped, replay not run: {', '.join(sorted(skipped))}")
    if failures:
        return 1
    # A run that passed nothing and skipped something completed no gate: it reports the skip status itself.
    return SKIP_STATUS if skipped and passed == 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
