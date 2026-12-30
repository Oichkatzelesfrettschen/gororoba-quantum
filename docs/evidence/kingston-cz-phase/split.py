"""Each reading of the repeated cz as a part of every gate and a part that comes once; the phase of the dropped shots.

For a reading r(n) = a + b n with r(0) = 0 before the first gate, 4 and 16 cz give b = (r16 - r4)/12 and
a = (4 r4 - r16)/3. The angles are measured against the circuits without a cz. A phase is known up to whole turns: one
turn more or less at 16 moves a by 2 pi/3, and one at 4 by 8 pi/3, so a is known modulo 2 pi/3 whatever the count. The
predictions stand in PREDICTION_unused.md.

Usage: "$PYTHON" docs/evidence/kingston-cz-phase/split.py [--check]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import linearity  # noqa: E402
import unused  # noqa: E402

RECORD = HERE / "split.json"
rule, family = unused.rule, unused.family
FEW, MANY = family.FEW, family.MANY
STEP = 2 * math.pi / 3
Reading = tuple[float, float]


def split(four: Reading, sixteen: Reading, zero_error: float) -> dict[str, float]:
    """Both readings are differences to one zero reading, so its error enters a as (4 - 1)/3 and leaves b."""
    once = (4 * four[0] - sixteen[0]) / 3
    error = math.sqrt((4 * four[1]) ** 2 + sixteen[1] ** 2 + (3 * zero_error) ** 2) / 3
    return {
        "each_gate": round((sixteen[0] - four[0]) / (MANY - FEW), 5),
        "once": round(once, 4),
        "once_error": round(error, 4),
        "once_in_errors": round(once / error, 1),
    }


def dropped(counts: dict[str, Any], wire: int, bit: int) -> dict[str, Any]:
    """Angle after 16 cz of the shots whose neighbor reads other than prepared, less that of the kept shots.

    The neighbor in 0 and in 1 give one angle for a pure Z phase, so a flip shows by the ZZ phase and by what it does to
    the center, a misreading by nothing.
    """
    sides, shots = [], []
    for axis in "xy":
        law = counts[family.name_of("gate", wire, bit, MANY, axis)] * (rule.INDEX >> wire & 1 != bit)
        zero, one = rule.right_of(counts, 0)
        shots.append(float(law.sum()))
        mean = float((law * (1 - 2 * (rule.INDEX & 1))).sum()) / max(shots[-1], 1.0)
        sides.append((mean - (zero - one)) / (zero + one - 1))
    point, kept = complex(*sides), rule.mean_of(counts, "gate", wire, bit, MANY)
    if min(shots) < 30 or abs(point) < rule.LEAST_LENGTH:
        return {"shots": [int(s) for s in shots], "angle_less_kept": None}
    error = math.hypot(1 / (abs(point) * math.sqrt(min(shots))), kept[1])
    angle = float(np.angle(point / kept[0]))
    return {
        "shots": [int(s) for s in shots],
        "length": round(abs(point), 2),
        "length_kept": round(abs(kept[0]), 2),
        "angle_less_kept": round(angle, 3),
        "in_errors": round(angle / error, 1),
    }


def row(counts: dict[str, Any], wire: int, bit: int) -> dict[str, Any]:
    zero, few, many = (rule.mean_of(counts, k, wire, bit, n) for k, n in (("zero", 0), ("gate", FEW), ("gate", MANY)))
    four = float(np.angle(few[0] / zero[0]))
    sixteen = float(np.angle(many[0] / zero[0]))
    sixteen += 2 * math.pi * round((4 * four - sixteen) / (2 * math.pi))
    phase = split((four, few[1]), (sixteen, many[1]), zero[1])
    nearest = phase["once"] - STEP * round(phase["once"] / STEP)
    logs = [(-math.log(abs(p[0]) / abs(zero[0])), p[1]) for p in (few, many)]
    shares = [
        unused.rate(counts, k, wire, bit, n, wire, 1 - bit) for k, n in (("zero", 0), ("gate", FEW), ("gate", MANY))
    ]
    return {
        "phase": phase,
        "phase_once_by_the_best_count_of_turns": [round(nearest, 4), round(nearest / phase["once_error"], 1)],
        "loss": split(logs[0], logs[1], zero[1]),
        "dropped": split(
            (shares[1][0] - shares[0][0], shares[1][1]), (shares[2][0] - shares[0][0], shares[2][1]), shares[0][1]
        ),
        "dropped_shots": dropped(counts, wire, bit),
    }


def compute() -> dict[str, Any]:
    all_counts, layouts = linearity.load(linearity.RUN, {c.name for c in family.design()})
    out = {}
    for counts, layout in zip(all_counts, layouts, strict=True):
        for wire in (1, 2, 3):
            out[f"{layout[0]}-{layout[wire]}"] = {f"neighbor_in_{b}": row(counts, wire, b) for b in (0, 1)}
    return {"schema": "kingston-cz-split-v1", "run": linearity.RUN, "couplers": out}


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
