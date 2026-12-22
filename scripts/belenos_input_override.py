"""Belenos input override: does naming the input mode in each setting still route the photon correctly?

A job can name an input mode in each of its settings, which lets one job read several columns of a block. In the three
jobs of belenos_offcone_mechanisms (2026-11-28) that did so, all 45 settings on mesh 29dc6ef8 from mode 20 read a wrong
routing; without the override all 16 retained settings that followed another mesh in their job read it correctly
(docs/evidence/quandela/opening-states). Those jobs also switched between two source modes.

The override job repeats the retained replay belenos_job16_replay/job-00 (circuit.json byte for byte, seeds 46667 and 20
in turn, 10,000 samples) and adds the input mode that the circuit has already, 20, to every setting. The control job is
the same without the field and is sent only when the override job reads "wrong".

Usage: "$PYTHON" scripts/belenos_input_override.py (--build | --check | --read RUN [CONTROL_RUN])
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import belenos_job16_replay as replay  # noqa: E402
import belenos_offcone_mechanisms as offcone  # noqa: E402

FAMILY = "belenos_input_override"
DESIGN = "docs/design/belenos-input-override-case.md"
JOBS = ("override", "control")
SOURCE_MODE = 20
# The opening loads the other mesh, so every seed-20 setting follows a load.
SEEDS = (replay.SEED_REFERENCE["value"], replay.SEED_Q1)
PREFIXES = {replay.SEED_REFERENCE["value"]: "14a96ca6", replay.SEED_Q1: offcone.MESH_PREFIX}
ENTRIES, SAMPLES = 6, replay.SAMPLES
# No retained setting of mesh 29dc6ef8 lies between 0.165 and 0.619.
PASS_LIMIT, FAIL_LIMIT = 0.20, 0.50
# A job reserves time at launch; the cap keeps the reservation near the need (hypothesis: it reserves max_duration).
MAX_DURATION = 90


def expected_seconds() -> float:
    return round(offcone.JOB_SECONDS + offcone.ENTRY_SECONDS * ENTRIES, 2)


def worst_seconds() -> float:
    return round(offcone.JOB_SECONDS + offcone.WORST_ENTRY_SECONDS * ENTRIES, 2)


def rows(job: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for k in range(ENTRIES):
        seed = SEEDS[k % 2]
        out.append({"name": f"e{k}-s{seed}-n{SAMPLES}", "compilation_seed": seed})
        if job == "override":
            out[-1]["input_mode"] = SOURCE_MODE
    return out


def preregistered() -> dict[str, Any]:
    return {
        "question": "whether naming the circuit's own input mode in every setting changes the routing of mesh 29dc6ef8",
        "observable": "tvd_cone_from_ideal of each setting (scripts/qd_belenos_cone.py run_cells)",
        "setting": f"passes at or below {PASS_LIMIT}, fails at or above {FAIL_LIMIT}, void on another mesh",
        "opening": "setting 0 is reported and decides nothing; when it does not pass, setting 1 is left out too",
        "readings_of_one_job": {
            "right": "every judged setting passes, on both meshes",
            "wrong": "every judged seed-20 setting fails, and each judged seed-46667 setting passes or fails",
            "mixed": "any other pattern, among them a void or intermediate load",
        },
        "readings_of_the_series": {
            "override works": "the override job reads right; the control is not sent",
            "override breaks the routing": "the override job reads wrong and the control reads right",
            "chip or service": "both read wrong",
            "undecided": "either job reads mixed, or the control is missing after a wrong override job",
        },
        "prediction": "override breaks the routing",
        "loads": "the three settings on mesh 14a96ca6, which the retained replay reads at 0.11 to 0.12",
        "before a report to the provider": "the pair is repeated with the control job first, since a fault that comes "
        "and goes with rate q gives this reading by chance with probability q (1 - q)",
    }


def documents(job: str) -> dict[str, bytes]:
    source = json.loads((offcone.SOURCE / "cases.json").read_text(encoding="utf-8"))
    circuit = (offcone.SOURCE / "circuit.json").read_bytes()
    offcone.require(hashlib.sha256(circuit).hexdigest() == offcone.CIRCUIT_SHA256, "job-16 circuit changed")
    offcone.require(worst_seconds() <= offcone.DURATION_MARGIN * MAX_DURATION, "the job leaves its duration margin")
    manifest = {
        "schema": source["schema"],
        "family": FAMILY,
        "job": job,
        "platforms": [offcone.PLATFORM],
        "command": source["command"],
        "gate_form": source["gate_form"],
        "min_detected_photons": source["min_detected_photons"],
        "iterations": ENTRIES,
        "max_samples": SAMPLES * ENTRIES,
        "max_shots": offcone.SHOT_HEADROOM * SAMPLES * ENTRIES,
        "max_duration": MAX_DURATION,
        "max_credits": round(offcone.PER_JOB_CREDITS + offcone.CREDITS_PER_SHOT * offcone.SHOT_HEADROOM * SAMPLES, 6),
        "expected_seconds": expected_seconds(),
        "census": source["census"],
        "circuit": source["circuit"],
        "blocks": source["blocks"],
        "settings": rows(job),
        "design": DESIGN,
        "seed_source": replay.SEED_REFERENCE,
        "seeded_from": {
            "case": "belenos_mesh/job-16",
            "cases_sha256": hashlib.sha256((offcone.SOURCE / "cases.json").read_bytes()).hexdigest(),
            "use": "circuit.json byte for byte and compilation seeds 46667 and 20",
        },
        "preregistered": preregistered(),
    }
    return {"cases.json": (json.dumps(manifest, indent=1) + "\n").encode(), "circuit.json": circuit}


def verdict(distance: float | None, served: str, seed: int) -> str:
    if distance is None or not served.startswith(PREFIXES[seed]):
        return "void"
    if distance <= PASS_LIMIT:
        return "pass"
    return "fail" if distance >= FAIL_LIMIT else "intermediate"


def job_reading(marks: Sequence[tuple[int, str]]) -> str:
    """right, wrong or mixed, from (seed, verdict) of every setting of one job in order.

    Setting 0 opens the job, the position that fails for reasons of its own, and is reported only; when it does not
    pass, setting 1 follows an unknown state and is left out as well. The other settings on seed 46667 are the loads: a
    void or intermediate one makes the job mixed, and a job reads right only when all judged settings pass."""
    offcone.require([seed for seed, _ in marks] == [SEEDS[k % 2] for k in range(ENTRIES)], "settings out of order")
    judged = marks[1:] if marks[0][1] == "pass" else marks[2:]
    loads = {mark for seed, mark in judged if seed == replay.SEED_REFERENCE["value"]}
    target = {mark for seed, mark in judged if seed == replay.SEED_Q1}
    if loads == target == {"pass"}:
        return "right"
    return "wrong" if target == {"fail"} and loads <= {"pass", "fail"} else "mixed"


def cells_reading(cells: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The verdict of every setting of one job and the reading of the job, from its cone cells."""
    marks = [
        (c["compilation_seed"], verdict(c["tvd_cone_from_ideal"], c["mesh_sha256"], c["compilation_seed"]))
        for c in cells
    ]
    return {
        "distances": [c["tvd_cone_from_ideal"] for c in cells],
        "verdicts": [mark for _, mark in marks],
        "reading": job_reading(marks),
    }


