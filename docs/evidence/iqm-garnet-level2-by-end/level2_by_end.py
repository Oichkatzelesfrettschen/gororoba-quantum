"""Whether the errors of a star's center and its leaves come together at one end of the trains only (PREDICTION.md).

Usage: "$PYTHON" docs/evidence/iqm-garnet-level2-by-end/level2_by_end.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_gate_loss_case as gate_loss  # noqa: E402
import iqm_link_check as link_check  # noqa: E402
import iqm_loss_setting_case as case  # noqa: E402

import iqm_records  # noqa: E402
import parallel  # noqa: E402

RUN = ROOT / "results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings"
CHECKS = {
    name: ROOT / "results/iqm/runs" / f"2026-12-25T{stamp}Z-garnet-a5-kernel-link-check-garnet-check-{name}"
    for name, stamp in (("a", "183454"), ("b", "183907"))
}
Array = np.ndarray[Any, np.dtype[Any]]


def of_circuit(wrong: Array) -> Array:
    """Wrong share of the center, of each leaf, and the covariance of the center with each leaf."""
    center = wrong[:, case.CENTER]
    leaves = wrong[:, [n for n in range(4) if n != case.CENTER]]
    joint = ((center - center.mean())[:, None] * (leaves - leaves.mean(0))).mean(0)
    return np.array([center.mean(), *leaves.mean(0), *joint])


def shot_error(wrong: Array) -> float:
    """Standard error of the summed covariance from the shots."""
    center = wrong[:, case.CENTER]
    leaves = wrong[:, [n for n in range(4) if n != case.CENTER]]
    terms = (center - center.mean()) * (leaves - leaves.mean(0)).sum(1)
    return float(terms.std(ddof=1) / np.sqrt(len(terms)))


def of_star(item: tuple[Array, Array]) -> tuple[Array, float]:
    """of_circuit and shot_error of one star in one circuit, from its shots and the bits it should end in."""
    wrong = (item[0] != item[1]).astype(float)
    return of_circuit(wrong), shot_error(wrong)


def last_pulses(circuit: dict[str, Any], qubit: str) -> int:
    """Pulses on a qubit after the last gate of the circuit."""
    steps = circuit["instructions"]
    last = max(n for n, step in enumerate(steps) if step["name"] == "cz")
    return sum(step["name"] == "prx" and step["locus"] == [qubit] for step in steps[last + 1 :])


def earlier(run_dir: Path) -> dict[str, Any]:
    """The same covariance in the coupler circuits of 2026-12-25, whose center ends in 0 or 1 with or without a flip
    after its last gate."""
    patch = case.star.source_patch()
    run = iqm_records.read_run(run_dir)
    by_cell: dict[str, dict[int, float]] = collections.defaultdict(dict)
    split: dict[str, list[float]] = collections.defaultdict(list)
    controls: dict[int, list[float]] = collections.defaultdict(list)
    pulses: dict[int, set[int]] = collections.defaultdict(set)
    circuits, items = [], []
    for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        stem = Path(row["file"]).stem
        circuit = json.loads((run_dir / row["file"]).read_text(encoding="utf-8"))
        if stem.startswith("read-"):
            ideal = [int(b) for b in stem.split("-")[1]]
        elif "-zz-" in stem:
            ideal = list(link_check.ideal_bits(circuit, patch))
        else:
            continue
        circuits.append((stem, circuit, ideal))
        items.append((np.asarray(measured["m"]), np.array(ideal)))
    for (stem, circuit, ideal), (read, _) in zip(circuits, parallel.ordered_map(of_star, items), strict=True):
        end, value = int(ideal[case.CENTER]), float(read[4:].sum())
        if stem.startswith("read-"):
            controls[end].append(value)
        else:
            by_cell[stem.rsplit("-", 1)[0]][end] = value
            pulses[end].add(last_pulses(circuit, patch[case.CENTER]))
            flipped = gate_loss.bits_before_gates(circuit, patch)[-1][1] != end
            split[f"end {end}, {'flipped' if flipped else 'not flipped'} after the last gate"].append(value)
    gaps = [ends[0] - ends[1] for ends in by_cell.values()]
    error = float(np.std(gaps, ddof=1) / np.sqrt(len(gaps)))
    return {
        "cells": len(gaps),
        "covariance": [round(float(np.mean([ends[e] for ends in by_cell.values()])), 5) for e in (0, 1)],
        "gap": round(float(np.mean(gaps)), 5),
        "error": round(error, 5),
        "t": round(float(np.mean(gaps)) / error, 2),
        "cells_with_a_positive_gap": sum(g > 0 for g in gaps),
        "without_gates": [round(float(np.mean(controls[e])), 5) for e in (0, 1)],
        "pulses_on_the_center_after_the_last_gate": [sorted(pulses[e]) for e in (0, 1)],
        "by_last_flip": {k: [len(v), round(float(np.mean(v)), 5)] for k, v in sorted(split.items())},
    }


def analyze() -> dict[str, Any]:
    run = iqm_records.read_run(RUN)
    stars = json.loads((RUN / "prediction.json").read_text(encoding="utf-8"))["stars"]
    rows: dict[tuple[int, str, int], list[tuple[Array, float]]] = collections.defaultdict(list)
    keys: list[tuple[int, str, int]] = []
    items: list[tuple[Array, Array]] = []
    for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        pulses, couplers, gates, last, where, _ = Path(row["file"]).stem.split("-")
        if where in ("first", "second"):
            continue
        bits = np.zeros(4, dtype=int)
        bits[case.CENTER] = int(last[1])
        shots_of = np.asarray(measured["m"])
        for n in range(len(stars)):
            keys.append((n, f"{pulses}-{couplers}-{gates}", int(last[1])))
            items.append((shots_of[:, 4 * n : 4 * n + 4], bits))
    for key, read in zip(keys, parallel.ordered_map(of_star, items), strict=True):
        rows[key].append(read)
    out: dict[str, Any] = {}
    for n, patch in enumerate(stars):
        table = {}
        cells: list[str] = sorted({cell for m, cell, _ in rows if m == n})
        spread = [np.var([v[4:].sum() for v, _ in rows[n, cell, end]], ddof=1) for cell in cells for end in (0, 1)]
        between = float(np.mean(spread))  # shots included
        for cell in cells:
            ends = []
            for end in (0, 1):
                values = np.array([v for v, _ in rows[n, cell, end]])
                shots = float(np.mean([e**2 for _, e in rows[n, cell, end]]))
                own = float(np.var(values[:, 4:].sum(1), ddof=1))
                ends.append((values.mean(0), max(shots, between, own) / len(values)))
            gap = float(ends[0][0][4:].sum() - ends[1][0][4:].sum())
            table[cell] = {
                "wrong_center": [round(float(v[0]), 4) for v, _ in ends],
                "wrong_leaves": [[round(float(x), 4) for x in v[1:4]] for v, _ in ends],
                "covariance_by_leaf": [[round(float(x), 5) for x in v[4:]] for v, _ in ends],
                "covariance": [round(float(v[4:].sum()), 5) for v, _ in ends],
                "gap": round(gap, 5),
                "gap_in_errors": round(gap / float(np.sqrt(ends[0][1] + ends[1][1])), 2),
            }
        out[patch[case.CENTER]] = {"leaves": [q for m, q in enumerate(patch) if m != case.CENTER], "cells": table}
    return {
        "schema": "iqm-level2-by-end-v1",
        "run": RUN.name,
        "order": ["end 0", "end 1"],
        "stars": out,
        "coupler checks of 2026-12-25": {name: earlier(path) for name, path in CHECKS.items()},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--out", type=Path)
    choice.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(analyze(), indent=1) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            print(f"{args.check.name}: differs", file=sys.stderr)
            return 1
        print(f"{args.check.name}: recomputed")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
