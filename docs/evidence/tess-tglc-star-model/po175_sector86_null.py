"""How often the PO175 map rule passes a source-free map of TESS sector 86.

The record is PREDICTIONS-po175-sector86-null.md beside this file.  Sector 86 has its own registered rule: a box of
64 x 128 px, 64 control offsets of 2 to 8 px in x and 8 to 20 px in y, and the bins that all 65 footprints share.
This script replays that rule at other places of a row strip of the same CCD (tess_ffi_strips.py).

    geometry                                              print the pass rates that the control layouts alone give
    synthetic --calib DIR --out OUT --maps N --seed REF   the rule on white noise with the sector 86 times and track
    gate --calib DIR --strip DIR --out OUT                the target box cut from the strip against the retained box
    null --calib DIR --strip DIR --out OUT                the rule at every source-free center of the strip
    rate --out OUT --seed REF                             rate86.json from the retained tables
    check --out OUT                                       recompute rate86.json from the retained tables

--calib holds wider86-bins.npz.  Work runs through parallel.py.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass
from itertools import product
from math import factorial
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_map_null as mn  # noqa: E402
import po175_sector as ps  # noqa: E402

# One-based detector column and row of the first pixel of wider86-bins.npz (the corner its second tile records,
# with the two rows the first tile starts later).
BOX_CORNER = (1424, 1563)
SECTOR = 86
# The offsets of the registered controls, in the order of the retained grid.
OFFSETS_86 = np.asarray(list(product((-8, -6, -4, -2, 2, 4, 6, 8), (-20, -16, -12, -8, 8, 12, 16, 20))), float)
# The gate of the strip against the retained box: largest change of the target's z, of its peak position in px and of
# the count of controls that reach it.
GATE_Z = 0.15
GATE_PX = 0.5
GATE_REACHED = 1


def pass_shares(offsets: np.ndarray, rim: float = 0.0, step: float = 0.25) -> np.ndarray:
    """The chance that a source-free map passes with 0, 1, 2 and 3 controls above it, from the layout alone.

    Local maxima are a Poisson process in the plane with independent heights.  A higher maximum counts once for each
    control map that holds it, and none may lie inside the center map.  A maximum of rank density l (higher maxima per
    px^2) passes when the multiplicities of the higher ones add up to at most 3; integrating over l and over the
    places the edge limit allows leaves no free parameter.  rim widens every map by the distance over which a maximum
    outside still raises the border value.

    Two higher maxima in one control map count twice here and once in the rule, so each share is a lower bound of the
    Poisson model.  For 64 controls without overlap the exact share is the core's part of the map over 65 at every
    count; the sum falls short of it by 2.3 percent.
    """
    half = ps.MAP_HALF + rim
    reach = float(np.abs(offsets).max()) + half
    axis = np.arange(-reach + step / 2, reach, step)
    x, y = np.meshgrid(axis, axis)
    cover = np.zeros(x.shape, int)
    for a, b in offsets:
        cover += (np.abs(x - a) <= half) & (np.abs(y - b) <= half)
    own = (np.abs(x) <= half) & (np.abs(y) <= half)
    core = (np.abs(x) <= ps.EDGE_LIMIT) & (np.abs(y) <= ps.EDGE_LIMIT)
    limit = ps.MAX_REACHED
    pixel = step * step
    areas = [float(((cover == m) & ~own).sum()) * pixel for m in range(limit + 1)]
    closed = float(((cover > limit) | own).sum()) * pixel
    # Past 40 mean counts in the closed area the integrand is below 1e-17.
    density = np.linspace(0.0, 40.0 / closed, 40001)
    empty = np.exp(-density * (closed + sum(areas[1:])))
    exact = np.zeros((limit + 1, len(density)))
    for counts in product(*(range(limit // m + 1) for m in range(1, limit + 1))):
        total = sum(m * n for m, n in enumerate(counts, start=1))
        if total <= limit:
            term = empty.copy()
            for m, n in enumerate(counts, start=1):
                term *= (density * areas[m]) ** n / factorial(n)
            exact[total] += term
    shares = np.zeros(limit + 1)
    for own_cover in range(limit + 1):
        area = float((core & (cover == own_cover)).sum()) * pixel
        for others in range(limit + 1 - own_cover):
            shares[own_cover + others] += area * float(np.trapezoid(exact[others], density))
    return shares


def geometry() -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for name, offsets in (("sectors 59 and 73", ps.OFFSETS), ("sector 86", OFFSETS_86)):
        for rim in (0.0, 0.5, 1.0):
            shares = pass_shares(offsets, rim)
            found[f"{name}, rim {rim}"] = {
                "pass_rate": float(shares.sum()),
                "share_of_passes_with_no_control_above": float(shares[0] / shares.sum()),
            }
    return found


@dataclass
class Box:
    """What the registered reading holds beside the pixels: bin times, track in box pixels, and the box size."""

    times: np.ndarray
    track: np.ndarray
    shape: tuple[int, int]


def load_box(calib: Path) -> tuple[Box, np.ndarray, np.ndarray]:
    """The box, its retained cube and the retained registered bins."""
    with np.load(calib / "wider86-bins.npz") as z:
        if not np.array_equal(z["grid"][1:], OFFSETS_86):
            raise ValueError("the retained grid is another one")
        bins = np.flatnonzero(z["geo"])[z["live"]]
        return Box(z["t"], z["track"], z["cube"].shape[1:]), z["cube"], bins


def registered_bins(box: Box, images: np.ndarray) -> np.ndarray:
    """The bins whose 65 rounded footprints keep the edge margin and hold weight, as the registered script took."""
    shifts = np.vstack([[0.0, 0.0], OFFSETS_86])
    xy = np.rint(box.track[None] + shifts[:, None]).astype(int)
    size = np.array(box.shape[::-1])
    bins = np.flatnonzero(((xy >= ps.EDGE_PX) & (xy <= size - 1 - ps.EDGE_PX)).all(axis=(0, 2)))
    weight = images[bins[None], xy[:, bins, 1], xy[:, bins, 0], 1]
    return bins[(weight > 0).all(0)]


def filtered(cube: np.ndarray, times: np.ndarray) -> tuple[np.ndarray, int]:
    """The registered filter, and 1 when its SVD did not converge.  The background modes are then the eigenvectors of
    the bin-by-bin Gram matrix (po175_sector.Filter), which span the same space."""
    try:
        return ps.fields(cube, times), 0
    except np.linalg.LinAlgError:
        return ps.Filter(cube, times)(cube), 1


def replay(box: Box, cube: np.ndarray, scale: float, gram: bool = False) -> dict[str, Any]:
    """The registered rule on one box: the target reading, its controls and its verdict.  gram forces the second route
    of filtered."""
    images, by_gram = (ps.Filter(cube, box.times)(cube), 1) if gram else filtered(cube, box.times)
    sector = ps.Sector(SECTOR, cube, box.times, box.track, registered_bins(box, images), OFFSETS_86, None)
    scored = ps.reproduce(sector, images, scale)
    mean, sd = scored["control_mean"], scored["control_sd"]
    raw, _, bins = ps.map_scores(sector, images, np.zeros(2), scale)
    fit = ps.fit_peak((raw - mean) / sd)
    tops = np.array([ps.map_scores(sector, images, offset, scale)[0].max() for offset in OFFSETS_86])
    count = ps.reached(fit["zmax"], (tops - mean) / sd)
    return {
        "mean": mean,
        "sd": sd,
        "on_track": (scored["score"] - mean) / sd,
        "zmax": fit["zmax"],
        "gx": fit["peak"][0],
        "gy": fit["peak"][1],
        "edge": int(fit["edge"]),
        "reached": count,
        "passes": int(ps.passes(fit["edge"], count)),
        "registered_bins": len(sector.bins),
        "bins": bins,
        "by_gram": by_gram,
    }


@dataclass
class Noise:
    """replay on one box of white noise; a callable for parallel.py."""

    box: Box
    seed: int
    scale: float

    def __call__(self, index: int) -> dict[str, Any]:
        rng = np.random.default_rng([self.seed, index])
        cube = 100.0 + rng.standard_normal((len(self.box.times), *self.box.shape))
        return {"strip": "noise", "cx": index * mn.BLOCK_PX, "cy": 0, **replay(self.box, cube, self.scale)}


def seeded(experiment: str, seed: int, source: str) -> dict[str, Any]:
    import qrng_seeds

    script = "docs/evidence/tess-tglc-star-model/po175_sector86_null.py"
    return {"seed": seed, "seed_source": qrng_seeds.seed_record(script, "--seed", experiment, source)}


def synthetic_cmd(calib: Path, out: Path, maps: int, seed: int, source: str) -> None:
    import parallel

    box, _, _ = load_box(calib)
    rows = parallel.ordered_map(Noise(box, seed, ps.kappa()), range(maps), min_items=2)
    mn.write_rows(out / "synthetic86.tsv.gz", rows)
    ps.write_json(out / "synthetic86.json", {**seeded("po175-sector86-noise", seed, source), **summary(rows)})


def summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Counts of the rule over maps: passes, maxima off the edge, and passes by the number of controls above."""
    passed = [r for r in rows if r["passes"]]
    return {
        "maps": len(rows),
        "passes": len(passed),
        "pass_rate": len(passed) / len(rows),
        "off_edge_share": 1 - float(np.mean([r["edge"] for r in rows])),
        "passes_by_controls_above": [sum(int(r["reached"]) == k for r in passed) for k in range(ps.MAX_REACHED + 1)],
        "median_zmax": float(np.median([r["zmax"] for r in rows])),
        "filtered_by_gram": int(sum(r.get("by_gram", 0) for r in rows)),
    }


