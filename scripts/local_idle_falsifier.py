"""Paired exact-law test of local idle padding against the retained dynamic IBM runs.

For every replica of every member that ghost_run.py ghosts on a run holding a dynamic member, this script
computes two exact laws under the member's execution snapshot (docs/evidence/calibration/history/):

- unpadded: dynamic_density.probabilities on the replica restricted to its active qubits, as ghost_run.exact_law,
  with the circuit's own delays written in as relaxation channels (scheduled_idle_replay.relaxed);
- padded: the same replica after idle_padding.pad under the restricted snapshot's Target durations, with the
  noise model's delay relaxation written in as channels (scheduled_idle_replay.relaxed).

It reports d = TVD(measured, padded) - TVD(measured, unpadded) per replica and, per run, the mean d, its standard
error over replicas and the replica count. The decision rule (issue 526) passes when a strict majority of eligible
runs has a negative mean d and lists each run whose mean d lies more than two standard errors above zero. Exact
laws carry no shot noise, so the script draws no seed.

Usage:
    "$PYTHON" scripts/local_idle_falsifier.py --runs all --out docs/evidence/local_idle_padding/result.json.gz
    "$PYTHON" scripts/local_idle_falsifier.py --runs results/live/2026-10-18T090603.530638Z --out OUT
    "$PYTHON" scripts/local_idle_falsifier.py --runs all --out OUT --parts DIR
    "$PYTHON" scripts/local_idle_falsifier.py --plan
    "$PYTHON" scripts/local_idle_falsifier.py --check docs/evidence/local_idle_padding/result.json.gz --runs RUN[,RUN]
    "$PYTHON" scripts/local_idle_falsifier.py --merge docs/evidence/local_idle_padding/result.json.gz [--out OUT]

``--check FILE`` requires FILE to list every audited run exactly once, recomputes its decision from its runs, and
reruns each run named by ``--runs`` (``all`` reruns every one), requiring the fresh summary to equal the retained one
exactly or, when the two ran on different numeric paths, every float to agree within TOLERANCE; it prints the largest
deviation per run beside the retained and the checking platform. ``--inserted FILE`` writes, from a retained result,
the secondary estimate over only the replicas whose padded law differs from the unpadded one.

``--parts DIR`` writes each run's full summary to DIR as soon as the run finishes and reuses a part whose
package versions and source digests (this script and the repository modules it evaluates with) match the
current ones, so a sweep that dies part way resumes at the first unfinished run. Each part and the result's
``platforms`` record the numeric path that computed the run (CPU model, numpy dispatch, OpenBLAS core, caps).
``--parts-only`` assembles the result from parts written elsewhere (the idle-falsifier workflow) and fails on a
missing or mismatched part. ``--merge RESULT`` evaluates only the audited runs RESULT (folded with its chain) lacks,
appends them, recomputes the decision and lists the merge under ``merged``, so a retention adds its run without
rerunning the rest. The merge becomes the next change file of RESULT's chain (gororoba_quantum/record_chain.py) and
RESULT keeps the bytes its plan pins; ``--out OUT`` writes the whole merged result to OUT instead.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import ghost_run  # noqa: E402
import numpy as np  # noqa: E402
from qiskit import QuantumCircuit, qpy  # noqa: E402
from qiskit.dagcircuit.exceptions import DAGCircuitError  # noqa: E402
from scheduled_idle_replay import _without_delays, relaxed  # noqa: E402

import calibration_snapshot  # noqa: E402
import idle_padding  # noqa: E402
import parallel  # noqa: E402
import record_chain  # noqa: E402
import snapshot_laws  # noqa: E402

SCHEMA = "local-idle-padding-falsifier-v1"
INSERTED_SCHEMA = "local-idle-padding-inserted-v1"
# Absolute agreement a fresh summary needs with the retained one when the two ran on different numeric paths: laws
# are stored to 12 digits and distances to 9, so a platform's last-bit rounding moves a stored value by at most a
# unit in its last place.
TOLERANCE = 1e-9

Item = tuple[bytes, dict[str, Any], list[float]]

# The modules whose code decides a run's summary; a part is reused only when every one is byte-identical.
PART_SOURCES = (
    "scripts/local_idle_falsifier.py",
    "scripts/ghost_run.py",
    "scripts/scheduled_idle_replay.py",
    "gororoba_quantum/calibration_snapshot.py",
    "gororoba_quantum/dynamic_density.py",
    "gororoba_quantum/idle_padding.py",
    "gororoba_quantum/snapshot_laws.py",
)


def _serialized(circuit: QuantumCircuit) -> bytes:
    buffer = io.BytesIO()
    qpy.dump(circuit, buffer)
    return buffer.getvalue()


def replica_pair(item: Item) -> dict[str, Any]:
    """Unpadded and padded TV distances of one restricted replica to its measured law."""
    import dynamic_density

    payload, snapshot, measured = item
    circuit = qpy.load(io.BytesIO(payload))[0]
    view, noise = calibration_snapshot.noise_model(snapshot)
    bare = dynamic_density.probabilities(relaxed(circuit, noise), noise)
    padded, inserted = idle_padding.pad(circuit, idle_padding.target_duration(view.target))
    law = dynamic_density.probabilities(relaxed(padded, noise), noise)
    hardware = np.asarray(measured)
    unpadded_tvd = ghost_run.tv(hardware, bare)
    padded_tvd = ghost_run.tv(hardware, law)
    return {
        "unpadded_tvd": round(unpadded_tvd, 9),
        "padded_tvd": round(padded_tvd, 9),
        "difference": round(padded_tvd - unpadded_tvd, 9),
        "inserted_dt": {str(q): v for q, v in sorted(inserted.items())},
        "unpadded_law": [round(float(v), 12) for v in bare],
        "padded_law": [round(float(v), 12) for v in law],
    }


def eligible_items(run_name: str, index: dict[str, Any]) -> tuple[dict[str, Any], list[tuple[str, int]], list[Item]]:
    """The run's header, (member, replica) keys and replica items, or a header naming why the run is out."""
    prepared = ghost_run.prepare(run_name, index)
    if "skipped" in prepared:
        return {"run": run_name, "out": prepared["skipped"]}, [], []
    import dynamic_density

    replicas, execution = prepared["replicas"], prepared["execution"]
    members = [m for m in prepared["members"] if m in execution]
    if not any(ghost_run.is_dynamic(r) for m in members for r in replicas[m][1]):
        return {"run": run_name, "out": "no dynamic member"}, [], []
    snapshots: dict[str, dict[str, Any]] = {}
    keys: list[tuple[str, int]] = []
    items: list[Item] = []
    refused: dict[str, str] = {}
    exact: list[str] = []
    for m in members:
        # The relaxation pass turns every top-level delay into channels and both arms then drop the delays, so a
        # member's own delays leave it in the branch-resolved model.
        reasons = [dynamic_density.structural_refusal(_without_delays(r)) for r in replicas[m][1]]
        if any(reasons):
            refused[m] = next(str(r) for r in reasons if r)
            continue
        try:
            # A qubit that acts only inside a control-flow body is not an active wire of the top-level DAG, so
            # restrict_circuit cannot drop the other wires; ghost_run keeps such a member on Aer.
            reduced_pairs = [snapshot_laws.restrict_circuit(r) for r in replicas[m][1]]
        except DAGCircuitError as error:
            refused[m] = f"restrict_circuit: {str(error)[:80]}"
            continue
        relative = execution[m]
        if relative not in snapshots:
            snapshots[relative] = json.loads((ROOT / relative).read_text(encoding="utf-8"))
        exact.append(m)
        for k, (reduced, qubits) in enumerate(reduced_pairs):
            restricted = snapshot_laws.restrict(snapshots[relative], qubits)
            keys.append((m, k))
            items.append((_serialized(reduced), restricted, prepared["measured"][m][k].tolist()))
    header = {
        "run": run_name,
        "backend": prepared["backend"],
        "members": len(exact),
        "members_refused": refused,
        "dynamic_members": sorted(m for m in exact if any(ghost_run.is_dynamic(r) for r in replicas[m][1])),
        "widths": sorted({ghost_run.active_width(r) for m in exact for r in replicas[m][1]}),
    }
    return header, keys, items


