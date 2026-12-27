"""T4: fraction of shuffle-null core maxima below the reversed-pass maximum, per family, CCD 3 V4."""

import csv
import gzip
import sys
from pathlib import Path

stage2 = Path(sys.argv[1])
evidence = Path(sys.argv[2])
units = [int(u) for u in sys.argv[3].split(",")]
cores = [(d, d) for d in range(8)]


def top(rows, core):
    vals = [
        float(r["value"])
        for r in rows
        if r["core"] == f"{core[0]},{core[1]}" and r["statistic"] == "snr" and r["rank"] == "1"
    ]
    return vals[0] if vals else None


def read_gz(path):
    with gzip.open(path, "rt") as h:
        return list(csv.DictReader(h, delimiter="\t"))


rev, fwd = read_gz(evidence / "peaks-reverse.tsv.gz"), read_gz(evidence / "peaks-forward.tsv.gz")
print("core  reversed  forward  " + "  ".join(f"cd{u:<4d} cds{u:<4d}" for u in units))
pooled: dict[str, list[bool]] = {"cd": [], "cds": []}
for c in cores:
    r, f = top(rev, c), top(fwd, c)
    line = f"{c[0]},{c[1]}  {r:8.3f}  {f:7.3f}  "
    for u in units:
        for fam in ("cd", "cds"):
            p = stage2 / f"search3-V4-{fam}{u}" / f"core-{c[0]}-{c[1]}.tsv"
            v = None
            if p.exists():
                with p.open() as h:
                    v = top(list(csv.DictReader(h, delimiter="\t")), c)
            if v is not None:
                pooled[fam].append(v < r)
            line += f"{v if v is not None else float('nan'):7.3f}  "
    print(line)
for fam, xs in pooled.items():
    share = sum(xs) / len(xs) if xs else float("nan")
    print(f"{fam}: {sum(xs)} of {len(xs)} below the reversed maximum, fraction {share:.3f}")
