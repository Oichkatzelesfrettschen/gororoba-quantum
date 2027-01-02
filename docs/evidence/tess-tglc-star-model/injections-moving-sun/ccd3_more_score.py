"""Scores of PREDICTIONS-ccd3-more.md from two records of nbody_injections.py ccd3.

ccd3_more_score.py CONTROL BODIES
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from best_member_score import loss

HERE = Path(__file__).resolve().parent
ARMS = ("sun_at_rest", "sun_moving")
ALPHA, WORTH, FLUX = 0.01, 0.25, 1.25
Row = dict[str, Any]


def control_off(control: list[Row], retained: list[Row]) -> list[list[Any]]:
    want = {(r["arm"], r["body"], r["flux"]): r for r in retained}
    off = []
    for r in control:
        w = want[r["arm"], r["body"], r["flux"]]
        same = (r["J"] is None) == (w["J"] is None) and abs((r["J"] or 0) - (w["J"] or 0)) <= 0.01
        if not same or r["near"] != w["near"] or abs(r["p"] - w["p"]) > 1e-9:
            off.append([r["arm"], r["body"], r["flux"]])
    return off


def score(control: list[Row], retained: list[Row], rows: list[Row]) -> list[str]:
    off = control_off(control, retained)
    lines = [f"K0 {'holds' if control and not off else 'FAILS'} {len(control)} rows, off: {off}"]
    if off or not control:
        return lines

    def of(arm: str, flux: float | None) -> list[Row]:
        mine = [r for r in rows if r["arm"] == arm and r["flux"] == flux and r["body"] != "edge"]
        return sorted(mine, key=lambda r: r["body"])

    for flux in (FLUX, 1.0):
        rest, moving = (of(arm, flux) for arm in ARMS)
        if [r["body"] for r in rest] != [r["body"] for r in moving] or len(rest) != 64:
            raise SystemExit("the arms do not hold the same 64 bodies")
        passed = [[r["p"] <= ALPHA for r in some] for some in (rest, moving)]
        got = loss(*passed)
        # A body without a score in one arm has no change; it stays in the loss.
        both = [(m["J"], r["J"]) for r, m in zip(rest, moving, strict=True) if None not in (m["J"], r["J"])]
        change = np.array([m - r for m, r in both])
        low = float(change.mean() - 1.645 * change.std(ddof=1) / np.sqrt(len(change)))
        share = float(np.mean(passed[0]))
        lines.append(f"{flux} e/s: {sum(passed[0])} and {sum(passed[1])} of {len(rest)} pass, loss {got}")
        lines.append(
            f"  joint score, moving less rest: mean {change.mean():.3f}, lower limit {low:.3f}, n {len(change)}"
        )
        if flux == FLUX:
            k1 = "holds" if got["high"] < WORTH else "FAILS" if got["loss"] >= WORTH else "undecided"
            lines.append(f"K1 {k1}")
            lines.append(f"K2 {'holds' if low > -0.5 else 'FAILS'}")
            lines.append(f"K3 {'holds' if 0.3 <= share <= 0.9 else 'FAILS'} {share:.3f}")
    edge = [of(arm, None) for arm in ARMS]
    none = [sum(r["near"] == 0 for r in some) for some in edge]
    n = len(edge[0])
    lines.append(f"edge: {none[0]} and {none[1]} of {n} without a member")
    lines.append(f"K4 {'holds' if n and none[0] <= 0.1 * n else 'FAILS'}")
    lines.append(f"K5 {'holds' if none[1] > 0.25 * n else 'FAILS'}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("control", type=Path)
    parser.add_argument("bodies", type=Path)
    a = parser.parse_args()
    records = (a.control, HERE / "ccd3.json", a.bodies)
    print("\n".join(score(*(json.loads(p.read_text())["rows"] for p in records))))


if __name__ == "__main__":
    main()
