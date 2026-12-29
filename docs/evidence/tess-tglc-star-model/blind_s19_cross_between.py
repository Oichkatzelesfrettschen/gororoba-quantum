"""What the forced cross-sector read loses between its members, and whether its midpoint rank is fair.

  blind_s19_cross_between.py between DIR OUT FLUX --seed qrng:<draw>#<index>
  blind_s19_cross_between.py midpoint DIR OUT
  blind_s19_cross_between.py report OUT [--check]

DIR is a stand-in of blind_s19_cross_standin.py. Its members stand on a regular grid of four orbit terms. `between`
draws 16 points inside that grid, lays each body on the track interpolated between the 16 corners of its cell, and
injects it at one of the places of blind_s19_cross_search.py; a second copy of the cube takes the same flux at the
same place on the member nearest to that track. Both are read as the forced read does. `midpoint` ranks the midpoint
score of 16 members, without flux, among the same track's far places, forward and time reversed: at the family's own
place and, for member k, at place k. `report` sums the retained tables of OUT into summary.txt, or compares them with
it. The record is PREDICTIONS-blind-s19-cross-between.md.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_s19_cross_search as cross  # noqa: E402
import blind_s19_cross_standin as standin  # noqa: E402

import qrng_seeds  # noqa: E402

PEAK_ROWS = "anchor-row135"
STANDINS = ("anchor-row5", "anchor-row85", PEAK_ROWS, "sector20-row5", "sector20-row85", "sector20-dense-row85")
FLUXES = (0.26, 0.4, 0.5)


def grid_of(directory: Path) -> tuple[int, ...]:
    held = json.loads((directory / "standin.json").read_text())
    counts = held.get("grid") or (standin.ANCHOR_GRID if held["mode"] == "anchor" else standin.SECTOR_GRID)
    if int(np.prod(counts)) != held["members"]:
        raise ValueError(f"{directory}: {held['members']} members are not a grid of {counts}")
    return tuple(int(c) for c in counts)


def between_track(pixels: np.ndarray, counts: tuple[int, ...], point: np.ndarray) -> np.ndarray:
    """The track at a point of the unit cube [0, 1]^4, linear in each term between the members of its cell."""
    at = point * (np.array(counts) - 1)
    low = np.minimum(at.astype(int), np.array(counts) - 2)
    part = at - low
    track = np.zeros(pixels.shape[1:])
    for corner in itertools.product((0, 1), repeat=len(counts)):
        weight = float(np.prod(np.where(corner, part, 1.0 - part)))
        track += weight * pixels[np.ravel_multi_index(tuple(low + corner), counts)].astype(np.float64)
    return track


def nearest(pixels: np.ndarray, track: np.ndarray) -> tuple[int, float, float]:
    """The member of least root mean square distance from a track, that distance and the largest in one bin, in px."""
    gap = np.linalg.norm(pixels - track, axis=2)
    size = np.sqrt((gap * gap).mean(axis=1))
    size[~np.isfinite(size)] = np.inf
    best = int(size.argmin())
    return best, float(size[best]), float(gap[best].max())


def between_cmd(directory: Path, out: Path, flux: float, seed: int, source: str) -> None:
    data = cross.load_dir(directory)
    points = np.random.default_rng(seed).uniform(size=(len(cross.INJECT_PLACES), 4))
    counts = grid_of(directory)
    lines = ["dx\tdy\tmember\tgap_px\tlargest_gap_px\tscore_between\tp_between\tscore_member\tp_member\n"]
    for place, point in zip(cross.INJECT_PLACES, points, strict=True):
        track = between_track(data["pixels"], counts, point)
        member, gap, widest = nearest(data["pixels"], track)
        cells = []
        for body in (track, data["pixels"][member].astype(np.float64)):
            cube = cross.gaussian_inject(data["cube"], (body + np.array(place))[None], flux)
            best, exclude, _ = cross.bundle_places(data, cube)
            score, p, _ = cross.place_p_value(best, place, exclude)
            cells.append(f"{score:.4f}\t{p:.6f}")
        lines.append(f"{place[0]}\t{place[1]}\t{member}\t{gap:.3f}\t{widest:.3f}\t" + "\t".join(cells) + "\n")
    (out / f"{directory.name}-between-{flux:g}.tsv").write_text("".join(lines))
    print(f"{directory.name} {flux:g} e/s, seed {source}: written")


def midpoint_cmd(directory: Path, out: Path) -> None:
    data = cross.load_dir(directory)
    picks = [int(m) for m in cross.spaced_members(data, len(cross.INJECT_PLACES))]
    lines = ["direction\tmember\tdx\tdy\tscore\tp_low\tplaces\n"]
    for name, reverse in (("forward", False), ("reverse", True)):
        maps, shifts, members_of, centers, _ = cross.trial_scores(data, data["cube"], reverse)
        exclude, held = cross.bundle_exclusion(shifts, members_of, centers), {}
        for z, members in maps:
            for m in set(picks) & {int(v) for v in members}:
                held[m] = cross.interior(z)
        for m, place in zip(picks, cross.INJECT_PLACES, strict=True):
            for at in ((0, 0), place):
                score, p, places = cross.low_rank(cross.member_places(held[m], centers[m] + np.array(at)), exclude)
                lines.append(f"{name}\t{m}\t{at[0]}\t{at[1]}\t{score:.4f}\t{p:.6f}\t{places}\n")
    (out / f"{directory.name}-midpoint.tsv").write_text("".join(lines))
    print(f"{directory.name}: written")


def report(out: Path) -> str:
    def rows(path: Path) -> list[dict[str, str]]:
        with path.open() as handle:
            held = list(csv.DictReader(handle, delimiter="\t"))
        # a place without coverage or without a null has no rank, and would count as one that is not low
        if not held or not all(np.isfinite(float(v)) for r in held for k, v in r.items() if k != "direction"):
            raise ValueError(f"{path.name} holds a read without a value")
        return held

    lines, pairs, inside = [], [0, 0], 0
    for name in STANDINS:
        if name == PEAK_ROWS:
            continue
        ratios, gaps, counts = [], [], []
        for flux in FLUXES:
            held = rows(out / f"{name}-between-{flux:g}.tsv")
            ratios += [float(r["score_between"]) / float(r["score_member"]) for r in held]
            gaps += [float(r["gap_px"]) for r in held]
            found = [sum(float(r[k]) <= cross.ALPHA for r in held) for k in ("p_between", "p_member")]
            pairs = [a + b for a, b in zip(pairs, found, strict=True)]
            counts.append(f"{flux:.2f} e/s {found[0]} and {found[1]}")
        lines.append(
            f"{name}: score ratio {np.median(ratios):.4f} ({min(ratios):.3f} to {max(ratios):.3f}), "
            f"gap {np.median(gaps):.3f} px (largest {max(gaps):.3f}); of 16 between and on members: {', '.join(counts)}"
        )
    lines.append(f"all pairs: {pairs[0]} and {pairs[1]} at p at or below {cross.ALPHA}")
    for way in ("forward", "reverse"):
        low = total = 0
        for name in STANDINS:
            held = [r for r in rows(out / f"{name}-midpoint.tsv") if r["direction"] == way]
            own = [float(r["p_low"]) for r in held if r["dx"] == r["dy"] == "0"]
            moved = [float(r["p_low"]) for r in held if (r["dx"], r["dy"]) != ("0", "0")]
            middle = float(np.median(own))
            inside += 0.05 <= middle <= 0.95
            low, total = low + sum(p <= 0.05 for p in moved), total + len(moved)
            lines.append(f"{way} {name}: own place, median rank {middle:.3f} ({min(own):.3f} to {max(own):.3f})")
        lines.append(f"{way}: {low} of {total} displaced ranks at or below 0.05")
    lines.append(f"own-place medians between 0.05 and 0.95: {inside} of {2 * len(STANDINS)}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("between", "midpoint"):
        s = sub.add_parser(name)
        s.add_argument("dir", type=Path)
        s.add_argument("out", type=Path)
        if name == "between":
            s.add_argument("flux", type=float)
            qrng_seeds.add_seed_argument(s, "--seed", required=True, help="qrng:<draw>#<index> of the 16 points")
    r = sub.add_parser("report")
    r.add_argument("out", type=Path)
    r.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.cmd == "report":
        text = report(args.out)
        if not args.check:
            (args.out / "summary.txt").write_text(text)
        elif (args.out / "summary.txt").read_text() != text:
            raise SystemExit("summary.txt differs from its recomputation")
        print(text, end="")
        return
    if args.cmd == "midpoint":
        midpoint_cmd(args.dir, args.out)
        return
    if args.flux <= 0:
        raise SystemExit("between takes a flux above 0")
    between_cmd(args.dir, args.out, args.flux, args.seed, args.seed_source)


if __name__ == "__main__":
    main()
