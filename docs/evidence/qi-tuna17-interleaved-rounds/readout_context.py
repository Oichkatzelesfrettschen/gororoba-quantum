"""Neighbor readout shift and job order of the interleaved Tuna-17 series, beside the flags of circuit_repeats.json.

Post hoc and descriptive. A class-minus-all contrast changes what the other class is driven with and the state that
class holds at readout. The readout batch of the crosstalk arm changes the state alone: it prepares one class in 1 and
reads all 17 qubits, beside a circuit that prepares none.

Blocks of the record.
  readout_shift: per qubit prepared in 0, P(1) with the other class prepared in 1 minus P(1) with every qubit in 0.
  flags: each flag of the sizing rows with its retained contrast and the ratio of the two magnitudes.
  order: batches whose queue order and finish order differ, and the range of the time from one job's finish to the
    next job's queue entry, in seconds.
The batch holds no circuit with every qubit in 1, so the shift of a qubit prepared in 1 is unmeasured here.

Usage: python3 docs/evidence/qi-tuna17-interleaved-rounds/readout_context.py OUT.json
"""

from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import qi_tuna17_interleaved_cases as case  # noqa: E402

RUNS = ROOT / "results/quantum_inspire/runs"
SERIES = "2026-11-19T1735Z-t17-characterization_interleaved_tuna_17"
REPEATS = Path(__file__).with_name("circuit_repeats.json")
CLASS_A = (0, 4, 5, 6, 10, 11, 12, 16)
CLASS_B = (1, 3, 7, 8, 9, 13, 14, 15)
BATCHES = 30


def readout_shift(p1: dict[str, list[float]]) -> dict[int, float]:
    """P(1) of a qubit prepared in 0: the other class in 1, minus every qubit in 0."""
    rest = p1["readout-0.cq"]
    pairs = [(q, "xt-prep1-B.cq") for q in CLASS_A] + [(q, "xt-prep1-A.cq") for q in CLASS_B]
    return {q: p1[name][q] - rest[q] for q, name in sorted(pairs)}


def times(run: Path) -> list[tuple[datetime.datetime, datetime.datetime]]:
    jobs = json.loads((run / "results.json").read_text(encoding="utf-8"))["jobs"]
    return [
        (
            datetime.datetime.fromisoformat(j["job"]["queued_at"]),
            datetime.datetime.fromisoformat(j["job"]["finished_at"]),
        )
        for j in jobs
    ]


def order(batches: dict[str, list[tuple[datetime.datetime, datetime.datetime]]]) -> dict[str, Any]:
    differ, waits = [], []
    for run, jobs in batches.items():
        by_queue = sorted(jobs)
        if by_queue != sorted(jobs, key=lambda job: job[1]):
            differ.append(run)
        waits += [(b[0] - a[1]).total_seconds() for a, b in zip(by_queue, by_queue[1:], strict=False)]
    return {
        "batches": len(batches),
        "queue_and_finish_order_differ": differ,
        "seconds_from_finish_to_next_queue_entry": {"least": round(min(waits), 3), "most": round(max(waits), 3)},
    }


def main(out: Path) -> None:
    runs = sorted(RUNS.glob(f"{SERIES}-*"))
    if len(runs) != BATCHES:
        raise SystemExit(f"want {BATCHES} runs, found {len(runs)}")
    held = [b for b in case.read_batches([r for r in runs if "crosstalk" in r.name]) if "readout-0.cq" in b["p1"]]
    if len(held) != 1:
        raise SystemExit(f"want one readout batch, found {len(held)}")
    shift = readout_shift(held[0]["p1"])
    rows = json.loads(REPEATS.read_text(encoding="utf-8"))["sizing"]["rows"]
    record = {
        "schema": "qi-tuna17-readout-context-v1",
        "run": held[0]["run"],
        "shots": held[0]["shots"],
        "readout_shift": {str(q): round(v, 6) for q, v in shift.items()},
        "largest_shift": round(max(abs(v) for v in shift.values()), 6),
        "flags": [
            {k: r[k] for k in ("unit", "context", "qubit", "retained")}
            | {"over_shift": round(abs(r["retained"]) / abs(shift[r["qubit"]]), 1)}
            for r in rows
        ],
        "order": order({run.name: times(run) for run in runs}),
    }
    out.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
