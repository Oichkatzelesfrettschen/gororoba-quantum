"""Test whether the highest reversed peaks of a sector's blind search lie near bright stars (prediction SS-8).

Usage: reversed_peaks_near_stars.py stars CONES
       reversed_peaks_near_stars.py report [--check]

stars   every Gaia DR3 star of G under 10 in the cone lists CONES of the star model, once, with its place on the CCD;
        writes sector-45/bright-stars.tsv
report  the distance from the highest reversed peak of each of the 20 highest cores to the nearest such star, against
        the same distance from places on a grid of 8 px over the searched cores; writes sector-45/reversed-stars.txt,
        or with --check compares it

The record is PREDICTIONS-second-sector-search.md.
"""

from __future__ import annotations

import csv
import gzip
import statistics
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import mannwhitneyu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sector_link_lists as lists  # noqa: E402

FAINTEST, CORES, STEP = 10.0, 20, 8.0
AREA = ((44.5, 2092.5), (0.5, 2048.5))  # the 64 searched cores of 256 px, in raw columns and rows
STARS, TEXT = lists.OUT / "bright-stars.tsv", lists.OUT / "reversed-stars.txt"
PEAKS = lists.OUT / "V4" / "peaks-reverse.tsv.gz"


def stars_stage(cones: Path) -> None:
    found: dict[str, tuple[float, float, float]] = {}
    for path in sorted(cones.glob("t*-full.csv")):
        with path.open(encoding="utf-8", newline="") as handle:
            for r in csv.DictReader(handle):
                if float(r["phot_g_mean_mag"] or 99) < FAINTEST:
                    found[r["designation"]] = (float(r["ra"]), float(r["dec"]), float(r["phot_g_mean_mag"]))
    names = sorted(found)
    sky = np.array([found[n][:2] for n in names])
    places = lists.header(lists.OUT / "wcs.txt").all_world2pix(sky, 1)
    lines = ["star\tcolumn\trow\tG"]
    lines += [f"{n}\t{c:.2f}\t{r:.2f}\t{found[n][2]:.3f}" for n, (c, r) in zip(names, places, strict=True)]
    STARS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(names)} stars of G under {FAINTEST:g}")


def highest(path: Path) -> list[tuple[float, float, float, str]]:
    """The highest peak of each core by the normalized score, highest core first: score, column, row, core."""
    best: dict[str, tuple[float, float, float, str]] = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle, delimiter="\t"):
            if r["statistic"] == "snr":  # the normalized score, by which the peaks of a core rank
                peak = (float(r["value"]), float(r["column"]), float(r["row"]), r["core"])
                best[r["core"]] = max(best.get(r["core"], peak), peak)
    return sorted(best.values(), reverse=True)


def nearest(stars: np.ndarray, places: np.ndarray) -> np.ndarray:
    return np.asarray(cKDTree(stars).query(places)[0])


def report_text() -> str:
    with STARS.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    stars = np.array([(float(r["column"]), float(r["row"])) for r in rows])
    peaks = highest(PEAKS)
    axis = [np.arange(low + STEP / 2, high, STEP) for low, high in AREA]
    grid = np.stack(np.meshgrid(*axis, indexing="ij"), -1).reshape(-1, 2)
    base = nearest(stars, grid)
    lines = [f"{len(rows)} stars of G under {FAINTEST:g}; {len(grid)} places on a grid of {STEP:g} px"]
    for name, chosen in ((f"the {CORES} highest cores", peaks[:CORES]), (f"all {len(peaks)} cores", peaks)):
        far = nearest(stars, np.array([p[1:3] for p in chosen]))
        p = mannwhitneyu(far, base, alternative="less").pvalue
        middle = f"{statistics.median(far):.1f} px against {np.median(base):.1f}"
        lines.append(f"{name}: median distance {middle}; rank-sum p {p:.2g}")
    lines.append("core, score, column, row, distance in px of the nearest star")
    for (score, column, row, core), d in zip(
        peaks[:CORES], nearest(stars, np.array([p[1:3] for p in peaks[:CORES]])), strict=True
    ):
        lines.append(f"  {core} {score:.3f} {column:.0f} {row:.0f} {d:.1f}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "stars":
        stars_stage(Path(argv[1]))
        return 0
    if argv == ["report"]:
        TEXT.write_text(report_text(), encoding="utf-8")
        print(TEXT.read_text(encoding="utf-8"), end="")
        return 0
    if argv == ["report", "--check"]:
        if TEXT.read_text(encoding="utf-8") != report_text():
            raise SystemExit(f"{TEXT.name} differs from what the tables give")
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
