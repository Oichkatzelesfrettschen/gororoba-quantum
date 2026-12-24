"""Score the shuffle-cause controls of PREDICTION-T4-controls.md against the retained reversed core maxima.

Usage: python t4_controls_analyze.py STAGE2 V4_EVIDENCE
"""

import csv
import gzip
import math
import statistics
import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

CORES = [(i, j) for i in range(8) for j in range(8) if i != j]
CONTROLS = ("revd37", "revd121", "cd127", "cds127")
SHUFFLES = ("cd37", "cds37", "cd83", "cds83", "cd121", "cds121")
# The reversed pass without the bins that a unit's shuffle leaves empty; units 83, 121 and 127 leave the same ones.
DROPPED = {"37": "revd37", "83": "revd121", "121": "revd121", "127": "revd121"}
HALF_SHIFT = 0.10


def top(rows, core):
    """The rank-1 snr of one core; a missing, repeated or non-finite row stops the reader."""
    name = f"{core[0]},{core[1]}"
    found = [r["value"] for r in rows if r["core"] == name and r["statistic"] == "snr" and r["rank"] == "1"]
    if len(found) != 1 or not math.isfinite(float(found[0])):
        raise SystemExit(f"core {name}: {found} is not one finite rank-1 snr")
    return float(found[0])


def reading(mean, error):
    """The registered reading of a paired mean shift and its standard error."""
    if mean <= -HALF_SHIFT and mean <= -3 * error:
        return "carries"
    return "below half size" if mean - 2 * error > -HALF_SHIFT else "unresolved"


def reversed_scores(evidence):
    """The rank-1 snr of the reversed pass at every core."""
    by_core = {}
    with gzip.open(evidence / "peaks-reverse.tsv.gz", "rt") as h:
        for r in csv.DictReader(h, delimiter="\t"):
            by_core.setdefault(r["core"], []).append(r)
    return {c: top(by_core.get(f"{c[0]},{c[1]}", []), c) for c in CORES}


def mode_scores(mode, stage2):
    """The rank-1 snr of one mode at every core."""
    scores = {}
    for c in CORES:
        with (stage2 / f"search3-V4-{mode}" / f"core-{c[0]}-{c[1]}.tsv").open() as h:
            scores[c] = top(csv.DictReader(h, delimiter="\t"), c)
    return scores


def compare(scores, ref):
    """The paired mean shift scores - ref with its reading, and the fraction of cores below ref (a tie counts half)."""
    diffs = [scores[c] - ref[c] for c in CORES]

    def below(values):
        return (sum(d < 0 for d in values) + sum(d == 0 for d in values) / 2) / len(values)

    mean, error = statistics.fmean(diffs), statistics.stdev(diffs) / math.sqrt(len(CORES))
    halves = [[d for c, d in zip(CORES, diffs, strict=True) if (c[0] < 4) == low] for low in (True, False)]
    return {
        "mean": mean,
        "error": error,
        "reading": reading(mean, error),
        "fraction": below(diffs),
        "ties": sum(d == 0 for d in diffs),
        "halves": [below(h) for h in halves],
    }


def main():
    stage2, evidence = Path(sys.argv[1]), Path(sys.argv[2])
    modes = (*CONTROLS, *SHUFFLES)
    found = ordered_map(partial(mode_scores, stage2=stage2), modes, min_items=2)
    scores = {"reverse": reversed_scores(evidence), **dict(zip(modes, found, strict=True))}
    pairs = [(mode, "reverse") for mode in (*CONTROLS, *SHUFFLES)]
    pairs += [(mode, DROPPED[mode.lstrip("cds")]) for mode in ("cd127", "cds127", *SHUFFLES)]
    out = {}
    for mode, base in pairs:
        r = out[mode, base] = compare(scores[mode], scores[base])
        print(
            f"{mode} - {base}: shift {r['mean']:+.3f} +- {r['error']:.3f} ({r['reading']}); below {r['fraction']:.3f}, "
            f"ties {r['ties']}, rows 0-3 {r['halves'][0]:.3f}, rows 4-7 {r['halves'][1]:.3f}"
        )
    return out


if __name__ == "__main__":
    main()
