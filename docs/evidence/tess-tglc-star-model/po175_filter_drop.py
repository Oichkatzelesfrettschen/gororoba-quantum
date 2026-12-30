"""Whether the sector 59 peak falls between two filters as a source or as a noise maximum falls.

The rule and its prediction are the last section of PREDICTIONS-po175-map-null.md.  A map is read with the registered
crop filter of its center.  Its largest value is then read again at the same point with the filter of the whole strip.
The drop is the first z less the second, each against the 64 control tracks of its own filter.

    noise --calib DIR --wide DIR --work DIR --out OUT            source-free maps with a maximum of MIN_Z or more
    plant --calib DIR --wide DIR --out OUT --offset 0|1          the same maps with one planted source each
    judge --out OUT                                              filter-drop.json

--work holds the filtered strip of po175_map_null.py filter; the other directories are those of that script.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import po175_map_null as null  # noqa: E402

STRIP = "59-1-4"
MIN_Z = 3.5
FLUX = null.ps.FLUXES[0]  # e/s; reads near the published z in sector 59
OFFSETS = ((1.0, 3.0), (-1.0, -2.0))  # px from the center, inside the edge limit
SPACING = (8 * null.PITCH, 4 * null.PITCH)  # centers this far apart share no control map
TAIL = 97.5
MIN_ROWS = 20


def controls(images: null.Images, track: np.ndarray, center: np.ndarray, scale: float) -> tuple[float, float]:
    """Mean and standard deviation of the 64 control scores, as po175_map_null.rule forms them."""
    every = np.arange(len(track))
    found = []
    for offset in null.ps.OFFSETS:
        xs, ys = null.coordinates(track, every, center + offset, np.zeros(1))
        values = null.gather(images, every, xs, ys)
        found.append(float(null.ps.scores(np.ascontiguousarray(values, dtype=np.float64), scale)[0]))
    return float(np.mean(found)), float(np.std(found, ddof=1))


def z_at(images: null.Images, track: np.ndarray, center: np.ndarray, peak: np.ndarray, scale: float) -> float:
    """z of the point center + peak on the bins of the map around center."""
    _, bins = null.map_values(images, track, np.arange(len(track)), center, scale)
    xs, ys = null.coordinates(track, bins, center + peak, np.zeros(1))
    values = np.ascontiguousarray(null.gather(images, bins, xs, ys), dtype=np.float64)
    mean, sd = controls(images, track, center, scale)
    return float((null.ps.scores(values, scale)[0] - mean) / sd)


@dataclass
class PlantedCrop:
    """The crop reading of one center with a source at offset; a module-level callable for parallel.py."""

    strip: null.Strip
    offset: tuple[float, float]
    scale: float

    def __call__(self, center: tuple[int, int]) -> dict[str, Any]:
        box = null.CropCenter(self.strip, np.zeros(1), self.scale).box(center)
        track = self.strip.track - self.strip.crop[:2]
        flux = np.full(len(track), FLUX)
        cube = null.plant(self.strip.cube(box), track + np.asarray(self.offset), flux)
        images = null.as_images(np.ascontiguousarray(null.ps.fields(cube, self.strip.times), dtype=np.float32))
        own = null.position(images, track, np.zeros(2), self.scale)
        mean, sd = controls(images, track, np.zeros(2), self.scale)
        return {
            "cx": center[0],
            "cy": center[1],
            "gx": own["gx"],
            "gy": own["gy"],
            "edge": int(own["edge"]),
            "crop_z": (own["top"] - mean) / sd,
        }


def with_strip(
    rows: list[dict[str, Any]], images: null.Images, track: np.ndarray, scale: float
) -> list[dict[str, Any]]:
    out = []
    for r in rows:
        center, peak = np.array([r["cx"], r["cy"]], float), np.array([r["gx"], r["gy"]], float)
        strip_z = z_at(images, track, center, peak, scale)
        out.append({**r, "strip_z": strip_z, "drop": r["crop_z"] - strip_z})
    return out


def noise_cmd(calib: Path, wide: Path, work: Path, out: Path) -> None:
    strip = null.load(calib, wide, STRIP)
    images, _ = null.stored(str(work), STRIP)
    known = json.loads((out / "peak.json").read_text())["readings"]["strip"]
    again = z_at(images, strip.track, np.zeros(2), np.array([known["gx"], known["gy"]]), null.ps.kappa())
    if abs(again - known["z"]) > 1e-6:
        raise ValueError(f"the strip filter reads {again} at the peak, the record {known['z']}")
    rows = [
        {"cx": int(r["cx"]), "cy": int(r["cy"]), "gx": r["gx"], "gy": r["gy"], "edge": 0, "crop_z": r["zmax"]}
        for r in null.tables(out, "crop")[STRIP]
        if not r["edge"] and r["zmax"] >= MIN_Z
    ]
    null.write_rows(out / "drop-noise.tsv.gz", with_strip(rows, images, strip.track, null.ps.kappa()))


def plant_cmd(calib: Path, wide: Path, out: Path, which: int) -> None:
    import parallel

    strip, scale, offset = null.load(calib, wide, STRIP), null.ps.kappa(), OFFSETS[which]
    held = [(int(r["cx"]), int(r["cy"])) for r in null.tables(out, "crop")[STRIP]]
    centers = sorted(c for c in held if c[0] % SPACING[0] == 0 and c[1] % SPACING[1] == 0)
    rows = parallel.ordered_map(PlantedCrop(strip, offset, scale), centers, min_items=2)
    cube, flux = strip.cube(), np.full(len(strip.track), FLUX)
    for center in centers:
        cube = null.plant(cube, strip.track + np.asarray(center) + np.asarray(offset), flux)
    images = null.as_images(np.ascontiguousarray(null.ps.fields(cube, strip.times), dtype=np.float32))
    null.write_rows(out / f"drop-plant-{which}.tsv.gz", with_strip(rows, images, strip.track, scale))


def verdict(peak: float, planted: np.ndarray, noise: np.ndarray) -> str:
    """The rule: a drop past the tail of one arm and inside that of the other assigns the other."""
    if min(len(planted), len(noise)) < MIN_ROWS:
        return "undecided: too few maps"
    as_source, as_noise = (bool(peak <= np.percentile(arm, TAIL)) for arm in (planted, noise))
    if as_source == as_noise:
        return "undecided"
    return "source-like" if as_source else "noise-like"


def arm(rows: list[dict[str, Any]]) -> dict[str, float | int]:
    drops = np.array([r["drop"] for r in rows])
    return {
        "maps": len(rows),
        "median_crop_z": float(np.median([r["crop_z"] for r in rows])),
        "median_drop": float(np.median(drops)),
        "limit_drop": float(np.percentile(drops, TAIL)),
        "largest_drop": float(drops.max()),
    }


def judge(out: Path) -> dict[str, Any]:
    peak = json.loads((out / "peak.json").read_text())["readings"]
    drop = peak["crop"]["z"] - peak["strip"]["z"]
    planted = [r for k in range(len(OFFSETS)) for r in null.read_table(out / f"drop-plant-{k}.tsv.gz")]
    kept = [r for r in planted if not r["edge"] and r["crop_z"] >= MIN_Z]
    noise = null.read_table(out / "drop-noise.tsv.gz")
    high = [r for r in noise if r["crop_z"] >= 3.75]
    drops = [np.array([r["drop"] for r in rows]) for rows in (kept, noise)]
    return {
        "peak_drop": drop,
        "planted": {"placed": len(planted), **arm(kept)},
        "noise": arm(noise),
        "noise_from_z_3.75": arm(high),
        "noise_at_or_past_the_peak": int((drops[1] >= drop).sum()),
        "planted_at_or_past_the_peak": int((drops[0] >= drop).sum()),
        "verdict": verdict(drop, *drops),
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for command, names in (
        ("noise", ("calib", "wide", "work", "out")),
        ("plant", ("calib", "wide", "out")),
        ("judge", ("out",)),
    ):
        one = commands.add_parser(command)
        for name in names:
            one.add_argument(f"--{name}", type=Path, required=True)
        if command == "plant":
            one.add_argument("--offset", type=int, choices=range(len(OFFSETS)), required=True)
    args = parser.parse_args(argv)
    if args.command == "noise":
        noise_cmd(args.calib, args.wide, args.work, args.out)
    elif args.command == "plant":
        plant_cmd(args.calib, args.wide, args.out, args.offset)
    else:
        null.ps.write_json(args.out / "filter-drop.json", judge(args.out))


if __name__ == "__main__":
    main()
