"""Why the highest reversed peaks of the blind search are high: the null of far trials, and stars on their paths.

Usage: reversed_peak_causes.py stars CCD BINNED STAGE2
       reversed_peak_causes.py gather WORK V4_GRID7
       reversed_peak_causes.py report [--check]

stars   the Gaia stars of G under 10 about a CCD of sector 19, ccd3 or ccd4; reversed-peak-causes/CCD-stars.tsv
gather  the reversed peaks and the search under a null for each distance shell, from the folders that surface_link.py
        passes and grid fill in WORK; V4_GRID7 is the folder of the grid7 pass of V4 on CCD 4 of sector 19, which no
        earlier table holds; reversed-peak-causes/
report  the verdicts, and the 20 highest reversed peaks of each CCD by cause; reversed-peak-causes/reading.txt

The record is PREDICTIONS-reversed-peak-causes.md. No random number is drawn.
"""

from __future__ import annotations

import csv
import gzip
import io
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_search_ccd as ccd  # noqa: E402
import one_sector_set as one  # noqa: E402
import sector_link_control as control  # noqa: E402
import sector_link_lists as lists  # noqa: E402

OUT = HERE / "reversed-peak-causes"
FIELDS = {"45": "sector 45", "ccd4": "sector 19 CCD 4", "ccd3": "sector 19 CCD 3"}
DEPTH = {"45": 1000, "ccd4": 250, "ccd3": 250}
STARRED, HIGHEST, COMMON = (
    250,
    20,
    slice(100, 250),
)  # peaks held against the stars, those named, those they stand beside
FAR_AU, FAR_SHELL, FAR_PEAKS = 70.0, 3, 50
FAINTEST, NEAR, FEWEST, SHARES = 10.0, 5.0, 3, (0.02, 0.8)
MOVE, EDGE, THIN, EXCESS = 40.0, 30.0, 0.5, 2.0
AREA = ((45, 2092), (1, 2048))
KEYS = ("core", "value", "column", "row", "delta_au")
CLASSES = ("far trial", "star on the path", "edge", "thin", "none of these")
Row = dict[str, str]


