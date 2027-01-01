"""The depth of the ZTF stacks on the sky of their targets and at the places of the widest nulls, body by body.

Usage: ztf_second_stage_sky.py nights BINNED3 BINNED4 STORE WORK [PLACE...]
       ztf_second_stage_sky.py bodies BINNED3 BINNED4 STORE WORK [PLACE...]
       ztf_second_stage_sky.py gather WORK
       ztf_second_stage_sky.py cells BINNED3 BINNED4 STORE
       ztf_second_stage_sky.py report [--check]

nights  from the whole maps of a place, bare and with the registered bodies of each magnitude, the factor by which the
        stack divides each night and the least weight it reads; files in WORK
bodies  bodies each alone in the images. The 64 registered ones of the nine places in their null cells, divided by the
        factors of the maps that held them all, which is the control; and 64 fresh ones of SKY_SEED at every place, once
        in their null cells and once moved to the target's; files in WORK
gather  those files; ztf-second-stage/sky-control.tsv and sky-fresh.tsv
cells   the two null cells above the pooled bar, night by night along the trial that gave them, and the sky that the
        strongest night reads there on all the others; writes ztf-second-stage/sky-cells.tsv
report  the reading; writes ztf-second-stage/sky.txt, or with --check compares it

A body changes an image within some 40 pixels of itself. So each is planted in a patch about its own track, which has
the pixels, the noise blocks and the trials of the whole stack. sky-bodies.tsv is a first reading with blocks and trials
of its own, which failed its control. The record is PREDICTIONS-ztf-second-stage-sky.md.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
import warnings
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_checks as checks  # noqa: E402
import ztf_second_stage_depth as depth  # noqa: E402
import ztf_second_stage_read as read  # noqa: E402
import ztf_second_stage_stack as driver  # noqa: E402
from numpy.lib.stride_tricks import sliding_window_view  # noqa: E402
from scipy.ndimage import map_coordinates  # noqa: E402
from scipy.signal import fftconvolve  # noqa: E402

import parallel  # noqa: E402

CONTROL, FRESH, CELLS = (depth.TABLES / f"sky-{name}.tsv" for name in ("control", "fresh", "cells"))
TEXT = depth.TABLES / "sky.txt"
SKY_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json#8"
WIDE = ("ccd3-002", "ccd3-004", "ccd3-027", "ccd4-025", "ccd4-039")  # the null cells scatter most there
HIGH = (("ccd3-017", (-288.0, -288.0)), ("ccd3-001", (144.0, -288.0)))  # the two null cells above the pooled bar
HALF = 24  # arcsec from a body to the edge of its patch
CLOSE = 3.0  # arcsec from a body within which its score is read, as in the stack
APART = 6.0  # arcsec between a track's places on two nights beyond which one night shows the sky of the other
STRAY = 8.0  # arcsec a trial may run from the body
TURN = 3  # steps of the rate axis on either side of the rate that fits an orbit to the body
SIDE = 2 * HALF + 1


Body = tuple[Any, np.ndarray, np.ndarray, float]  # orbit, place at T0, motion beside the orbit and magnitude


def places() -> list[str]:
    return [*read.sample(), *WIDE]


class Image:
    """One cutout with its PSF, opened once for all the bodies planted in it, one at a time, on the grid of the whole
    map that the stack makes of it: a map of this half-width about this place of the plane."""

    def __init__(self, store: Path, row: dict[str, str], corner: Any, center: np.ndarray, half: int) -> None:
        _, (image, psf) = stack.names(row)
        with warnings.catch_warnings(), stack.fits.open(store / image) as hdus:
            warnings.simplefilter("ignore", stack.FITSFixedWarning)
            hdu = next(h for h in hdus if h.data is not None and h.data.ndim == 2)
            self.data, self.wcs = driver.without_fill(hdu.data).astype(np.float64), stack.WCS(hdu.header)
            self.zero = float(hdu.header["MAGZP"])
        kernel = np.clip(stack.fits.getdata(store / psf).astype(np.float64), 0.0, None)
        self.psf, self.corner = kernel / kernel.sum(), corner
        self.color = stack.G_MINUS_R if row["filtercode"] == "zg" else 0.0
        self.scale = 10.0 ** (-0.4 * (22.5 + self.color - self.zero))
        self.half, self.knots = half, np.linspace(-half, half, 2 * half // 32 + 1)
        gy, gx = np.meshgrid(self.knots, self.knots, indexing="ij")
        ra, dec = stack.plane_radec(corner, np.stack([gx + center[0], gy + center[1]], -1))
        self.places = [p.reshape(gx.shape) for p in self.wcs.all_world2pix(ra.ravel(), dec.ravel(), 0)]
        # the cut of the whole map, from whose corner its noise blocks count
        self.low = [max(int(p.min()) - 40, 0) for p in self.places]
        self.high = [min(int(p.max()) + 41, size) for p, size in zip(self.places, self.data.shape[::-1], strict=True)]
        self.covered = all(h - a >= 3 * stack.BLOCK for a, h in zip(self.low, self.high, strict=True))

    def patch(self, at: np.ndarray, bodies: list[tuple[Any, float]]) -> tuple[Any, Any] | None:
        """Numerator and weight of the matched filter about a whole number of arcsec from the center of the map."""
        axis = [np.arange(-HALF, HALF + 1.0) + a for a in at]
        step = self.knots[1] - self.knots[0]
        where = np.stack(np.meshgrid(*((a + self.half) / step for a in axis[::-1]), indexing="ij"))
        px, py = (map_coordinates(p, where, order=1) for p in self.places)
        cuts = []
        for p, low, high in zip((px, py), self.low, self.high, strict=True):
            a = low + stack.BLOCK * max((int(p.min()) - 40 - low) // stack.BLOCK, 0)
            b = min(low + stack.BLOCK * -((low - int(p.max()) - 41) // stack.BLOCK), high)
            # the last block of the whole cut may be short, and then takes the noise of the one before it
            if b == high:
                a = max(min(a, low + stack.BLOCK * ((high - low) // stack.BLOCK - 1)), low)
            cuts.append((a, b))
        (x0, x1), (y0, y1) = cuts
        if not self.covered or x1 - x0 < stack.BLOCK or y1 - y0 < stack.BLOCK:
            return None
        data = self.data[y0:y1, x0:x1].copy()
        for (bx, by), magnitude in bodies:
            r, d = stack.plane_radec(self.corner, np.array([[bx, by]]))
            cx, cy = (float(v[0]) for v in self.wcs.all_world2pix(r, d, 0))
            flux = 10.0 ** (-0.4 * (magnitude + self.color - self.zero))
            stack.add_source(data, self.psf, cx - x0, cy - y0, flux)
        middle, scatter = driver.noise_map(data)
        clean = data - middle
        good = np.isfinite(clean) & np.isfinite(scatter) & (np.abs(np.nan_to_num(clean)) <= stack.CLIP * scatter)
        inverse = np.where(good, 1.0 / scatter**2, 0.0)
        kernel = self.psf[::-1, ::-1]
        top = fftconvolve(np.where(good, clean, 0.0) * inverse, kernel, mode="same") * self.scale
        weight = np.clip(fftconvolve(inverse, kernel**2, mode="same"), 0.0, None) * self.scale**2
        spots = np.stack([py - y0, px - x0])
        out = [map_coordinates(m, spots, order=k, cval=0.0).astype(np.float32) for m, k in ((top, 3), (weight, 1))]
        finite = scatter[np.isfinite(scatter)]
        typical = np.median(finite) if finite.size else np.inf
        empty = out[1] <= 1e-3 * self.scale**2 * (self.psf**2).sum() / typical**2
        for m in out:
            m[empty] = 0.0
        return out[0], out[1]


Wanted = tuple[np.ndarray, tuple[Any, float]]  # the middle of a patch on the map, and its body with its place


def patches(task: tuple[Path, dict[str, str], Any, np.ndarray, int, list[Wanted]]) -> np.ndarray | None:
    """The patches of one image, [body, (numerator, weight), row, column], each with its own body alone."""
    store, row, corner, center, half, wanted = task
    if not read.stacked(store, row):
        return None
    image = Image(store, row, corner, center, half)
    out = np.zeros((len(wanted), 2, SIDE, SIDE), np.float32)
    for k, (at, body) in enumerate(wanted):
        found = image.patch(at, [body])
        if found is not None:
            out[k] = found
    return out


def whole_maps(geo: Any, folder: Path, magnitude: float | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    """The nightly maps of a place as its stack makes them, and what they were divided by."""
    factors: list[float] = []
    shares: list[float] = []

    def spread(top: Any, weight: Any, plain: Any = stack.spread_of) -> float:
        factors.append(plain(top, weight))
        return factors[-1]

    with driver.stage(geo, folder):
        made = stack.all_maps

        def kept(tasks: list[Any]) -> Any:
            maps = made(tasks)
            shares.extend(0.0 if m is None else float(m[2]) for m in maps)
            return maps

        maps = folder / f"sky-{magnitude}-maps.npz"
        with (
            mock.patch.object(stack, "spread_of", spread),
            mock.patch.object(stack, "all_maps", kept),
            mock.patch.object(stack, "tag", lambda geo, args: f"sky-{magnitude}"),
        ):
            driver.in_memory(maps)
            stack.prepare_stage(geo, driver.options(magnitude))
        held = dict(np.load(maps))
        driver.drop(maps)
    half = held["top"].shape[1] // 2
    middle = np.s_[:, half - 60 : half + 61, half - 60 : half + 61]
    least = 0.25 * float(held["weight"][middle].mean((1, 2)).sum())
    return held, {"spread": factors, "images": shares, "times": held["times"].tolist(), "half": half, "least": least}


def nights_stage(binned: dict[str, Path], store: Path, work: Path, labels: list[str]) -> None:
    for label in labels:
        for magnitude in (None, *driver.BODIES) if label in read.sample() else (None,):
            path = work / f"{label}-{magnitude}.json"
            if not path.exists():
                with driver.once():
                    _, held = whole_maps(driver.geometry(label, store, binned), store / label, magnitude)
                path.write_text(json.dumps(held))
                print(label, magnitude, f"widest night {max(held['spread']):.2f}", flush=True)


class Trials:
    """Where the search reads each night for a trial, in whole pixels from the middle of the maps: the numerator, and
    the first pixel of the cell of COARSE by COARSE whose mean weight it takes. The arithmetic is that of stack.scan."""

    def __init__(self, times: np.ndarray, half: int) -> None:
        self.times, self.half, self.rates = times, half, stack.rate_axis()
        self.reach = int(np.abs(self.rates).max() * stack.WINDOW) + 4
        groups: list[list[int]] = []
        for k, t in enumerate(times):
            if groups and t - times[groups[-1][0]] <= stack.GROUP_DAYS:
                groups[-1].append(k)
            else:
                groups.append([k])
        self.middle = np.zeros(len(times))
        for g in groups:
            self.middle[g] = float(times[g].mean())

    def spots(self, offsets: np.ndarray, rates: np.ndarray, pixel: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """For [trial, night, axis] of orbits, and rates and pixels [trial, axis]; pixels count from the reference."""
        rates, pixel = rates[:, None], pixel[:, None] + stack.HALF
        coarse = np.rint(rates / stack.GROUP_RATE) * stack.GROUP_RATE
        first = offsets + coarse * (self.times - self.middle)[:, None] + self.half - stack.HALF - self.reach
        then = self.reach + rates * (self.middle - stack.T0)[:, None]
        cell = np.rint(first / stack.COARSE) + np.rint(then / stack.COARSE) + pixel // stack.COARSE
        found = np.rint(first) + np.rint(then) + pixel - self.half, cell * stack.COARSE - self.half
        return found[0].astype(int), found[1].astype(int)


def summed(maps: np.ndarray, spots: tuple[np.ndarray, np.ndarray], least: float) -> np.ndarray:
    """S of each trial on nightly maps [(numerator, weight), night, row, column], read at places counted from their
    middles; 0 where the weight is too small."""
    k, middle, c = np.arange(maps.shape[1]), maps.shape[2] // 2, stack.COARSE
    pooled = sliding_window_view(maps[1], (c, c), axis=(1, 2)).mean((-2, -1))
    top, weight = (
        m[k, at[..., 1] + middle, at[..., 0] + middle].sum(-1) for m, at in zip((maps[0], pooled), spots, strict=True)
    )
    return np.asarray(np.divide(top, np.sqrt(np.maximum(weight, 1e-30)), out=np.zeros_like(top), where=weight > least))


class Place:
    """A place with its images grouped into the nights of the stack, and the trials of its search."""

    def __init__(self, label: str, store: Path, binned: dict[str, Path], held: dict[str, Any]) -> None:
        self.frames, self.geo = store / label / "frames", driver.geometry(label, store, binned)
        self.rows = stack.load_rows(self.geo, "forward")
        self.stamps = np.array([float(r["btjd"]) for r in self.rows])
        self.centers = self.geo.ground(self.geo.reference, self.stamps)
        spread = np.abs(self.geo.family(self.stamps)[2] - self.centers).max((0, 2))
        # the half-widths of ztf_second_stage_tail.dated_maps, whose cuts the noise blocks count from
        self.halves = [
            int(stack.HALF + stack.RATE * abs(t - stack.T0) + s + 12) for t, s in zip(self.stamps, spread, strict=True)
        ]
        groups = [[i for i in g if held["images"][i] > 0] for g in stack.nights_of(self.rows)]
        self.nights = [g for g in groups if g]
        self.times = np.array(held["times"])
        if len(self.nights) != len(self.times):
            raise SystemExit(f"the nights of {label} are not those of its maps")
        self.trials = Trials(self.times, held["half"])
        self.reference = self.geo.ground(self.geo.reference, self.times)
        _, self.kept, paths = self.geo.family(self.times)
        self.offsets = paths - self.reference

    def track(self, body: Body, times: np.ndarray) -> np.ndarray:
        """The places of a body in the plane over the times."""
        state, at, rate, _ = body
        out: np.ndarray = self.geo.ground(state, times) + at + np.outer(times - stack.T0, rate)
        return out

    def middles(self, body: Body) -> np.ndarray:
        """The pixel of each night's map nearest the body, from the middle of the map."""
        return np.asarray(np.rint(self.track(body, self.times) - self.reference))

    def maps(self, bodies: list[Body]) -> np.ndarray:
        """The nightly patches along each body's track, [body, (numerator, weight), night, row, column], undivided."""
        corner = (self.geo.n0, self.geo.east, self.geo.north)
        night = {i: n for n, g in enumerate(self.nights) for i in g}
        tracks, middles = [self.track(b, self.stamps) for b in bodies], [self.middles(b) for b in bodies]
        tasks = [
            (self.frames, self.rows[i], corner, self.centers[i], self.halves[i])
            + ([(m[n], (t[i], b[3])) for t, m, b in zip(tracks, middles, bodies, strict=True)],)
            for i, n in night.items()
        ]
        out = np.zeros((len(bodies), 2, len(self.nights), SIDE, SIDE), np.float32)
        # some images at a time, so that no more than a pool's worth of patches is held
        for start in range(0, len(tasks), 24):
            found = parallel.ordered_map(patches, tasks[start : start + 24], min_items=2)
            for n, some in zip(list(night.values())[start : start + 24], found, strict=True):
                if some is not None:
                    out[:, :, n] += some
        return out

    def near(self, body: Body) -> tuple[np.ndarray, np.ndarray]:
        """Where the trials that stay near a body read, counted from the middles of its patches."""
        _, at, rate, _ = body
        dt, axis = self.times - stack.T0, self.trials.rates
        path = self.track(body, self.times) - self.reference
        gap = self.offsets - path + at
        fit = -np.einsum("t,ktj->kj", dt, gap) / (dt @ dt)
        steps = np.arange(-TURN, TURN + 1)
        turned = np.stack(np.meshgrid(steps, steps, indexing="ij"), -1).reshape(-1, 2)
        index = np.rint((fit - axis[0]) / stack.RATE_STEP).astype(int)[:, None] + turned
        orbit, which = np.nonzero(((index >= 0) & (index < len(axis))).all(-1))
        rates = axis[index[orbit, which]]
        x, y = (np.arange(math.ceil(c - CLOSE), math.floor(c + CLOSE) + 1) for c in at)
        pixels = np.array([(p, q) for p in x for q in y if math.hypot(p - at[0], q - at[1]) <= CLOSE])
        middles = self.middles(body)
        tops, weights = [], []
        for pixel in pixels:
            top, weight = self.trials.spots(self.offsets[orbit], rates, np.broadcast_to(pixel, rates.shape))
            close = np.abs(top - path).max((1, 2)) <= STRAY
            tops.append(top[close] - middles)
            weights.append(weight[close] - middles)
        return np.concatenate(tops).astype(int), np.concatenate(weights).astype(int)

    def scores(self, bodies: list[Body], held: dict[str, Any]) -> list[float]:
        """The largest S of the trials near each body, with the factors and the least weight of these maps."""
        divide = np.maximum(np.array(held["spread"]), 1.0) ** 2
        maps = self.maps(bodies) / divide[:, None, None].astype(np.float32)
        out = []
        for body, own in zip(bodies, maps, strict=True):
            spots = self.near(body)
            out.append(float(summed(own, spots, held["least"]).max(initial=0.0)) if len(spots[0]) else 0.0)
        return out


