"""What the pulses of the job of 2026-12-31 do to its reading, from the single shots and the schedule that was played.

The rule reads "pulses disturb" at 151: a pair of pulses right behind each cz changes the turn. This record shares no
code with the rule. It reads the parts again from the raw shots, with the errors of the shots and each of the four
passes. It tells how far the parts move if the change by the pairs "early" and "late" is taken off "flip", which has
one pulse at each of the two places. It also checks where the machine played the cz and the pulses of the center.
Exploratory: written after the verdicts were read.

    "$PYTHON" -B docs/evidence/kingston-cz-rest/pulses.py [--check]
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "results/live/2026-12-31T061727.093428Z"
OUT = Path(__file__).with_suffix(".json")
PASSES, GATES, SX = (0, 1, 2, 3), 7, 8
TARGET = 3  # wire of the neighbor
Name = tuple[str, int, int, int, str]  # kind, neighbor, cz, rest, axis
# Weights of the turns that make each number; "row" is seven cz in a row.
SUMS: dict[str, dict[tuple[str, int], float]] = {
    "70_dt_add": {("plain", 70): 1, ("row", 0): -1},
    "310_dt_add": {("plain", 310): 1, ("row", 0): -1},
    "pair_at_the_start_adds": {("early", 310): 1, ("plain", 310): -1},
    "pair_at_the_end_adds": {("late", 310): 1, ("plain", 310): -1},
    "filled_time_adds": {("filled", 0): 1, ("row", 0): -1},
    "gates": {("plain", 310): 0.5, ("flip", 310): 0.5, ("row", 0): -1},
    "waits": {("plain", 310): 0.5, ("flip", 310): -0.5},
    "waits_at_70_dt": {("plain", 70): 0.5, ("flip", 70): -0.5},
    "gates_less_the_pairs": {
        ("plain", 310): 1.5,
        ("flip", 310): 0.5,
        ("early", 310): -0.5,
        ("late", 310): -0.5,
        ("row", 0): -1,
    },
    "waits_less_the_pairs": {
        ("plain", 310): -0.5,
        ("flip", 310): -0.5,
        ("early", 310): 0.5,
        ("late", 310): 0.5,
    },
}


def moved(site: Site, weights: dict[tuple[str, int], float], bit: int) -> list[float]:
    """Change of a sum from the first two passes to the last two, and its error."""
    (one, a), (two, b) = (site.total(weights, bit, half) for half in ((0, 1), (2, 3)))
    return [round(two - one, 3), round(math.hypot(a, b), 3)]


def parsed(member: str) -> tuple[Name, int]:
    kind, bit, count, rest, axis, copy = member.split("-")
    return (kind, int(bit[1:]), int(count[1:]), int(rest[1:]), axis), int(copy[1:])


class Site:
    """Shots of one star, by circuit and pass: right and wrong readings of the center and of its neighbor."""

    def __init__(self) -> None:
        self.shots: dict[Name, dict[int, list[str]]] = defaultdict(dict)
        self.read: dict[int, dict[int, list[str]]] = defaultdict(dict)

    def point(self, name: Name, passes: tuple[int, ...]) -> tuple[float, float]:
        """Mean of the center where the neighbor reads as prepared, its readout taken off, and the error."""
        zero, one = (
            sum(s[-1] == str(b) for n in passes for s in self.read[b][n]) / sum(len(self.read[b][n]) for n in passes)
            for b in (0, 1)
        )
        kept = [s[-1] for n in passes for s in self.shots[name][n] if s[-1 - TARGET] == str(name[1])]
        raw = 1 - 2 * kept.count("1") / len(kept)
        scale = zero + one - 1
        return (raw - (zero - one)) / scale, math.sqrt((1 - raw * raw) / len(kept)) / scale

    def phase(self, kind: str, bit: int, count: int, rest: int, passes: tuple[int, ...]) -> tuple[float, float]:
        (x, dx), (y, dy) = (self.point((kind, bit, count, rest, axis), passes) for axis in "xy")
        return cmath.phase(complex(x, y)), ((y * dx) ** 2 + (x * dy) ** 2) / (x * x + y * y) ** 2

    def turn(self, kind: str, rest: int, bit: int, passes: tuple[int, ...]) -> tuple[float, float]:
        """Turn by seven cz less that of the same circuit without them, and its variance."""
        bare = ({"row": "row", "filled": "filler"}.get(kind, "still" + kind), bit, 0, rest)
        (a, da), (b, db) = self.phase(kind, bit, GATES, rest, passes), self.phase(*bare, passes)
        # An ideal cz with the neighbor in 1 is half a turn. All turns here lie well inside one half turn.
        return math.remainder(a - b - math.pi * bit * GATES, 2 * math.pi), da + db

    def total(self, weights: dict[tuple[str, int], float], bit: int, passes: tuple[int, ...]) -> tuple[float, float]:
        turns = [(w, self.turn(kind, rest, bit, passes)) for (kind, rest), w in weights.items()]
        return sum(w * t for w, (t, _) in turns), math.sqrt(sum(w * w * v for w, (_, v) in turns))


def after_the_shot_before(sites: dict[int, Site]) -> list[dict[str, Any]]:
    """Difference of a bit after a 1 and after a 0 of the same bit in the shot before, over all probes and passes."""
    out = []
    for center, site in sites.items():
        for wire, name in ((0, "center"), (TARGET, "neighbor")):
            top = weight = 0.0
            for shots in (s for copies in site.shots.values() for s in copies.values()):
                bits = [int(s[-1 - wire]) for s in shots]
                groups = [[b for a, b in zip(bits, bits[1:], strict=False) if a == before] for before in (0, 1)]
                share = sum(bits[1:]) / (len(bits) - 1)
                if min(map(len, groups)) < 20 or not 0 < share < 1:
                    continue
                variance = share * (1 - share) * sum(1 / len(g) for g in groups)
                top += (sum(groups[1]) / len(groups[1]) - sum(groups[0]) / len(groups[0])) / variance
                weight += 1 / variance
            out.append(
                {
                    "center": center,
                    "read": name,
                    "difference": round(top / weight, 4),
                    "errors": round(top / math.sqrt(weight), 1),
                }
            )
    return out


def misplaced(timing: str, name: Name, centers: dict[int, int]) -> list[str]:
    """Centers whose cz, waits or pulses inside the waits were played at other times than the design has them."""
    kind, _, count, rest, _ = name
    if kind not in ("plain", "flip", "early", "late") or not count:
        return []
    want = {
        "plain": [],
        "flip": [0, rest - SX],
        "early": [0, SX],
        "late": [rest - 2 * SX, rest - SX],
    }[kind]
    rows = [line.split(",") for line in timing.splitlines()]
    out = []
    for center, neighbor in centers.items():
        plays = [(r[1], int(r[3]), int(r[4])) for r in rows if r[2] == f"Qubit {center}" and r[5] == "play"]
        pair = {f"cz_{center}_{neighbor}", f"cz_{neighbor}_{center}"}
        cz = [(start, start + size) for label, start, size in plays if label in pair]
        gaps = [b[0] - a[1] for a, b in zip(cz, cz[1:], strict=False)]
        inside = [
            [start - end for label, start, _ in plays if label not in pair and end <= start < end + rest]
            for _, end in cz
        ]
        if len(cz) != GATES or set(gaps) != {rest} or any(found != want for found in inside):
            out.append(f"{'-'.join(map(str, name))} at {center}: gaps {sorted(set(gaps))}, pulses {inside[0]}")
    return out


def loaded() -> tuple[dict[int, Site], dict[str, Any]]:
    """The shots by center, and what the played schedule says."""
    plan = json.loads((RUN / "record.json").read_text(encoding="utf-8"))
    pubs = {p["name"]: p for p in plan["execution_pubs"]}
    layouts = [r["initial_layout"] for r in plan["groups"][0]["replicas"]]
    centers = {layout[0]: layout[TARGET] for layout in layouts}
    sites: dict[int, Site] = {center: Site() for center in centers}
    excess, checked, other = set(), 0, []
    for path in sorted(RUN.glob("raw/*/pub_*.json")):
        pub = json.loads(path.read_text(encoding="utf-8"))
        planned = pubs[pub["pub_name"]]
        member = planned["components"][0]["member"]
        timing = pub["metadata"]["compilation"]["scheduler_timing"]
        excess.add(timing["circuit_duration"] - planned["target_gate_lower_bound_dt"])
        for n, layout in enumerate(layouts):
            shots = pub["registers"][f"g0_r{n}_c"]["bitstrings"]
            if member.startswith("read"):
                _, bit, copy = member.split("-")
                sites[layout[0]].read[int(bit)][int(copy[1:])] = shots
            else:
                name, turn = parsed(member)
                sites[layout[0]].shots[name][turn] = shots
        if not member.startswith("read"):
            name, _ = parsed(member)
            other += misplaced(timing["timing"], name, centers)
            checked += name[0] in ("plain", "flip", "early", "late") and name[2] > 0
    return sites, {
        "neighbors": centers,
        "dt_beyond_the_planned_length": sorted(excess),
        "circuits_with_rests_checked": checked,
        "played_otherwise": other,
    }


def record() -> dict[str, Any]:
    sites, played = loaded()
    centers = played.pop("neighbors")
    scored = {s["center"]: s for s in json.loads((RUN / "cz_rest.json").read_text(encoding="utf-8"))["sites"]}
    couplers, furthest = {}, 0.0
    for center, site in sites.items():
        states = {}
        for bit in (0, 1):
            row = {}
            for label, weights in SUMS.items():
                value, error = site.total(weights, bit, PASSES)
                row[label] = {
                    "turn": round(value, 4),
                    "error": round(error, 4),
                    "by_pass": [round(site.total(weights, bit, (n,))[0], 2) for n in PASSES],
                    "last_two_passes_less_first_two": moved(site, weights, bit),
                }
                if label in ("gates", "waits"):
                    rule = scored[center]["neighbor_in"][str(bit)][label]["310"]
                    furthest = max(furthest, abs(rule - value))
            states[str(bit)] = row
        couplers[f"{center}-{centers[center]}"] = states
    return {
        "schema": "kernel-cz-rest-pulses-v1",
        "status": "exploratory",
        "run": RUN.name,
        **played,
        "furthest_from_the_rule": round(furthest, 4),
        "after_the_shot_before": after_the_shot_before(sites),
        "couplers": couplers,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.check:
        same = OUT.read_text(encoding="utf-8") == text
        print("pulses.json:", "recomputed" if same else "differs")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
