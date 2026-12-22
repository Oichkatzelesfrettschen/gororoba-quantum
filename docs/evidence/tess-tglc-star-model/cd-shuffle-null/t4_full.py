"""Read the amended 448-run design. Usage: python t4_full.py STAGE2 V4_EVIDENCE."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import statistics
from collections import Counter
from pathlib import Path

CORES = tuple((i, j) for i in range(8) for j in range(8) if i != j)
UNITS = (9, 37, 83, 121)


def maximum(rows, core):
    values = [
        float(r["value"])
        for r in rows
        if r["core"] == f"{core[0]},{core[1]}" and r["statistic"] == "snr" and r["rank"] == "1"
    ]
    if len(values) != 1 or not math.isfinite(values[0]):
        raise ValueError(f"{core}: expected one finite rank-1 snr, got {values}")
    return values[0]


def summarize(reference, scores):
    counts = {}
    below = dict.fromkeys(UNITS, 0)
    ties = 0
    for core in CORES:
        r = reference[core]
        values = [scores[core, p] for p in UNITS]
        counts[core] = sum(v < r for v in values)
        ties += sum(v == r for v in values)
        for p, v in zip(UNITS, values, strict=True):
            below[p] += v < r
    histogram = Counter(counts.values())
    total = sum(counts.values())
    denom = len(CORES) * len(UNITS)
    delta = abs(1000 * total - 500 * denom)
    band = "holds" if delta <= 94 * denom else ("fails" if delta > 141 * denom else "inconclusive")
    # Descriptive only. Both orientations give the same weight to each endpoint.
    edges = [
        (counts[i, j], counts[a, b])
        for i, j in CORES
        for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
        if (a, b) in counts
    ]
    x, y = zip(*edges, strict=True)
    corr = statistics.correlation(x, y) if len(set(x)) > 1 else None
    return {
        "below": total,
        "comparisons": denom,
        "fraction": total / denom,
        "per_unit": {str(p): {"below": k, "cores": len(CORES), "fraction": k / len(CORES)} for p, k in below.items()},
        "registered_band": band,
        "ties": ties,
        "histogram": [histogram[k] for k in range(5)],
        "edge_neighbor_correlation": corr,
        "counts": {f"{i},{j}": k for (i, j), k in counts.items()},
    }


def read_full(stage2: Path, evidence: Path):
    with gzip.open(evidence / "peaks-reverse.tsv.gz", "rt") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    reference = {core: maximum(rows, core) for core in CORES}
    result = {}
    for family in ("cd", "cds"):
        scores = {}
        for core in CORES:
            for p in UNITS:
                path = stage2 / f"search3-V4-{family}{p}" / f"core-{core[0]}-{core[1]}.tsv"
                with path.open() as stream:
                    scores[core, p] = maximum(csv.DictReader(stream, delimiter="\t"), core)
        result[family] = summarize(reference, scores)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage2", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    print(json.dumps(read_full(args.stage2, args.evidence), indent=2, allow_nan=False))