def drawn(geo: Any, magnitude: float, home: bool) -> list[Body]:
    """Bodies in their null cells, or each moved to the target's."""
    found = stack.bodies_for(geo, magnitude)
    return [(s, o + (0.0 if home else np.array(cell)), r, magnitude) for cell, o, r, s in found]


def bodies_stage(binned: dict[str, Path], store: Path, work: Path, labels: list[str]) -> None:
    for label in labels:
        path = work / f"{label}-bodies.json"
        if path.exists():
            continue
        out = []
        with driver.once():
            bare = json.loads((work / f"{label}-None.json").read_text())
            place = Place(label, store, binned, bare)
            for magnitude in driver.BODIES:
                sets = {}
                if label in read.sample():
                    crowd = json.loads((work / f"{label}-{magnitude}.json").read_text())
                    sets["control"] = place.scores(drawn(place.geo, magnitude, False), crowd)
                with mock.patch.object(stack, "SEED", SKY_SEED):
                    for sky, home in (("null", False), ("target", True)):
                        sets[sky] = place.scores(drawn(place.geo, magnitude, home), bare)
                out += [{"place": label, "r": magnitude, "sky": s, "largest_S": v} for s, v in sets.items()]
                print(label, magnitude, {s: round(float(np.median(v)), 2) for s, v in sets.items()}, flush=True)
        path.write_text(json.dumps(out))


