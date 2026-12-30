"""Whether the machine played the gates and waits of the job of 2026-12-30 as planned, read before its verdict was used.

For every circuit that reads one of the four centers, or its target neighbor, behind cz in a row, the schedule that the
machine returned gives the wait before the first cz, those between the cz and that behind the last one. For all 138
circuits it gives the whole length, less the planned one.

    "$PYTHON" -B docs/evidence/kingston-cz-growth/played.py [--check]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "results/live/2026-12-30T021736.623400Z"
OUT = Path(__file__).with_suffix(".json")
PAIRS = {151: 138, 53: 52, 109: 118, 67: 66}


def waits(plays: list[tuple[str, int, int]], pair: tuple[int, int]) -> tuple[int, int, set[int], int | None]:
    """Number of cz, the wait before the first, those between them, and that behind the last if a pulse follows."""
    names = {f"cz_{a}_{b}" for a, b in (pair, pair[::-1])}
    gates = [(start, start + size) for name, start, size in plays if name in names]
    pulses = [(start, start + size) for name, start, size in plays if name.startswith(("sx_", "x_"))]
    before = gates[0][0] - max(end for _, end in pulses if end <= gates[0][0])
    after = [start - gates[-1][1] for start, _ in pulses if start >= gates[-1][1]]
    between = {b[0] - a[1] for a, b in zip(gates, gates[1:], strict=False)}
    return len(gates), before, between, min(after, default=None)


def record() -> dict[str, Any]:
    plan = json.loads((RUN / "record.json").read_text(encoding="utf-8"))
    pubs = {p["name"]: p for p in plan["execution_pubs"]}
    excess: Counter[int] = Counter()
    arms: set[tuple[str, int, int, int]] = set()
    other: list[str] = []
    for path in sorted(RUN.glob("raw/*/pub_*.json")):
        pub = json.loads(path.read_text(encoding="utf-8"))
        planned = pubs[pub["pub_name"]]
        name = planned["components"][0]["member"]
        timing = pub["metadata"]["compilation"]["scheduler_timing"]
        excess[timing["circuit_duration"] - planned["target_gate_lower_bound_dt"]] += 1
        kind, _, *rest_of_name = name.split("-")
        if kind not in ("row", "gap", "after", "lead", "partner"):
            continue
        count, rest = int(rest_of_name[0][1:]), int(rest_of_name[1][1:])
        if not count:
            continue
        rows = [line.split(",") for line in timing["timing"].splitlines()]
        want = {
            "row": (0, 0, 0),
            "gap": (0, rest, rest),
            "after": (0, 0, rest),
            "lead": (rest, 0, 0),
            "partner": (0, 0, 0),
        }[kind]
        for pair in PAIRS.items():
            read = pair[kind == "partner"]
            plays = [(r[1], int(r[3]), int(r[4])) for r in rows if r[2] == f"Qubit {read}" and r[5] == "play"]
            gates, before, between, after = waits(plays, pair)
            arms.add((kind, count, rest, read))
            if (gates, before) != (count, want[0]) or between - {want[1]} or after not in (None, want[2]):
                other.append(f"{name} at {read}")
    return {
        "schema": "kernel-cz-growth-played-v1",
        "run": RUN.name,
        "circuits_by_dt_beyond_the_planned_length": {str(k): v for k, v in sorted(excess.items())},
        "arms_read": len(arms),
        "arms_played_otherwise": other,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=2) + "\n"
    if args.check:
        same = OUT.read_text(encoding="utf-8") == text
        print("played.json:", "recomputed" if same else "differs")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
