"""T4 full: per family, the mean over the 56 off-diagonal cores of k_c / 4, where k_c counts the four unit null
maxima below the core's reversed-pass maximum (AMENDMENT-T4-full.md, ERRATUM-T4-full.md, PREDICTION-T4-full-2adic.md).

Usage: t4_full_analyze.py STAGE2 EVIDENCE
STAGE2 holds search3-V4-{cd,cds}{9,37,83,121}/core-I-J.tsv; EVIDENCE holds peaks-reverse.tsv.gz of CCD 3 V4.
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
    if len(vals) != 1:
        raise SystemExit(f"core {key}: {len(vals)} rank-1 snr rows")
    return vals[0]


def main():
    stage2, evidence = Path(sys.argv[1]), Path(sys.argv[2])
    with gzip.open(evidence / "peaks-reverse.tsv.gz", "rt") as h:
        rev = list(csv.DictReader(h, delimiter="\t"))
    ref = {c: top(rev, c) for c in CORES}
    out = {}
    for fam in ("cd", "cds"):
        k = {}
        below = {u: 0 for u in UNITS}
        for c in CORES:
            n = 0
            for u in UNITS:
                with (stage2 / f"search3-V4-{fam}{u}" / f"core-{c[0]}-{c[1]}.tsv").open() as h:
                    v = top(list(csv.DictReader(h, delimiter="\t")), c)
                if v < ref[c]:
                    n += 1
                    below[u] += 1
            k[c] = n
        mean = sum(v / 4 for v in k.values()) / len(CORES)
        band = "holds" if abs(mean - 0.5) <= HOLD else ("fails" if abs(mean - 0.5) > FAIL else "inconclusive")
        hist = [sum(1 for v in k.values() if v == b) for b in range(5)]
        pairs = [(k[a], k[b]) for a in CORES for b in CORES if a < b and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1]
        mx = sum(p[0] for p in pairs) / len(pairs)
        my = sum(p[1] for p in pairs) / len(pairs)
        cov = sum((p[0] - mx) * (p[1] - my) for p in pairs)
        sx = math.sqrt(sum((p[0] - mx) ** 2 for p in pairs))
        sy = math.sqrt(sum((p[1] - my) ** 2 for p in pairs))
        corr = cov / (sx * sy) if sx and sy else float("nan")
        out[fam] = (mean, band, hist, {u: below[u] / len(CORES) for u in UNITS}, corr, len(pairs))
        print(
            f"{fam}: mean k/4 = {mean:.4f} ({band}); k histogram 0..4 = {hist} (uniform 11.2 each); "
            f"per-unit fraction below R = "
            + ", ".join(f"{u}: {below[u] / len(CORES):.3f}" for u in UNITS)
            + f"; adjacent-core k correlation = {corr:.3f} over {len(pairs)} pairs"
        )
    return out


if __name__ == "__main__":
    main()