def gather(work: Path) -> None:
    rows = [r for p in places() for r in json.loads((work / f"{p}-bodies.json").read_text())]
    rows = [r | {"largest_S": " ".join(f"{v:.3f}" for v in r["largest_S"])} for r in rows]
    depth.write(CONTROL, [r for r in rows if r["sky"] == "control"])
    depth.write(FRESH, [r for r in rows if r["sky"] != "control"])


def on_maps(maps: np.ndarray, there: np.ndarray) -> np.ndarray:
    """What each night's map [numerator or weight, night, row, column] holds at its (column, row); 0 off the map."""
    inside = ((there >= 0) & (there < maps.shape[2])).all(1)
    column, row = np.where(inside[:, None], there, 0).T
    return np.asarray(np.where(inside, maps[:, np.arange(len(there)), row, column], 0.0))


def other_nights(maps: np.ndarray, track: np.ndarray, reference: np.ndarray, n: int, half: int) -> np.ndarray:
    """What the other nights hold at the place of the track on night n, where the track itself is over APART off."""
    there = np.rint(track[n] - reference).astype(int) + half
    return np.asarray(on_maps(maps, there)[:, np.hypot(*(track - track[n]).T) > APART].sum(1))


def without_sky(rows: list[dict[str, str]]) -> float:
    """S of a cell when each night gives up the flux that the other nights show at its place."""
    top, weight, held, other = (
        np.array([float(r[k]) for r in rows]) for k in ("top", "weight", "fixed_top", "fixed_weight")
    )
    seen = other > 0
    share = np.where(seen, weight / np.where(seen, other, 1.0), 0.0)
    return float((top - share * held).sum() / math.sqrt((weight + share * weight).sum()))