def run_summary(header: dict[str, Any], keys: list[tuple[str, int]], rows: list[dict[str, Any]]) -> dict[str, Any]:
    differences = np.asarray([row["difference"] for row in rows])
    n = len(differences)
    mean = float(differences.mean())
    se = float(differences.std(ddof=1) / math.sqrt(n)) if n > 1 else math.nan
    dynamic = set(header["dynamic_members"])
    dynamic_d = [row["difference"] for (m, _), row in zip(keys, rows, strict=True) if m in dynamic]
    return {
        **header,
        "replicas": n,
        "mean_difference": round(mean, 9),
        "standard_error": round(se, 9) if n > 1 else None,
        "mean_unpadded_tvd": round(float(np.mean([row["unpadded_tvd"] for row in rows])), 9),
        "mean_padded_tvd": round(float(np.mean([row["padded_tvd"] for row in rows])), 9),
        "dynamic_replicas": len(dynamic_d),
        "dynamic_mean_difference": round(float(np.mean(dynamic_d)), 9) if dynamic_d else None,
        "per_replica": {
            m: [row for (member, _), row in zip(keys, rows, strict=True) if member == m]
            for m in dict.fromkeys(member for member, _ in keys)
        },
    }


def decision(runs: list[dict[str, Any]]) -> dict[str, Any]:
    scored = [run for run in runs if "mean_difference" in run]
    lower = [run["run"] for run in scored if run["mean_difference"] < 0]
    worse = [
        run["run"]
        for run in scored
        if run["standard_error"] is not None and run["mean_difference"] > 2 * run["standard_error"]
    ]
    return {
        "eligible_runs": len(scored),
        "runs_lower": len(lower),
        "passes": 2 * len(lower) > len(scored),
        "runs_worse_by_two_se": worse,
    }


