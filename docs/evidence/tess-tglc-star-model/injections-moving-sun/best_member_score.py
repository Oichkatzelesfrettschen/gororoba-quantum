"""Read the stages of best_member_follow_up.py against PREDICTIONS-best-member.md.

    best_member_score.py FOLDER

FOLDER holds control.json, false-alarms.json, peaks.json and power.json, and more.json after the second look.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

ALPHA = 0.01
SHARE = 0.25
ARMS = ("sun_at_rest", "sun_moving")
Row = dict[str, Any]


def loss(still: list[bool], moving: list[bool], *, z: float = 1.645) -> dict[str, float]:
    """Share of the bodies lost with the moving Sun, read in pairs, with one-sided limits at Z."""
    n = len(still)
    if not n:
        raise ValueError("no body to compare")
    b = sum(s and not m for s, m in zip(still, moving, strict=True))
    c = sum(m and not s for s, m in zip(still, moving, strict=True))
    half = z * float(np.sqrt(b + c - (b - c) ** 2 / n)) / n + 1 / n
    return {"n": n, "lost": b, "gained": c, "loss": (b - c) / n, "low": (b - c) / n - half, "high": (b - c) / n + half}


def passes(rows: list[Row], key: str, arm: str, flux: float, test: str) -> list[bool]:
    held = [r for r in rows if (r["key"], r["arm"], r["flux"], r["test"]) == (key, arm, flux, test)]
    return [r["p"] <= ALPHA for r in sorted(held, key=lambda r: r["member"])]


def pairs(rows: list[Row], key: str, flux: float, test: str, z: float = 1.645) -> dict[str, float]:
    """The loss between the arms, for the same bodies in both."""
    bodies = [
        sorted(r["member"] for r in rows if (r["key"], r["arm"], r["flux"], r["test"]) == (key, arm, flux, test))
        for arm in ARMS
    ]
    if bodies[0] != bodies[1]:
        raise ValueError("the arms hold different bodies")
    return loss(*(passes(rows, key, arm, flux, test) for arm in ARMS), z=z)


def sweep(rows: list[Row], key: str, flux: float, z: float) -> list[float]:
    """The largest upper limit of the loss over every cut of p from 0.001 to 0.05, and the cut. Not a prediction."""
    arms = []
    for arm in ARMS:
        held = [r for r in rows if (r["key"], r["arm"], r["flux"], r["test"]) == (key, arm, flux, "members")]
        arms.append(np.array([r["p"] for r in sorted(held, key=lambda r: r["member"])]))
    every = np.concatenate(arms)
    cuts = sorted({0.001, 0.05, *every[(every >= 0.001) & (every <= 0.05)].tolist()})
    limit, cut = max((loss(*((p <= c).tolist() for p in arms), z=z)["high"], c) for c in cuts)
    return [limit, cut]


def second_look(rows: list[Row]) -> dict[str, Any]:
    """C1 to C3 of the second look, on its new bodies alone, with one-sided 97.5 percent limits."""
    key, flux = "73-1-4", 1.0
    if {(r["key"], r["flux"]) for r in rows} != {(key, flux)}:
        raise ValueError("a row of another chip or flux")
    members, same = (pairs(rows, key, flux, t, z=1.96) for t in ("members", "same_state"))
    best = [
        [r["best"] for r in rows if (r["arm"], r["test"]) == (a, "members") and r["best"] is not None] for a in ARMS
    ]
    shared = [sum(b.count(x) > 1 for x in b) for b in best]
    able = same["loss"] >= SHARE and max(shared) <= 0.05 * members["n"]
    if members["high"] < SHARE:
        verdict = "passes"
    elif members["loss"] >= SHARE and members["low"] > 0:
        verdict = "fails"
    else:
        verdict = "undecided"
    found = sum(passes(rows, key, "sun_at_rest", flux, "members")) / members["n"]
    return {
        "C1": [verdict if able else f"no verdict (read alone: {verdict})", members],
        "C2": [same["loss"] >= SHARE, same],
        "bodies that share a best member": shared,
        "C3": [0.45 <= found <= 0.71, found],
        "largest limit over the cuts": sweep(rows, key, flux, 1.96),
    }


def score(stages: dict[str, dict[str, Any]]) -> dict[str, Any]:
    alarms, power = stages["false-alarms"], stages["power"]
    keys = sorted({r["key"] for r in alarms["rows"]})
    null = {
        k: [
            r["p"] <= ALPHA
            for r in alarms["rows"]
            if r["key"] == k and r["member"] is not None and r["score"] is not None
        ]
        for k in keys
    }
    empty = {k: sum(r["p"] <= ALPHA for r in alarms["rows"] if r["key"] == k and r["member"] is None) for k in keys}
    flux = power["deciding_flux"]
    chips = {
        k: {test: pairs(power["rows"], k, flux[k], test) for test in ("members", "same_state")}
        for k in keys
        if k in flux
    }
    b0 = not stages["control"]["control_rows_off"]
    b5 = len(chips) == len(keys) and all(c["same_state"]["loss"] >= SHARE for c in chips.values())
    if any(c["members"]["loss"] >= SHARE and c["members"]["low"] > 0 for c in chips.values()):
        b4 = "fails"
    elif len(chips) == len(keys) and all(c["members"]["high"] < SHARE for c in chips.values()):
        b4 = "passes"
    else:
        b4 = "undecided"
    if not b0 or alarms["rejected"] or not b5:
        b4 = f"no verdict (read alone: {b4})"
    return {
        "B0": b0,
        "B1": {k: [sum(v) / len(v) <= ALPHA, sum(v), len(v)] for k, v in null.items()},
        "B1 rejects": alarms["rejected"],
        "B2": {k: [v <= 3, v] for k, v in empty.items()},
        "B3": [len(flux) == len(keys) and max(flux.values()) <= 1.5, flux],
        "B4": [b4, {k: c["members"] for k, c in chips.items()}],
        "largest limit over the cuts": {k: sweep(power["rows"], k, flux[k], 1.645) for k in chips},
        "B5": [b5, {k: c["same_state"] for k, c in chips.items()}],
        "B6": [not any(r["p"] <= ALPHA for r in stages["peaks"]["rows"]), [r["p"] for r in stages["peaks"]["rows"]]],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    a = parser.parse_args()
    stages = {
        s: json.loads((a.folder / f"{s}.json").read_text()) for s in ("control", "false-alarms", "peaks", "power")
    }
    out = score(stages)
    more = a.folder / "more.json"
    if more.exists():
        out["second look"] = second_look(json.loads(more.read_text())["rows"])
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