def cells_stage(binned: dict[str, Path], store: Path) -> None:
    out = []
    for label, cell in HIGH:
        rows = checks.read(store / label / "place-cells.tsv")
        found = next(r for r in rows if (float(r["cell_x"]), float(r["cell_y"])) == cell)
        with driver.once():
            geo = driver.geometry(label, store, binned)
            held, facts = whole_maps(geo, store / label)
            times = held["times"]
            reference = geo.ground(geo.reference, times)
            _, kept, paths = geo.family(times)
        distance, radial = float(found["distance_au"]), float(found["radial_au_day"])
        same = [k for k, s in enumerate(kept) if abs(s[4] - distance) < 6e-3 and abs(s[5] - radial) < 1e-6]
        if len(same) != 1:
            raise SystemExit(f"{len(same)} orbits of {label} are that of its cell")
        rate, pixel = (
            np.array([[float(found[a]), float(found[b])]]) for a, b in (("rate_east", "rate_north"), ("x", "y"))
        )
        spots = Trials(times, facts["half"]).spots((paths - reference)[same], rate, pixel)
        maps, k, half = np.stack([held["top"], held["weight"]]), np.arange(len(times)), facts["half"]
        total = float(summed(maps, spots, facts["least"])[0])
        own = maps[:, k, spots[0][0, :, 1] + half, spots[0][0, :, 0] + half]
        strongest = int(own[0].argmax())
        there = np.rint(spots[0][0, strongest] + reference[strongest] - reference).astype(int) + half
        sky = on_maps(maps, there)
        fixed = [other_nights(maps, spots[0][0] + reference, reference, int(n), half) for n in k]
        for n, t in enumerate(times):
            values = {"top": own[0, n], "weight": own[1, n], "sky_top": sky[0, n], "sky_weight": sky[1, n]}
            values |= {"fixed_top": fixed[n][0], "fixed_weight": fixed[n][1]}
            entry = {"place": label, "stack_S": found["largest_S"], "S": f"{total:.3f}", "night": f"{t:.3f}"}
            out.append(entry | {name: f"{v:.6g}" for name, v in values.items()})
        print(label, f"S {total:.3f} where the stack has {found['largest_S']}", flush=True)
    depth.write(CELLS, out)