@dataclass
class Strip:
    """The live bins of a sector 86 row strip and the place of the retained box in it."""

    directory: Path
    live: np.ndarray
    home: tuple[int, int]
    shape: tuple[int, int]

    def cut(self, box: Box, center: tuple[int, int]) -> np.ndarray:
        x, y = self.home[0] + center[0], self.home[1] + center[1]
        high, wide = box.shape
        if min(x, y) < 0 or x + wide > self.shape[1] or y + high > self.shape[0]:
            raise ValueError("a box leaves the strip")
        data = np.load(self.directory / "cube.npy", mmap_mode="r")
        return np.array(data[:, y : y + high, x : x + wide][self.live], float)


def load_strip(directory: Path, box: Box) -> Strip:
    origin = json.loads((directory / "origin.json").read_text())
    if (origin["sector"], origin["camera"], origin["ccd"]) != (SECTOR, 1, 4):
        raise ValueError("the strip is of another CCD")
    live = np.flatnonzero(mn.live_bins(directory))
    times = np.load(directory / "time.npy")[live]
    if len(live) != len(box.times) or np.abs(times - box.times).max() > 0.125:
        raise ValueError(f"the strip holds {len(live)} live bins that do not pair with the {len(box.times)} retained")
    shape = np.load(directory / "cube.npy", mmap_mode="r").shape[1:]
    home = (BOX_CORNER[0] - origin["column0"], BOX_CORNER[1] - origin["row0"])
    return Strip(directory, live, home, (int(shape[0]), int(shape[1])))


