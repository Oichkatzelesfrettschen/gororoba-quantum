"""Inventory the retained ibm_kingston reads that start from a reset qubit.

Metadata and submitted circuits decide every field; no outcome is counted. A run of
results/live enters when it is not one of the twelve state-preparation runs that the
exploratory lifetime read used, it retains ISA circuits, and a job of it ran on
ibm_kingston with init_qubits on. Per PUB and physical qubit:

- first: the (register, bit) of a read preceded by diagonal operations only, so the
  qubit holds what the reset and the earlier circuits left.
- final: the (register, bit, kind) of a read after which only delays, barriers and rz
  act, with kind "g" (the read is a ground read) or "p" (the qubit was driven first).

The pair classes join PUB i to PUB i+1 of the same shot: G (final g, then first) and
P (final p, then first). The reads of a pair lie rep_delay plus the duration of the
later circuit apart under the documented column-wise execution order. A layered circuit
holds an operation after a measurement, so its reads need not lie at its end.

    python inventory.py --out inventory.json | --check inventory.json
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

DT = 4e-9
BACKEND = "ibm_kingston"
# The state-preparation runs whose lag the exploratory read used (a4_lag1_memory.json).
SPENT = (
    "2026-10-18T083402",
    "2026-10-18T083403",
    "2026-10-18T083404",
    "2026-10-18T214519",
    "2026-10-18T220218",
    "2026-10-26T190449",
    "2026-10-26T190506",
    "2026-10-27T010741",
    "2026-10-27T010917",
    "2026-10-27T011025",
    "2026-10-27T011140",
)
DIAGONAL = frozenset({"rz", "delay", "barrier", "id", "cz", "rzz", "z", "s", "sdg", "t", "tdg"})
IDLE = frozenset({"rz", "delay", "barrier"})


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def classify(circuit: Any) -> tuple[dict[int, list[Any]], dict[int, list[Any]]]:
    """(first, final) maps of one ISA circuit, keyed by physical qubit."""
    driven: set[int] = set()
    first: dict[int, list[Any]] = {}
    final: dict[int, list[Any]] = {}
    measured: set[int] = set()
    for instruction in circuit.data:
        name = instruction.operation.name
        qubits = [circuit.find_bit(q).index for q in instruction.qubits]
        if name == "measure":
            qubit = qubits[0]
            ((register, bit),) = circuit.find_bit(instruction.clbits[0]).registers
            where = [register.name, bit]
            ground = qubit not in driven
            if ground and qubit not in measured:
                first[qubit] = where
            final[qubit] = [*where, "g" if ground else "p"]
            measured.add(qubit)
            continue
        for qubit in qubits:
            if name not in IDLE:
                final.pop(qubit, None)
            if name not in DIAGONAL:
                driven.add(qubit)
    return first, final


def layered(circuit: Any) -> bool:
    """Whether an operation follows a measurement, so a first read can lie before the circuit ends."""
    measured = False
    for instruction in circuit.data:
        name = instruction.operation.name
        if name == "measure":
            measured = True
        elif measured and name not in IDLE:
            return True
    return False


def job_entry(item: tuple[str, str]) -> dict[str, Any] | None:
    from qiskit import qpy

    run, job = Path(item[0]), Path(item[1])
    meta = json.loads((job / "result_metadata.json").read_text())
    execution = meta.get("options", {}).get("execution", {})
    record = json.loads((run / "record.json").read_text())
    backend_of = {e["name"]: e.get("backend") for e in record.get("execution_pubs") or []}
    backends = sorted(record.get("backends") or {})
    with (run / "isa.qpy").open("rb") as handle:
        circuits: dict[str, list[Any]] = collections.defaultdict(list)
        for circuit in qpy.load(handle):
            circuits[circuit.name].append(circuit)
    index = json.loads((job / "index.json").read_text())["files"]
    pubs: list[dict[str, Any]] = []
    for path in sorted(job.glob("pub_*.json"), key=lambda p: int(p.stem.split("_")[1])):
        raw = json.loads(path.read_text())
        name = raw["pub_name"]
        backend = backend_of.get(name) or (backends[0] if len(backends) == 1 else None)
        if backend != BACKEND:
            return None
        require(len(circuits[name]) == 1, f"{run.name}: circuit name {name} is not unique")
        duration = raw["metadata"]["compilation"]["scheduler_timing"]["circuit_duration"]
        first, final = classify(circuits[name][0])
        pubs.append(
            {
                "file": path.name,
                "sha256": index[path.name],
                "circuit_us": round(duration * DT * 1e6, 3),
                "layered": layered(circuits[name][0]),
                "shots": max(r["num_shots"] for r in raw["registers"].values()),
                "first": {str(q): v for q, v in sorted(first.items())},
                "final": {str(q): v for q, v in sorted(final.items())},
            }
        )
    require(execution.get("init_qubits", True) is True, f"{run.name}: init_qubits is off")
    require(len({p["shots"] for p in pubs}) == 1, f"{run.name}: PUBs differ in shots")
    rep_us = round(float(execution.get("rep_delay") or 2.5e-4) * 1e6, 3)
    return {
        "run": run.name,
        "job": job.name,
        "calibration": (record.get("backends") or {}).get(BACKEND, {}).get("calibration"),
        "rep_delay_us": rep_us,
        "shots": pubs[0]["shots"],
        "slot_us": round(sum(rep_us + p["circuit_us"] for p in pubs), 3),
        "pubs": pubs,
    }


def candidates() -> tuple[list[tuple[str, str]], list[str]]:
    jobs: list[tuple[str, str]] = []
    skipped: list[str] = []
    for run in sorted((ROOT / "results/live").iterdir()):
        found = sorted(j for j in run.glob("raw/*") if any(j.glob("pub_*.json")))
        if not found or run.name.startswith(SPENT):
            continue
        if not ((run / "isa.qpy").exists() and (run / "record.json").exists()):
            skipped.append(run.name)
            continue
        jobs += [(str(run), str(job)) for job in found]
    return jobs, skipped


def pair_counts(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    table: dict[tuple[str, str, int, float], list[int]] = collections.defaultdict(lambda: [0, 0])
    for job in jobs:
        for before, after in zip(job["pubs"], job["pubs"][1:], strict=False):
            gap = round(job["rep_delay_us"] + after["circuit_us"])
            for qubit, read in before["final"].items():
                if qubit in after["first"]:
                    cell = table[(job["run"], read[2], gap, job["slot_us"])]
                    cell[0] += 1
                    cell[1] += job["shots"]
    return [
        {"run": run, "class": kind.upper(), "gap_us": gap, "slot_us": slot, "pairs": n, "shot_pairs": m}
        for (run, kind, gap, slot), (n, m) in sorted(table.items())
    ]


def build_result() -> dict[str, Any]:
    items, skipped = candidates()
    jobs = [j for j in ordered_map(job_entry, items, min_items=2) if j is not None]
    jobs = [j for j in jobs if any(p["first"] or p["final"] for p in j["pubs"])]
    return {"backend": BACKEND, "spent": list(SPENT), "skipped_runs": skipped, "jobs": jobs, "pairs": pair_counts(jobs)}


def encode(result: dict[str, Any]) -> str:
    return json.dumps(result, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = encode(build_result())
    if args.out:
        args.out.write_text(text)
        return 0
    return 0 if args.check.read_text() == text else 1


if __name__ == "__main__":
    raise SystemExit(main())
