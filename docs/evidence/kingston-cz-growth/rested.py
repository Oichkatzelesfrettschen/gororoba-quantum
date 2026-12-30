"""What rests between the cz add at each of the four couplers, read after the verdict "open" of the job of 2026-12-30.

The rule gives a share of the way only where 7 T(1) and T(7) lie 0.3 rad apart, and reads no rest where the row looks
like equal angles. This record gives the turns in rad with the errors of their shots, tries a law with one rate of
recovery, and sets the turns by 16 cz beside those of 2026-12-29. Exploratory: written after the verdicts were read.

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
EARLIER = ROOT / "results/live/2026-12-29T205902.175833Z/cz_phase.json"
SNAPSHOTS = ROOT / "docs/evidence/calibration/history/ibm_kingston"
DATES = ("20261229T1238420800", "20261229T1814020800")  # in force for the two jobs
OUT = Path(__file__).with_suffix(".json")
N = family.GAPPED
Array = np.ndarray
Weights = dict[tuple[str, int, int], float]


def turned(count: int, rest: int, cz_dt: int, kind: str) -> Weights:
    """The phases, each with its weight, that make the turn after count cz less the turn at rest."""
    out: Weights = defaultdict(float, {(kind, count, rest): 1.0, ("row", 0, 0): -1.0})
    time = count * (cz_dt + rest) if kind == "gap" else count * cz_dt + rest
    short, long = family.WAITS
    part = min(max(0.0, (time - short) / (long - short)), 1.0)
    for wait, share in ((short, min(time / short, 1.0) * (1 - part)), (long, part)):
        out[("wait", 0, wait)] -= share
        out[("row", 0, 0)] += share
    return out


def add(*parts: tuple[float, Weights]) -> Weights:
    out: Weights = defaultdict(float)
    for weight, phases in parts:
        for name, share in phases.items():
            out[name] += weight * share
    return out


class State:
    """One center with its target neighbor in bit: the turns of the rule, and the shot error of any sum of them."""

    def __init__(self, counts: dict[str, Array], one: dict[str, Any], bit: int, cz_dt: int) -> None:
        self.counts, self.one, self.bit, self.cz_dt = counts, one, bit, cz_dt
        self.row = {int(n): t for n, t in one["turn_by_count"].items()}
        self.gap = {rest: one["gap"][str(rest)]["turn_up_to_whole_turns"] for rest in family.GAPS}

    def variance(self, name: tuple[str, int, int]) -> float:
        """Of one phase, from the binomial errors of x and y, each with its own size."""
        kind, count, rest = name
        (x, of_x), (y, of_y) = (rule.mean(self.counts, kind, self.bit, count, rest, axis) for axis in "xy")
        return (y * y * of_x**2 + x * x * of_y**2) / (x * x + y * y) ** 2

    def error(self, weights: Weights) -> float:
        return math.sqrt(sum(w * w * self.variance(name) for name, w in weights.items() if w))

    def turn(self, count: int, rest: int = 0, kind: str = "row") -> Weights:
        return turned(count, rest, self.cz_dt, kind)

    def out(self, value: float, weights: Weights) -> list[float]:
        error = self.error(weights)
        return [round(value, 3), round(error, 3), round(value / error, 1)]

    def rests(self) -> dict[str, list[float]]:
        """What a wait behind each of seven cz adds to the turn, and one wait behind the last."""
        row = self.turn(N)
        found = {
            f"{rest}_dt_behind_each": self.out(
                turn - self.row[N], add((1, self.turn(N, rest, "gap")), (-1, self.turn(N)))
            )
            for rest, turn in self.gap.items()
        }
        behind = add((1, self.turn(N, family.TRAIL, "after")), (-1, row))
        return {**found, f"{family.TRAIL}_dt_behind_the_last": self.out(self.one["wait_behind_adds"], behind)}

    def bend(self) -> list[float]:
        """Zero where every gate turns by one angle."""
        many = rule.MANY
        weights = add((1, self.turn(many)), (-many / 4, self.turn(4)))
        return self.out(self.row[many] - many / 4 * self.row[4], weights)

    def shares(self) -> dict[str, list[float]]:
        """The part of the way from T(7) to 7 T(1) that each rest brings back."""
        way, first = N * self.row[1] - self.row[N], add((N, self.turn(1)), (-1, self.turn(N)))
        found = {}
        for rest, turn in self.gap.items():
            share = (turn - self.row[N]) / way
            weights = add((1 / way, self.turn(N, rest, "gap")), (-1 / way, self.turn(N)), (-share / way, first))
            found[str(rest)] = self.out(share, weights)
        return found

    def steps(self) -> dict[str, list[float]]:
        row = {0: 0.0, **self.row}
        found = {}
        for a, b in zip(row, list(row)[1:], strict=False):
            size = 1 / (b - a)
            weights = add((size, self.turn(b)), *([(-size, self.turn(a))] if a else []))
            found[f"{a}-{b}"] = self.out((row[b] - row[a]) * size, weights)
        return found

    def second_less_first(self) -> list[float]:
        weights = add((1, self.turn(2)), (-2, self.turn(1)))
        return self.out(self.row[2] - 2 * self.row[1], weights)

    def rivals(self) -> dict[str, list[float]]:
        """The turn with 310 dt behind each cz against that of seven first gates, and against seven single waits."""
        rest = family.TRAIL
        gapped = self.turn(N, rest, "gap")
        found = {
            "seven_first_gates_less_it": self.out(
                N * self.row[1] - self.gap[rest], add((N, self.turn(1)), (-1, gapped))
            )
        }
        for count, adds in ((1, self.one["tail_after_one_gate"][str(rest)]), (N, self.one["wait_behind_adds"])):
            wait = add((1, self.turn(count, rest, "after")), (-1, self.turn(count)))
            found[f"it_less_seven_waits_as_behind_{count}_cz"] = self.out(
                self.gap[rest] - self.row[N] - N * adds, add((1, gapped), (-1, self.turn(N)), (-N, wait))
            )
        return found

    def law(self) -> dict[str, float]:
        """A gate adds each + first s and keeps the share kept of s; a rest brings s back to 1 at one rate.

        It meets the eight turns of the row and the two with rests, under the covariance of the phases they share.
        """
        counts = list(self.row)
        seen = np.array([*self.row.values(), *self.gap.values()])
        rows = [*(self.turn(n) for n in counts), *(self.turn(N, rest, "gap") for rest in family.GAPS)]
        names = sorted({name for row in rows for name in row})
        weights = np.array([[row.get(name, 0.0) for name in names] for row in rows])
        spread = weights @ np.diag([self.variance(name) for name in names]) @ weights.T
        reads = np.array([*counts, *(N for _ in family.GAPS)], dtype=float)
        rests = np.array([*(0 for _ in counts), *family.GAPS], dtype=float)
        whiten = np.linalg.inv(np.linalg.cholesky(spread))

        aim = whiten @ seen

        def misses(q: Array) -> Array:
            """One line for each line of q, a share kept and a time of rest; the two linear turns are solved for."""
            kept, dt = q[:, :1], q[:, 1:]
            left = np.exp(-rests / dt)  # s goes to a s + 1 - left with each gate, and rests at the level below
            a = kept * left
            level = (1 - left) / (1 - a)
            total = reads * level + (1 - level) * (1 - a**reads) / (1 - a)
            model = whiten @ np.stack([np.broadcast_to(reads, total.shape), total], axis=2)
            axes, _ = np.linalg.qr(model)
            return np.asarray((axes @ (axes.swapaxes(1, 2) @ aim[:, None]))[..., 0] - aim)

        grid = np.array([(k, dt) for k in np.linspace(0, 0.99, 34) for dt in np.geomspace(1, 1e4, 41)])
        start = grid[np.argmin((misses(grid) ** 2).sum(axis=1))]
        best = least_squares(
            lambda q: misses(q[None])[0], start, bounds=([-1e-9, 0.9], [0.999, 1.1e4]), x_scale=[0.1, 50]
        )
        return {"chi2": round(2 * float(best.cost), 1), "degrees_of_freedom": len(seen) - 4}


def two_jobs(sites: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The turns by 16 cz less those at rest, on 2026-12-29 and in this run, where both read them."""
    then = {}
    for s in json.loads(EARLIER.read_text(encoding="utf-8"))["sites"]:
        for wire, gate in s["couplers"].items():
            for bit, sign in ((0, 1), (1, -1)):
                then[s["center"], int(wire), bit] = round(rule.MANY * (gate["z_gate"] + sign * gate["zz_gate"]), 3)
    now = {}
    for s in sites:
        for bit, one in s["neighbor_in"].items():
            now[s["center"], s["target"], int(bit)] = one["turn_by_count"][str(rule.MANY)]
        for wire, turn in s["turn_16_of_the_other_couplers"].items():
            now[s["center"], int(wire), 0] = turn
    return [
        {"center": c, "neighbor": w, "neighbor_in": bit, "2026-12-29": then[c, w, bit], "2026-12-30": round(turn, 3)}
        for (c, w, bit), turn in now.items()
        if (c, w, bit) in then
    ]


