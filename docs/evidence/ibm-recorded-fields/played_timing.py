"""Played against planned length of every retained IBM circuit.

Planned is target_gate_lower_bound_dt of the run's record.json; played is circuit_duration of the machine's schedule.
The two meet by the name of the pub: a run can hold several jobs, and as text pub_100 sorts before pub_11.
--check recomputes the job folders that the record names and says how many folders came later.

Usage: "$PYTHON" docs/evidence/ibm-recorded-fields/played_timing.py [--check]
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402

LIVE = ROOT / "results/live"
RECORD = HERE / "played-timing.json"


def read(folder: str) -> dict[str, Any]:
    """One job: how many circuits play how many dt longer than planned, and where the reset ends."""
    path = LIVE / folder
    record = path.parents[1] / "record.json"
    planned, backend = {}, ""
    if record.exists():
        pubs = json.loads(record.read_text(encoding="utf-8")).get("execution_pubs") or []
        backend = next((pub["backend"] for pub in pubs if pub.get("backend")), "")
        planned = {pub["name"]: pub.get("target_gate_lower_bound_dt") for pub in pubs}
    longer: Counter[int] = Counter()
    resets: Counter[int] = Counter()
    unpaired = 0
    played = []
    for file in path.glob("pub_*.json"):
        pub = json.loads(file.read_text(encoding="utf-8"))
        if pub["pub_name"].startswith("ibm_"):
            backend = "_".join(pub["pub_name"].split("_")[:2])
        timing = pub["metadata"]["compilation"]["scheduler_timing"]
        played.append(f"{pub['pub_name']} {timing['circuit_duration']}\n")
        plan = planned.get(pub["pub_name"])
        if plan is None:
            unpaired += 1
            continue
        longer[timing["circuit_duration"] - plan] += 1
        rows = [line.split(",") for line in timing["timing"].splitlines()]
        ends = [int(row[3]) + int(row[4]) for row in rows if row[1].startswith("INIT")]
        if ends:
            resets[max(ends)] += 1
    return {
        "job_folder": folder,
        "backend": backend,
        "circuits": sum(longer.values()) + unpaired,
        "unpaired": unpaired,
        "played_sha256": hashlib.sha256("".join(sorted(played)).encode()).hexdigest(),  # every name with its length
        "longer_than_planned_dt": {
            "least": min(longer),
            "usual": max(longer, key=lambda n: (longer[n], -n)),
            "most": max(longer),
        }
        if longer
        else None,
        "reset_ends_dt": sorted(resets),
    }


def compute(folders: list[str]) -> dict[str, Any]:
    jobs = list(parallel.ordered_map(read, folders, min_items=1))
    paired = [job for job in jobs if job["longer_than_planned_dt"]]
    usual = Counter((job["backend"], job["longer_than_planned_dt"]["usual"]) for job in paired)
    even = [
        job for job in paired if job["longer_than_planned_dt"]["most"] - job["longer_than_planned_dt"]["least"] <= 3
    ]
    return {
        "schema": "ibm-played-timing-v1",
        "job_folders": len(jobs),
        "circuits": sum(job["circuits"] for job in jobs),
        "circuits_without_a_plan": sum(job["unpaired"] for job in jobs),
        "folders_with_one_excess_within_3_dt": len(even),
        "folders_by_backend_and_usual_excess_dt": {f"{b} {n}": count for (b, n), count in sorted(usual.items())},
        "jobs": jobs,
    }


def main() -> int:
    found = sorted({str(p.parent.relative_to(LIVE)) for p in LIVE.glob("*/raw/*/pub_*.json")})
    if "--check" in sys.argv[1:]:
        retained = RECORD.read_text(encoding="utf-8")
        named = [job["job_folder"] for job in json.loads(retained)["jobs"]]
        same = json.dumps(compute(named), indent=1) + "\n" == retained
        later = len(set(found) - set(named))
        print(f"{RECORD.name}: {'recomputed' if same else 'differs'}, {later} job folders came later")
        return 0 if same else 1
    RECORD.write_text(json.dumps(compute(found), indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