def evaluate(name: str, index: dict[str, Any], plan: bool = False) -> dict[str, Any]:
    """One run's summary, or its header naming why it is out (with its replica count under plan)."""
    header, keys, items = eligible_items(name, index)
    if not items:
        header.setdefault("out", "no member with an exact law")
        return header
    if plan:
        return {**header, "replicas": len(items)}
    # Each exact law takes seconds to minutes, so even a two-replica run fills the pool.
    return run_summary(header, keys, parallel.ordered_map(replica_pair, items, min_items=2))


def check(path: Path, runs: str, index: dict[str, Any]) -> None:
    retained = read_result(path)
    listed = [run["run"] for run in retained["runs"]]
    if sorted(listed) != sorted(ghost_run.audited_runs()) or len(set(listed)) != len(listed):
        raise RuntimeError(f"{path}: runs are not each audited run exactly once")
    if retained.get("schema") != SCHEMA or retained.get("decision") != decision(retained["runs"]):
        raise RuntimeError(f"{path}: schema or decision differs from its runs")
    by_run = {run["run"]: run for run in retained["runs"]}
    names = listed if runs == "all" else runs.split(",")
    deviations: dict[str, float] = {}
    for name in names:
        if name not in by_run:
            raise RuntimeError(f"{path}: {name} is not a retained run")
        fresh = evaluate(name, index)
        deviation = 0.0 if fresh == by_run[name] else largest_deviation(fresh, by_run[name])
        if not deviation <= TOLERANCE:
            raise RuntimeError(f"{path}: {name} does not reproduce (largest deviation {deviation})")
        deviations[name] = deviation
    retained_on = retained.get("platforms", {})
    print(
        json.dumps(
            {
                "checked": names,
                "largest_deviation": deviations,
                "retained_platforms": {name: retained_on.get(name) for name in names},
                "platform": platform(),
                "versions": versions(),
            }
        )
    )


def largest_deviation(fresh: Any, retained: Any) -> float:
    """The largest absolute difference between matching floats of two summaries; inf when their structure differs."""
    if isinstance(fresh, bool) or isinstance(retained, bool):
        return 0.0 if fresh == retained else math.inf
    if isinstance(fresh, (int, float)) and isinstance(retained, (int, float)):
        if isinstance(fresh, int) and isinstance(retained, int):
            return 0.0 if fresh == retained else math.inf
        return abs(float(fresh) - float(retained))
    if isinstance(fresh, dict) and isinstance(retained, dict):
        if fresh.keys() != retained.keys():
            return math.inf
        return max((largest_deviation(fresh[k], retained[k]) for k in fresh), default=0.0)
    if isinstance(fresh, list) and isinstance(retained, list):
        if len(fresh) != len(retained):
            return math.inf
        return max((largest_deviation(a, b) for a, b in zip(fresh, retained, strict=True)), default=0.0)
    return 0.0 if fresh == retained else math.inf