def gates_that_changed() -> dict[str, int]:
    """Published entries, gate length and error, that differ between the calibrations of the two jobs."""
    old, new = (json.loads((SNAPSHOTS / f"{name}.json").read_text(encoding="utf-8"))["instructions"] for name in DATES)
    found = {}
    for gate in ("cz", "sx"):
        then, now = ({tuple(e["qargs"]): e for e in one[gate]} for one in (old, new))
        found[gate] = sum(then[k] != now[k] for k in then)
        found[f"{gate}_entries"] = len(then)
    return found


def record() -> dict[str, Any]:
    retained = json.loads((RUN / "cz_growth.json").read_text(encoding="utf-8"))
    if retained != json.loads(json.dumps(rule.analyze(RUN))):
        raise SystemExit("cz_growth.json does not follow from the run")
    group = json.loads((RUN / "collect.json").read_bytes())[1]
    plan = json.loads((RUN / "record.json").read_text(encoding="utf-8"))["groups"][0]
    all_counts = rule.first_rule.collected(group, {c.name for c in family.design()})
    where = {r["initial_layout"][0]: n for n, r in enumerate(plan["replicas"])}
    sites = {}
    for s in retained["sites"]:
        cz_dt = family.CZ_LENGTHS.get(frozenset((s["center"], s["target"])), family.CZ_DT)
        states = {b: State(all_counts[where[s["center"]]], one, int(b), cz_dt) for b, one in s["neighbor_in"].items()}
        sites[f"{s['center']}-{s['target']}"] = {
            "verdict": s["verdict"],
            "neighbor_in": {
                b: {
                    "wait_adds": state.rests(),
                    "turn_16_less_4_times_turn_4": state.bend(),
                    "rivals_at_310_dt": state.rivals(),
                }
                | (
                    {
                        "a_gate_adds": state.steps(),
                        "second_gate_less_first": state.second_less_first(),
                        "share_of_the_way": state.shares(),
                        "one_rate": state.law(),
                    }
                    if s["center"] == 151
                    else {}
                )
                for b, state in states.items()
            },
        }
    return {
        "schema": "kernel-cz-growth-rested-v2",
        "status": "exploratory",
        "run": RUN.name,
        "form": "turn in rad, its error, their ratio",
        "couplers": sites,
        "published_gate_entries_that_changed_between_the_jobs": gates_that_changed(),
        "turns_by_16_cz_less_those_at_rest": two_jobs(retained["sites"]),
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
