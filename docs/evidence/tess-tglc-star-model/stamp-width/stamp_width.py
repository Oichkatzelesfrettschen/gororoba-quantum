"""The width of the stacked stamp of a peak against the widths of reversed maxima and of recovered injections.

Usage: python stamp_width.py table TABLES [--check]

TABLES holds stamps-NAME.tsv, the stamps table that blind_s19_ccd3_shape.py writes for a CCD with --recovered: one
row a stamp with its group (injection, on the injected track; recovered, an injection's peak on its trial track; null,
the largest reversed peak of a core; candidate, an admitted forward peak), the Gaussian width sigma of the stamp and
the width epsf_sigma of the point-spread function of its tile. The statistic is w = sigma / epsf_sigma. table writes
TABLES/width.tsv, one row a set of stamps, and TABLES/candidates.tsv, one row a candidate with the share of nulls as
narrow as it, the share of like-score recovered injections as wide as it, and the verdict of PREDICTION.md, or "no
verdict" where the injections on their injected tracks have a median w outside CONTROL. --check compares both with
the recomputation. The script takes no random input.
"""

from __future__ import annotations

import csv
import math
import statistics
import sys
from pathlib import Path

FAR_AU = 77.8
# The recovered injections a candidate is held against: those whose peak has an snr near a threshold peak's.
LIKE = (6.0, 8.0)
SHARE = 0.10
# The registered band of the median width of the injections on their injected tracks (PREDICTION.md, controls).
CONTROL = (0.9, 1.4)
WIDTH_COLUMNS = ("ccd", "set", "stamps", "fitted", "median_w", "w_10", "w_90", "auc_null_wider")
CANDIDATE_COLUMNS = (
    "ccd",
    "core",
    "column",
    "row",
    "distance_au",
    "snr",
    "sigma_px",
    "w",
    "nulls",
    "nulls_as_narrow",
    "recovered",
    "recovered_as_wide",
    "verdict",
)
Rows = list[dict[str, str]]


def read(path: Path) -> Rows:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def width(row: dict[str, str]) -> float:
    """sigma over the tile's ePSF sigma; NaN where the fit gave no width."""
    return float(row["sigma"]) / float(row["epsf_sigma"])


def fitted(rows: Rows) -> list[float]:
    return sorted(w for w in map(width, rows) if math.isfinite(w))


def quantile(values: list[float], q: float) -> float:
    """The value at rank q (n - 1) of the sorted list, by linear interpolation."""
    place = q * (len(values) - 1)
    low = math.floor(place)
    high = min(low + 1, len(values) - 1)
    return values[low] + (place - low) * (values[high] - values[low])


def auc(high: list[float], low: list[float]) -> float:
    """The share of pairs in which the value of high exceeds that of low; a tie counts one half."""
    wins = sum((a > b) + 0.5 * (a == b) for a in high for b in low)
    return wins / (len(high) * len(low))


def sets_of(rows: Rows) -> dict[str, Rows]:
    null = [r for r in rows if r["group"] == "null"]
    recovered = [r for r in rows if r["group"] == "recovered"]
    return {
        "null": null,
        "null far": [r for r in null if float(r["distance_au"]) >= FAR_AU],
        "injection": [r for r in rows if r["group"] == "injection"],
        "recovered": recovered,
        "recovered like": [r for r in recovered if LIKE[0] <= float(r["peak_score"]) <= LIKE[1]],
    }


def verdict(as_narrow: float, as_wide: float) -> str:
    """source-like: narrower than all but SHARE of the nulls and as wide as SHARE of the recovered or more;
    null-like: wider than all but SHARE of the recovered, and more than SHARE of the nulls as narrow; else undecided."""
    if as_narrow <= SHARE and as_wide >= SHARE:
        return "source-like"
    if as_wide < SHARE and as_narrow > SHARE:
        return "null-like"
    return "undecided"


def control_holds(injected: list[float]) -> bool:
    """Whether the fitted widths of the injections on their injected tracks have a median inside CONTROL. Outside it,
    or without a fitted injection, the stamp or the point-spread function differs and a candidate gets no verdict."""
    return bool(injected) and CONTROL[0] <= statistics.median(injected) <= CONTROL[1]


def tables(folder: Path) -> dict[str, str]:
    widths, candidates = ["\t".join(WIDTH_COLUMNS)], ["\t".join(CANDIDATE_COLUMNS)]
    for path in sorted(folder.glob("stamps-*.tsv")):
        name = path.stem.removeprefix("stamps-")
        rows = read(path)
        sets = sets_of(rows)
        null = fitted(sets["null"])
        like = fitted(sets["recovered like"])
        held = control_holds(fitted(sets["injection"]))
        if len(null) < 2 or len(like) < 2:
            raise SystemExit(f"{path.name}: fewer than two fitted nulls or like-score recovered injections")
        for label, members in sets.items():
            values = fitted(members)
            if not values:
                continue
            versus = "-" if label.startswith("null") else f"{auc(null, values):.3f}"
            spread = (
                f"{statistics.median(values):.3f}",
                f"{quantile(values, 0.1):.3f}",
                f"{quantile(values, 0.9):.3f}",
            )
            widths.append("\t".join(map(str, (name, label, len(members), len(values), *spread, versus))))
        for r in rows:
            if r["group"] != "candidate":
                continue
            w = width(r)
            head = (name, r["core"], r["column"], r["row"], r["distance_au"], r["peak_score"], r["sigma"])
            if not math.isfinite(w):
                candidates.append("\t".join((*head, "nan", str(len(null)), "", str(len(like)), "", "no fit")))
                continue
            as_narrow = sum(v <= w for v in null) / len(null)
            as_wide = sum(v >= w for v in like) / len(like)
            shares = (f"{w:.3f}", len(null), f"{as_narrow:.3f}", len(like), f"{as_wide:.3f}")
            word = verdict(as_narrow, as_wide) if held else "no verdict"
            candidates.append("\t".join(map(str, (*head, *shares, word))))
    return {"width.tsv": "\n".join(widths) + "\n", "candidates.tsv": "\n".join(candidates) + "\n"}


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["table"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        folder = Path(args[1])
        for name, text in tables(folder).items():
            if len(args) == 2:
                (folder / name).write_text(text)
            elif (folder / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
