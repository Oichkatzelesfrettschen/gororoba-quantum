"""Scores of PREDICTIONS-search-chain.md from the records of search_chain.py.

search_chain_score.py CONTROL BODIES
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from best_member_score import loss

HERE = Path(__file__).resolve().parent
CUT, WORTH = 0.0082, 0.25
ARMS = ("sun_at_rest", "sun_moving")


def verdict(got: dict[str, float]) -> str:
    return "holds" if got["high"] < WORTH else "FAILS" if got["loss"] >= WORTH else "undecided"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("control", type=Path)
    parser.add_argument("bodies", type=Path)
    a = parser.parse_args()
    control, rows = json.loads(a.control.read_text()), json.loads(a.bodies.read_text())["rows"]
    retained = {
        (r["key"], r["arm"], r["member"]): r
        for r in json.loads((HERE / "best-member/eight/bodies.json").read_text())["rows"]
    }

    def of(group: str, arm: str) -> list[dict[str, Any]]:
        return sorted(
            (r for r in rows if (r["group"], r["arm"]) == (group, arm)), key=lambda r: (r["key"], r["member"])
        )

    def passes(row: dict[str, Any], read: str) -> bool:
        return row["peak"] is not None and row[read]["p"] is not None and row[read]["p"] <= CUT

    spaced, near = ({arm: of(group, arm) for arm in ARMS} for group in ("spaced", "near_side"))
    off = [
        [r["key"], r["arm"], r["member"]]
        for arm in ARMS
        for r in spaced[arm]
        for want in [retained[r["key"], r["arm"], r["member"]]]
        if any(
            (r["true_path"][k] is None) != (want[k] is None)
            or (want[k] is not None and abs(r["true_path"][k] - want[k]) > most)
            for k, most in (("p", 2e-4), ("score", 1e-4))
        )
    ]
    same = [[(r["key"], r["member"]) for r in spaced[arm]] for arm in ARMS]
    if same[0] != same[1]:
        raise SystemExit("the two arms hold other bodies")
    counted = [len(spaced[arm]) for arm in ARMS] == [128, 128] and [len(near[arm]) for arm in ARMS] == [32, 32]
    s0 = counted and not control["control_rows_off"] and not off
    print(f"S0 {'holds' if s0 else 'FAILS'} {len(control['control_rows_off'])} control rows off, {len(off)} reads off")
    if not s0:
        raise SystemExit("S0 fails, so the run decides nothing")
    found = {arm: [r for r in spaced[arm] if r["peak"]] for arm in ARMS}
    shares = {arm: len(found[arm]) / 128 for arm in ARMS}
    print("S1", "holds" if min(shares.values()) >= 0.8 else "FAILS", {k: round(v, 3) for k, v in shares.items()})
    close = {
        arm: sum(max(abs(r["peak"]["x"] - r["at59"][0]), abs(r["peak"]["y"] - r["at59"][1])) <= 1 for r in found[arm])
        / max(1, len(found[arm]))
        for arm in ARMS
    }
    print("S2", "holds" if min(close.values()) >= 0.8 else "FAILS", {k: round(v, 3) for k, v in close.items()})
    chain = {arm: [passes(r, "measured") for r in spaced[arm]] for arm in ARMS}
    true = {arm: [passes(r, "true_path") for r in spaced[arm]] for arm in ARMS}
    price = loss(true["sun_at_rest"], chain["sun_at_rest"])
    sun = loss(chain["sun_at_rest"], chain["sun_moving"])
    print("S3", verdict(price), price)
    print("S4", verdict(sun), sun)
    side = {arm: sum(passes(r, "measured") for r in near[arm]) for arm in ARMS}
    print("S5", "holds" if side["sun_moving"] < side["sun_at_rest"] else "FAILS", side)
    for arm in ARMS:
        none = sum(r["measured"]["fallback"] for r in found[arm])
        ends = sorted(r["measured"]["track_off"] for r in found[arm])
        print(
            f"{arm}: {sum(true[arm])} pass at the true path, {sum(chain[arm])} of 128 at the measured peak; "
            f"{none} peaks by the nearest member, track off by {ends[len(ends) // 2]:.2f} pixels in the median"
        )
        for key in sorted({r["key"] for r in spaced[arm]}):
            both = [(c, t) for r, c, t in zip(spaced[arm], chain[arm], true[arm], strict=True) if r["key"] == key]
            print(f"  {key}: chain {sum(c for c, _ in both)}, true path {sum(t for _, t in both)} of {len(both)}")
    print("read after the verdicts:")
    for arm in ARMS:
        print("  price of a measured peak,", arm, loss(true[arm], chain[arm]))
    for key in sorted({r["key"] for r in spaced["sun_at_rest"]}):
        at = [i for i, r in enumerate(spaced["sun_at_rest"]) if r["key"] == key]
        rest, moving = ([chain[arm][i] for i in at] for arm in ARMS)
        print(f"  {key}: price of the peak at rest", loss([true["sun_at_rest"][i] for i in at], rest))
        print(f"  {key}: price of the moving Sun", loss(rest, moving))


if __name__ == "__main__":
    main()
