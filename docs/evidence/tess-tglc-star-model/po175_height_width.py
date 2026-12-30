"""One score from the height and the blur width of a map peak, against the PO175 map rule on unread sector 86 maps.

The record is PREDICTIONS-po175-height-width.md beside this file.

    places --calib CALIB --out OUT                          the map places of each band, places.tsv.gz and places.json
    read --calib CALIB --strip DIR --out OUT --band NAME    every place, bare and planted; read-NAME.tsv.gz
    fit --out OUT --seed REF                                the score and its cutoffs from the old band; score.json
    judge --out OUT                                         the verdict on the new bands; verdict.json
    check --out OUT                                         recompute the records from the retained tables

--calib holds wider86-bins.npz, --strip a row strip of tess_ffi_strips.py, OUT the table known-bodies-86.tsv of
known_bodies_ccd.py.  Work runs through parallel.py.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_map_null as mn  # noqa: E402
import po175_peak_shape as shape  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_sector86_null as s86  # noqa: E402

# One-based detector rows of each band.  The old band is read; the two others are not.
BANDS = {"old": (1470, 1717), "low": (1, 1469), "high": (1718, 2048)}
NEW = ("low", "high")
COLUMNS = (45, 2092)
# Accepted frames, all frames and live bins of sector 86 camera 1 CCD 4, known from the old strip.
FRAMES = {
    "frames": 11207,
    "accepted": 7378,
    "bins_with_data": 152,
    "frame_list_sha256": "8ee2ffb8093b742ec5016221e7c6b35f8781461742d9c24948270d133b3202b4",
}
SHIFTS = np.vstack([[0.0, 0.0], s86.OFFSETS_86])
# Distance of 2018 PO175 from TESS at mid-sector, au: a nearer body covers a longer path.
TRACK_AU = 38.9
FLUX = 0.7
BLURS = shape.BLURS
FOUND_PX = 2.0
RULES = ("map_rule", "height", "joint")


def known_bodies(out: Path) -> list[dict[str, str]]:
    with (out / "known-bodies-86.tsv").open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def body_near(center: tuple[int, int], box: s86.Box, body: dict[str, str]) -> bool:
    """Whether one of the 65 maps at this center could read a pixel the body crosses.  The reach holds half the track,
    half the path of the body (longer the nearer it is), the raw reach of two maps and 10 px of slack, with room in y
    for a path that is tilted against the track."""
    span = box.track.max(0) - box.track.min(0)
    middle = (box.track.max(0) + box.track.min(0)) / 2
    nearer = TRACK_AU / float(body["delta_au"])
    slack = np.array([10.0, 10.0 + 0.35 * span[0] * max(0.0, nearer - 1.0)])
    reach = (span + span * max(1.0, nearer)) / 2 + 2 * mn.RAW_HALF + slack
    at = np.asarray(s86.BOX_CORNER) + middle + np.asarray(center) + SHIFTS
    away = np.abs(at - np.array([float(body["column"]), float(body["row"])]))
    return bool((away <= reach).all(1).any())


def band_places(box: s86.Box, bodies: list[dict[str, str]], band: str) -> tuple[list[tuple[int, int]], int]:
    """The centers of a band that no known body comes near, and how many centers the band holds in all."""
    first, last = BANDS[band]
    home = (s86.BOX_CORNER[0] - COLUMNS[0], s86.BOX_CORNER[1] - first)
    strip = s86.Strip(Path(), np.zeros(0, int), home, (last - first + 1, COLUMNS[1] - COLUMNS[0] + 1))
    every = s86.centers(strip, box)
    return [c for c in every if not any(body_near(c, box, b) for b in bodies)], len(every)


def digest(centers: list[tuple[int, int]]) -> str:
    return hashlib.sha256(";".join(f"{x},{y}" for x, y in centers).encode()).hexdigest()


def places_cmd(calib: Path, out: Path) -> None:
    box, _, _ = s86.load_box(calib)
    bodies = known_bodies(out)
    record, rows = {}, []
    for band, (first, last) in BANDS.items():
        kept, total = band_places(box, bodies, band)
        record[band] = {"rows": [first, last], "centers": total, "kept": len(kept), "sha256": digest(kept)}
        rows += [{"strip": band, "cx": x, "cy": y} for x, y in kept]
    mn.write_rows(out / "places.tsv.gz", rows)
    ps.write_json(out / "places.json", record)
    print(json.dumps(record, indent=1))


def load_places(out: Path, band: str) -> list[tuple[int, int]]:
    rows = [r for r in mn.read_table(out / "places.tsv.gz") if r["strip"] == band]
    centers = [(int(r["cx"]), int(r["cy"])) for r in rows]
    if digest(centers) != json.loads((out / "places.json").read_text())[band]["sha256"]:
        raise ValueError("the places are not the recorded ones")
    return centers


@dataclass
class Reader:
    """The map of one place as it is, and with a source planted, each through its own fit of the background."""

    strip: s86.Strip
    box: s86.Box
    scale: float
    band: str
    fluxes: tuple[float, ...]

    def reading(self, cube: np.ndarray) -> dict[str, Any]:
        images, by_gram = s86.filtered(cube, self.box.times)
        sector = ps.Sector(
            s86.SECTOR, cube, self.box.times, self.box.track, s86.registered_bins(self.box, images), s86.OFFSETS_86, None
        )
        scored = ps.reproduce(sector, images, self.scale)
        mean, sd = scored["control_mean"], scored["control_sd"]
        raw, _, count = ps.map_scores(sector, images, np.zeros(2), self.scale)
        fit = ps.fit_peak((raw - mean) / sd)
        tops = np.array([ps.map_scores(sector, images, o, self.scale)[0].max() for o in s86.OFFSETS_86])
        reached = ps.reached(fit["zmax"], (tops - mean) / sd)
        bins = ps.map_support(sector, images, np.zeros(2), ps.GRID)
        held = mn.as_images(np.ascontiguousarray(images, dtype=np.float32))
        found = shape.readings(held, self.box.track, self.box.times, np.array(fit["peak"]), bins, (mean, sd))
        return {
            "height": fit["zmax"],
            "width": found["shape_width"],
            "misfit": found["shape_misfit"],
            "gx": fit["peak"][0],
            "gy": fit["peak"][1],
            "edge": int(fit["edge"]),
            "reached": reached,
            "passes": int(ps.passes(fit["edge"], reached)),
            "mean": mean,
            "sd": sd,
            "bins": count,
            "by_gram": by_gram,
        }

    def __call__(self, item: tuple[int, tuple[int, int]]) -> list[dict[str, Any]]:
        import blind_s19_cross_search as xs

        index, center = item
        cube = self.strip.cut(self.box, center)
        at, blur = ps.placement(index + 1)[1], BLURS[index % len(BLURS)]
        rows = []
        for flux in (0.0, *self.fluxes):
            here = xs.gaussian_inject(cube, (self.box.track + at)[None], flux, blur) if flux else cube
            head = {"strip": self.band, "cx": center[0], "cy": center[1], "flux": flux, "blur": blur if flux else 0.0}
            head |= {"px": float(at[0]), "py": float(at[1])}
            try:
                rows.append({**head, "failed": 0, **self.reading(here)})
            except (ValueError, np.linalg.LinAlgError):
                rows.append({**head, "failed": 1, **dict.fromkeys(READ_KEYS, 0)})
        return rows


READ_KEYS = ("height", "width", "misfit", "gx", "gy", "edge", "reached", "passes", "mean", "sd", "bins", "by_gram")


def gate_strip(directory: Path, band: str) -> None:
    """The strip holds the band's rows and columns and the known counts of frames and bins.  No pixel is read."""
    held = json.loads((directory / "provenance.json").read_text())
    want = {"sector": s86.SECTOR, "camera": 1, "ccd": 4, "rows": list(BANDS[band]), "columns": list(COLUMNS), **FRAMES}
    wrong = {k: held.get(k) for k, v in want.items() if held.get(k) != v}
    if wrong:
        raise SystemExit(f"the strip is another one: {wrong}")


def read_cmd(calib: Path, directory: Path, out: Path, band: str, fluxes: tuple[float, ...]) -> None:
    import parallel

    target = out / f"read-{band}.tsv.gz"
    if target.exists():
        raise SystemExit(f"{target.name} exists; a band is read once")
    gate_strip(directory, band)
    box, _, _ = s86.load_box(calib)
    strip = s86.load_strip(directory, box)
    items = list(enumerate(load_places(out, band)))
    start = time.perf_counter()
    rows = parallel.ordered_map(Reader(strip, box, ps.kappa(), band, fluxes), items, min_items=2)
    mn.write_rows(target, [r for found in rows for r in found])
    print(f"{band}: {len(items)} places, {time.perf_counter() - start:.0f} s", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("places", "read"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--calib", type=Path)
    parser.add_argument("--strip", type=Path)
    parser.add_argument("--band", choices=tuple(BANDS))
    parser.add_argument("--fluxes", default=str(FLUX))
    args = parser.parse_args()
    if args.command == "places":
        places_cmd(args.calib, args.out)
    else:
        read_cmd(args.calib, args.strip, args.out, args.band, tuple(float(f) for f in args.fluxes.split(",")))


if __name__ == "__main__":
    main()
