"""Shot reduction and verdicts for the center of an IQM star and a leaf that no gate touches.

Input: shots of circuits named TIMING-READING-rREPEAT-cCOPY with eight bits, four for each of two stars. The statistic
of a circuit is the covariance of the errors of the center and the leaf: the share of the shots with both wrong less
the product of their two shares. A pattern is a difference of covariances less the same difference after a wait, so it
is no share of the shots. scripts/iqm_idle_neighbor_case.py describes the timings and readings and builds the circuits.
"""

from __future__ import annotations

import collections
import json
import math
from collections.abc import Collection
from pathlib import Path
from typing import Any

import numpy as np

import iqm_records
import parallel

Array = np.ndarray[Any, np.dtype[Any]]
Cell = tuple[str, str]  # timing, reading
GATE_LEAF, OTHER, CENTER, SUSPECT = range(4)  # positions in a star
CLEAN = 2.0  # errors of the first pulse from which level 2 is no longer named alone
SIGMAS = 3.0
LEAST_SWAP = 0.65  # least share that the half turn 12 moves
LEAST = 0.002  # the pattern does not recur if early lies below; the retained one is 0.0044 on QB8


def ideal(kind: str) -> list[int]:
    """Bits of a star on a chip without errors: the leaves in 0; after second and lift the center is in 2, read as 1."""
    bits = [0] * 4
    bits[CENTER] = int(kind != "flip")
    return bits


def together(wrong: Array) -> Array:
    """Of one circuit and one star: covariance of the errors of the center with those of the suspect, the other and the
    leaf of the gate, its error from the shots for the suspect, and the wrong share of the center."""
    away = wrong - wrong.mean(0)
    terms = away[:, CENTER, None] * away[:, [SUSPECT, OTHER, GATE_LEAF]]
    return np.array([*terms.mean(0), terms[:, 0].std() / math.sqrt(len(wrong)), wrong[:, CENTER].mean()])


def optics(wrong: dict[Cell, float]) -> dict[str, float]:
    """What the readings after a wait tell of the turn 12 and of level 2, from the shares of ones of the center.

    lift gives m r2 + (1 - m) r1 and second m r2 + (1 - m) r0, with r0, r1 and r2 the shares of ones of the levels."""
    r1, r0 = 1 - wrong["wait", "stay"], wrong["wait", "flip"]
    second, lift = 1 - wrong["wait", "second"], 1 - wrong["wait", "lift"]
    moved = 1 - (lift - second) / (r1 - r0)
    r2 = (lift - (1 - moved) * r1) / moved if moved > 0.1 else r1
    even = (r1 - second) / (r1 - r0)  # weight of stay at which a center in 0 leaves the contrast of level 2
    pattern = 2 * r2 - r1 - r0
    level = (2 * moved - 1) * (r2 - r0) + even * (r1 - r2)
    return {"moved": moved, "reads_one": r2, "even": even, "ratio": level / pattern if pattern > 0.1 else 0.0}


