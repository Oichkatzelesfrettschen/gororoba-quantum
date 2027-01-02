"""Whether the qubits of the second Garnet star fail together after CZ gates, on the job of 2026-12-28.

The prediction is PREDICTION-second-star.md. Both stars ran in the same circuits; the counting is that of
shared_errors.py. The control shifts the shots of each qubit in a cycle by a different amount, which keeps the wrong
share of every qubit and takes away what two qubits share in one shot.

Usage: "$PYTHON" docs/evidence/iqm-garnet-shared-errors/second_star.py [--write | --check]
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import shared_errors as first

import iqm_records  # path set by shared_errors

RUN = first.RUNS / "2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings"
RESULT = Path(__file__).with_name("second-star.json")
SIGMAS = 3.0


def group_of(pulses: str, couplers: str) -> str:
    if pulses in ("zero", "rest", "idle"):
        return "without gates"
    return "one coupler" if couplers == "1" else "three couplers"


def leaves_together(circuits: list[first.Array]) -> list[float]:
    """Mean covariance of the errors of two leaves, and its error from the spread between the circuits."""
    pairs = list(itertools.combinations(first.LEAVES, 2))
    values = [float(np.mean([np.cov(w[:, a], w[:, b])[0, 1] for a, b in pairs])) for w in circuits]
    return [round(float(np.mean(values)), 5), round(float(np.std(values, ddof=1)) / math.sqrt(len(values)), 5)]


def shifted(wrong: first.Array) -> first.Array:
    return np.stack([np.roll(wrong[:, q], q * len(wrong) // 5) for q in range(4)], axis=1)


def verdicts(groups: dict[str, Any]) -> dict[str, bool]:
    mean, error = groups["three couplers"]["two_leaves"]
    zero, zero_error = groups["without gates"]["two_leaves"]
    wrong = groups["three couplers"]
    return {
        "P1": mean > SIGMAS * error,
        "P2": wrong["all_four_wrong"] >= 2 * wrong["all_four_wrong_if_independent"],
        "P3": abs(zero) <= SIGMAS * zero_error,
    }


def spread(values: list[float]) -> list[float]:
    return [round(float(np.mean(values)), 5), round(float(np.std(values, ddof=1)) / math.sqrt(len(values)), 5)]


def after(cells: dict[tuple[int, str, int], list[first.Array]], patches: list[list[str]]) -> dict[str, Any]:
    """Found after the verdicts: the joint errors by train and prepared center, and between the two stars."""
    stars: dict[str, Any] = {}
    for (star, train, end), rows in sorted(cells.items()):
        tables = [first.independent(w) for w in rows]
        stars.setdefault(patches[star][first.CENTER], {})[f"{train}, center in {end}"] = {
            "two_leaves": leaves_together(rows),
            "two_leaves_center_read_right": leaves_together([w[w[:, first.CENTER] == 0] for w in rows]),
            "all_four_wrong": int(sum(n[15] for n, _ in tables)),
            "all_four_wrong_if_independent": round(float(sum(e[15] for _, e in tables)), 1),
        }
    between: dict[str, list[float]] = collections.defaultdict(list)
    for (star, train, end), rows in sorted(cells.items()):
        for mine, other in zip(rows, cells[1, train, end], strict=True) if star == 0 else ():
            pairs = itertools.product(first.LEAVES, repeat=2)
            between[train].append(float(np.mean([np.cov(mine[:, a], other[:, b])[0, 1] for a, b in pairs])))
    next_shot: dict[str, list[float]] = collections.defaultdict(list)
    for (star, train, _), rows in sorted(cells.items()):
        for w in rows:
            ordered = itertools.permutations(first.LEAVES, 2)
            value = float(np.mean([np.cov(w[:-1, a], w[1:, b])[0, 1] for a, b in ordered]))
            next_shot[f"{patches[star][first.CENTER]}, {train}"].append(value)
    return {
        "stars": stars,
        "leaves_of_different_stars": {t: spread(v) for t, v in sorted(between.items())},
        "a_leaf_and_another_in_the_next_shot": {t: spread(v) for t, v in sorted(next_shot.items())},
    }


def record() -> dict[str, Any]:
    run = iqm_records.read_run(RUN)
    stars = json.loads((RUN / "prediction.json").read_text(encoding="utf-8"))["stars"]
    tables: dict[tuple[int, str], list[first.Array]] = collections.defaultdict(list)
    cells: dict[tuple[int, str, int], list[first.Array]] = collections.defaultdict(list)
    for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        pulses, couplers, _, end, where, _ = Path(row["file"]).stem.split("-")
        if where in ("first", "second"):  # one star at rest
            continue
        shots = np.asarray(measured["m"])
        for n in range(len(stars)):
            ideal = np.zeros(4, dtype=int)
            ideal[first.CENTER] = int(end[1])
            group, wrong = group_of(pulses, couplers), (shots[:, 4 * n : 4 * n + 4] != ideal).astype(int)
            tables[n, group].append(wrong)
            cells[n, pulses if group == "without gates" else group, int(end[1])].append(wrong)
    out: dict[str, Any] = {"schema": "iqm-garnet-second-star-v1", "run": RUN.name, "stars": {}}
    for n, patch in enumerate(stars):
        parts: dict[str, Any] = {}
        for title, change in (("shots", np.asarray), ("control, each qubit shifted", shifted)):
            groups = {}
            for (star, group), rows in sorted(tables.items()):
                if star == n:
                    changed = [change(w) for w in rows]
                    groups[group] = {**first.joint(changed, tuple(patch)), "two_leaves": leaves_together(changed)}
            parts[title] = {"groups": groups, "verdicts": verdicts(groups)}
        out["stars"][patch[first.CENTER]] = parts
    out["after_the_verdicts"] = after(cells, stars)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--write", action="store_true")
    choice.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
    elif args.check:
        if RESULT.read_text(encoding="utf-8") != text:
            print(f"{RESULT.name}: differs from the shots", file=sys.stderr)
            return 1
        print(f"{RESULT.name}: recomputed")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
