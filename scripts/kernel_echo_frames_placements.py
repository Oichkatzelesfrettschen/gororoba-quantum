"""Exploratory: the kernel value of e1pie26 on each placement of the collected echo and frame job.

The rule of the case (scripts/kernel_echo_frames_rule.py) reads the contrast. This script was written after the job was
read, and no prediction covers it. It gives the value 8 + 8 (c_C - c_R) / (c_C + c_R), exactly 12, for each placement
and cell with its standard error, and the scatter of the five values in units of that error. Four of the eight frames
hold as many shots as the four copies of the fixed form, so the mean over the 70 choices of four compares equal shots.
The rule is also applied with each placement left out.

The loops run serially: all 700 values of the two echo settings with five placements take 9 ms (measured on a
Linux x86-64 host with Python 3.14, 2026-12-26).

Usage: "$PYTHON" scripts/kernel_echo_frames_placements.py RUN [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_rule as rule  # noqa: E402

import kernel_echo_frames as family  # noqa: E402


def value(p: rule.Array) -> tuple[float, float]:
    """Kernel value from the shares of selector 0 by form and selector circuit, and its error from the shots alone."""
    mean = p.mean(0)
    noise = (p * (1 - p)).mean(0) / family.SHOTS / len(p)
    cplx, real = mean[1] - mean[0], mean[3] - mean[2]
    slope = 16 / (cplx + real) ** 2
    error = slope * math.sqrt(real**2 * (noise[0] + noise[1]) + cplx**2 * (noise[2] + noise[3]))
    return float(8 + 8 * (cplx - real) / (cplx + real)), error


def report(run: Path) -> dict[str, Any]:
    _, entry = json.loads((run / "collect.json").read_text(encoding="utf-8"))
    counts = rule.collected(entry, {c.name for c in family.circuits()})
    p, shots = rule.shares(counts)
    fours = [list(c) for c in itertools.combinations(range(family.COPIES, len(rule.FORMS)), family.COPIES)]
    cells = {}
    for n, echo in enumerate(family.ECHOES):
        for form, choices in (("fixed", [list(range(family.COPIES))]), ("random", fours)):
            rows = np.array([[value(one[n, c]) for one in p] for c in choices])
            whole = [value(one[n, family.COPIES :] if form == "random" else one[n, : family.COPIES]) for one in p]
            cells[f"{echo} {form}"] = {
                "values": [round(v, 2) for v, _ in whole],
                "errors": [round(e, 2) for _, e in whole],
                "spread_at_equal_shots": round(float(rows[:, :, 0].std(1, ddof=1).mean()), 2),
                "error_at_equal_shots": round(float(np.sqrt((rows[:, :, 1] ** 2).mean())), 2),
            }
    left_out = {}
    for n in range(len(p)):
        found = rule.judge(np.delete(p, n, axis=0), shots)
        left_out[str(n)] = {k: found[k] for k in ("reading", "echo_gain", "frame_scatter")}
    return {"schema": "kernel-echo-frames-placements-v1", "exact": 12, "cells": cells, "without_placement": left_out}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(report(args.run), indent=1) + "\n"
    if args.check:
        same = args.check.read_text(encoding="utf-8") == text
        print(f"{args.check.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
