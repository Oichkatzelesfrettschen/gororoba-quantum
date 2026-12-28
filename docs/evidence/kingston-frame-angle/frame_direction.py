"""Whether the phase of the CZ between qubits 53 and 39 depends on the order in which a circuit names the two.

The circuits of the job of 2026-12-27 write this gate as cz(0, 1) or cz(1, 0). frame_angle.py gives both one Z phase on
wire 0. Here each order has its own phase, chosen on three quarters of the random frames and scored on the rest.

Usage: "$PYTHON" docs/evidence/kingston-frame-angle/frame_direction.py [--write | --check]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame_angle as search

RESULT = Path(__file__).with_name("result_direction.json")
NAME = search.NAMES.index("Z on the first at CZ 0-1")


def table(key: search.Key) -> search.Array:
    """Shifts by phase at cz(0, 1), phase at cz(1, 0) and label."""
    gates, bits, ideal = search.programs()[key]
    angles = np.zeros((len(search.GRID), len(search.NAMES)))
    angles[:, NAME] = search.GRID
    rows = []
    for extra in range(1 - len(search.GRID), len(search.GRID)):
        turned = []
        for gate in gates:
            turned.append(gate)
            if gate[:2] == ("cz", (0, 1)):
                turned.append(("rz", (0,), 0.02 * extra))
        rows.append(search.shifts((turned, bits, ideal), angles))
    size = len(search.GRID)
    return np.array([[rows[one - two + size - 1][two] for two in range(size)] for one in range(size)])


def record() -> dict[str, Any]:
    family, rule = search.family, search.rule
    keys = list(search.programs())
    orders = [[g[1] for g in search.programs()[k][0] if g[0] == "cz" and set(g[1]) == {0, 1}] for k in keys]
    laws = dict(zip(keys, search.parallel.ordered_map(table, keys, min_items=1), strict=True))
    kind, digest, counts, _ = rule.read(search.RUN)
    replicas = json.loads((search.RUN / "record.json").read_text(encoding="utf-8"))["groups"][0]["replicas"]
    place = [r["initial_layout"][0] for r in replicas].index(53)
    errors, shots, spread = {}, {}, {}
    for sign in family.SIGNS:
        right, wrong = rule.stacked(counts, rule.names_of(kind, sign, "on", range(family.FORMS)), place)
        contrast = (right - wrong) / (right + wrong)
        noise = (1 - contrast**2) / (right + wrong - 1)
        for form in range(1, family.FORMS):
            mean = contrast[form].mean(0)
            key = (sign, form)
            shots[key] = float(noise[form].mean()) / family.COPIES / float(mean.mean()) ** 2
            errors[key] = ((laws[key] - mean / mean.mean()) ** 2).mean(-1)
            spread[key] = float(((mean / mean.mean() - 1) ** 2).mean()) - shots[key]

    def scored(allowed: search.Array) -> dict[str, Any]:
        picks, missed = [], 0.0
        for fold in range(search.FOLDS):
            train = np.sum([e for (_, f), e in errors.items() if f % search.FOLDS != fold], axis=0)
            one, two = np.unravel_index(int(np.where(allowed, train, np.inf).argmin()), train.shape)
            picks.append([search.GRID[one], search.GRID[two]])
            missed += sum(float(e[one, two]) - shots[k] for k, e in errors.items() if k[1] % search.FOLDS == fold)
        return {"r2_left_out": round(1 - missed / sum(spread.values()), 3), "chosen": picks}

    size = len(search.GRID)
    return {
        "schema": "kingston-frame-direction-v1",
        "run": search.RUN.name,
        "collect_sha256": digest,
        "cz_by_order": [sum(o.count(w) for o in orders) for w in ((0, 1), (1, 0))],
        "one_phase": scored(np.eye(size, dtype=bool)),
        "a_phase_for_each_order": scored(np.ones((size, size), dtype=bool)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--write", action="store_true")
    choice.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
    elif args.check:
        if RESULT.read_text(encoding="utf-8") != text:
            print(f"{RESULT.name}: differs from the shots", file=sys.stderr)
            return 1
        print(f"{RESULT.name}: recomputed")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