def assess(rows: dict[Cell, list[Array]]) -> dict[str, Any]:
    """The verdicts on one star from together() of every circuit, by cell."""
    mean = {cell: np.mean(row, axis=0) for cell, row in rows.items()}
    # The scatter of the circuits over that of their shots, from all cells; in the retained job it is 1.07.
    scatter = sum(float(np.var([v[0] for v in row], ddof=1)) * (len(row) - 1) for row in rows.values())
    expected = sum(float(np.mean([v[3] ** 2 for v in row])) * (len(row) - 1) for row in rows.values())
    excess = max(1.0, math.sqrt(scatter / expected))

    def error(cell: Cell) -> float:
        return excess * math.sqrt(float(np.mean([v[3] ** 2 for v in rows[cell]])) / len(rows[cell]))

    def of(*parts: tuple[float, str, dict[str, float]]) -> tuple[float, float]:
        """A sum of contrasts, each less its value after a wait, and its error."""
        total: dict[Cell, float] = collections.defaultdict(float)
        for factor, timing, weights in parts:
            for kind, w in weights.items():
                total[timing, kind] += factor * w
                total["wait", kind] -= factor * w
        value = sum(w * float(mean[cell][0]) for cell, w in total.items())
        return value, math.sqrt(sum((w * error(cell)) ** 2 for cell, w in total.items()))

    def above(found: tuple[float, float]) -> bool:
        return found[0] > SIGMAS * found[1]

    seen = optics({cell: float(v[4]) for cell, v in mean.items()})
    pattern = {"flip": 1.0, "stay": -1.0}
    level = {"second": 1.0, "stay": seen["even"]}
    pulse = {"twice": 1.0, "stay": -1.0}
    found = {timing: of((1.0, timing, pattern)) for timing in ("early", "overlap", "held")}
    recurs = {timing: above(v) for timing, v in found.items()}

    def under_half(timing: str, of_timing: str) -> bool:
        return above(of((0.5, of_timing, pattern), (-1.0, timing, pattern)))

    if recurs["overlap"]:
        cause = "undecided"
        if under_half("held", "overlap"):
            cause = "the pulse on the leaf during the gate"
        elif recurs["held"]:
            more = above(of((1.0, "overlap", pattern), (-1.0, "held", pattern)))
            cause = "a waiting leaf" + (", and more with the pulse" if more else "")
    elif recurs["early"]:
        cause = "the reading right after the gate" if under_half("overlap", "early") else "undecided"
    else:
        gone = all(v + SIGMAS * e < LEAST for v, e in (found["early"], found["overlap"]))
        cause = "the pattern does not recur" if gone else "undecided"
    two, two_error = of((1.0, "overlap", level))
    mechanism = "not asked"
    if recurs["overlap"]:
        mechanism = "undecided"
        if above((two, two_error)):
            # A detuned center lets both turns fail in part: it shows in twice, or in second beyond the pattern.
            first = of((1.0, "overlap", pulse))
            clean = first[0] < CLEAN * first[1] and above(of((1.0, "overlap", pattern), (-1.0, "overlap", pulse)))
            beyond = above(of((1.0, "overlap", level), (-max(1.0, seen["ratio"]), "overlap", pattern)))
            mechanism = "level 2" if clean and not beyond else "level 2 or a detuned center"
        elif two <= 0 and above(of((seen["ratio"], "overlap", pattern), (-1.0, "overlap", level))):
            mechanism = "not level 2"
    usable = seen["moved"] >= LEAST_SWAP
    return {
        "verdict": f"{cause}; {mechanism}" if usable else "void: the turn 12 moves too little",
        "scatter_over_shots": round(excess, 3),
        "readings_after_a_wait": {k: round(v, 3) for k, v in seen.items()},
        "pattern": {timing: [round(v, 5), round(e, 5)] for timing, (v, e) in found.items()},
        "level 2": [round(two, 5), round(two_error, 5)],
        "level 2 expected": round(seen["ratio"] * found["overlap"][0], 5),
        "first pulse": [round(v, 5) for v in of((1.0, "overlap", pulse))],
        "cells": {
            "-".join(cell): {
                "suspect": [round(float(v[0]), 5), round(error(cell), 5)],
                "other": round(float(v[1]), 5),
                "leaf of the gate": round(float(v[2]), 5),
                "wrong_center": round(float(v[4]), 4),
            }
            for cell, v in mean.items()
        },
    }


def read_shots(names: list[str], shots: list[Any], stars: list[list[str]], cells: Collection[Cell]) -> dict[str, Any]:
    """The verdict on each star from the shots of the named circuits; cells: all (timing, reading) that must occur."""
    items, keys = [], []
    for name, measured in zip(names, shots, strict=True):
        timing, kind, _, _ = name.split("-")
        read = np.asarray(measured["m"])
        if read.ndim != 2 or read.shape[1] != 8 or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{name}: not eight bits per shot")
        for n in range(2):
            keys.append((n, (timing, kind)))
            items.append((read[:, 4 * n : 4 * n + 4] != np.array(ideal(kind))).astype(float))
    rows: dict[int, dict[Cell, list[Array]]] = {n: collections.defaultdict(list) for n in range(2)}
    for (n, cell), row in zip(keys, parallel.ordered_map(together, items), strict=True):
        rows[n][cell].append(row)
    if any(set(r) != set(cells) for r in rows.values()):
        raise iqm_records.RecordError("a cell is missing")
    return {patch[CENTER]: {"suspect": patch[SUSPECT], **assess(rows[n])} for n, patch in enumerate(stars)}


def analyze(run_dirs: list[Path], case_dir: Path, jobs: Collection[str], cells: Collection[Cell]) -> dict[str, Any]:
    """Both jobs together; one alone only if the other did not complete, by the same rule."""
    names: list[str] = []
    shots: list[Any] = []
    billed = {}
    for run_dir in run_dirs:
        run = iqm_records.read_run(run_dir)
        if run.submission["qc"] != "garnet" or run.results["status"] != "completed":
            raise iqm_records.RecordError(f"{run_dir.name}: not a completed Garnet run")
        for file in ("cases.json", "prediction.json"):
            if (run_dir / file).read_bytes() != (case_dir / file).read_bytes():
                raise iqm_records.RecordError(f"{run_dir.name}/{file} differs from the case")
        if run.job["compilation"]["calibration_set_id"] != run.row["options"]["calibration_set_id"]["garnet"]:
            raise iqm_records.RecordError(f"{run_dir.name}: the job ran on another calibration set")
        job = str(run.row["job"])
        if job in billed:
            raise iqm_records.RecordError(f"{job} is given twice")
        billed[job] = run.billed_seconds
        names += [Path(row["file"]).stem for row in run.row["circuits"]]
        shots += run.completed_measurements()
    stars = json.loads((case_dir / "prediction.json").read_text(encoding="utf-8"))["stars"]
    return {
        "schema": "iqm-idle-neighbor-v1",
        "runs": [run_dir.name for run_dir in run_dirs],
        "missing": [job for job in jobs if job not in billed],
        "billed_seconds": billed,
        "stars": read_shots(names, shots, stars, cells),
    }
