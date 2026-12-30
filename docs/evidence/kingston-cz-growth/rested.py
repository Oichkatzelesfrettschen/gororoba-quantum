"""What a rest behind each cz adds at 151-138, read after the verdict "open" of the job of 2026-12-30.

The rule gives a share of the way only where 7 T(1) and T(7) lie 0.3 rad apart. This record gives the turns in rad with
their shot errors, and two rivals of "a rested gate turns like a first one": the wait itself turns the qubit, and
nothing changes with a rest. Exploratory: the verdicts were known when it was written.

    "$PYTHON" -B docs/evidence/kingston-cz-growth/rested.py [--check]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import kernel_cz_growth_rule as rule  # noqa: E402

import kernel_cz_growth as family  # noqa: E402

RUN = ROOT / "results/live/2026-12-30T021736.623400Z"
EARLIER = ROOT / "docs/evidence/kingston-cz-phase/linearity.json"
OUT = Path(__file__).with_suffix(".json")
N = family.GAPPED
CZ_DT = family.CZ_LENGTHS[frozenset((151, 138))]
Array = np.ndarray


def terms(count: int, rest: int, cz_dt: int, kind: str) -> dict[tuple[str, int, int], float]:
    """The phases, each with its weight, that make the turn after count cz less the turn at rest."""
    out: dict[tuple[str, int, int], float] = defaultdict(float, {(kind, count, rest): 1.0, ("row", 0, 0): -1.0})
    time = count * (cz_dt + rest) if kind == "gap" else count * cz_dt + rest
    short, long = family.WAITS
    part = max(0.0, (time - short) / (long - short))
    for wait, share in ((short, min(time / short, 1.0) * (1 - part)), (long, part)):
        out[("wait", 0, wait)] -= share
        out[("row", 0, 0)] += share
    return out


def read(counts: dict[str, Array], one: dict[str, Any], bit: int, cz_dt: int) -> dict[str, Any]:
    """The turns of one state, each with its error in rad from all phases that enter it, and the ratio of the two."""
    row = {0: 0.0, **{int(n): t for n, t in one["turn_by_count"].items()}}

    def with_error(value: float, *parts: tuple[float, dict[tuple[str, int, int], float]]) -> list[float]:
        weights: dict[tuple[str, int, int], float] = defaultdict(float)
        for weight, phases in parts:
            for name, share in phases.items():
                weights[name] += weight * share
        error = math.sqrt(sum((w * rule.plane(counts, k, bit, n, r)[1]) ** 2 for (k, n, r), w in weights.items() if w))
        return [round(value, 3), round(error, 3), round(value / error, 1)]

    def turn(count: int, rest: int = 0, kind: str = "row") -> dict[tuple[str, int, int], float]:
        return terms(count, rest, cz_dt, kind)

    steps = sorted(row)
    out: dict[str, Any] = {
        "a_gate_adds": {
            f"{a}-{b}": with_error((row[b] - row[a]) / (b - a), (1 / (b - a), turn(b)), (-1 / (b - a), turn(a)))
            for a, b in zip(steps, steps[1:], strict=False)
            if a
        }
    }
    out["a_gate_adds"]["0-1"] = with_error(row[1], (1.0, turn(1)))
    for rest in family.GAPS:
        gapped = one["gap"][str(rest)]["turn_up_to_whole_turns"]
        held = {
            "adds_to_7_cz": with_error(gapped - row[N], (1.0, turn(N, rest, "gap")), (-1.0, turn(N))),
            "short_of_7_first_gates": with_error(N * row[1] - gapped, (N, turn(1)), (-1.0, turn(N, rest, "gap"))),
        }
        if rest == family.TRAIL:
            for count, adds in ((1, one["tail_after_one_gate"][str(rest)]), (N, one["wait_behind_adds"])):
                held[f"less_7_waits_as_behind_{count}_cz"] = with_error(
                    gapped - row[N] - N * adds,
                    (1.0, turn(N, rest, "gap")),
                    (-1.0, turn(N)),
                    (-N, turn(count, rest, "after")),
                    (N, turn(count)),
                )
        out[f"rest_{rest}"] = held
    return out


def lasting(one: dict[str, Any], error: float) -> dict[str, float]:
    """A law with four numbers: a gate adds each + first s and keeps the share kept of s; a rest brings s back to 1.

    It meets the eight turns of the row and the two with rests; the phase of the start is common to all, so it is free.
    """
    counts = [int(n) for n in one["turn_by_count"]]
    seen = [*one["turn_by_count"].values(), *(g["turn_up_to_whole_turns"] for g in one["gap"].values())]

    def misses(q: Array) -> Array:
        each, first, kept, dt, start = q
        turns = []
        for rest, reads in ((0, counts), *((r, [N]) for r in family.GAPS)):
            turn, s = 0.0, 1.0
            for n in range(1, max(reads) + 1):
                turn += each + first * s
                s = 1 - (1 - s * kept) * math.exp(-rest / dt)
                if n in reads:
                    turns.append(turn + start)
        return np.append(np.array(turns) - seen, start) / error

    low, high = [-0.3, -2.0, 0.0, 5.0, -0.2], [0.3, 2.0, 0.99, 3000.0, 0.2]
    fits = [
        least_squares(misses, [0.03, 0.2, k, dt, 0.0], bounds=(low, high), x_scale=[0.01, 0.1, 0.1, 50, 0.01])
        for k in (0.3, 0.6, 0.9)
        for dt in (30.0, 100.0, 300.0)
    ]
    best = min(fits, key=lambda f: float(f.cost))
    names = ("each_gate", "first_gate_more", "kept", "rested_in_dt")
    found = {name: round(float(v), 2 if name == "kept" else 3) for name, v in zip(names, best.x, strict=False)}
    return {"chi2": round(2 * float(best.cost), 1), "degrees_of_freedom": 6, **found}


def two_calibrations(sites: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The turns by 16 cz on 2026-12-29 and in this run, for each coupler and state that both read."""
    then = {
        (r["center"], r["neighbor"], r["neighbor_in"]): r["turn_16"]
        for r in next(v for k, v in json.loads(EARLIER.read_text(encoding="utf-8")).items() if k != "schema")
    }
    now = {}
    for s in sites:
        for bit, one in s["neighbor_in"].items():
            now[(s["center"], s["target"], int(bit))] = one["turn_by_count"]["16"]
        for wire, turn in s["turn_16_of_the_other_couplers"].items():
            now[(s["center"], int(wire), 0)] = turn
    return [
        {"center": c, "neighbor": w, "neighbor_in": bit, "2026-12-29": then[c, w, bit], "2026-12-30": turn}
        for (c, w, bit), turn in now.items()
        if (c, w, bit) in then
    ]


