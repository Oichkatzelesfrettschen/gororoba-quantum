"""Stack retained ZTF images along the orbits that join two TESS peaks of different sectors.

Usage: ztf_linked_pair.py family BINNED STORE
       ztf_linked_pair.py control BINNED WORK
       ztf_linked_pair.py nulls|bodies|draw BINNED STORE
       ztf_linked_pair.py open BINNED STORE
       ztf_linked_pair.py report [--check]

family   the orbits that join the pair within LIMIT, as tracks over the nights; no image is read
control  the same for 2007 XV50, which links to itself, on the maps its own stack left in WORK; BINNED is that of CCD 3
nulls    the largest S of each null cell of place ccd4-029, whose cutouts are in STORE; the target stays withheld
bodies   the same with 64 injected bodies on orbits of the pair, at each magnitude of BODIES
draw     where these bodies stand and how far their orbits lie from the pair; no image is read
open     the target cell; it stops unless the record, the code and the other tables are committed as they stand
report   the reading of the tables; writes ztf-linked-pair/reading.txt, or with --check compares it

The record is PREDICTIONS-ztf-linked-pair-wide.md. A first run searched the orbits under the limit of the linker alone
and drew its bodies from them; its record is PREDICTIONS-ztf-linked-pair.md, its tables are in ztf-linked-pair/narrow.
The maps are those of ztf_second_stage_stack.py and the search is orbit_scan.scan with one rate, zero, since each orbit
of the pair carries its own.
"""

from __future__ import annotations

import csv
import hashlib
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import sector_link_control as control  # noqa: E402
import sector_link_lists as lists  # noqa: E402
import ztf_second_stage_stack as driver  # noqa: E402

import parallel  # noqa: E402
from tess import orbit_scan, sector_link  # noqa: E402

OUT, FAINT = HERE / "ztf-linked-pair", HERE / "faint-motion"
RECORD = HERE / "PREDICTIONS-ztf-linked-pair-wide.md"
PLACE = "ccd4-029"
# field, column and row in sector 19; column and row in sector 45
PAIR = ("ccd4", "827", "446", "714", "978")
XV50 = ("ccd3", "1988", "713", "314", "68")
# Index 7 of docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json; earlier draws took 5 and 6.
BODY_SEED = 43638
BODIES = (20.6, 21.4, 21.8, 22.2)
COLORS = (0.65, 1.1)  # g - r of every other body; the filter assumes the first
COUNT = 64
LIMIT = 9.0  # chi-square of the searched orbits, at the scatter of the linker
TWELFTHS = 2 * np.pi * np.arange(12) / 12
# places of the second peak against the first, arcsec: a grid and a ring about it
SHIFTS = [(24.0 * i, 24.0 * j) for i in range(-1, 2) for j in range(-1, 2)] + [
    (float(48 * np.cos(a)), float(48 * np.sin(a))) for a in TWELFTHS
]
APART = 1.2  # arcsec, the farthest an orbit of the pair runs from the nearest one searched, a shift aside
STEP, SIDE = 48.0, 6  # arcsec between null cells, and how many lie on each side of the target
CLEAR = 60.0  # arcsec from the target to the middle of the nearest null cell
COVERED = 0.5
LEVEL = 0.01
SAMPLES = (401, 81)

Pair = tuple[np.ndarray, np.ndarray, tuple[Any, Any]]


def pair(names: tuple[str, ...]) -> Pair:
    """Directions, mean motions and sectors of two listed forward peaks."""
    field, *spots = names
    held = lists.observer()
    sectors = held["19"], held["45"]
    found = []
    for path, where, spot, sector in (
        (lists.FIRST, field, spots[:2], sectors[0]),
        (lists.SECOND, "sector45", spots[2:], sectors[1]),
    ):
        rows = [
            r
            for r in control.table(path)
            if (r["pass"], r["field"], r["column"], r["row"]) == ("forward", where, *spot)
        ]
        if len(rows) != 1:
            raise SystemExit(f"{len(rows)} forward peaks at {spot} of {where}")
        found.append(lists.lines_and_rates(rows, sector))
    return np.stack([f[0][0] for f in found]), np.concatenate([f[1][0] for f in found]), sectors