def read(path: Path) -> list[Row]:
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def keep(path: Path, rows: list[Row]) -> None:
    text = io.StringIO()
    writer = csv.DictWriter(text, KEYS, delimiter="\t", lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    path.write_bytes(gzip.compress(text.getvalue().encode(), mtime=0))


def stars(name: str, binned: Path, stage2: Path) -> None:
    found: dict[str, tuple[float, float, float]] = {}
    for path in sorted((stage2 / "cones").glob("t*-full.csv")):
        with path.open(encoding="utf-8", newline="") as handle:
            for r in csv.DictReader(handle):
                if float(r["phot_g_mean_mag"] or 99) < FAINTEST:
                    found[r["designation"]] = float(r["ra"]), float(r["dec"]), float(r["phot_g_mean_mag"])
    names = sorted(found)
    places = lists.header(binned / "wcs.txt").all_world2pix(np.array([found[n][:2] for n in names]), 1)
    OUT.mkdir(exist_ok=True)
    rows = [
        {"star": n, "column": f"{c:.2f}", "row": f"{r:.2f}", "G": f"{found[n][2]:.3f}"}
        for n, (c, r) in zip(names, places, strict=True)
    ]
    control.write(OUT / f"{name}-stars.tsv", rows)
    print(len(rows), "stars of", name)


def table_of(folder: Path) -> list[Row]:
    rows = [r for i, j in np.ndindex(8, 8) for r in control.table(folder / f"core-{i}-{j}.tsv")]
    return [r for r in rows if r["statistic"] == "snr"]


def gather(work: Path, grid7: Path) -> None:
    OUT.mkdir(exist_ok=True)
    for field, depth in DEPTH.items():
        held: dict[tuple[int, int], tuple[Any, int]] = {}
        ratios = []
        for i, j in np.ndindex(8, 8):
            d = dict(np.load(work / field / f"faces-{field}-reverse-{i}-{j}.npz"))
            held |= {(int(c), int(r)): (d, k) for k, (c, r) in enumerate(d["place"])}
            ratios.append(np.median(d["shell_grid"] / d["pooled_grid"], axis=(1, 2)))
        rows = one.peaks(field, "reverse")[:depth]
        found = [held[int(r["column"]), int(r["row"])] for r in rows]
        some = {k: np.array([d[k][at] for d, at in found]) for k in ("shell", "scale", "shell_scale", "typical")}
        paths = {k: np.array([d[k][at] for d, at in found[:STARRED]]) for k in ("bins", "path")}
        out: dict[str, Any] = {"ratio": np.array(ratios), "kappa": found[0][0]["kappa"], **some, **paths}
        np.savez_compressed(OUT / f"{field}-reverse.npz", **out)
        for mode in ("forward", "reverse", "grid7"):
            keep(OUT / f"{field}-shell-{mode}.tsv.gz", table_of(work / field / f"search3-V4-shell-{mode}"))
        print(field, len(rows), "reversed peaks")
    keep(OUT / "ccd4-V4-grid7.tsv.gz", table_of(grid7))


def star_places(field: str) -> np.ndarray:
    path = HERE / "sector-45" / "bright-stars.tsv" if field == "45" else OUT / f"{field}-stars.tsv"
    return np.array([[float(r["column"]), float(r["row"])] for r in control.table(path)])


def excesses(held: Any, places: np.ndarray) -> np.ndarray:
    """What the bins of each peak within NEAR px of a star hold beyond their share by weight, in sd; NaN for a peak that
    does not count. Only the stars in the box of a path are measured, so the loop
    takes 22 ms at most over the 250 peaks and 2,717 stars of CCD 4 (Ryzen 5 5600X3D, one thread)."""
    out = np.full(len(held["bins"]), np.nan)
    low, high = held["path"].min(2) - NEAR, held["path"].max(2) + NEAR
    for k, ((u, w), (column, row)) in enumerate(zip(held["bins"], held["path"], strict=True)):
        some = places[((places >= low[k]) & (places <= high[k])).all(1)]
        if not len(some):
            continue
        gap = np.hypot(column[:, None] - some[:, 0], row[:, None] - some[:, 1]).min(1)
        near = (gap <= NEAR) & (w > 0)
        share = float(w[near].sum() / w.sum())
        if near.sum() >= FEWEST and SHARES[0] <= share <= SHARES[1]:
            left = float(held["kappa"]) * w.sum() * share * (1 - share)
            out[k] = (u[near].sum() - share * u.sum()) / np.sqrt(left)
    return out


def star_gap(held: Any, places: np.ndarray) -> tuple[float, float]:
    """The mean excess over that with moved stars, and its error with each peak left out of both in turn: the moved
    stars meet the same peaks eight times."""
    own, turned = excesses(held, places), np.stack([excesses(held, places + m) for m in moved()])
    whole = float(np.nanmean(own) - np.nanmean(turned))
    left = [np.nanmean(np.delete(own, k)) - np.nanmean(np.delete(turned, k, 1)) for k in range(len(own))]
    return whole, float(np.sqrt((len(own) - 1) * np.var(left)))


def rescaled(held: Any, rows: list[Row]) -> list[Row]:
    """The listed peaks with the null scale of their own shell and nothing else of a search by shell."""
    own = held["shell_scale"][np.arange(len(rows)), held["shell"]]
    return [r | {"value": str(float(r["value"]) * a / b)} for r, a, b in zip(rows, held["scale"], own, strict=True)]


def against_search(alone: list[Row], shell: list[Row]) -> np.ndarray:
    """The rescaled score over that of the search by shell, for each listed peak that both hold at one distance."""
    found = {(r["column"], r["row"], r["delta_au"]): float(r["value"]) for r in shell}
    keys = [(r["column"], r["row"], r["delta_au"]) for r in alone]
    return np.array([float(r["value"]) / found[k] for r, k in zip(alone, keys, strict=True) if k in found])


def starts_near(rows: list[Row], places: np.ndarray) -> float:
    """The share of the peaks whose own place lies within NEAR px of a star."""
    at = np.array([[float(r["column"]), float(r["row"])] for r in rows])
    return float((np.hypot(at[:, None, 0] - places[:, 0], at[:, None, 1] - places[:, 1]).min(1) <= NEAR).mean())


def moved() -> list[np.ndarray]:
    return [MOVE * np.array([a, b]) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]


def at_edge(places: np.ndarray) -> np.ndarray:
    return np.asarray(
        np.any([(places[:, k] < low + EDGE) | (places[:, k] > high - EDGE) for k, (low, high) in enumerate(AREA)], 0)
    )


def core_maxima(rows: list[Row], count: int = 1) -> list[Row]:
    """The `count` highest peaks of each core."""
    out = []
    for core in dict.fromkeys(r["core"] for r in rows):
        out += sorted((r for r in rows if r["core"] == core), key=lambda r: -float(r["value"]))[:count]
    return out


def beyond(rows: list[Row], count: int) -> int:
    return sum(float(r["delta_au"]) > FAR_AU for r in core_maxima(rows, count))


def found_bodies(rows: list[Row], bar: float) -> list[bool]:
    """Which bodies of the grid7 pass have a peak over the bar within 2 px, as admit_cmd of the search asks."""
    at = np.array([[float(r["column"]), float(r["row"])] for r in rows if float(r["value"]) > bar]).reshape(-1, 2)
    return [
        bool((np.hypot(*(at - [c, r]).T) <= 2.0).any()) for c, r, *_ in ccd.grid7_injections(AREA[0][0], AREA[1][0])
    ]


def highest(rows: list[Row]) -> float:
    return max(float(r["value"]) for r in rows)


def causes(field: str, held: Any, rows: list[Row], bar: float) -> list[str]:
    """The first class of the record that holds for each of the STARRED highest reversed peaks."""
    value = np.array([float(r["value"]) for r in rows])[:STARRED]
    own = held["shell_scale"][np.arange(len(held["shell"])), held["shell"]][:STARRED]
    places = np.array([[float(r["column"]), float(r["row"])] for r in rows])[:STARRED]
    weight = held["bins"][:, 1].sum(1)
    tests = np.stack(
        [
            (held["shell"][:STARRED] == FAR_SHELL) & (value * held["scale"][:STARRED] / own < bar),
            np.nan_to_num(excesses(held, star_places(field)), nan=-np.inf) >= EXCESS,
            at_edge(places),
            weight < THIN * held["typical"][:STARRED],
            np.ones(len(value), bool),
        ]
    )
    return [CLASSES[k] for k in tests.argmax(0)]


def report_text() -> str:
    text: list[str] = []
    facts: dict[str, dict[str, Any]] = {}
    for field, name in FIELDS.items():
        held = dict(np.load(OUT / f"{field}-reverse.npz"))
        rows = one.peaks(field, "reverse")
        listed = rows[: DEPTH[field]]
        shell = {m: read(OUT / f"{field}-shell-{m}.tsv.gz") for m in ("forward", "reverse", "grid7")}
        far = np.flatnonzero(held["shell"] == FAR_SHELL)[:FAR_PEAKS]
        ratio = held["shell_scale"][far, FAR_SHELL] / held["scale"][far]
        bars = highest(rows), highest(shell["reverse"])
        counts = beyond(rows, 3), beyond(shell["reverse"], 3)
        text.append(f"{name}: null scale of each shell over the pooled one, median of the cores")
        text.append("  " + " ".join(f"{v:.3f}" for v in np.median(held["ratio"], 0)))
        text.append(
            f"  far shell at its {len(far)} highest reversed peaks: median {np.median(ratio):.3f}, quartiles "
            f"{np.quantile(ratio, 0.25):.3f} and {np.quantile(ratio, 0.75):.3f}"
        )
        text.append(
            f"  of the three highest reversed peaks of each core beyond {FAR_AU:g} au: {counts[0]} under one null, "
            f"{counts[1]} under a null by shell"
        )
        text.append(f"  R {bars[0]:.3f} and {bars[1]:.3f}")
        alone = rescaled(held, listed)
        text.append(
            f"  the scale alone, on the {len(listed)} listed peaks: {beyond(listed, 3)} far ones before and "
            f"{beyond(alone, 3)} after, R {highest(alone):.3f}"
        )
        both_ways = against_search(alone, shell["reverse"])
        text.append(
            f"  rescaled over searched score of the {len(both_ways)} that keep their distance: median "
            f"{np.median(both_ways):.4f}, 0.05 and 0.95 quantiles {np.quantile(both_ways, 0.05):.4f} and "
            f"{np.quantile(both_ways, 0.95):.4f}"
        )
        plain = read(OUT / "ccd4-V4-grid7.tsv.gz") if field == "ccd4" else one_pass(field)
        before, after = found_bodies(plain, bars[0]), found_bodies(shell["grid7"], bars[1])
        gained, lost = (
            sum(a and not b for a, b in zip(*pair, strict=True)) for pair in ((after, before), (before, after))
        )
        text.append(
            f"  planted bodies over R: {sum(before)} and {sum(after)} of {len(before)}, {gained} gained, {lost} lost"
        )
        bodies = [known(field, one.peaks(field, "forward"), bars[0]), known(field, shell["forward"], bars[1])]
        text.append(f"  catalogued bodies over R: {', '.join(bodies[0]) or 'none'}; {', '.join(bodies[1]) or 'none'}")
        places = star_places(field)
        real, turned = excesses(held, places), np.concatenate([excesses(held, places + m) for m in moved()])
        real, turned = real[np.isfinite(real)], turned[np.isfinite(turned)]
        gap, error = star_gap(held, places)
        text.append(
            f"  star excess of {len(real)} of {STARRED} reversed peaks {real.mean():+.3f}, "
            f"{(real >= EXCESS).mean():.3f} at {EXCESS:g} or more; {len(turned)} with moved stars "
            f"{turned.mean():+.3f}, {(turned >= EXCESS).mean():.3f}; difference {gap:+.3f}, error {error:.3f}"
        )
        bar = float(np.quantile([float(r["value"]) for r in core_maxima(shell["reverse"])], 0.95))
        named = causes(field, held, listed, bar)
        top, rest = Counter(named[:HIGHEST]), Counter(named[COMMON])
        grid = np.stack(np.meshgrid(*(np.arange(a, b + 1, 8.0) for a, b in AREA)), -1).reshape(-1, 2)
        text.append(f"  the {HIGHEST} highest, and the share of ranks 101 to 250 (bar of the rescaled score {bar:.3f})")
        for c in CLASSES:
            line = f"    {c}: {top[c]}, {rest[c] / sum(rest.values()):.3f}"
            text.append(line + (f"; {at_edge(grid).mean():.3f} of all places" if c == "edge" else ""))
        shells = np.bincount(held["shell"][:HIGHEST], minlength=FAR_SHELL + 1)
        starred = excesses(held, places)[:HIGHEST] >= EXCESS
        by_chance = np.mean([(excesses(held, places + m)[:HIGHEST] >= EXCESS).sum() for m in moved()])
        own, both = int(starred.sum()), int((starred & (held["shell"][:HIGHEST] == FAR_SHELL)).sum())
        text.append(
            f"    by shell of distance, near to far: {' '.join(map(str, shells))}; star excess of {EXCESS:g} or more: "
            f"{own}, {both} of them in the far shell, and {by_chance:.3f} with moved stars"
        )
        under_both = [rows[:STARRED], sorted(shell["reverse"], key=lambda r: -float(r["value"]))[:STARRED]]
        shares = [
            (starts_near(some, places), float(np.mean([starts_near(some, places + m) for m in moved()])))
            for some in under_both
        ]
        text.append(
            f"    of the {STARRED} highest within {NEAR:g} px of a star: {shares[0][0]:.3f} and {shares[0][1]:.3f} "
            f"with moved stars; under a null by shell {shares[1][0]:.3f} and {shares[1][1]:.3f}"
        )
        facts[field] = {"ratio": float(np.median(ratio)), "counts": counts, "bars": bars, "gap": gap, "error": error}
        facts[field]["bodies"] = sum(before), sum(after)
    test, other = facts["45"], facts["ccd3"]
    fall = {f: v["bars"][0] - v["bars"][1] for f, v in facts.items()}
    verdicts = (
        ("RC-1", test["ratio"] >= 1.05, f"median scale of the far shell {test['ratio']:.3f} of the one used"),
        ("RC-2", test["counts"][1] <= test["counts"][0] / 2, f"{test['counts'][1]} of 192, {test['counts'][0]} before"),
        (
            "RC-3",
            fall["45"] <= 0.15 and fall["ccd3"] >= 0.15,
            f"R falls by {fall['45']:.3f} on sector 45 and {fall['ccd3']:.3f} on CCD 3",
        ),
        (
            "RC-4",
            all(abs(v["bodies"][0] - v["bodies"][1]) <= 10 for v in facts.values()),
            "planted bodies found " + ", ".join(f"{v['bodies'][0]} and {v['bodies'][1]}" for v in facts.values()),
        ),
        (
            "RC-5",
            test["gap"] >= 0.3 and test["gap"] > 2 * test["error"],
            f"{test['gap']:+.3f}, error {test['error']:.3f}; CCD 3 {other['gap']:+.3f}, error {other['error']:.3f}",
        ),
    )
    text += [f"{n} {'holds' if good else 'fails'}: {what}" for n, good, what in verdicts]
    return "\n".join(text) + "\n"


def one_pass(field: str) -> list[Row]:
    rows = control.table(HERE / one.TABLES[field] / "V4" / "peaks-grid7.tsv.gz")
    return [r for r in rows if r["statistic"] == "snr"]


def known(field: str, rows: list[Row], bar: float) -> list[str]:
    at = np.array([[float(r["column"]), float(r["row"])] for r in rows if float(r["value"]) > bar]).reshape(-1, 2)
    out = []
    for r in control.table(HERE / one.KNOWN[field] / "known-bodies.tsv"):
        gap = np.hypot(*(at - [float(r["column"]), float(r["row"])]).T)
        if r["on_science_pixels"] == "true" and (gap <= 2.0).any():
            out.append(r["name"])
    return out


def main(argv: list[str]) -> int:
    if len(argv) == 4 and argv[0] == "stars":
        stars(argv[1], Path(argv[2]), Path(argv[3]))
    elif len(argv) == 3 and argv[0] == "gather":
        gather(Path(argv[1]), Path(argv[2]))
    elif argv == ["report"]:
        (OUT / "reading.txt").write_text(report_text())
        print((OUT / "reading.txt").read_text(), end="")
    elif argv == ["report", "--check"]:
        same = (OUT / "reading.txt").read_text() == report_text()
        print("the retained text" if same else "NOT the retained text")
        return int(not same)
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
