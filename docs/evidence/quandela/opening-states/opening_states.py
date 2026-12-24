"""The wrong routing states of Belenos mesh 29dc6ef8 over every retained job, and what they have in common.

Exploratory: written on 2026-12-22 after the runs were read. Every retained setting that sent one photon into mode 20 of
mesh 29dc6ef8 enters. A setting fails when the total variation distance of its one-click distribution from the served
mesh's ideal exceeds 0.4; the script refuses a setting between 0.23 and 0.6.

  openings: the first setting of each job, with its budget and the number of input modes its settings name.
  pairs: the distance between the distributions of two failing openings, the nearest pairs first.
  counts: failing settings by position and by the number of input modes the job names. "after another mesh"
    holds the settings that follow, in their job, a setting on another mesh.

Usage: python3 docs/evidence/quandela/opening-states/opening_states.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import qd_belenos_mesh as mesh  # noqa: E402

RECORD = Path(__file__).with_name("result.json")
MESH, SOURCE, LIMIT = "29dc6ef8", 20, 0.4
RESULTS = ROOT / "results/quandela"


def distance(a: np.ndarray, b: np.ndarray) -> float:
    return 0.5 * float(np.abs(a - b).sum())


def collected() -> list[tuple[str, Path]]:
    """Every retained qpu:belenos run with counts, by its receipt and in order of submission, with a short name: the
    directory of a run submitted from its case, the submission time and the job of any other."""
    found = []
    for receipt in RESULTS.rglob("submission.json"):
        run = receipt.parent
        submission = json.loads(receipt.read_text(encoding="utf-8"))
        raw = run / "raw/result.json"
        if submission.get("platform") != "qpu:belenos" or not raw.exists():
            continue
        if json.loads(raw.read_text(encoding="utf-8")).get("results") is None:
            continue
        name = f"{run.parent.name}/{run.name}"
        if run.parent == RESULTS / "runs":
            name = f"{run.name[:18]} {json.loads((run / 'cases.json').read_text(encoding='utf-8'))['job']}"
        found.append((submission["submitted_utc"], name, run))
    return [(name, run) for _, name, run in sorted(found)]


def settings(run: Path) -> list[dict[str, Any]]:
    """The mode-20 settings of one run on the mesh, in order, with what ran before them."""
    inner = mesh.raw_result(run)
    named = json.loads((run / "cases.json").read_text(encoding="utf-8")).get("settings") or [{}]
    rows, other = [], False
    for index, entry in enumerate(inner.get("results_list") or [inner]):
        if "computed_circuit" not in entry or "computed_input" not in entry:
            continue
        served = mesh.mesh_sha(entry["computed_circuit"])[:8]
        occupation = entry["computed_input"].rsplit("|", 1)[1].rstrip(">").split(",")
        photons = [k for k, n in enumerate(occupation) if n != "0"]
        if served == MESH and photons == [SOURCE]:
            counts = np.zeros(mesh.MODES)
            samples = 0
            for state, n in mesh.bscount(entry["results"]).items():
                samples += n
                if sum(state) == 1:
                    counts[state.index(1)] += n
            elements = mesh.decode(entry["computed_circuit"])
            ideal = mesh.propagate(elements, [v for kind, _, v in elements if kind == "ps"], SOURCE)[0]
            shares = counts / counts.sum()
            rows.append(
                {
                    "index": index,
                    "samples": samples,
                    "inputs_named": len({s["input_mode"] for s in named if "input_mode" in s}),
                    "after_another_mesh": other,
                    "shares": shares,
                    "distance": distance(shares, ideal),
                }
            )
        other = other or served != MESH
    return rows


def record() -> dict[str, Any]:
    rows = [{"job": name, **row} for name, run in collected() for row in settings(run)]
    distances = sorted(row["distance"] for row in rows)
    gap = [d for d in distances if 0.23 < d < 0.6]
    if gap:
        raise SystemExit(f"opening_states: settings between the two groups: {gap}")
    openings = [r for r in rows if r["index"] == 0]
    failing = [r for r in openings if r["distance"] > LIMIT]
    pairs = sorted(
        (round(distance(a["shares"], b["shares"]), 3), a["job"], a["samples"], b["job"], b["samples"])
        for a, b in itertools.combinations(failing, 2)
    )

    def count(chosen: list[dict[str, Any]]) -> dict[str, int]:
        return {"settings": len(chosen), "failing": sum(r["distance"] > LIMIT for r in chosen)}

    plain = [r for r in rows if not r["inputs_named"]]
    return {
        "schema": "belenos-opening-states-v1",
        "largest_passing_distance": f"{max(d for d in distances if d <= LIMIT):.3f}",
        "least_failing_distance": f"{min(d for d in distances if d > LIMIT):.3f}",
        "openings": [
            {
                "job": r["job"],
                "samples": r["samples"],
                "inputs_named": r["inputs_named"],
                "distance_from_ideal": f"{r['distance']:.3f}",
            }
            for r in openings
        ],
        "nearest_pairs_of_failing_openings": [
            {"distance": f"{d:.3f}", "jobs": [a, b], "samples": [m, n]} for d, a, m, b, n in pairs[:6]
        ],
        "other_pairs_least_distance": f"{pairs[4][0]:.3f}",
        "counts": {
            "no override, opening at 10,000": count([r for r in plain if r["index"] == 0 and r["samples"] == 10000]),
            "no override, opening at 1,500": count([r for r in plain if r["index"] == 0 and r["samples"] == 1500]),
            "no override, later, same mesh so far": count(
                [r for r in plain if r["index"] > 0 and not r["after_another_mesh"]]
            ),
            "no override, after another mesh": count([r for r in plain if r["after_another_mesh"]]),
            "two inputs named, opening": count([r for r in rows if r["inputs_named"] == 2 and r["index"] == 0]),
            "two inputs named, after another mesh": count(
                [r for r in rows if r["inputs_named"] == 2 and r["after_another_mesh"]]
            ),
            "one input named, after another mesh": count(
                [r for r in rows if r["inputs_named"] == 1 and r["after_another_mesh"]]
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    elif text != RECORD.read_text(encoding="utf-8"):
        raise SystemExit("opening_states: the record differs from the recomputation")


if __name__ == "__main__":
    main()