def name_of(rows: list[dict[str, str]]) -> tuple[str, str]:
    """The class of a null cell by the record, and the numbers it stands on."""
    top, weight, sky_top, sky_weight = (
        np.array([float(r[k]) for r in rows]) for k in ("top", "weight", "sky_top", "sky_weight")
    )
    total, parts = top.sum() / math.sqrt(weight.sum()), top / math.sqrt(weight.sum())
    k = int(parts.argmax())
    others = np.arange(len(rows)) != k
    fixed = sky_top[others].sum() / math.sqrt(max(sky_weight[others].sum(), 1e-300))
    covered = int((sky_weight[others] > 0).sum())
    seen, flux = weight > 0, top.sum() / weight.sum()
    chi, free = float(((top - flux * weight)[seen] ** 2 / weight[seen]).sum()), int(seen.sum()) - 1
    text = f"S {total:.2f} (stack {rows[0]['stack_S']}), night {rows[k]['night']} gives {parts[k]:.2f}, "
    text += f"without it {top[others].sum() / math.sqrt(weight[others].sum()):.2f}, "
    text += f"its sky on {covered} other nights {fixed:+.2f}, chi-square {chi:.1f} for {free}"
    if parts[k] > total / 2:
        return "one night", text
    if abs(fixed) >= 4:
        return "fixed sky", text
    return ("steady" if abs(chi - free) <= 3 * math.sqrt(2 * free) else "unexplained"), text


