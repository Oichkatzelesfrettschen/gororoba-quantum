"""Read the records of period_sets.py against PREDICTIONS-period-sets.md.

    period_sets_score.py FRESH.json [--gaps GAPS.json]

FRESH.json decides P1 to P6 and reports P7. GAPS.json, from the run that also measures the first 3.5 years, decides P8
and P9.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

KINDS = ("random", "300_d")
Row = dict[str, Any]


def share(rows: list[Row], kind: str, count: str) -> tuple[float, float]:
    """Mean share of the trials and its error from the spread between pulsars."""
    x = np.array([r[kind][count] / r[kind]["trials"] for r in rows])
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def wrong(rows: list[Row], kind: str) -> tuple[float, float]:
    """Wrong names as a share of the names given, and its error as a ratio of sums over the pulsars."""
    names = np.array([r[kind]["named"] for r in rows], dtype=float)
    off = names - [r[kind]["named_right"] for r in rows]
    if not names.any():
        return 0.0, float("nan")
    ratio, n = float(off.sum() / names.sum()), len(rows)
    spread = float(((off - ratio * names) ** 2).sum())
    return ratio, float(np.sqrt(n / (n - 1) * spread) / names.sum()) if n > 1 else float("nan")


def verdict(ok: bool) -> str:
    return "pass" if ok else "fail"


def score(rows: list[Row]) -> dict[str, Any]:
    short, long = ([r for r in rows if test(r["span_years"])] for test in (lambda y: y < 5, lambda y: y >= 6))
    covered, right = ({k: share(rows, k, c) for k in KINDS} for c in ("covered", "named_right"))
    off = {k: wrong(rows, k) for k in KINDS}
    bad = [
        r["pulsar"] for r in rows if any(r[k]["named"] and 1 - r[k]["named_right"] / r[k]["named"] > 0.1 for k in KINDS)
    ]
    a, b = share(long, "300_d", "named_right"), share(short, "300_d", "named_right")
    gap = share(long, "300_d", "named")[0] - share(short, "300_d", "named")[0]
    falls = [
        (r["300_d"]["named_right"] - r["cuts"]["3.5"]["300_d"]["named_right"]) / r["300_d"]["trials"] for r in long
    ]
    return {
        "pulsars": {"all": len(rows), "under 5 years": len(short), "over 6 years": len(long)},
        "P1": [verdict(min(v[0] for v in covered.values()) >= 0.95), covered],
        "P2": [verdict(max(v[0] for v in off.values()) <= 0.05), off],
        "P3": [verdict(right["300_d"][0] >= 0.9), right["300_d"]],
        "P4": [verdict(right["random"][0] >= 0.9), right["random"]],
        "P5": [verdict(len(bad) <= len(rows) / 10), bad],
        "P6": ["not decided" if len(short) < 3 else verdict(gap >= 0.1), gap],
        "P3a": [verdict(a[0] >= 0.95), a],
        "P3b": [
            verdict(b[0] >= 0.5 and max(wrong(short, k)[0] for k in KINDS) <= 0.05),
            b,
            [wrong(short, k) for k in KINDS],
        ],
        "P7": ["void", float(np.median(falls))],
    }


def score_gaps(rows: list[Row]) -> dict[str, Any]:
    held = [
        r
        for r in rows
        if "cuts" in r
        and r["cuts"]["3.5"]["longest_gap_days"] > 400
        and r["cuts"]["first 3.5"]["longest_gap_days"] <= 250
    ]
    if len(held) < 5:
        return {"pulsars": len(held), "P8": ["not decided"], "P9": ["not decided"]}
    whole, last, first = (
        np.array([part(r)["300_d"]["named_right"] / part(r)["300_d"]["trials"] for r in held])
        for part in (lambda r: r, lambda r: r["cuts"]["3.5"], lambda r: r["cuts"]["first 3.5"])
    )
    gain, fall = float(np.median(first - last)), float(np.median(whole - first))
    return {"pulsars": len(held), "P8": [verdict(gain >= 0.3), gain], "P9": [verdict(fall < 0.25), fall]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fresh", type=Path)
    parser.add_argument("--gaps", type=Path)
    a = parser.parse_args()
    out = score(json.loads(a.fresh.read_text())["pulsars"])
    if a.gaps:
        out["first 3.5 years"] = score_gaps(json.loads(a.gaps.read_text())["pulsars"])
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
