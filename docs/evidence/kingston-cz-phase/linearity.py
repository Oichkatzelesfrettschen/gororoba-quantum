"""Whether repeated cz turn a qubit by the same angle each: the turn after 4 and after 16 cz, on two jobs.

Written after the verdict of the job of 2026-12-29 was read, so exploratory. A phase that belongs to one gate gives
turn(16) = 4 turn(4). The excess is turn(16) - 4 turn(4) in units of its error from the shots; the two numbers also give
a straight line, whose slope is the angle of a late gate and whose offset is what the first gates add once. Two points
cannot test that line.

Usage: "$PYTHON" docs/evidence/kingston-cz-phase/linearity.py [--check]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_cz_phase_rule as rule  # noqa: E402
import kernel_phase_correction_rule as earlier_rule  # noqa: E402

import kernel_cz_phase as family  # noqa: E402
import kernel_phase_correction as earlier  # noqa: E402

RUN = "2026-12-29T205902.175833Z"
EARLIER = "2026-12-27T224405.674268Z"
RECORD = HERE / "linearity.json"
FEW, MANY = family.FEW, family.MANY
Point = tuple[complex, float]


def load(run: str, names: set[str]) -> tuple[list[dict[str, Any]], list[list[int]]]:
    where = ROOT / "results/live" / run
    entry = json.loads((where / "collect.json").read_text(encoding="utf-8"))[1]
    record = json.loads((where / "record.json").read_text(encoding="utf-8"))["groups"][0]
    return rule.first_rule.collected(entry, names), [r["initial_layout"] for r in record["replicas"]]


def turn(point: Point, zero: Point) -> tuple[float, float]:
    return float(np.angle(point[0] / zero[0])), math.hypot(point[1], zero[1])


def row(center: int, near: int, bit: int, points: tuple[Point, Point, Point]) -> dict[str, Any]:
    zero, few, many = points
    (four, _), (sixteen, _) = turn(few, zero), turn(many, zero)
    sixteen += 2 * math.pi * round((four * MANY / FEW - sixteen) / (2 * math.pi))
    ratio = MANY / FEW
    # turn(16) - 4 turn(4) holds the angle of the zero circuits three times.
    error = math.sqrt(many[1] ** 2 + (ratio * few[1]) ** 2 + ((ratio - 1) * zero[1]) ** 2)
    slope = (sixteen - four) / (MANY - FEW)
    return {
        "center": center,
        "neighbor": near,
        "neighbor_in": bit,
        "turn_4": round(four, 4),
        "turn_16": round(sixteen, 4),
        "excess_in_errors": round((sixteen - ratio * four) / error, 1),
        "line_slope": round(slope, 4),
        "line_offset": round(four - FEW * slope, 4),
        "length_4": round(abs(few[0]), 3),
        "length_16": round(abs(many[0]), 3),
    }


def earlier_point(counts: dict[str, Any], bit: int, repeats: int) -> Point:
    """As the rule of that job reads it, without the readout of the center taken off."""
    index = np.arange(64)
    sides, kept = [], []
    for axis in "xy":
        law = np.where(index >> 1 & 1 == bit, counts[earlier.direct_name(bit, repeats, axis)], 0)
        kept.append(float(law.sum()))
        sides.append(float((law * (1 - 2 * (index & 1))).sum()) / kept[-1])
    point = complex(*sides)
    return point, 1 / (abs(point) * math.sqrt(min(kept)))


def compute() -> dict[str, Any]:
    counts, layouts = load(RUN, {c.name for c in family.design()})
    rows = []
    for one, layout in zip(counts, layouts, strict=True):
        for wire in (1, 2, 3):
            for bit in (0, 1):
                zero = rule.mean_of(one, "zero", wire, bit, 0)
                few, many = (rule.mean_of(one, "gate", wire, bit, n) for n in (FEW, MANY))
                rows.append(row(layout[0], layout[wire], bit, (zero, few, many)))
    counts, layouts = load(EARLIER, {c.name for c in earlier.design()})
    if earlier_rule.family.REPEATS != (0, FEW, MANY):
        raise ValueError("the earlier job repeats the cz otherwise")
    before = []
    for one, layout in zip(counts, layouts, strict=True):
        for bit in (0, 1):
            zero, few, many = (earlier_point(one, bit, n) for n in (0, FEW, MANY))
            before.append(row(layout[0], layout[1], bit, (zero, few, many)))
    return {"schema": "kingston-cz-linearity-v1", RUN: rows, EARLIER: before}


def main() -> int:
    text = json.dumps(compute(), indent=1) + "\n"
    if "--check" in sys.argv[1:]:
        same = RECORD.read_text(encoding="utf-8") == text
        print(f"{RECORD.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    RECORD.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
