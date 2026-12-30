"""Judge the ten predictions on the blind search of sector 45 and its links to sector 19, from retained tables alone.

Usage: second_sector_search_read.py stars CONES
       second_sector_search_read.py report [--check]

stars   every Gaia DR3 star of G under 10 in the cone lists CONES of the star model, once, with its place on the CCD;
        writes sector-45/bright-stars.tsv
report  SS-1 to SS-10 with the numbers behind them, and the distance from the highest reversed peak of each of the 20
        highest cores to the nearest such star; writes sector-45/reading.txt, or with --check compares it

The record is PREDICTIONS-second-sector-search.md. The links come from sector_link_lists.py, which takes two hours.
"""

from __future__ import annotations

import csv
import gzip
import math
import statistics
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import mannwhitneyu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sector_link_control as control  # noqa: E402
import sector_link_lists as lists  # noqa: E402

FAINTEST, CORES, STEP = 10.0, 20, 8.0
AREA = ((44.5, 2092.5), (0.5, 2048.5))  # the 64 searched cores of 256 px, in raw columns and rows
STARS, TEXT = lists.OUT / "bright-stars.tsv", lists.OUT / "reading.txt"
TABLES = lists.OUT / "V4"
PEAKS, FORWARD = TABLES / "peaks-reverse.tsv.gz", TABLES / "peaks-forward.tsv.gz"
EXPECTED = {"84922 (2003 VS2)": "ccd4", "19521 Chaos (1998 WH24)": "ccd4", "470443 (2007 XV50)": "ccd3"}
FAR, CLOSE = 29.0, 2.0  # au of the catalogued bodies that SS-3 counts; px of a peak from its body
CHANCE, PLANTED = 21, 170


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


def balance(path: Path) -> list[tuple[float, dict[str, str]]]:
    """B of every normalized peak: the part of the two orbits' scores that a steady source leaves near zero."""
    out = []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle, delimiter="\t"):
            if r["statistic"] == "snr":
                w = float(r["share1"])
                odd = math.sqrt(1 - w) * float(r["orbit1"]) - math.sqrt(w) * float(r["orbit2"])
                out.append((odd * float(r["value"]) / float(r["other"]), r))
    return out


def link_counts(links: list[dict[str, str]], linked: list[dict[str, str]]) -> tuple[list[str], int, int]:
    """The expected bodies that link to themselves, the links of two reversed lists, and those of two forward lists
    without a pair that holds a catalogued body, all at the published scatter."""
    forward = [r for r in linked if (r["pass19"], r["pass45"]) == ("forward", "forward")]
    same = [
        b for b, ccd in EXPECTED.items() if (ccd, b, b) in {(r["sector19"], r["body19"], r["body45"]) for r in forward}
    ]
    chance = sum(int(r["published"]) for r in links if (r["pass19"], r["pass45"]) == ("reverse", "reverse"))
    return same, chance, sum((r["body19"], r["body45"]) == ("-", "-") for r in forward)


def complete(links: list[dict[str, str]]) -> None:
    """Refuse a table that leaves a crossing of the lists out: a pair that was never tried is no pair without a link."""
    want = {(c, a, b) for c in lists.CCDS for a in ("forward", "reverse") for b in ("forward", "reverse")}
    held = [(r["sector19"], r["pass19"], r["pass45"]) for r in links]
    if sorted(held) != sorted(want) or any(int(r["pairs"]) != control.TOP**2 for r in links):
        raise SystemExit(f"links.tsv lacks a crossing of two lists of {control.TOP}")


def verdicts(star_p: float) -> list[str]:
    bar = next(float(r["R_s"]) for r in control.table(TABLES / "thresholds.tsv") if r["shell"] == "all")
    above = control.table(TABLES / "admission.tsv")
    found = {r["nearest_known"]: r for r in above if float(r["nearest_px"]) <= CLOSE}
    known = [r for r in control.table(lists.OUT / "known-bodies.tsv") if r["on_science_pixels"] == "true"]
    far = {r["name"] for r in known if float(r["delta_au"]) > FAR}
    others = [n for n in found if n in far and n not in EXPECTED]
    planted = [r for r in control.table(TABLES / "injections-grid7.tsv") if float(r["factor_of_0.91_e_s"]) <= 2.0]
    kept = sum(r["recovered_shell"] == "True" for r in planted)
    links = control.table(lists.OUT / "links.tsv")
    complete(links)
    same, chance, leads = link_counts(links, control.table(lists.OUT / "linked.tsv"))
    spread = statistics.stdev(b for b, _ in balance(PEAKS))
    ours = {(r["column"], r["row"]): name for name, r in found.items() if name in EXPECTED}
    odd = {ours[k]: b for b, r in balance(FORWARD) if (k := (r["column"], r["row"])) in ours}
    scores = ", ".join(f"{n} {r['score']}" for n, r in found.items() if n in EXPECTED)
    lines = [
        (6.5 <= bar <= 8.5, "SS-1", f"R {bar:.3f}"),
        (set(EXPECTED) <= set(found), "SS-2", scores),
        (not others, "SS-3", f"other catalogued bodies above R: {', '.join(others) or 'none'}"),
        (kept >= PLANTED, "SS-4", f"{kept} of {len(planted)} planted bodies"),
        (set(same) == set(EXPECTED), "SS-5", f"linked to themselves: {', '.join(same) or 'none'}"),
        (chance <= CHANCE, "SS-6", f"{chance} links of two reversed lists"),
        (leads <= CHANCE, "SS-7", f"{leads} links of two forward lists without a catalogued body"),
        (star_p < 0.01, "SS-8", f"rank-sum p {star_p:.2g}"),
        (0.90 <= spread <= 1.10, "SS-9", f"standard deviation of B {spread:.3f}"),
        (
            set(odd) == set(EXPECTED) and max(map(abs, odd.values())) < 3,
            "SS-10",
            "B " + ", ".join(f"{b:+.2f} {n}" for n, b in odd.items()),
        ),
    ]
    text = [f"{name} {'holds' if held else 'fails'}: {what}" for held, name, what in lines]
    left = [r for r in above if float(r["nearest_px"]) > CLOSE]
    text.append("peaks above R away from every catalogued body: column, row, score, au, expected by chance as high")
    text += [f"  {r['column']} {r['row']} {r['score']} {r['delta_au']} {r['tail_expected']}" for r in left]
    return text


def report_text() -> str:
    with STARS.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    stars = np.array([(float(r["column"]), float(r["row"])) for r in rows])
    peaks = highest(PEAKS)
    axis = [np.arange(low + STEP / 2, high, STEP) for low, high in AREA]
    grid = np.stack(np.meshgrid(*axis, indexing="ij"), -1).reshape(-1, 2)
    base = nearest(stars, grid)
    lines = verdicts(
        float(mannwhitneyu(nearest(stars, np.array([p[1:3] for p in peaks[:CORES]])), base, alternative="less").pvalue)
    )
    lines.append("")
    lines += [f"{len(rows)} stars of G under {FAINTEST:g}; {len(grid)} places on a grid of {STEP:g} px"]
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
