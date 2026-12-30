"""Readings of the job of 2026-12-29T20:59Z that its rule did not use: loss, waits, neighbors, dropped shots, order, and
whether one gate, repeated, can make the turns at 151-138.

The predictions for the first five stand in PREDICTION_unused.md. The last was thought of afterwards. Its model: the
center is a qubit apart from all else, starts along x, and every cz turns it by the same rotation about any axis; the
length may start at 0.9 to 1 and shrinks by the same share at each cz. Four readings, x and y after 4 and 16 cz, meet
five free numbers, so a poor fit is no matter of chance or of too stiff a model.

Usage: "$PYTHON" docs/evidence/kingston-cz-phase/unused.py [--check]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "scripts"), str(HERE.parents[2] / "gororoba_quantum")]
import kernel_cz_phase_rule as rule  # noqa: E402
import linearity  # noqa: E402

import kernel_cz_phase as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

RECORD = HERE / "unused.json"
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#966"
SHUFFLES, STARTS = 10_000, 200
FEW, MANY, SHOTS = family.FEW, family.MANY, family.SHOTS
Counts = dict[str, Any]
Rate = tuple[float, float]


def rate(counts: Counts, kind: str, gate: int, bit: int, repeats: int, wire: int, value: int) -> Rate:
    """Share of shots of the two axes in which wire reads value, and its error."""
    name = 0 if kind in ("zero", "wait") and not bit else gate
    laws = [counts[family.name_of(kind, name, bit, repeats, axis)] for axis in "xy"]
    share = float(sum(law[rule.INDEX >> wire & 1 == value].sum() for law in laws)) / (2 * SHOTS)
    return share, math.sqrt(max(share * (1 - share), 1 / (2 * SHOTS)) / (2 * SHOTS))


def less(a: Rate, b: Rate) -> dict[str, float]:
    error = math.hypot(a[1], b[1])
    return {"rise": round(a[0] - b[0], 4), "in_errors": round((a[0] - b[0]) / error, 1)}


def loss(counts: Counts, wire: int, bit: int) -> dict[str, float]:
    points = [rule.mean_of(counts, k, wire, bit, n) for k, n in (("zero", 0), ("gate", FEW), ("gate", MANY))]
    lengths = [abs(p[0]) for p in points]
    # The error of a length is at most that of the angle times the length.
    ratio = lengths[2] / lengths[1]
    return {
        **{f"length_{n}": round(v, 3) for n, v in zip((0, FEW, MANY), lengths, strict=True)},
        "ratio_16_to_4": round(ratio, 3),
        "ratio_error": round(ratio * math.hypot(points[1][1], points[2][1]), 3),
    }


def offset(counts: Counts, wire: int, bit: int) -> Rate:
    """Turn of the center during the wait, in kHz."""
    zero, wait = (rule.mean_of(counts, k, wire, bit, 0) for k in ("zero", "wait"))
    unit = 2 * math.pi * family.WAIT_DT * rule.first_rule.DT * 1e3
    return float(np.angle(wait[0] / zero[0])) / unit, math.hypot(wait[1], zero[1]) / unit


def one_gate(counts: Counts, wire: int, bit: int, starts: np.ndarray) -> dict[str, float]:
    """Least chi squared of any rotation repeated 4 and 16 times, and of a turn about z alone."""
    zero = rule.mean_of(counts, "zero", wire, bit, 0)
    seen = []
    for n in (FEW, MANY):
        point = rule.mean_of(counts, "gate", wire, bit, n)
        turned = point[0] / zero[0] * abs(zero[0])
        seen.append((n, turned, math.hypot(point[1], zero[1]) * abs(turned)))

    def misses(q: np.ndarray) -> list[float]:
        out = []
        for n, want, error in seen:
            state = (Rotation.from_rotvec(q[:3]) ** n).apply([q[4], 0, 0]) * math.exp(-q[3] * n)
            out += [(state[0] - want.real) / error, (state[1] - want.imag) / error]
        return out

    # A rotation by more than pi is one by less about the opposite axis.
    low, high = [-math.pi] * 3 + [0, 0.9], [math.pi] * 3 + [0.05, 1.0]
    any_axis = min(least_squares(misses, [*v, 0.002, 0.97], bounds=(low, high)).cost for v in starts)
    about_z = min(
        least_squares(
            lambda q: misses(np.array([0, 0, *q])), [z, 0.002, 0.97], bounds=([-0.6, 0, 0.9], [0.6, 0.05, 1.0])
        ).cost
        for z in np.linspace(-0.4, 0.4, 17)
    )
    return {"any_axis": round(2 * any_axis, 1), "about_z": round(2 * about_z, 1)}


def one_gate_of(item: tuple[Counts, int, int, np.ndarray]) -> dict[str, float]:
    return one_gate(*item)


def drift(counts: Counts, order: list[str], draws: np.random.Generator) -> dict[str, Any]:
    """Rank correlation of two quantities with the place in the job, and the share of shuffles that reach it."""

    def trend(places: list[float], values: list[float]) -> dict[str, float]:
        a, b = (rankdata(v) - (len(v) + 1) / 2 for v in (places, values))
        rho = float(a @ b / math.sqrt((a @ a) * (b @ b)))
        reach = np.array([abs(draws.permutation(a) @ b) for _ in range(SHUFFLES)]) >= abs(a @ b) - 1e-9
        return {"rho": round(rho, 2), "share_of_shuffles": round(float(reach.mean()), 3)}

    out: dict[str, Any] = {}
    for wire in (1, 2, 3):
        rows = [
            (float(order.index(n)), float(counts[n][rule.INDEX >> wire & 1 == 1].sum()))
            for n in order
            if not n.startswith(family.READ) and not (f"-w{wire}-" in n and "-b1-" in n)
        ]
        out[f"wire_{wire}_reads_1"] = trend([r[0] for r in rows], [r[1] for r in rows])
    places, lengths, kinds = [], [], []
    for kind, wire, bit, repeats in family.rows():
        if kind in ("zero", "gate"):
            places.append(float(np.mean([order.index(family.name_of(kind, wire, bit, repeats, a)) for a in "xy"])))
            lengths.append(abs(rule.mean_of(counts, kind, wire or 1, bit, repeats)[0]))
            kinds.append(repeats)
    middle = {n: float(np.median([v for v, k in zip(lengths, kinds, strict=True) if k == n])) for n in set(kinds)}
    out["length"] = trend(places, [v / middle[k] for v, k in zip(lengths, kinds, strict=True)])
    return out


def compute() -> dict[str, Any]:
    all_counts, layouts = linearity.load(linearity.RUN, {c.name for c in family.design()})
    record = json.loads((linearity.ROOT / "results/live" / linearity.RUN / "record.json").read_text(encoding="utf-8"))
    order = [p["components"][0]["member"] for p in record["execution_pubs"]]
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    starts = draws.normal(size=(STARTS, 3))
    starts *= (math.pi * draws.uniform(size=STARTS) / np.linalg.norm(starts, axis=1))[:, None] * 0.55
    asked = [
        (n, wire, bit)
        for n, layout in enumerate(layouts)
        for wire in (1, 2, 3)
        for bit in (0, 1)
        if (layout[0], layout[wire]) in ((151, 138), (53, 52), (53, 39))
    ]
    items = [(all_counts[n], wire, bit, starts) for n, wire, bit in asked]
    fits = dict(zip(asked, parallel.ordered_map(one_gate_of, items, min_items=1), strict=True))
    sites = []
    for n, (counts, layout) in enumerate(zip(all_counts, layouts, strict=True)):
        rest = offset(counts, 1, 0)
        couplers = {}
        for wire in (1, 2, 3):
            moved = offset(counts, wire, 1)
            still = {b: rate(counts, "zero", wire, b, 0, wire, 1 - b) for b in (0, 1)}
            gone = {b: rate(counts, "gate", wire, b, MANY, wire, 1 - b) for b in (0, 1)}
            waited = rate(counts, "wait", wire, 1, 0, wire, 0)
            beside = [
                less(rate(counts, "gate", wire, b, MANY, w, 1), rate(counts, "zero", wire, b, 0, w, 1))
                for b in (0, 1)
                for w in {1, 2, 3} - {wire}
            ]
            couplers[str(layout[wire])] = {
                "loss": {f"neighbor_in_{b}": loss(counts, wire, b) for b in (0, 1)},
                "offset_by_neighbor_khz": [round(moved[0] - rest[0], 1), round(math.hypot(moved[1], rest[1]), 1)],
                "dropped_after_16_cz": {f"neighbor_in_{b}": less(gone[b], still[b]) for b in (0, 1)},
                "dropped_after_the_wait_neighbor_in_1": less(waited, still[1]),
                "dropped_16_cz_less_wait_neighbor_in_1": less(gone[1], waited),
                "largest_change_beside": max(beside, key=lambda r: abs(r["in_errors"])),
                "one_gate_repeated_chi2": {f"neighbor_in_{b}": fits[n, wire, b] for b in (0, 1)}
                if (n, wire, 0) in fits
                else None,
            }
        sites.append(
            {
                "center": layout[0],
                "offset_khz": [round(rest[0], 1), round(rest[1], 1)],
                "couplers": couplers,
                "order": drift(counts, order, draws),
            }
        )
    return {"schema": "kingston-cz-unused-readings-v1", "run": linearity.RUN, "sites": sites}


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
