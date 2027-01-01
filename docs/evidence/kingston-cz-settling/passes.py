"""The turns of the plain rests in each of the four passes, and the phase verdict that "tips" withheld at 151.

Written after a look at the data, so it checks that a reading is no accident of one pass and decides nothing.

Usage: "$PYTHON" docs/evidence/kingston-cz-settling/passes.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import kernel_cz_settling_rule as rule  # noqa: E402

RUN = ROOT / "results/live/2027-01-01T015934.681689Z"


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
        for bit in (0, 1):
            passes = [rule.turns_of(rule.pooled(counts[n], (p,)), bit)[0] for p in rule.family.PASSES]
            rests[str(bit)] = {
                str(r): [round(t["plain", r][0] - t["plain", 0][0], 3) for t in passes] for r in rule.family.RESTS[1:]
            }
        out[str(found["center"])] = {"added_by_rest_in_each_pass": rests, "phase_if_not_withheld": rule.phase_of(found)}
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