def gate_cmd(calib: Path, directory: Path, out: Path) -> None:
    """The target reading from the retained box and from the strip.  A failed gate is recorded and ends nonzero."""
    box, cube, bins = load_box(calib)
    strip = load_strip(directory, box)
    ours = strip.cut(box, (0, 0))
    scale = ps.kappa()
    retained, cut = replay(box, cube, scale), replay(box, ours, scale)
    published = json.loads((mn.RECORD / "localize.json").read_text())["sectors"][str(SECTOR)]
    if abs(retained["zmax"] - published["zmax"]) > 1e-6 or retained["registered_bins"] != len(bins):
        raise ValueError(f"the replay reads {retained['zmax']}, the published record {published['zmax']}")
    apart = float(np.hypot(cut["gx"] - retained["gx"], cut["gy"] - retained["gy"]))
    change = np.abs(ours - cube)
    record = {
        "published_zmax": published["zmax"],
        "retained_box": retained,
        "strip_box": cut,
        "strip_box_by_gram": replay(box, ours, scale, gram=True),
        "pixel_difference": {"median": float(np.median(change)), "p99": float(np.quantile(change, 0.99))},
        "bin_time_difference_days": float(np.abs(np.load(directory / "time.npy")[strip.live] - box.times).max()),
        "peak_moved_px": apart,
        "passes_gate": bool(
            abs(cut["zmax"] - retained["zmax"]) <= GATE_Z
            and apart <= GATE_PX
            and abs(cut["reached"] - retained["reached"]) <= GATE_REACHED
        ),
    }
    ps.write_json(out / "gate86.json", record)
    print(json.dumps(record, indent=1))
    if not record["passes_gate"]:
        raise SystemExit("the strip does not reproduce the registered reading")


