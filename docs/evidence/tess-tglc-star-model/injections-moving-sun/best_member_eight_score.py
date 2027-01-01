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
from scipy.stats import beta, binomtest

HERE = Path(__file__).resolve().parent
RATE = 0.01
Row = dict[str, Any]


def by_peak(rows: list[dict[str, Any]], hit: np.ndarray) -> float:
    """The upper limit of 95 percent with the tracks that meet the same noise peak, known by an equal score, as one."""
    hits, n = int(hit.sum()), len(rows)
    _, peak = np.unique([round(r["score"], 5) for r in rows], return_inverse=True)
    share = hits / n
    excess = np.bincount(peak, weights=hit - share)
    design = max(1.0, float((excess**2).sum() / (n * share * (1 - share)))) if hits else 1.0
    return float(beta.ppf(0.95, hits / design + 1, (n - hits) / design))


def passes(rows: list[Row], cut: float) -> dict[str, Any]:
    """How many null tracks pass, whether that exceeds 1 percent, and one-sided 95 percent upper limits: for independent
    tracks, and with the tracks that meet the same noise peak, known by an equal score, as one cluster."""
    hit = np.array([r["p"] <= cut for r in rows], dtype=float)
    hits, n = int(hit.sum()), len(rows)
    test = binomtest(hits, n, RATE, alternative="greater")
    upper = float(binomtest(hits, n, RATE, alternative="less").proportion_ci(0.95).high)
    first = np.array([r["p_one"] <= RATE for r in rows], dtype=float)
    return {
        "passes": hits,
        "one_orientation": int(first.sum()),
        "one_orientation_upper_by_peak": by_peak(rows, first),
        "of": n,
        "chance": float(test.pvalue),
        "upper": upper,
        "upper_by_peak": by_peak(rows, hit),
        "holds": bool(test.pvalue >= 0.05 and upper <= 0.02),
    }


def by_turn(rows: list[Row]) -> dict[str, list[float]]:
    """For each orientation the median count of places and the mean share of them that reach the score of the peak."""
    x = np.array([r["by_turn"] for r in rows], dtype=float)
    return {
        "places": np.median(x[..., 1], axis=0).tolist(),
        "share": np.nanmean(x[..., 0] / np.where(x[..., 1] > 0, x[..., 1], np.nan), axis=0).round(4).tolist(),
    }


def same_reads(new: list[Row], old: list[Row], names: tuple[str, ...]) -> int:
    """The rows of NEW whose score or one-orientation rank differs from that of OLD."""
    want = {tuple(r[n] for n in names): r for r in old}
    found = [(r, want[tuple(r[n] for n in names)]) for r in new]
    return sum(abs((r["score"] or 0) - (o["score"] or 0)) > 1e-4 or abs(r["p_one"] - o["p"]) > 2e-4 for r, o in found)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE / "best-member/eight")
    a = parser.parse_args()
    cut = float(json.loads((HERE / "best-member/noise-rank.json").read_text())["cut"])
    got = {name: json.loads((a.folder / f"{name}.json").read_text()) for name in ("control", "null", "peaks", "bodies")}
    old = {name: json.loads((HERE / f"best-member/{name}.json").read_text())["rows"] for name in ("control", "power")}
    off = same_reads(got["control"]["rows"], old["control"], ("key", "arm", "flux", "member"))
    first = [r for r in old["power"] if r["test"] == "members"]
    moved = same_reads(got["bodies"]["rows"], first, ("key", "arm", "flux", "member"))
    out: dict[str, Any] = {
        "cut": cut,
        "E1": {"reads": len(got["control"]["rows"]), "off": off, "bodies_off": moved, "holds": off == 0},
        "E2": {"holds": cut >= 0.008},
        "E3": {},
        "E4": {},
        "by_turn": {},
    }
    for key in ("73-1-4", "73-1-3"):
        rows = [r for r in got["null"]["rows"] if r["key"] == key and r["score"] is not None]
        out["E3"][key] = passes(rows, cut)
        size = np.array([np.prod([x + 1 for x in r["extent"]]) for r in rows])
        for name, big in (("over the median", size > np.median(size)), ("with its ties", size >= np.median(size))):
            out["E4"][f"{key} {name}"] = passes([r for r, b in zip(rows, big, strict=True) if b], cut)
        if "by_turn" in rows[0]:
            out["by_turn"][key] = by_turn(rows)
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
