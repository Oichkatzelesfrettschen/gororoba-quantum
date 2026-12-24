"""What a switch of the input mode inside a qpu:belenos job does to the routing, over every retained one-photon job.

Exploratory: written on 2026-12-24 after the runs were read. Every retained setting that sends one photon into the
24-mode chip enters, with the total variation distance of its one-click distribution from the ideal of its served mesh.

  switching_jobs: each job whose settings use more than one input mode, with the distances by input mode.
  same_input_jobs: the jobs of 2026-11-28 and later that keep one input mode.
  failing_input_20: for the failing settings of the switching jobs of 2026-11-28, the distance to the nearest other
    input of the same mesh and, after another mesh, to that mesh and to the counts of the setting before.
  repeats_of_the_setting_before: settings of any job that lie within NEAR of the ideal of the setting before them and
    beyond FAR from their own, with the distance of the returned circuit from the requested column.

Usage: python3 docs/evidence/quandela/input-switching/input_switching.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening-states"))

import opening_states  # noqa: E402

import parallel  # noqa: E402  (on sys.path once opening_states is imported)

mesh = opening_states.mesh
RECORD = HERE / "result.json"
OUTAGE_DAY = "2026-11-28"
NEAR, FAR = 0.1, 0.9


class Ideals:
    """The ideal one-photon output distributions of the served meshes, each computed at its first use."""

    def __init__(self) -> None:
        self.elements: dict[str, Any] = {}
        self.known: dict[tuple[str, int], np.ndarray] = {}

    def add(self, circuit: str) -> str:
        served: str = mesh.mesh_sha(circuit)
        if served not in self.elements:
            self.elements[served] = mesh.decode(circuit)
        return served

    def __call__(self, served: str, source: int) -> np.ndarray:
        if (served, source) not in self.known:
            elements = self.elements[served]
            phases = [v for kind, _, v in elements if kind == "ps"]
            self.known[served, source] = mesh.propagate(elements, phases, source)[0]
        return self.known[served, source]


def one_photon_settings(run: Path, ideal: Ideals) -> list[dict[str, Any]]:
    """The settings of a run that send one photon into the whole chip, in order; an empty list for any other run."""
    inner = mesh.raw_result(run)
    rows = []
    for index, entry in enumerate(inner.get("results_list") or [inner]):
        if "computed_circuit" not in entry or "computed_input" not in entry:
            continue
        occupation = entry["computed_input"].rsplit("|", 1)[1].rstrip(">").split(",")
        photons = [k for k, n in enumerate(occupation) if n != "0"]
        if len(occupation) != mesh.MODES or len(photons) != 1 or occupation[photons[0]] != "1":
            continue
        served = ideal.add(entry["computed_circuit"])
        counts = np.zeros(mesh.MODES)
        for state, n in mesh.bscount(entry["results"]).items():
            if sum(state) == 1:
                counts[state.index(1)] += n
        shares = counts / counts.sum()
        distance = opening_states.distance(shares, ideal(served, photons[0]))
        rows.append({"index": index, "input": photons[0], "mesh": served, "shares": shares, "distance": distance})
    return rows


def spread(values: list[float]) -> dict[str, Any]:
    return {"settings": len(values), "least": f"{min(values):.3f}", "largest": f"{max(values):.3f}"}


def summary(submitted: str, name: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    inputs = sorted({row["input"] for row in rows})
    return {
        "submitted_utc": submitted,
        "job": name,
        "meshes": len({row["mesh"] for row in rows}),
        "switches": sum(a["input"] != b["input"] for a, b in zip(rows, rows[1:], strict=False)),
        "distances": {str(k): spread([row["distance"] for row in rows if row["input"] == k]) for k in inputs},
    }


def run_findings(item: tuple[str, Path]) -> dict[str, Any]:
    """What one run adds to the record; the unit that parallel.ordered_map maps."""
    name, run = item
    ideal = Ideals()
    submitted = json.loads((run / "submission.json").read_text(encoding="utf-8"))["submitted_utc"]
    rows = one_photon_settings(run, ideal)
    switches = len({row["input"] for row in rows}) > 1
    design = json.loads((run / "cases.json").read_text(encoding="utf-8")).get("settings") or []
    own: list[float] = []
    held: list[float] = []
    copied: list[float] = []
    repeats = []
    for before, row in zip([None, *rows], rows, strict=False):
        failed = submitted[:10] == OUTAGE_DAY and row["input"] == 20 and row["distance"] > opening_states.LIMIT
        if failed and switches:
            shares, served = row["shares"], row["mesh"]
            own.append(min(opening_states.distance(shares, ideal(served, k)) for k in range(mesh.MODES)))
            if before is not None and before["mesh"] != served:
                held.append(opening_states.distance(shares, ideal(before["mesh"], 20)))
                copied.append(opening_states.distance(shares, before["shares"]))
        if before is None or before["index"] + 1 != row["index"]:
            continue
        to_before = opening_states.distance(row["shares"], ideal(before["mesh"], before["input"]))
        if to_before < NEAR and row["distance"] > FAR:
            asked = np.zeros(mesh.MODES)
            column = np.array(design[row["index"]]["column"])
            asked[: len(column)] = (column**2).sum(axis=1)
            returned = ideal(row["mesh"], row["input"])
            repeats.append(
                {
                    "job": name,
                    "index": row["index"],
                    "distance_from_own": f"{row['distance']:.3f}",
                    "distance_from_setting_before": f"{to_before:.3f}",
                    "returned_circuit_from_the_requested_one": f"{opening_states.distance(asked, returned):.3f}",
                }
            )
    return {
        "settings": len(rows),
        "meshes": set(ideal.elements),
        "switching": [summary(submitted, name, rows)] if switches else [],
        "steady": [summary(submitted, name, rows)] if rows and not switches and submitted >= OUTAGE_DAY else [],
        "own": own,
        "held": held,
        "copied": copied,
        "repeats": repeats,
    }


def record() -> dict[str, Any]:
    found = parallel.ordered_map(run_findings, opening_states.collected(), min_items=2)

    def joined(key: str) -> list[Any]:
        return [entry for part in found for entry in part[key]]

    own, held, copied = joined("own"), joined("held"), joined("copied")
    return {
        "schema": "belenos-input-switching-v1",
        "one_photon_settings": sum(part["settings"] for part in found),
        "meshes": len(set(joined("meshes"))),
        "switching_jobs": joined("switching"),
        "same_input_jobs": joined("steady"),
        "failing_input_20": {
            "settings": len(own),
            "least_distance_from_any_input_of_the_same_mesh": f"{min(own):.3f}",
            "after_another_mesh": len(held),
            "least_distance_from_the_mesh_before_at_input_20": f"{min(held):.3f}",
            "least_distance_from_the_counts_before": f"{min(copied):.3f}",
        },
        "repeats_of_the_setting_before": joined("repeats"),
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
        raise SystemExit("input_switching: the record differs from the recomputation")


if __name__ == "__main__":
    main()
