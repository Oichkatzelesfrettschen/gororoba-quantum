"""T4 full: per family, the mean over the 56 off-diagonal cores of k_c / 4, where k_c counts the four unit null
maxima below the core's reversed-pass maximum (AMENDMENT-T4-full.md, ERRATUM-T4-full.md, PREDICTION-T4-full-2adic.md).

Usage: t4_full_analyze.py STAGE2 EVIDENCE
STAGE2 holds search3-V4-{cd,cds}{9,37,83,121}/core-I-J.tsv; EVIDENCE holds peaks-reverse.tsv.gz of CCD 3 V4.
Every one of the 448 scores and 56 references must hold one finite rank-1 snr. A tie counts as not below.
"""

import csv
import gzip
import math
import sys
from pathlib import Path

UNITS = (9, 37, 83, 121)
CORES = [(i, j) for i in range(8) for j in range(8) if i != j]
HOLD, FAIL = 0.094, 0.141


def top(rows, core):
    key = f"{core[0]},{core[1]}"
    vals = [float(r["value"]) for r in rows if r["core"] == key and r["statistic"] == "snr" and r["rank"] == "1"]
    if len(vals) != 1 or not math.isfinite(vals[0]):
        raise SystemExit(f"core {key}: expected one finite rank-1 snr, got {vals}")
    return vals[0]


def summarize(ref, scores):
    """Counts of one family: ref maps a core to its reversed maximum, scores maps (core, unit) to a null maximum."""
    if not all(math.isfinite(v) for v in [ref[c] for c in CORES] + [scores[c, u] for c in CORES for u in UNITS]):
        raise ValueError("a reference or score is not finite")
    k = {c: sum(scores[c, u] < ref[c] for u in UNITS) for c in CORES}
    mean = sum(v / 4 for v in k.values()) / len(CORES)
    pairs = [(k[a], k[b]) for a in CORES for b in CORES if a < b and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1]
    mx = sum(p[0] for p in pairs) / len(pairs)
    my = sum(p[1] for p in pairs) / len(pairs)
    cov = sum((p[0] - mx) * (p[1] - my) for p in pairs)
    sx = math.sqrt(sum((p[0] - mx) ** 2 for p in pairs))
    sy = math.sqrt(sum((p[1] - my) ** 2 for p in pairs))
    return {
        "mean": mean,
        "band": "holds" if abs(mean - 0.5) <= HOLD else ("fails" if abs(mean - 0.5) > FAIL else "inconclusive"),
        "histogram": [sum(1 for v in k.values() if v == b) for b in range(5)],
        "per_unit": {u: sum(scores[c, u] < ref[c] for c in CORES) / len(CORES) for u in UNITS},
        "ties": sum(scores[c, u] == ref[c] for c in CORES for u in UNITS),
        "correlation": cov / (sx * sy) if sx and sy else float("nan"),
        "pairs": len(pairs),
    }


def main():
    stage2, evidence = Path(sys.argv[1]), Path(sys.argv[2])
    with gzip.open(evidence / "peaks-reverse.tsv.gz", "rt") as h:
        rev = list(csv.DictReader(h, delimiter="\t"))
    ref = {c: top(rev, c) for c in CORES}
    out = {}
    for fam in ("cd", "cds"):
        scores = {}
        for c in CORES:
            for u in UNITS:
                with (stage2 / f"search3-V4-{fam}{u}" / f"core-{c[0]}-{c[1]}.tsv").open() as h:
                    scores[c, u] = top(csv.DictReader(h, delimiter="\t"), c)
        r = out[fam] = summarize(ref, scores)
        print(
            f"{fam}: mean k/4 = {r['mean']:.4f} ({r['band']}); "
            f"k histogram 0..4 = {r['histogram']} (uniform 11.2 each); "
            f"per-unit fraction below R = "
            + ", ".join(f"{u}: {v:.3f}" for u, v in r["per_unit"].items())
            + f"; adjacent-core k correlation = {r['correlation']:.3f} over {r['pairs']} pairs; ties = {r['ties']}"
        )
    return out


if __name__ == "__main__":
    main()
