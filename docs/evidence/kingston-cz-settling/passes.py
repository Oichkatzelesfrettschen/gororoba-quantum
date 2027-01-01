"""The turns of the plain rests in each of the four passes, and the phase verdict that "tips" withheld at 151.

"scatter" is chi squared of the turns T of one pass about their mean over the passes, by the errors of the shots, with
its degrees of freedom: over all rests and kinds of pulses, for both states of the neighbor. A ratio over 1 says that
the passes differ by more than shots do.

Written after a look at the data, so it checks that a reading is no accident of one pass and decides nothing.

Usage: "$PYTHON" docs/evidence/kingston-cz-settling/passes.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import kernel_cz_settling_rule as rule  # noqa: E402

RUN = ROOT / "results/live/2027-01-01T015934.681689Z"


def lifted(heights: dict[str, float]) -> dict[str, float]:
    """The greatest |z| and the spread, with the circuits that hold both pulses at once and without them."""
    rest = [z for name, z in heights.items() if not name.startswith("early")]
    return {
        "greatest": round(max(map(abs, heights.values())), 3),
        "spread": round(max(heights.values()) - min(heights.values()), 3),
        "greatest_without_early": round(max(map(abs, rest)), 3),
        "spread_without_early": round(max(rest) - min(rest), 3),
    }


def without(found: dict[str, Any], bit: str, rest: int) -> float:
    """The chi squared of the best law, as read, when the turn at one rest has no weight."""
    states = copy.deepcopy(found["neighbor_in"])
    states[bit]["plain"][rest] = (states[bit]["plain"][rest][0], 1e3)
    return rule.recovery(list(states.values()), False)["chi2"]


def read() -> dict[str, Any]:
    _, group = json.loads((RUN / "collect.json").read_text(encoding="utf-8"))
    whole = json.loads((RUN / "record.json").read_text(encoding="utf-8"))
    layouts = [r["initial_layout"] for r in whole["groups"][0]["replicas"]]
    names = {c.name for c in rule.family.design()}
    counts = rule.first_rule.collected(group, names, rule.family.SHOTS)
    out: dict[str, Any] = {}
    for n in rule.family.placed(layouts) or ():
        found = rule.site(counts[n], layouts[n])
        rests: dict[str, Any] = {}
        chi2, degrees = 0.0, 0
        for bit in (0, 1):
            passes = [rule.turns_of(rule.pooled(counts[n], (p,)), bit)[0] for p in rule.family.PASSES]
            for key in passes[0]:
                values = np.array([t[key][0] for t in passes])
                weights = 1 / np.array([t[key][1] for t in passes]) ** 2
                chi2 += float((weights * (values - np.average(values, weights=weights)) ** 2).sum())
                degrees += len(values) - 1
            rests[str(bit)] = {
                str(r): [round(t["plain", r][0] - t["plain", 0][0], 3) for t in passes] for r in rule.family.RESTS[1:]
            }
        out[str(found["center"])] = {
            "added_by_rest_in_each_pass": rests,
            "phase_if_not_withheld": rule.phase_of(found),
            "scatter": {"chi2": round(chi2, 1), "degrees": degrees},
            "along_z": {bit: lifted(s["along_z"]) for bit, s in found["neighbor_in"].items()},
            "waits_add_at_8_if_frequency": {
                bit: round(rule.by_waits(s["phase"], 8), 3) for bit, s in found["neighbor_in"].items()
            },
            "chi2_without_70_in_0": round(without(found, "0", 70), 1),
        }
    return {"schema": "kernel-cz-settling-passes-v1", "run": RUN.name, "sites": out}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--out", type=Path)
    choice.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(read(), indent=1) + "\n"
    if args.check:
        same = args.check.read_text(encoding="utf-8") == text
        print(f"{args.check.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