def record() -> dict[str, Any]:
    retained = json.loads((RUN / "cz_growth.json").read_text(encoding="utf-8"))
    if retained != json.loads(json.dumps(rule.analyze(RUN))):
        raise SystemExit("cz_growth.json does not follow from the run")
    group = json.loads((RUN / "collect.json").read_bytes())[1]
    plan = json.loads((RUN / "record.json").read_text(encoding="utf-8"))["groups"][0]
    layouts = [r["initial_layout"] for r in plan["replicas"]]
    where = next(n for n, layout in enumerate(layouts) if layout[0] == 151)
    counts = rule.first_rule.collected(group, {c.name for c in family.design()})[where]
    states = next(s for s in retained["sites"] if s["center"] == 151)["neighbor_in"]
    return {
        "schema": "kernel-cz-growth-rested-v1",
        "status": "exploratory",
        "run": RUN.name,
        "turns_by_16_cz": two_calibrations(retained["sites"]),
        "form": "turn in rad, its error, their ratio",
        "neighbor_in": {
            bit: {**read(counts, one, int(bit), CZ_DT), "law": lasting(one, one["error_of_a_turn"] / math.sqrt(2))}
            for bit, one in states.items()
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=2) + "\n"
    if args.check:
        same = OUT.read_text(encoding="utf-8") == text
        print("rested.json:", "recomputed" if same else "differs")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