def judged(x: np.ndarray, lines: np.ndarray, both: Pair) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Place, velocity and distance at the first sector of each orbit, and whether it joins the pair."""
    _, measured, sectors = both
    u = np.broadcast_to(lines, (len(x), 2, 3))
    r, v, _, _, near, _ = sector_link.orbit(x, u, sectors)
    miss = (sector_link.motions(x, u, sectors) - measured) / control.HAN
    chi = (miss * miss).sum(-1)
    return r, v, near, sector_link.allowed(r, v) & (chi < LIMIT)


def shifted(both: Pair, east: float, north: float) -> np.ndarray:
    lines = both[0].copy()
    lines[1] = control.moved(lines[1], np.array([east, north]))
    return lines


def grid(low: np.ndarray, high: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    axes = [np.linspace(a, b, n) for a, b, n in zip(low, high, shape, strict=True)]
    return np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 2)


def box(both: Pair, lines: np.ndarray) -> tuple[np.ndarray, np.ndarray] | None:
    """The least and the greatest inverse distance and radial speed of the orbits that join the pair."""
    low, high = np.array([1 / 200.0, -0.0055]), np.array([1 / 20.0, 0.0055])
    for shape in ((451, 41), (101, 51), (101, 51)):
        x = grid(low, high, shape)
        with np.errstate(all="ignore"):
            good = judged(x, lines, both)[3]
        if not good.any():
            return None
        step = (high - low) / (np.array(shape) - 1)
        low, high = np.maximum(x[good].min(0) - step, low), np.minimum(x[good].max(0) + step, high)
    return low, high


def seen_from_palomar(geo: Any, r: np.ndarray, v: np.ndarray, near: np.ndarray, both: Pair, times: Any) -> np.ndarray:
    """Plane places over the times, [orbit, time, axis], of bodies at r and v when the light of mid-sector left them."""
    import astropy.units as u
    from astropy.coordinates import get_body_barycentric
    from astropy.time import Time

    first = both[2][0]
    sun = get_body_barycentric("sun", Time(np.asarray(times) + 2457000.0, format="jd", scale="utc"))
    observer = stack.palomar(times) + sun.xyz.to_value(u.au).T
    t = np.asarray(times) - first.times[first.middle]
    away = np.broadcast_to(near[:, None], (len(near), len(t)))
    for _ in range(3):
        place = sector_link.propagate(r[:, None], v[:, None], t - (away - near[:, None]) / sector_link.LIGHT)[0]
        lines = place - observer
        away = np.linalg.norm(lines, axis=-1)
    out: np.ndarray = geo.plane(lines / away[..., None])
    return out


def tracks_at(task: tuple[Any, Pair, tuple[float, float], np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """The orbits that join the pair with its second place moved by a shift: their tracks and [distance, speed]."""
    geo, both, shift, times = task
    lines = shifted(both, *shift)
    found = box(both, lines)
    if found is None:
        return np.zeros((0, len(times), 2)), np.zeros((0, 2))
    x = grid(*found, SAMPLES)
    with np.errstate(all="ignore"):
        r, v, near, good = judged(x, lines, both)
    out = seen_from_palomar(geo, r[good], v[good], near[good], both, times)
    return out, np.stack([near[good], x[good, 1]], 1)


def cover(tracks: np.ndarray, apart: float = APART) -> np.ndarray:
    """The tracks that stay when each one within `apart` of a kept one, up to a shift, is dropped. Each choice reads the
    ones before it, so the loop has no independent items.

    Two such tracks differ by at most twice `apart` in how far they run east from the first night to the last. In the
    order of that run a kept track is compared with the few that follow it within that much."""
    run = tracks[:, -1, 0] - tracks[:, 0, 0]
    order = np.argsort(run, kind="stable")
    run, bare = run[order], tracks[order].astype(np.float32)
    end = np.searchsorted(run, run + 2 * apart, side="right")
    left, kept = np.ones(len(run), bool), []
    for k in range(len(run)):
        if not left[k]:
            continue
        kept.append(k)
        near = k + np.flatnonzero(left[k : end[k]])
        gap = bare[near] - bare[k]
        gap -= (gap.max(1, keepdims=True) + gap.min(1, keepdims=True)) / 2
        left[near[(gap * gap).sum(-1).max(1) <= apart**2]] = False
    return np.asarray(order[kept])


def family(geo: Any, both: Pair, times: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    """The searched orbits of a pair, as tracks and [distance, speed], and the number they stand for."""
    found = parallel.ordered_map(tracks_at, [(geo, both, s, times) for s in SHIFTS], min_items=2)
    tracks, orbits = (np.concatenate([f[k] for f in found]) for k in (0, 1))
    if not len(tracks):
        raise SystemExit("no orbit joins the pair")
    kept = cover(tracks)
    return tracks[kept], orbits[kept], len(tracks)


def cells() -> list[tuple[float, float]]:
    ticks = [STEP * k for k in range(-SIDE, SIDE + 1)]
    return [(x, y) for y in ticks for x in ticks if np.hypot(x, y) >= CLEAR]


def searched(geo: Any, both: Pair, maps: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The largest S at each position, the orbit that gave it, the orbits, and the weight of each null cell against
    that of the target."""
    held = np.load(maps)
    times, top, weight = held["times"], held["top"], held["weight"]
    tracks, orbits, _ = family(geo, both, times)
    offsets = tracks - geo.ground(geo.reference, times)
    space = orbit_scan.Grid(stack.HALF, stack.WINDOW, stack.T0, stack.GROUP_DAYS, stack.GROUP_RATE, stack.COARSE)
    best, argument = orbit_scan.scan(top, weight, times, offsets, np.zeros(1), space)
    half, r = weight.shape[1] // 2, int(stack.RADIUS)

    def load(x: float, y: float) -> float:
        i, j = half + int(y), half + int(x)
        return float(weight[:, i - r : i + r + 1, j - r : j + r + 1].sum())

    share = np.array([load(*c) for c in cells()]) / load(0.0, 0.0)
    return best, argument, orbits, share


