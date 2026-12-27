"""How much the sign contrast differs between the labels of e1pie26, in one fixed form and averaged over Pauli frames.

The selector of the kernel circuit has a noiseless sign for each of the 32 labels and both arms, 64 signs in all. Noise
that acts alike on every label shrinks all contrasts by one factor and leaves the signs. A coherent error of the gates
gives each label its own shift. The shift repeats when the same circuit is repeated. Four random Pauli frames average
four independent shifts, which leaves a quarter of their variance.

For one placement and echo setting, with c the 64 contrasts (positive where the sign is right) and n their shots:

  E = [var(c) - mean((1 - c^2) / n)] / mean(c)^2

is the variance between labels beyond the shots. Four copies of the fixed form are compared with the mean of E over the
70 choices of four frames out of eight, so both sides hold equal shots. R is the geometric mean of E(copies) / E(frames)
over all placements and both echo settings.

The rule reads a repeat on other placements. It was written after the job of 2026-12-26 was read, so that job sets the
prediction and tests nothing.

Usage: "$PYTHON" scripts/kernel_echo_frames_labels.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_echo_frames_labels.py --plan RUN [--out FILE | --check FILE]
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
import kernel_echo_frames as family  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
LABELS = 32
FLOOR = 1e-3  # least E, so that a cell without scatter beyond its shots keeps a ratio
AGREES, FAILS = 2.5, 1.6  # bounds on R
FOURS = np.array(
    [[n in c for n in range(family.FRAMES)] for c in itertools.combinations(range(family.FRAMES), family.COPIES)],
    dtype=float,
)
PLAN_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#3"
TRIALS = 500
ARMS_AGREE = 0.5  # correlation of the shifts of one label in the two arms, near that of the retained jobs


def excess(contrast: Array, shots: Array) -> Array:
    """E over the last axis."""
    noise = ((1 - contrast**2) / shots).mean(-1)
    return np.asarray((contrast.var(-1, ddof=1) - noise) / contrast.mean(-1) ** 2)


def pooled(right: Array, wrong: Array, sets: Array) -> Array:
    """E by placement of the circuits (first axis) that each row of sets takes together, in the mean over the rows."""
    a, b = (np.tensordot(sets, side, axes=1) for side in (right, wrong))
    return np.asarray(excess((a - b) / (a + b), a + b).mean(0))


def cell(copies: tuple[Array, Array], frames: tuple[Array, Array]) -> dict[str, Array]:
    """Counts of right and wrong signs by circuit, placement and label -> E by placement."""
    return {
        "one_copy": pooled(*copies, np.eye(family.COPIES)),
        "copies": pooled(*copies, np.ones((1, family.COPIES))),
        "one_frame": pooled(*frames, np.eye(family.FRAMES)),
        "four_frames": pooled(*frames, FOURS),
    }


def geometric(ratio: Array) -> float:
    return float(np.exp(np.log(ratio).mean()))


def verdict(ratios: Array) -> str:
    """The frames remove the shifts, or leave them, or the job does not say."""
    mean, above = geometric(ratios), int((ratios > 1).sum())
    if mean >= AGREES and above >= len(ratios) - 1:
        return "frames average the shifts"
    return "frames do not average the shifts" if mean <= FAILS else "open"


def ratios_of(cells: list[dict[str, Array]], above: str, below: str) -> Array:
    return np.concatenate([np.maximum(c[above], FLOOR) / np.maximum(c[below], FLOOR) for c in cells])


def read(run: Path) -> dict[str, tuple[Array, Array]]:
    """Counts of right and wrong signs by placement and label, for each circuit of the complex kernel."""
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))
    group = record["groups"][0]
    out = {}
    for path in run.glob("raw/*/pub_*.json"):
        member = group["members"][int(path.stem.removeprefix("pub_"))]
        if "-cplx-" not in member["name"]:
            continue
        ideal = np.array([float(p) for p in member["ideal"]])
        registers = json.loads(path.read_text(encoding="utf-8"))["registers"]
        rows = []
        for n in range(len(group["replicas"])):
            values = [int(s, 2) for s in registers[f"g0_r{n}_c"]["bitstrings"]]
            rows.append(np.bincount(values, minlength=2 * LABELS))
        out[member["name"]] = signed(np.array(rows), ideal)
    return out


def signed(counts: Array, ideal: Array) -> tuple[Array, Array]:
    """The selector is the lowest bit and the other five are the label."""
    zero, one = ideal[0::2], ideal[1::2]
    kept = zero + one > 1e-9
    right = np.where(zero > one, counts[:, 0::2], counts[:, 1::2])[:, kept]
    wrong = np.where(zero > one, counts[:, 1::2], counts[:, 0::2])[:, kept]
    return right, wrong


def analyze(run: Path) -> dict[str, Any]:
    counts = read(run)

    def stack(echo: str, letter: str, size: int) -> tuple[Array, Array]:
        """Circuit, placement, label; the two arms side by side."""
        sides = [
            np.array(
                [
                    np.concatenate([counts[f"e1pie26-cplx-{s}-{echo}-{letter}{n}"][k] for s in family.SIGNS], axis=1)
                    for n in range(size)
                ]
            )
            for k in (0, 1)
        ]
        return sides[0], sides[1]

    cells, rows = [], {}
    for echo in family.ECHOES:
        copies, frames = stack(echo, "c", family.COPIES), stack(echo, "f", family.FRAMES)
        found = cell(copies, frames)
        cells.append(found)
        rows[echo] = {
            **{k: [round(float(x), 4) for x in v] for k, v in found.items()},
            "wrong_signs_copies": [int(n) for n in (copies[0].sum(0) <= copies[1].sum(0)).sum(1)],
            "wrong_signs_eight_frames": [int(n) for n in (frames[0].sum(0) <= frames[1].sum(0)).sum(1)],
            "wrong_signs_four_frames": round(
                float(np.mean(np.tensordot(FOURS, frames[0] - frames[1], axes=1) <= 0)) * frames[0].shape[2], 3
            ),
        }
    ratios = ratios_of(cells, "copies", "four_frames")
    return {
        "schema": "kernel-echo-frames-labels-v1",
        "run": run.name,
        "signs": copies[0].shape[2],
        "cells": rows,
        "ratios": [round(float(x), 2) for x in ratios],
        "R": round(geometric(ratios), 2),
        "ratios_above_1": int((ratios > 1).sum()),
        "four_copies_over_one": round(geometric(ratios_of(cells, "copies", "one_copy")), 2),
        "four_frames_over_one": round(geometric(ratios_of(cells, "four_frames", "one_frame")), 2),
        "outcome": verdict(ratios),
    }


def plan(run: Path) -> dict[str, Any]:
    """Rates of the outcomes for a repeat on four placements. Each trial draws contrast and shifts of a cell from the
    first job; own is the share of a frame's shift variance that it shares with no other frame."""
    first = analyze(run)
    counts = read(run)
    level: dict[str, Array] = {}
    for echo in family.ECHOES:
        a, b = (
            np.sum(
                [counts[f"e1pie26-cplx-{s}-{echo}-f{n}"][k].sum(1) for s in family.SIGNS for n in range(family.FRAMES)],
                axis=0,
            )
            for k in (0, 1)
        )
        level[echo] = (a - b) / (a + b)
    draws = np.random.default_rng(qrng_seeds.resolve(PLAN_SEED)[0])
    shots = family.SHOTS // LABELS
    rates, means = {}, {}
    for own in (1.0, 0.75, 0.5, 0.25, 0.0):
        tally: dict[str, int] = {}
        found = []
        for _ in range(TRIALS):
            cells = []
            places = draws.integers(len(level["off"]), size=4)
            for echo in family.ECHOES:
                spread = np.sqrt(np.maximum(np.array(first["cells"][echo]["one_frame"])[places], FLOOR))

                def shifts(size: int) -> Array:
                    label, arm = draws.normal(size=(2, size, 4, LABELS)), draws.normal(size=(2, size, 4, LABELS))
                    both = math.sqrt(ARMS_AGREE) * label[0] + math.sqrt(1 - ARMS_AGREE) * arm
                    return np.concatenate([both[0], both[1]], axis=2)

                common = shifts(1)
                mean = level[echo][places][:, None]
                sides = []
                for size, part in ((family.COPIES, 0.0), (family.FRAMES, own)):
                    shift = math.sqrt(1 - part) * common + math.sqrt(part) * shifts(size)
                    p = np.clip((1 + mean * (1 + spread[:, None] * shift)) / 2, 0, 1)
                    right = draws.binomial(shots, p)
                    sides.append((right, shots - right))
                cells.append(cell(*sides))
            ratios = ratios_of(cells, "copies", "four_frames")
            outcome = verdict(ratios)
            tally[outcome] = tally.get(outcome, 0) + 1
            found.append(geometric(ratios))
        rates[str(own)] = {k: round(v / TRIALS, 4) for k, v in sorted(tally.items())}
        means[str(own)] = [round(float(q), 2) for q in np.quantile(found, (0.05, 0.5, 0.95))]
    return {
        "schema": "kernel-echo-frames-labels-plan-v1",
        "first_job": first["run"],
        "R_of_the_first_job": first["R"],
        "placements": 4,
        "seed": PLAN_SEED,
        "trials": TRIALS,
        "share_of_the_shift_that_is_new_in_each_frame": rates,
        "R_at_5_50_95_percent": means,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", type=Path)
    parser.add_argument("--plan", action="store_true")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--out", type=Path)
    target.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps((plan if args.plan else analyze)(args.run), indent=1) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise SystemExit(f"{args.check} differs from its replay")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