def report_text() -> str:
    found: dict[tuple[str, float, str], np.ndarray] = {
        (r["place"], float(r["r"]), r["sky"]): np.array(r["largest_S"].split(), float)
        for path in (CONTROL, FRESH)
        for r in checks.read(path)
    }
    whole = {(r["place"], float(r["r"])): np.array(r["largest_S"].split(), float) for r in checks.read(read.FOUND)}
    nulls = read.judged()
    level = read.level_bar(nulls.pool, read.FAMILY / len(read.new_places()))
    bars = {p: statistics.fmean(nulls.scores[p]) + level * statistics.stdev(nulls.scores[p]) for p in places()}
    passed = {k: float((v > bars[k[0]]).mean()) for k, v in found.items()}

    gaps = [found[(*k, "control")] - v for k, v in whole.items()]
    shares = [abs(passed[(*k, "control")] - float((v > bars[k[0]]).mean())) for k, v in whole.items()]
    middle = float(np.median(np.concatenate(gaps)))
    mean = abs(
        statistics.fmean(passed[(*k, "control")] for k in whole)
        - statistics.fmean(float((v > bars[k[0]]).mean()) for k, v in whole.items())
    )
    stands = abs(middle) <= 0.3 and mean <= 0.05
    text = [
        f"control on {len(whole)} sets: median difference in S {middle:+.3f}, shares over all sets differ by {mean:.4f}"
    ]
    text[0] += f", by {max(shares):.3f} at most in one set; {'it stands' if stands else 'it FAILS'}"
    text.append("place, bar, metadata limit there, half recovery in the null cells and on the target's sky")
    text.append("  and the shares over the bar at r 21.4, 21.8 and 22.2, null cells / target")
    halves: dict[str, float | None] = {}
    limits: dict[str, float] = {}
    for p in places():
        row = read.row_of(p, "depth-{}.tsv")
        limits[p] = float(row["limit_r"]) - 2.5 * math.log10(bars[p] / 5)
        by = {s: {m: passed[p, m, s] for m in driver.BODIES} for s in ("null", "target")}
        half = {s: read.half_found(v) for s, v in by.items()}
        halves[p] = half["null"]
        shown = [
            f"{half[s]:.2f}" if half[s] is not None else ("fainter" if by[s][22.2] > 0.5 else "brighter") for s in by
        ]
        sets = ", ".join(f"{by['null'][m]:.2f}/{by['target'][m]:.2f}" for m in driver.BODIES)
        text.append(f"  {p} {bars[p]:.2f} {limits[p]:.2f} {shown[0]} {shown[1]}; {sets}")
    deeper = [p for p in WIDE if (halves[p] or (99.0 if passed[p, 22.2, "null"] > 0.5 else 0.0)) > limits[p]]
    common = {p: float((found[p, 21.4, "null"] > 10.4).mean()) for p in WIDE}
    own = {p: passed[p, 21.4, "null"] for p in WIDE}
    every = {s: statistics.fmean(v for k, v in passed.items() if k[2] == s) for s in ("null", "target")}
    apart = [p for p in places() if abs(passed[p, 21.8, "null"] - passed[p, 21.8, "target"]) > 0.15]
    gaps_by_place = [
        statistics.fmean(passed[p, m, "target"] - passed[p, m, "null"] for m in driver.BODIES) for p in places()
    ]
    error = statistics.stdev(gaps_by_place) / math.sqrt(len(gaps_by_place))
    cells = checks.read(CELLS)
    named = {label: name_of([r for r in cells if r["place"] == label]) for label, _ in HIGH}
    text += [f"null cell of {p}: {name}; {why}" for p, (name, why) in named.items()]
    for p, _ in HIGH:
        rest = without_sky([r for r in cells if r["place"] == p])
        mean, spread = statistics.fmean(nulls.scores[p]), statistics.stdev(nulls.scores[p])
        text.append(
            f"  {p} without the sky that other nights show at each night's place: S {rest:.2f}, where the null cells "
            f"have {mean:.2f} with a spread of {spread:.2f}"
        )
    verdicts = [
        ("Z-1", len(deeper) >= 3, f"{len(deeper)} of 5 deeper than the metadata: {', '.join(deeper) or 'none'}"),
        (
            "Z-2",
            min(common.values()) >= 0.9 and sum(v < 0.9 for v in own.values()) >= 3,
            "over 10.4 and over their own bar at r 21.4: "
            + ", ".join(f"{p} {common[p]:.2f} {own[p]:.2f}" for p in WIDE),
        ),
        (
            "Z-3",
            abs(every["null"] - every["target"]) <= 0.05 and len(apart) <= 2,
            f"{every['null']:.4f} in null cells, {every['target']:.4f} at targets, error {error:.4f}; "
            f"over 0.15 apart at r 21.8: {', '.join(apart) or 'none'}",
        ),
        ("Z-4", all(n != "steady" for n, _ in named.values()), ", ".join(n for n, _ in named.values())),
    ]
    text += [f"{n} {('holds' if good else 'fails') if stands else 'is not read'}: {what}" for n, good, what in verdicts]
    return "\n".join(text) + "\n"


def main(argv: list[str]) -> int:
    if argv == ["report"]:
        TEXT.write_text(report_text())
        print(TEXT.read_text(), end="")
        return 0
    if argv == ["report", "--check"]:
        same = TEXT.read_text() == report_text()
        print("the retained text" if same else "NOT the retained text")
        return int(not same)
    if len(argv) == 2 and argv[0] == "gather":
        gather(Path(argv[1]))
        return 0
    if len(argv) >= 4 and argv[0] in ("nights", "bodies", "cells"):
        binned, store = {"ccd3": Path(argv[1]), "ccd4": Path(argv[2])}, Path(argv[3])
        if argv[0] == "cells":
            cells_stage(binned, store)
            return 0
        if len(argv) > 4:
            work = Path(argv[4])
            work.mkdir(parents=True, exist_ok=True)
            (nights_stage if argv[0] == "nights" else bodies_stage)(binned, store, work, argv[5:] or places())
            return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
