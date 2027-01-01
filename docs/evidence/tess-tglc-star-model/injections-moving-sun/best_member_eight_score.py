"""Score the eight-orientation follow-up against PREDICTIONS-eight-orientations.md.

    best_member_eight_score.py [FOLDER]

FOLDER holds control.json, null.json, peaks.json and bodies.json; the cut is that of best-member/noise-rank.json.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
RATE = 0.01
Row = dict[str, Any]


def passes(rows: list[Row], cut: float) -> dict[str, Any]:
    """How many null tracks pass, whether that exceeds 1 percent, and the one-sided 95 percent upper limit."""
    hits = sum(r["p"] <= cut for r in rows)
    test = binomtest(hits, len(rows), RATE, alternative="greater")
    upper = binomtest(hits, len(rows), RATE, alternative="less").proportion_ci(0.95).high
    return {
        "passes": hits,
        "one_orientation": sum(r["p_one"] <= RATE for r in rows),
        "of": len(rows),
        "chance": float(test.pvalue),
        "upper": float(upper),
        "holds": bool(test.pvalue >= 0.05 and upper <= 0.02),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE / "best-member/eight")
    a = parser.parse_args()
    cut = float(json.loads((HERE / "best-member/noise-rank.json").read_text())["cut"])
    got = {name: json.loads((a.folder / f"{name}.json").read_text()) for name in ("control", "null", "peaks", "bodies")}
    out: dict[str, Any] = {"cut": cut, "E1": {"rows_off": len(got["control"]["control_rows_off"])}, "E3": {}, "E4": {}}
    for key in ("73-1-4", "73-1-3"):
        rows = [r for r in got["null"]["rows"] if r["key"] == key and r["score"] is not None]
        out["E3"][key] = passes(rows, cut)
        size = np.array([np.prod([x + 1 for x in r["extent"]]) for r in rows])
        large = [r for r, big in zip(rows, size > np.median(size), strict=True) if big]
        out["E4"][key] = {**passes(large, cut), "median_extent": float(np.median(size))}
    out["E5"] = {}
    for key in ("73-1-4", "73-1-3"):
        for arm in ("sun_at_rest", "sun_moving"):
            rows = [r for r in got["bodies"]["rows"] if r["key"] == key and r["arm"] == arm]
            eight, one = (sum(r[p] <= c for r in rows) for p, c in (("p", cut), ("p_one", RATE)))
            out["E5"][f"{key} {arm}"] = {
                "eight": eight,
                "one": one,
                "of": len(rows),
                "holds": one - eight <= 0.1 * len(rows),
            }
    found = [[r["key"], r["peak"], r["p"]] for r in got["peaks"]["rows"] if r["p"] <= cut]
    out["E6"] = {"peaks_that_pass": found, "holds": not found}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