def inserted_estimate(retained: dict[str, Any]) -> dict[str, Any]:
    """Per scored run, mean d over only the replicas whose padded law differs from the unpadded one."""
    runs = []
    for run in retained["runs"]:
        if "per_replica" not in run:
            continue
        rows = [row for member in run["per_replica"].values() for row in member]
        acting = [row["difference"] for row in rows if row["padded_law"] != row["unpadded_law"]]
        n = len(acting)
        mean = sum(acting) / n if n else None
        se = float(np.std(acting, ddof=1) / math.sqrt(n)) if n > 1 else None
        runs.append(
            {
                "run": run["run"],
                "replicas": len(rows),
                "acting_replicas": n,
                "inserted_replicas": sum(1 for row in rows if row["inserted_dt"]),
                "mean_difference": round(mean, 9) if mean is not None else None,
                "standard_error": round(se, 9) if se is not None else None,
            }
        )
    acting_runs = [run for run in runs if run["acting_replicas"]]
    return {
        "schema": INSERTED_SCHEMA,
        "runs": runs,
        "runs_with_acting_replicas": len(acting_runs),
        "runs_lower": sum(1 for run in acting_runs if run["mean_difference"] < 0),
    }


def versions() -> dict[str, str]:
    import qiskit
    import qiskit_aer

    return {"qiskit": qiskit.__version__, "qiskit_aer": qiskit_aer.__version__, "numpy": np.__version__}


def platform() -> dict[str, Any]:
    """The numeric path this process takes: CPU model, numpy's enabled dispatch targets, each OpenBLAS core, caps."""
    import threadpoolctl
    from numpy._core._multiarray_umath import __cpu_dispatch__, __cpu_features__

    try:
        info = Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines()
    except OSError:
        info = []
    model = next((line.split(":", 1)[1].strip() for line in info if line.startswith("model name")), "unknown")
    flags = next((line.split(":", 1)[1].split() for line in info if line.startswith("flags")), [])
    return {
        "cpu": model,
        "avx512f": "avx512f" in flags,
        "numpy_dispatch": [name for name in __cpu_dispatch__ if __cpu_features__.get(name)],
        "openblas": sorted(
            str(item.get("architecture"))
            for item in threadpoolctl.threadpool_info()
            if item.get("internal_api") == "openblas"
        ),
        "caps": {name: os.environ.get(name) for name in ("OPENBLAS_CORETYPE", "NPY_DISABLE_CPU_FEATURES")},
    }


def read_base(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def read_result(path: Path) -> dict[str, Any]:
    """The retained result: path, whose bytes a plan pins, folded with the change files of its chain (record_chain)."""
    return record_chain.fold(path, read_base, serialize)


def write_result(path: Path, text: str) -> None:
    """Write TEXT to PATH, gzip-compressed with a zero timestamp when PATH ends in .gz; equal text, equal bytes."""
    data = text.encode("utf-8")
    path.write_bytes(gzip.compress(data, compresslevel=9, mtime=0) if path.suffix == ".gz" else data)


def part_identity() -> dict[str, Any]:
    sources = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in PART_SOURCES}
    return {"versions": versions(), "sources": sources}


