"""Belenos opening budget: does the sample budget of a job's first setting decide the routing of mesh 29dc6ef8?

On mesh 29dc6ef8 (circuit of belenos_mesh/job-16, seed 20) every retained job that opened with 10,000 samples routed
the photon wrongly in its first setting, and both jobs that opened with 1,500 samples routed it correctly (F1 of
docs/archive/handoffs/belenos-first-load-hypothesis-2026-10-18.md). The rule was read off those jobs. Four jobs test it
in the order small, large, large, small, so that a drift of the hour or of the service moves both budgets alike.

A small job opens at 1,500 samples and follows with three settings of 10,000 on the same mesh; a large job is one
setting of 10,000. Every job reuses job-16's circuit.json byte for byte, seed 20, its source mode and the default
mitigations.

Usage: "$PYTHON" scripts/belenos_opening_budget.py (--build | --check | --read RUN...)
  --build  write results/quandela/cases/belenos_opening_budget/{small-0,large-0,large-1,small-1}
  --check  rebuild and compare byte for byte
  --read   print the preregistered reading of the collected runs, named in the order of JOBS; a prefix is allowed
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

import belenos_offcone_mechanisms as offcone  # noqa: E402
import qd_belenos_mesh as mesh  # noqa: E402

FAMILY = "belenos_opening_budget"
DESIGN = "docs/design/belenos-opening-budget-case.md"
SMALL, LARGE = 1500, 10000
BUDGETS = {"small": (SMALL, LARGE, LARGE, LARGE), "large": (LARGE,)}
JOBS = ("small-0", "large-0", "large-1", "small-1")
SEED = mesh.DWELL_Q1_SEED
# The limits of the hypothesis note: healthy 29dc6ef8 settings read 0.078 to 0.158 and failing ones 0.62 or more.
PASS_LIMIT, FAIL_LIMIT = 0.20, 0.50


def budgets(job: str) -> tuple[int, ...]:
    return BUDGETS[job.split("-")[0]]


def expected_seconds(job: str) -> float:
    return round(offcone.JOB_SECONDS + offcone.ENTRY_SECONDS * len(budgets(job)), 2)


def worst_seconds(job: str) -> float:
    return round(offcone.JOB_SECONDS + offcone.WORST_ENTRY_SECONDS * len(budgets(job)), 2)


def preregistered() -> dict[str, Any]:
    return {
        "question": "whether the sample budget of the opening setting decides the routing of mesh 29dc6ef8",
        "observable": "tvd_cone_from_ideal of each setting (scripts/qd_belenos_cone.py run_cells)",
        "setting": f"passes at or below {PASS_LIMIT}, fails at or above {FAIL_LIMIT}, intermediate between; void when "
        f"the served mesh does not start with {offcone.MESH_PREFIX}",
        "order": ", ".join(JOBS) + ", each submitted after the previous one is collected",
        "stopping": "a void or intermediate opening, a small opening that fails, or a large opening that passes "
        "ends the series; the jobs left are not sent",
        "readings": {
            "budget": "both small openings pass and both large openings fail",
            "not budget": "a small opening fails or a large opening passes",
            "undecided": "an opening is void or intermediate, or the series is not complete",
        },
        "persistence": "in each small job, the three later settings pass: a good opening holds without a new load; "
        "reported beside the reading and never part of it",
        "prediction": "budget, with all six later settings passing",
    }


def documents(job: str) -> dict[str, bytes]:
    source = json.loads((offcone.SOURCE / "cases.json").read_text(encoding="utf-8"))
    circuit = (offcone.SOURCE / "circuit.json").read_bytes()
    offcone.require(
        hashlib.sha256(circuit).hexdigest() == offcone.CIRCUIT_SHA256, "belenos_mesh/job-16 circuit changed"
    )
    offcone.require(worst_seconds(job) <= offcone.DURATION_MARGIN * offcone.MAX_DURATION, f"{job} leaves the margin")
    rows = [
        {
            "name": f"e{k}-s{SEED}-n{n}",
            "compilation_seed": SEED,
            "max_samples": n,
            "max_shots": offcone.SHOT_HEADROOM * n,
        }
        for k, n in enumerate(budgets(job))
    ]
    manifest = {
        "schema": source["schema"],
        "family": FAMILY,
        "job": job,
        "platforms": [offcone.PLATFORM],
        "command": source["command"],
        "gate_form": source["gate_form"],
        "min_detected_photons": source["min_detected_photons"],
        "iterations": len(rows),
        "max_samples": sum(budgets(job)),
        "max_shots": offcone.SHOT_HEADROOM * sum(budgets(job)),
        "max_duration": offcone.MAX_DURATION,
        "max_credits": round(
            offcone.PER_JOB_CREDITS + offcone.CREDITS_PER_SHOT * offcone.SHOT_HEADROOM * max(budgets(job)), 6
        ),
        "expected_seconds": expected_seconds(job),
        "census": source["census"],
        "circuit": source["circuit"],
        "blocks": source["blocks"],
        "settings": rows,
        "design": DESIGN,
        "seeded_from": {
            "case": "belenos_mesh/job-16",
            "cases_sha256": hashlib.sha256((offcone.SOURCE / "cases.json").read_bytes()).hexdigest(),
            "use": f"circuit.json byte for byte and compilation seed {SEED} (mesh {offcone.MESH_PREFIX})",
        },
        "preregistered": preregistered(),
    }
    return {"cases.json": (json.dumps(manifest, indent=1) + "\n").encode(), "circuit.json": circuit}


def verdict(distance: float | None, served: str) -> str:
    if distance is None or not served.startswith(offcone.MESH_PREFIX):
        return "void"
    if distance <= PASS_LIMIT:
        return "pass"
    return "fail" if distance >= FAIL_LIMIT else "intermediate"


def reading(series: Sequence[tuple[str, Sequence[str]]]) -> dict[str, Any]:
    """The preregistered reading from (job, verdict of each setting), in the order of JOBS."""
    offcone.require([job for job, _ in series] == list(JOBS[: len(series)]), "the runs are not a prefix of the series")
    openings = {job: verdicts[0] for job, verdicts in series}
    wrong = [j for j, v in openings.items() if v == ("fail" if j.startswith("small") else "pass")]
    if wrong:
        result = "not budget"
    elif len(series) < len(JOBS) or any(v in ("void", "intermediate") for v in openings.values()):
        result = "undecided"
    else:
        result = "budget"
    stopped = bool(wrong) or any(v in ("void", "intermediate") for v in openings.values())
    later = [v for job, verdicts in series if job.startswith("small") for v in verdicts[1:]]
    return {
        "reading": result,
        "openings": openings,
        "later_settings_passing": f"{sum(v == 'pass' for v in later)} of {len(later)}",
        "send_next": None if stopped or len(series) == len(JOBS) else JOBS[len(series)],
    }


def read(runs: Sequence[Path]) -> dict[str, Any]:
    import qd_belenos_cone as cone

    series = []
    for run in runs:
        job = json.loads((run / "cases.json").read_text(encoding="utf-8"))["job"]
        offcone.require(
            (run / "cases.json").read_bytes() == (offcone.CASES / FAMILY / job / "cases.json").read_bytes(),
            f"{run}: another case",
        )
        cells = cone.run_cells(run)
        series.append((job, [verdict(c["tvd_cone_from_ideal"], c["mesh_sha256"]) for c in cells]))
    return reading(series)


def build(check_only: bool) -> int:
    for job in JOBS:
        for name, data in documents(job).items():
            path = offcone.CASES / FAMILY / job / name
            if check_only:
                offcone.require(path.exists() and path.read_bytes() == data, f"{path.relative_to(ROOT)} differs")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
    total, worst = (round(sum(f(job) for job in JOBS), 2) for f in (expected_seconds, worst_seconds))
    print(f"{FAMILY}: {len(JOBS)} jobs, {total} s expected, {worst} s at the slowest retained rate")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--build", action="store_true")
    group.add_argument("--check", action="store_true")
    group.add_argument("--read", nargs="+", type=Path)
    args = parser.parse_args()
    if args.read:
        print(json.dumps(read(args.read), indent=1))
        return 0
    return build(check_only=args.check)


if __name__ == "__main__":
    raise SystemExit(main())