def series_reading(override: str, control: str | None) -> dict[str, Any]:
    """A control that was sent always counts: without a right control no reading names the field."""
    if control is None:
        result = "override works" if override == "right" else "undecided"
        return {"reading": result, "send_control": override == "wrong"}
    table = {
        ("wrong", "right"): "override breaks the routing",
        ("wrong", "wrong"): "chip or service",
        ("right", "right"): "override works",
    }
    return {"reading": table.get((override, control), "undecided"), "send_control": False}


def read(run: Path, job: str) -> dict[str, Any]:
    import qd_belenos_cone as cone
    import qd_belenos_mesh as mesh

    import qd_records

    qd_records.read_run(run)
    offcone.require(
        (run / "cases.json").read_bytes() == (offcone.CASES / FAMILY / job / "cases.json").read_bytes(),
        f"{run}: not the {job} job of this case",
    )
    for entry in mesh.raw_result(run)["results_list"]:
        problems = cone.entry_problems(entry, SOURCE_MODE, SAMPLES)
        offcone.require(not problems, f"{run}: {problems}")
    return {"job": job, **cells_reading(cone.run_cells(run))}


def build(check_only: bool) -> int:
    for job in JOBS:
        for name, data in documents(job).items():
            path = offcone.CASES / FAMILY / job / name
            if check_only:
                offcone.require(path.exists() and path.read_bytes() == data, f"{path.relative_to(ROOT)} differs")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
    print(f"{FAMILY}: {expected_seconds()} s a job, {worst_seconds()} s at the slowest retained rate")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--build", action="store_true")
    group.add_argument("--check", action="store_true")
    group.add_argument("--read", nargs="+", type=Path)
    args = parser.parse_args()
    if args.read:
        offcone.require(len(args.read) <= len(JOBS), "name the override run and, after it, the control run")
        jobs = [read(run, job) for run, job in zip(args.read, JOBS, strict=False)]
        control = jobs[1]["reading"] if len(jobs) > 1 else None
        print(json.dumps({"jobs": jobs, **series_reading(jobs[0]["reading"], control)}, indent=1))
        return 0
    return build(check_only=args.check)


if __name__ == "__main__":
    raise SystemExit(main())