def centers(strip: Strip, box: Box) -> list[tuple[int, int]]:
    """Box moves on the lattice of po175_map_null.PITCH that stay on the strip and whose 65 maps read no raw pixel of
    the target map, over all bins (boxes around the whole track)."""
    rounded = np.rint(box.track).astype(int)
    near = rounded.max(0) - rounded.min(0) + 2 * mn.RAW_HALF
    shifts = np.vstack([[0.0, 0.0], OFFSETS_86])
    high, wide = box.shape
    axes = []
    for home, size, length in ((strip.home[0], strip.shape[1], wide), (strip.home[1], strip.shape[0], high)):
        first, last = -(home // mn.PITCH), (size - length - home) // mn.PITCH
        axes.append([mn.PITCH * k for k in range(first, last + 1)])
    return [(cx, cy) for cy, cx in product(axes[1], axes[0]) if not (np.abs(shifts + [cx, cy]) <= near).all(1).any()]


@dataclass
class NullBox:
    """replay at one center of the strip; a callable for parallel.py."""

    strip: Strip
    box: Box
    scale: float

    def __call__(self, center: tuple[int, int]) -> dict[str, Any]:
        cube = self.strip.cut(self.box, center)
        return {"strip": "86-1-4", "cx": center[0], "cy": center[1], **replay(self.box, cube, self.scale)}


def null_cmd(calib: Path, directory: Path, out: Path) -> None:
    import parallel

    if not json.loads((out / "gate86.json").read_text())["passes_gate"]:
        raise SystemExit("the gate did not pass")
    box, _, _ = load_box(calib)
    strip = load_strip(directory, box)
    places = centers(strip, box)
    start = time.perf_counter()
    rows = parallel.ordered_map(NullBox(strip, box, ps.kappa()), places, min_items=2)
    mn.write_rows(out / "null86.tsv.gz", rows)
    print(f"{len(places)} centers, {time.perf_counter() - start:.0f} s", flush=True)


def rate_record(out: Path, seed: int, source: str) -> dict[str, Any]:
    rows, noise = mn.read_table(out / "null86.tsv.gz"), mn.read_table(out / "synthetic86.tsv.gz")
    passed = [r for r in rows if r["passes"]]
    alone = sum(int(r["reached"]) == 0 for r in passed)
    return {
        **seeded("po175-sector86-null", seed, source),
        "null": {**summary(rows), "interval": mn.interval(rows, "passes", seed)},
        "synthetic": {**summary(noise), "wilson_95": mn.wilson(summary(noise)["pass_rate"], len(noise))},
        "geometry": geometry(),
        "share_of_passes_with_no_control_above": {
            "share": alone / len(passed) if passed else None,
            "wilson_95": mn.wilson(alone / len(passed), len(passed)) if passed else None,
        },
        "target": {k: v for k, v in json.loads((out / "gate86.json").read_text())["retained_box"].items()},
        "null_maps_off_edge_reaching_target_z": sum(
            not r["edge"] and r["zmax"] >= json.loads((out / "gate86.json").read_text())["retained_box"]["zmax"]
            for r in rows
        ),
    }


def main(argv: list[str] | None = None) -> None:
    import qrng_seeds

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for command, names in (
        ("geometry", ()),
        ("synthetic", ("calib", "out")),
        ("gate", ("calib", "strip", "out")),
        ("null", ("calib", "strip", "out")),
        ("rate", ("out",)),
        ("check", ("out",)),
    ):
        one = commands.add_parser(command)
        for name in names:
            one.add_argument(f"--{name}", type=Path, required=True)
        if command == "synthetic":
            one.add_argument("--maps", type=int, required=True)
        if command in ("synthetic", "rate"):
            qrng_seeds.add_seed_argument(one, "--seed", required=True, help="qrng:<draw>#<index>")
    args = parser.parse_args(argv)
    if args.command == "geometry":
        print(json.dumps(geometry(), indent=1))
    elif args.command == "synthetic":
        synthetic_cmd(args.calib, args.out, args.maps, args.seed, args.seed_source)
    elif args.command == "gate":
        gate_cmd(args.calib, args.strip, args.out)
    elif args.command == "null":
        null_cmd(args.calib, args.strip, args.out)
    elif args.command == "rate":
        ps.write_json(args.out / "rate86.json", rate_record(args.out, args.seed, args.seed_source))
    else:
        stored = json.loads((args.out / "rate86.json").read_text())
        again = rate_record(args.out, stored["seed"], stored["seed_source"]["sources"][0])
        ps.compare(again, stored, "rate86", ps.TABLE_TOLERANCE)
        print("check passed")


if __name__ == "__main__":
    main()