def largest(best: np.ndarray, *discs: tuple[tuple[float, float], float]) -> tuple[float, int]:
    """The largest value within every one of the discs, each a center and a radius, and where it is."""
    x, y = np.meshgrid(*2 * [np.arange(len(best)) - len(best) // 2])
    held = best
    for cell, radius in discs:
        held = np.where(np.hypot(x - cell[0], y - cell[1]) <= radius, held, -np.inf)
    at = int(held.argmax())
    return float(held.flat[at]), at


def recovered(best: np.ndarray, at: tuple[float, float], cell: tuple[float, float]) -> float:
    """The largest S within 3 arcsec of a body and within RADIUS of the place of its target, or 0 for a body so far off
    that no trial position lies in both. Positions without weight are no reading and stop the run."""
    discs = (at, 3.0), (cell, stack.RADIUS)
    value = largest(best, *discs)[0]
    if np.isfinite(value):
        return max(value, 0.0)
    if np.isfinite(largest(np.zeros_like(best), *discs)[0]):
        raise SystemExit("a body lies where the images hold nothing")
    return 0.0


def commit(name: str, rows: list[dict[str, Any]]) -> None:
    OUT.mkdir(exist_ok=True)
    control.write(OUT / name, rows)


def workspace(store: Path) -> Path:
    """A folder of this module's own whose place links to the images of the store, so that the store stays as it is."""
    own = store.parent / f"{store.name}-linked"
    with (store / PLACE / "place-frames.csv").open() as handle:
        rows = [r for r in csv.DictReader(handle) if r["forward"] == "1"]
    lost = [n for r in rows for n in stack.names(r)[1] if not (store / PLACE / "frames" / n).is_file()]
    # without its vectors the stack would ask JPL for them
    lost += [n for n in ("tess-vectors.json",) if not (store / PLACE / n).is_file()]
    if not rows or lost:
        raise SystemExit(f"{len(lost)} files of {len(rows)} images are missing")
    (own / PLACE).mkdir(parents=True, exist_ok=True)
    for name in ("frames", "place-frames.csv", "tess-vectors.json"):
        if not (own / PLACE / name).exists():
            (own / PLACE / name).symlink_to((store / PLACE / name).resolve())
    return own


def pictures(store: Path) -> dict[str, str]:
    """The list of images of the place: how many are searched, and the digest of the list."""
    text = (store / PLACE / "place-frames.csv").read_bytes()
    count = sum(r["forward"] == "1" for r in csv.DictReader(text.decode().splitlines()))
    return {"place": PLACE, "images": str(count), "sha256": hashlib.sha256(text).hexdigest()}


def same_pictures(store: Path) -> None:
    if control.table(OUT / "images.tsv") != [pictures(store)]:
        raise SystemExit("the images are not those of the null cells")


def slips(sector: str) -> np.ndarray:
    """Errors of place in pixels and of motion in arcsec a day of the faint planted bodies of a sector that scored as
    the two peaks do, [body, (column, row, east, north)]."""
    rows = [r for r in control.table(FAINT / f"{sector}.tsv") if r["score"] != "-" and 5.5 <= float(r["score"]) < 6.5]
    return np.array([[float(r[k]) for k in ("d_column", "d_row", "d_east", "d_north")] for r in rows])


def drawn(geo: Any, both: Pair, magnitude: float) -> list[tuple[tuple[float, float], np.ndarray, np.ndarray, Any]]:
    """COUNT bodies that could have given the two peaks, each in a null cell: cell, offset at T0, no rate, orbit.

    Each place is off its peak by the error of a faint planted body and a part of a pixel. The orbit is drawn evenly in
    inverse distance and speed and kept with the likelihood of the four errors of motion it implies, each of the scatter
    of the linker, which is above that of the faint planted bodies. No chi-square limit is set, so that the bodies the
    search leaves out are lost."""
    _, measured, sectors = both
    errors = slips("19"), slips("45")
    rng = np.random.default_rng([BODY_SEED, BODIES.index(magnitude)])
    out = []

    def place(e: np.ndarray) -> np.ndarray:
        x, y = (e[rng.integers(len(e)), :2] + rng.uniform(-0.5, 0.5, 2)) * control.PIXEL
        # columns and rows stand at an angle to east and north that the pair does not need: the errors have no axis
        angle = rng.uniform(0.0, 2 * np.pi)
        return np.array([x * np.cos(angle) - y * np.sin(angle), x * np.sin(angle) + y * np.cos(angle)])

    for k in rng.permutation(len(cells()))[:COUNT]:
        first, second = place(errors[0]), place(errors[1])
        lines = shifted(both, *(second - first))
        while True:
            x = rng.uniform([1 / 90.0, -0.004], [1 / 40.0, 0.004], (4096, 2))
            u = np.broadcast_to(lines, (len(x), 2, 3))
            with np.errstate(all="ignore"):
                r, v, _, _, near, _ = sector_link.orbit(x, u, sectors)
                miss = (sector_link.motions(x, u, sectors) - measured) / control.HAN
                chance = np.where(sector_link.allowed(r, v), np.exp(-0.5 * (miss * miss).sum(-1)), 0.0)
            good = np.flatnonzero(rng.uniform(size=len(x)) < np.nan_to_num(chance))
            if len(good):
                break
        at = int(good[0])
        out.append((cells()[k], first, np.zeros(2), (r[at], v[at], near[at])))
    return out


def colored(tasks: list[Any]) -> list[Any]:
    """The tasks of the maps with every other body redder: fainter in g by the difference of the two colors."""
    return [
        (
            *t[:5],
            [(at, m + (COLORS[k % 2] - COLORS[0]) * (t[1]["filtercode"] == "zg")) for k, (at, m) in enumerate(t[5])],
        )
        for t in tasks
    ]


@contextmanager
def planted(both: Pair) -> Iterator[None]:
    """The stack's injection with the bodies of the pair: `drawn` for the draw, two-body tracks for their paths."""
    plain, maps = stack.Geometry.ground, driver.cutouts

    def ground(self: Any, state: Any, times: Any, reverse: bool = False) -> np.ndarray:
        if not isinstance(state, tuple):
            out: np.ndarray = plain(self, state, times, reverse)
            return out
        r, v, near = state
        return seen_from_palomar(self, r[None], v[None], np.array([near]), both, times)[0]

    with (
        mock.patch.object(stack.Geometry, "ground", ground),
        mock.patch.object(stack, "bodies_for", lambda geo, magnitude: drawn(geo, both, magnitude)),
        mock.patch.object(driver, "cutouts", lambda tasks: maps(colored(tasks))),
    ):
        yield


def stage(magnitude: float | None, binned: Path, store: Path, both: Pair) -> Any:
    """The nightly maps of the place, with bodies or without, and the search of them."""
    own = workspace(store)
    maps = driver.maps_of((PLACE, magnitude), own)
    with driver.once():
        geo = driver.geometry(PLACE, own, {"ccd4": binned})
        with driver.stage(geo, own / PLACE), planted(both):
            driver.in_memory(maps)
            stack.prepare_stage(geo, driver.options(magnitude))
            found = searched(geo, both, maps)
            bodies = drawn(geo, both, magnitude) if magnitude is not None else []
        driver.drop(maps)
    return *found, bodies


def nulls_stage(binned: Path, store: Path) -> None:
    best, _, orbits, share, _ = stage(None, binned, store, pair(PAIR))
    rows = [
        {"cell_x": f"{c[0]:.0f}", "cell_y": f"{c[1]:.0f}", "coverage": f"{s:.3f}"}
        | {"largest_S": f"{largest(best, (c, stack.RADIUS))[0]:.3f}"}
        for c, s in zip(cells(), share, strict=True)
    ]
    commit("nulls.tsv", rows)
    commit("images.tsv", [pictures(store)])
    print(f"{len(orbits)} orbits; {len(rows)} null cells, largest {max(float(r['largest_S']) for r in rows):.3f}")


def bodies_stage(binned: Path, store: Path) -> None:
    same_pictures(store)
    rows = []
    for magnitude in BODIES:
        best, _, _, _, bodies = stage(magnitude, binned, store, pair(PAIR))
        for k, (cell, offset, _, state) in enumerate(bodies):
            at = (cell[0] + offset[0], cell[1] + offset[1])
            # the target is looked for within RADIUS of its place, so a body beyond that is lost
            found = recovered(best, at, cell)
            entry = {"magnitude": magnitude, "color": COLORS[k % 2], "x": f"{at[0]:.2f}", "y": f"{at[1]:.2f}"}
            entry |= {"distance_au": f"{state[2]:.2f}", "largest_S": f"{found:.3f}"}
            rows.append(entry)
    commit("bodies.tsv", rows)


def draw_stage(binned: Path, store: Path) -> None:
    """Where the planted bodies stand and how far their orbits lie from the pair, which needs no image: drawn.tsv."""
    both, rows = pair(PAIR), []
    _, measured, held = both
    gone = held[1].times[held[1].middle] - held[0].times[held[0].middle]
    for magnitude in BODIES:
        for k, (cell, offset, _, (r, v, near)) in enumerate(drawn(None, both, magnitude)):
            first = sector_link.motion(sector_link.seen(r[None], v[None], held[0], np.array([near])), held[0])[0]
            away = np.array([near])
            for _ in range(3):
                place, speed = sector_link.propagate(r[None], v[None], gone - (away - near) / sector_link.LIGHT)
                away = np.linalg.norm(place - held[1].observer[held[1].middle], axis=-1)
            second = sector_link.motion(sector_link.seen(place, speed, held[1], away), held[1])[0]
            chi = (((np.concatenate([first, second]) - measured) / control.HAN) ** 2).sum()
            entry = {"magnitude": magnitude, "color": COLORS[k % 2], "cell_x": f"{cell[0]:.0f}"}
            entry |= {"cell_y": f"{cell[1]:.0f}", "offset": f"{np.hypot(*offset):.2f}", "chi_square": f"{chi:.3f}"}
            rows.append(entry)
    commit("drawn.tsv", rows)


def draw_reading(bodies: list[dict[str, str]], bar: float) -> list[str]:
    rows = control.table(OUT / "drawn.tsv")
    if [(r["magnitude"], r["color"]) for r in rows] != [(r["magnitude"], r["color"]) for r in bodies]:
        raise SystemExit("the draw is not that of the bodies")
    far = [float(r["offset"]) > stack.RADIUS for r in rows]
    lost = [float(r["largest_S"]) <= bar for r in bodies]
    beyond = [float(r["chi_square"]) >= LIMIT for r in rows]
    text = [
        f"  of all {len(rows)} bodies {sum(far)} stand over {stack.RADIUS:g} arcsec from the place, "
        f"{sum(a and b for a, b in zip(far, lost, strict=True))} of them lost",
        f"  {sum(beyond)} of them have orbits at a chi-square of {LIMIT:g} or more, "
        f"{sum(a and b for a, b in zip(beyond, lost, strict=True))} of these lost",
    ]
    for s in ("19", "45"):
        found = [
            r for r in control.table(FAINT / f"moving-{s}.tsv") if r["score"] != "-" and 5.5 <= float(r["score"]) < 6.5
        ]
        off = [np.hypot(float(r["d_column"]), float(r["d_row"])) * control.PIXEL > stack.RADIUS for r in found]
        text.append(f"  of {len(off)} moving bodies of sector {s} at score 5.5 to 6.5 {sum(off)} stand as far off")
    return text


def control_stage(binned: Path, work: Path) -> None:
    """2007 XV50 along the orbits that join its own two peaks, on the maps of its first stack."""
    both = pair(XV50)
    with driver.once():
        geo = stack.Geometry("xv50", work, binned)
        best, argument, orbits, share = searched(geo, both, work / "xv50-maps.npz")
    value, at = largest(best, ((0.0, 0.0), stack.RADIUS))
    # a bright body reaches the cells beside its own, which its reading as a target does not count
    null = [largest(best, (c, stack.RADIUS))[0] for c, s in zip(cells(), share, strict=True) if s >= COVERED]
    distance, speed = orbits[int(argument.flat[at])]
    size = len(best)
    entry = {"orbits": len(orbits), "null_cells": len(null), "largest_null": f"{max(null):.3f}"}
    entry |= {"median_null": f"{np.median(null):.3f}", "largest_S": f"{value:.3f}"}
    entry |= {"x": at % size - size // 2, "y": at // size - size // 2}
    commit("control.tsv", [entry | {"distance_au": f"{distance:.2f}", "radial_au_day": f"{speed:.6f}"}])
    print(entry)


def share(null: list[float], score: float) -> float:
    """The share of the null cells, with the target counted among them, that score as high as the target."""
    return (1 + sum(v >= score for v in null)) / (1 + len(null))


def covered_nulls() -> list[float]:
    rows = control.table(OUT / "nulls.tsv")
    if [(float(r["cell_x"]), float(r["cell_y"])) for r in rows] != cells():
        raise SystemExit("the null cells are not all there")
    if not np.isfinite([float(r["coverage"]) for r in rows]).all():
        raise SystemExit("a null cell has no coverage")
    null = [float(r["largest_S"]) for r in rows if float(r["coverage"]) >= COVERED]
    if not np.isfinite(null).all() or 1 / (1 + len(null)) > LEVEL:
        raise SystemExit(f"{len(null)} covered null cells cannot certify {LEVEL}")
    return null


def planted_bodies() -> list[dict[str, str]]:
    rows = control.table(OUT / "bodies.tsv")
    if [float(r["magnitude"]) for r in rows] != [m for m in BODIES for _ in range(COUNT)]:
        raise SystemExit("the bodies are not all there")
    if not np.isfinite([float(r["largest_S"]) for r in rows]).all():
        raise SystemExit("a body lies where the images hold nothing")
    if [float(r["color"]) for r in rows] != [COLORS[k % 2] for _ in BODIES for k in range(COUNT)]:
        raise SystemExit("the colors of the bodies are not those planted")
    return rows


def known_body() -> dict[str, str]:
    rows = control.table(OUT / "control.tsv")
    if len(rows) != 1 or not float(rows[0]["largest_S"]) > float(rows[0]["largest_null"]):
        raise SystemExit("the control on 2007 XV50 is missing or fails")
    return rows[0]


def open_stage(binned: Path, store: Path) -> None:
    covered_nulls()
    planted_bodies()
    known_body()
    same_pictures(store)
    loaded = [Path(f) for m in list(sys.modules.values()) if (f := getattr(m, "__file__", None))]
    tree = HERE.parents[2]
    needed = [RECORD, *(f for f in loaded if f.is_relative_to(tree)), lists.FIRST, lists.SECOND, lists.OBSERVER]
    needed += [OUT / f"{n}.tsv" for n in ("control", "nulls", "bodies", "images")] + [
        FAINT / f"{s}.tsv" for s in ("19", "45")
    ]
    needed += [HERE / "ztf-second-stage" / "places-ccd4-forward.tsv", HERE / "sector-45" / "field.json"]
    git = ["git", "-C", str(HERE)]
    held = subprocess.run([*git, "ls-files", "--error-unmatch", *map(str, needed)], capture_output=True)  # noqa: S603
    text = subprocess.run([*git, "status", "--porcelain", "--", *map(str, needed)], capture_output=True, check=True)  # noqa: S603
    if held.returncode or text.stdout:
        raise SystemExit("the record, the code and the tables must be committed as they stand")
    best, argument, orbits, _, _ = stage(None, binned, store, pair(PAIR))
    value, at = largest(best, ((0.0, 0.0), stack.RADIUS))
    if not np.isfinite(value):
        raise SystemExit("the images do not cover the target")
    size, (distance, speed) = len(best), orbits[int(argument.flat[at])]
    entry = {"largest_S": f"{value:.3f}", "x": at % size - size // 2, "y": at // size - size // 2}
    commit("target.tsv", [entry | {"distance_au": f"{distance:.2f}", "radial_au_day": f"{speed:.6f}"}])
    print(entry)


def reading() -> str:
    null = covered_nulls()
    bar = max(null)
    known, bodies = known_body(), planted_bodies()
    text = [
        f"2007 XV50 on the orbits that join its two peaks: S {known['largest_S']} at ({known['x']}, {known['y']}) "
        f"arcsec, {known['distance_au']} au; largest of {known['null_cells']} null cells {known['largest_null']}",
        f"the pair ({PAIR[1]}, {PAIR[2]}) and ({PAIR[3]}, {PAIR[4]}) at place {PLACE}: {len(null)} covered null cells, "
        f"median {np.median(null):.3f}, largest {bar:.3f}",
    ]
    for m in BODIES:
        some = [r for r in bodies if float(r["magnitude"]) == m]
        found = [float(r["largest_S"]) for r in some]
        by = [sum(float(r["largest_S"]) > bar for r in some if float(r["color"]) == c) for c in COLORS]
        text.append(
            f"  r {m}: {sum(s > bar for s in found)} of {len(found)} bodies pass, {by[0]} of g - r {COLORS[0]} and "
            f"{by[1]} of {COLORS[1]}; median S {np.median(found):.2f}"
        )
    text += draw_reading(bodies, bar)
    if not (OUT / "target.tsv").exists():
        return "\n".join([*text, "target withheld"]) + "\n"
    (target,) = control.table(OUT / "target.tsv")
    score = float(target["largest_S"])
    if not np.isfinite(score):
        raise SystemExit("the target has no score")
    chance = share(null, score)
    text.append(
        f"target: S {score:.3f} at ({target['x']}, {target['y']}) arcsec, {target['distance_au']} au; share of the "
        f"null {chance:.3f}; {'passes' if chance <= LEVEL else 'does not pass'} at {LEVEL}"
    )
    return "\n".join(text) + "\n"


def report(check: bool) -> int:
    text, path = reading(), OUT / "reading.txt"
    if check:
        same = path.read_text() == text
        print("the retained text" if same else "NOT the retained text")
        return int(not same)
    path.write_text(text)
    print(text, end="")
    return 0


def family_stage(binned: Path, store: Path) -> None:
    """What the orbits of the pair span over the nights of its images."""
    both = pair(PAIR)
    own = workspace(store)
    with driver.once():
        geo = driver.geometry(PLACE, own, {"ccd4": binned})
        rows = stack.load_rows(geo, "forward")
        each = np.array([float(r["btjd"]) for r in rows])
        times = np.array([each[g].mean() for g in stack.nights_of(rows)])
        tracks, orbits, count = family(geo, both, times)
        gap = tracks - np.median(tracks, 0)
    wide = np.ptp(gap, 0)
    errors = control.planted()[:, :2]
    steps = np.linspace(-0.5, 0.5, 21)
    inside = np.stack(np.meshgrid(steps, steps), -1).reshape(-1, 2)
    off = np.linalg.norm(errors[:, None] + inside, axis=-1) * control.PIXEL
    print(f"{len(rows)} images on {len(times)} nights from {times[0]:.1f} to {times[-1]:.1f}")
    near, far = orbits[:, 0].min(), orbits[:, 0].max()
    print(f"{count} orbits of {len(SHIFTS)} shifts, {len(tracks)} searched; {near:.2f} to {far:.2f} au")
    print(f"span at the first and the last night, arcsec: {wide[0].round(1)} and {wide[-1].round(1)}")
    print(
        f"planted bodies of sector 19 found within {stack.RADIUS:.0f} arcsec of their place: {(off <= 24).mean():.3f}"
    )


def main(argv: list[str]) -> int:
    stages = {"family": family_stage, "control": control_stage, "nulls": nulls_stage, "bodies": bodies_stage}
    stages |= {"draw": draw_stage, "open": open_stage}
    if argv in (["report"], ["report", "--check"]):
        return report(len(argv) == 2)
    if len(argv) == 3 and argv[0] in stages:
        stages[argv[0]](Path(argv[1]), Path(argv[2]))
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
