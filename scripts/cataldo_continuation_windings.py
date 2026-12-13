"""Recount the last bracket and validate the composite continuation record.

Run python scripts/cataldo_continuation_windings.py to emit the replacement bracket on stdout.
The pinned continuation supplies all other fields. Refinement tests sampling, not a proof of enclosure.
"""

from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from typing import Any

import cataldo_stability_continuation as csc
import cataldo_wormhole_stability as cws
import numpy as np

DIRECTORY = csc.ROOT / "docs/evidence/cataldo-stability-continuation"
SOURCE = "6ec9c55dcc642ec6303cae81c17719ea1b298acf3f3e40eb7c2785e998e6cfb6"
REFINED = "d22d91a6fe3006fc427bee213572c4307a6051644124f1c62e761f5bc3183cce"
require = csc.require


def source() -> dict[str, Any]:
    data = (DIRECTORY / "continuation.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == SOURCE, "continuation changed")
    return json.loads(data)


def perimeter(rectangle: list[list[float]], root: complex, n: int) -> np.ndarray:
    """Halve the two bottom intervals beside the root projection down to a quarter clearance or less."""
    (left, bottom), (right, top) = rectangle
    dx = (right - left) / n
    clearance = root.imag - bottom
    require(
        n % 2 == 0 and abs(root.real - (left + right) / 2) <= math.ulp(root.real) and clearance > 0,
        "off-center refinement",
    )
    depth = max(0, math.ceil(math.log2(4 * dx / clearance)))
    offsets = dx * np.exp2(-np.arange(1, depth + 1))
    x = np.sort(np.concatenate((np.linspace(left, right, n, endpoint=False), root.real - offsets, root.real + offsets)))
    return np.concatenate(
        (
            x + 1j * bottom,
            right + 1j * np.linspace(bottom, top, n, endpoint=False),
            np.linspace(right, left, n, endpoint=False) + 1j * top,
            left + 1j * np.linspace(top, bottom, n + 1),
        )
    )


def recount(record: dict[str, Any]) -> dict[str, Any]:
    (bracket,) = record["brackets"]
    root = complex(*record["track"][-1]["rows"][-1]["s2"])
    prob = cws._Shooting(csc.closure(Fraction(bracket["c"])), bracket["l_out"], csc.Y0)
    coarse = perimeter(bracket["rectangle"], root, csc.BRACKET_POINTS)
    fine = np.empty(2 * len(coarse) - 1, dtype=complex)
    fine[::2] = coarse
    fine[1::2] = 0.5 * (coarse[:-1] + coarse[1:])
    values, normalized = prob.matching(fine, "robin")
    counts, steps, minima = [], [], []
    for stride in (2, 1):
        w, wn = values[::stride], normalized[::stride]
        phase = np.unwrap(np.angle(w))
        counts.append(round(float((phase[-1] - phase[0]) / (2 * np.pi))))
        steps.append(float(np.max(np.abs(np.diff(phase)))))
        minima.append(float(np.min(np.abs(wn))))
    require(all(math.isfinite(m) and m > 0 for m in minima), "invalid matching minimum")
    return dict(bracket, count=counts[0], count_by_sampling=counts, max_phase_step=steps, min_normalized_w=min(minima))


def validate(record: dict[str, Any]) -> None:
    """Require every sampled phase increment below one radian and finite positive normalized minima.

    Both rectangle resolutions must agree with the reported count. These finite checks cannot exclude
    a complete turn between adjacent samples.
    """
    validate_windings(record)
    csc.validate(record)


def validate_windings(record: dict[str, Any]) -> None:
    """Check sampling diagnostics independently of the continuation physics."""
    require(len(record["brackets"]) == len(record["wide_count_at_last_anchor"]) == 1, "missing rectangle")
    require(len(record["end_counts"]) == 2 * csc.END_BRACKETS, "incomplete end counts")
    require(bool(record["odd"]["windings"]), "missing odd circles")
    circles = [r["winding"] for leg in record["track"] for r in leg["rows"]] + record["odd"]["windings"]
    rectangles = record["brackets"] + record["wide_count_at_last_anchor"] + record["end_counts"]
    for row in circles + rectangles:
        minimum = row["min_normalized_w"]
        require(math.isfinite(minimum) and minimum > 0, "invalid matching minimum")
    for circle in circles:
        require(0 <= circle["max_phase_step"] < 1, "circle phase step")
    for box in rectangles:
        require(
            box["count"] in (0, 1) and box["count_by_sampling"] == [box["count"]] * 2, "inconsistent rectangle count"
        )
        steps = box["max_phase_step"]
        require(len(steps) == 2 and all(0 <= s < 1 for s in steps), "rectangle phase step")


def assemble(bracket: dict[str, Any]) -> dict[str, Any]:
    record = source()
    (original,) = record["brackets"]
    for key in ("c", "l_out", "rectangle"):
        require(bracket[key] == original[key], f"changed bracket {key}")
    record["brackets"] = [bracket]
    validate(record)
    return record


def retained() -> dict[str, Any]:
    """Read the digest-bound successor and validate all counts in the combined record."""
    data = (DIRECTORY / "refined-bracket.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == REFINED, "refined bracket changed")
    return assemble(json.loads(data))


if __name__ == "__main__":
    revised = recount(source())
    assemble(revised)
    print(json.dumps(revised, indent=1, sort_keys=True))