def evaluate_with_parts(
    name: str, index: dict[str, Any], parts: Path, identity: dict[str, Any], parts_only: bool = False
) -> tuple[dict[str, Any], dict[str, Any]]:
    """The run's summary and the platform that computed it, from a matching part in PARTS or a fresh evaluation
    written there before returning."""
    part = parts / (Path(name).name + ".json")
    if part.exists():
        stored = json.loads(part.read_text(encoding="utf-8"))
        if stored.get("identity") == identity and stored.get("summary", {}).get("run") == name:
            return stored["summary"], stored["platform"]
    if parts_only:
        raise RuntimeError(f"{part}: no part matching the current versions and sources")
    summary, computed_on = evaluate(name, index), platform()
    parts.mkdir(parents=True, exist_ok=True)
    staging = part.with_suffix(".tmp")
    staging.write_text(
        json.dumps({"identity": identity, "platform": computed_on, "summary": summary}, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    staging.replace(part)
    return summary, computed_on


class Eligible:
    """eligible_items() of one run under a fixed index, for the process pool."""

    def __init__(self, index: dict[str, Any]) -> None:
        self.index = index

    def __call__(self, name: str) -> tuple[dict[str, Any], list[tuple[str, int]], list[Item]]:
        return eligible_items(name, self.index)


def follows(run: dict[str, Any], prepared: tuple[dict[str, Any], list[tuple[str, int]], list[Item]]) -> bool:
    """Whether a retained summary still follows from the run's current inputs (its header and replica count).

    A newly indexed job of a listed run changes its members, execution snapshots or replicas, and so its header.
    """
    header, _, items = prepared
    if not items:
        expected = {"out": "no member with an exact law", **header}
        return all(run.get(key) == value for key, value in expected.items()) and "mean_difference" not in run
    return all(run.get(key) == value for key, value in header.items()) and run.get("replicas") == len(items)


def merge(retained: dict[str, Any], index: dict[str, Any]) -> dict[str, Any]:
    """retained with each audited run it lacks, or whose inputs changed, evaluated; every other run keeps its summary.

    Every audited run's inputs are prepared through the pool and compared with its retained summary; the replicas of
    every run to evaluate then form one pooled map. The result's ``merged`` list records each merge's added and
    replaced runs and package versions, and the decision is recomputed over every run.
    """
    names = ghost_run.audited_runs()
    by_run = {run["run"]: run for run in retained["runs"]}
    prepared = dict(zip(names, parallel.ordered_map(Eligible(index), names, min_items=2), strict=True))
    todo = [name for name in names if name not in by_run or not follows(by_run[name], prepared[name])]
    pairs = [item for name in todo for item in prepared[name][2]]
    rows = parallel.ordered_map(replica_pair, pairs, min_items=2)
    fresh: dict[str, dict[str, Any]] = {}
    cursor = 0
    for name in todo:
        header, keys, items = prepared[name]
        if not items:
            fresh[name] = {"out": "no member with an exact law", **header}
            continue
        fresh[name] = run_summary(header, keys, rows[cursor : cursor + len(items)])
        cursor += len(items)
    added = [name for name in todo if name not in by_run]
    replaced = [name for name in todo if name in by_run]
    platforms = dict(retained.get("platforms", {}))
    for name in todo:
        platforms[name] = platform()
        print(json.dumps({k: v for k, v in fresh[name].items() if k != "per_replica"}), flush=True)
    runs = [fresh.get(run["run"], run) for run in retained["runs"]] + [fresh[name] for name in added]
    entry: dict[str, Any] = {"runs": added, "versions": versions()}
    if replaced:
        entry["replaced"] = replaced
    merged = [*retained.get("merged", []), entry] if todo else retained.get("merged")
    result = dict(retained, platforms=platforms, runs=runs, decision=decision(runs))
    if merged is not None:
        result["merged"] = merged
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", default="all", help="all, or comma-separated run directories")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--plan", action="store_true", help="print each run's eligibility, widths and replica count")
    parser.add_argument("--parts", type=Path, help="directory of per-run summaries to write and resume from")
    parser.add_argument("--parts-only", action="store_true", help="assemble from --parts and refuse to evaluate")
    parser.add_argument("--inserted", type=Path, help="write the acting-replica estimate of a retained result to --out")
    parser.add_argument("--check", type=Path, help="rerun the --runs runs of a retained result and compare")
    parser.add_argument("--merge", type=Path, help="evaluate only the audited runs a retained result lacks, into --out")
    args = parser.parse_args()
    index = json.loads(ghost_run.INDEX.read_text(encoding="utf-8"))
    if args.check:
        check(args.check, args.runs, index)
        return 0
    if args.merge:
        merged = merge(read_result(args.merge), index)
        if args.out is None or args.out.resolve() == args.merge.resolve():
            written = record_chain.append(args.merge, merged, read_base, serialize)
            print(f"merge: {written or 'nothing to add; no change file'}")
        else:
            write_result(args.out, serialize(merged))
        return 0
    if args.inserted:
        # inserted.json is pinned by docs/state/plans/heron-local-idle-padding.json, so it reads the pinned base.
        estimate = inserted_estimate(read_base(args.inserted))
        text = json.dumps(estimate, indent=1, sort_keys=True) + "\n"
        if args.out:
            args.out.write_text(text, encoding="utf-8")
        print(text, end="")
        return 0
    names = ghost_run.audited_runs() if args.runs == "all" else args.runs.split(",")
    if args.parts and args.plan:
        parser.error("--parts applies to an evaluation, not to --plan")
    if args.parts_only and not args.parts:
        parser.error("--parts-only needs --parts")
    identity = part_identity() if args.parts else None
    runs: list[dict[str, Any]] = []
    platforms: dict[str, dict[str, Any]] = {}
    for name in names:
        if args.parts and identity is not None:
            summary, platforms[name] = evaluate_with_parts(name, index, args.parts, identity, args.parts_only)
        else:
            summary = evaluate(name, index, args.plan)
            platforms[name] = platform()
        runs.append(summary)
        print(json.dumps({k: v for k, v in summary.items() if k != "per_replica"}), flush=True)
    if args.plan:
        return 0
    result = {
        "schema": SCHEMA,
        "versions": versions(),
        "platforms": platforms,
        "runs": runs,
        "decision": decision(runs),
    }
    print(json.dumps(result["decision"]))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        write_result(args.out, json.dumps(result, indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
