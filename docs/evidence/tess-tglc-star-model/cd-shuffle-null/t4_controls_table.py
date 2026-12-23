"""Keep the core maxima behind RESULT-T4-controls.md in one table and score PREDICTION-T4-controls.md and
PREDICTION-T4-axis.md from it.

Usage: python t4_controls_table.py make STAGE2 V4_EVIDENCE TABLE
       python t4_controls_table.py score TABLE

score prints the registered readings of t4_controls_analyze.py, the two of the axis record, then the pooled shifts,
which are exploratory: they were chosen after the scores were read.
"""

import csv
import gzip
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t4_controls_analyze as registered  # noqa: E402

MODES = ("cd9", "cds9", *registered.SHUFFLES, *registered.CONTROLS, "flip")
# Name, modes averaged at each core, and the pass they are compared with.
POOLED = (
    ("unit 9, both signs", ("cd9", "cds9"), ("reverse",)),
    ("unit 9, unsigned", ("cd9",), ("flip",)),
    ("unit 37, both signs", ("cd37", "cds37"), ("revd37",)),
    ("units 83 and 121, both signs", ("cd83", "cds83", "cd121", "cds121"), ("revd121",)),
    ("units 83 and 121, unsigned", ("cd83", "cd121"), ("cd127",)),
    ("unit 83, unsigned", ("cd83",), ("cd127",)),
    ("unit 121, unsigned", ("cd121",), ("cd127",)),
    ("units 83 and 121, signed", ("cds83", "cds121"), ("cds127",)),
)


def collect(stage2, evidence):
    """Core maximum of the reversed pass and of every mode, per core."""
    with gzip.open(evidence / "peaks-reverse.tsv.gz", "rt") as h:
        rows = list(csv.DictReader(h, delimiter="\t"))
    scores = {"reverse": {c: registered.top(rows, c) for c in registered.CORES}}
    for mode in MODES:
        scores[mode] = {}
        for c in registered.CORES:
            with (stage2 / f"search3-V4-{mode}" / f"core-{c[0]}-{c[1]}.tsv").open() as h:
                scores[mode][c] = registered.top(csv.DictReader(h, delimiter="\t"), c)
    return scores


def write_table(scores, path):
    lines = ["\t".join(("core", *scores))]
    lines += ["\t".join((f"{i},{j}", *(str(v[i, j]) for v in scores.values()))) for i, j in registered.CORES]
    path.write_text("\n".join(lines) + "\n")


def read_table(path):
    with path.open() as h:
        rows = list(csv.DictReader(h, delimiter="\t"))
    cores = [tuple(map(int, r["core"].split(","))) for r in rows]
    if cores != registered.CORES:
        raise SystemExit("the table does not hold the 56 off-diagonal cores in order")
    return {m: {c: float(r[m]) for c, r in zip(cores, rows, strict=True)} for m in ("reverse", *MODES)}


def pooled(scores, modes, bases):
    """Mean over the cores, and its standard error, of the average of the modes minus the average of the bases."""
    diffs = [
        statistics.fmean(scores[m][c] for m in modes) - statistics.fmean(scores[b][c] for b in bases)
        for c in registered.CORES
    ]
    return statistics.fmean(diffs), statistics.stdev(diffs) / math.sqrt(len(diffs))


def main():
    command, *args = sys.argv[1:]
    if command == "make":
        write_table(collect(Path(args[0]), Path(args[1])), Path(args[2]))
        return
    if command != "score":
        raise SystemExit(__doc__)
    scores = read_table(Path(args[0]))
    pairs = [(m, "reverse") for m in (*registered.CONTROLS, *registered.SHUFFLES)]
    pairs += [(m, registered.DROPPED[m.lstrip("cds")]) for m in ("cd127", "cds127", *registered.SHUFFLES)]
    for mode, base in pairs:
        r = registered.compare(scores[mode], scores[base])
        print(
            f"{mode} - {base}: shift {r['mean']:+.3f} +- {r['error']:.3f} ({r['reading']}); below {r['fraction']:.3f}"
        )
    r = registered.compare(scores["flip"], scores["reverse"])
    print(f"axis 1: flip - reverse: shift {r['mean']:+.3f} +- {r['error']:.3f} (predicted above 0, at most +0.12)")
    mean, error = pooled(scores, ("cd9", "cds9"), ("flip",))
    print(f"axis 2: unit 9, both signs - flip: shift {mean:+.3f} +- {error:.3f} ({registered.reading(mean, error)})")
    print("exploratory:")
    for name, modes, bases in POOLED:
        mean, error = pooled(scores, modes, bases)
        print(f"{name} - {' and '.join(bases)}: {mean:+.3f} +- {error:.3f}")


if __name__ == "__main__":
    main()
