"""The depth of the ZTF stacks on the sky of their targets and at the places of the widest nulls, body by body.

Usage: ztf_second_stage_sky.py nights BINNED3 BINNED4 STORE WORK
       ztf_second_stage_sky.py bodies BINNED3 BINNED4 STORE WORK
       ztf_second_stage_sky.py cells BINNED3 BINNED4 STORE WORK
       ztf_second_stage_sky.py report [--check]

nights  the factor by which the stack divides each night of a place, from its whole maps; one file a place in WORK
bodies  the 64 registered bodies of each place and magnitude, each alone in the images: once in its null cell and once
        moved to the target's; writes ztf-second-stage/sky-bodies.tsv
cells   the two null cells above the pooled bar, night by night along the trial that gave them, and the sky each night
        reads there on all the others; writes ztf-second-stage/sky-cells.tsv
report  the reading; writes ztf-second-stage/sky.txt, or with --check compares it

A body changes an image within some 40 pixels of itself. So each is planted in a patch about its own track, filtered as
frame_maps of the stack does, and read along the trials that stay near it. ztf_second_stage_read.py holds the scores
that the whole stack gave the same bodies at nine places. The record is PREDICTIONS-ztf-second-stage-sky.md.
"""

from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_depth as depth  # noqa: E402
import ztf_second_stage_read as read  # noqa: E402
import ztf_second_stage_stack as driver  # noqa: E402
from scipy.ndimage import map_coordinates  # noqa: E402
from scipy.signal import fftconvolve  # noqa: E402

import parallel  # noqa: E402

BODIES, CELLS, TEXT = (depth.TABLES / name for name in ("sky-bodies.tsv", "sky-cells.tsv", "sky.txt"))
WIDE = ("ccd3-002", "ccd3-004", "ccd3-027", "ccd4-025", "ccd4-039")  # the null cells scatter most there
HIGH = (("ccd3-017", (-288.0, -288.0)), ("ccd3-001", (144.0, -288.0)))  # the two null cells above the pooled bar
HALF = 24  # arcsec from a body to the edge of its patch
CLOSE = 3.0  # arcsec from a body within which its score is read, as in the stack
STRAY = 8.0  # arcsec a trial may run from the body
TURN = 3  # steps of the rate axis on either side of the rate that fits an orbit to the body
HOME = (0.0, 0.0)


def places() -> list[str]:
    return [*read.sample(), *WIDE]


class Image:
    """One cutout with its PSF, opened once for all the bodies planted in it, one at a time."""

    def __init__(self, store: Path, row: dict[str, str], corner: Any) -> None:
        _, (image, psf) = stack.names(row)
        with warnings.catch_warnings(), stack.fits.open(store / image) as hdus:
            warnings.simplefilter("ignore", stack.FITSFixedWarning)
            hdu = next(h for h in hdus if h.data is not None and h.data.ndim == 2)
            self.data, self.wcs = driver.without_fill(hdu.data).astype(np.float64), stack.WCS(hdu.header)
            zero = float(hdu.header["MAGZP"])
        kernel = np.clip(stack.fits.getdata(store / psf).astype(np.float64), 0.0, None)
        self.psf, self.corner = kernel / kernel.sum(), corner
        self.color = stack.G_MINUS_R if row["filtercode"] == "zg" else 0.0
        self.zero, self.scale = zero, 10.0 ** (-0.4 * (22.5 + self.color - zero))

    def patch(self, center: np.ndarray, bodies: list[tuple[Any, float]], half: int = HALF) -> tuple[Any, Any] | None:
        """Numerator and weight of the matched filter about a place of the plane: frame_maps of the stack, whose bits
        it has, on an image already open."""
        axis = np.arange(-half, half + 1.0)
        knots = np.linspace(-half, half, 2 * half // 32 + 1)
        gy, gx = np.meshgrid(knots, knots, indexing="ij")
        ra, dec = stack.plane_radec(self.corner, np.stack([gx + center[0], gy + center[1]], -1))
        px, py = self.wcs.all_world2pix(ra.ravel(), dec.ravel(), 0)
        place = np.stack(np.meshgrid(*(2 * [(axis + half) / (knots[1] - knots[0])]), indexing="ij"))
        px, py = (map_coordinates(p.reshape(gx.shape), place, order=1) for p in (px, py))
        x0, x1 = max(int(px.min()) - 40, 0), min(int(px.max()) + 41, self.data.shape[1])
        y0, y1 = max(int(py.min()) - 40, 0), min(int(py.max()) + 41, self.data.shape[0])
        if x1 - x0 < 3 * stack.BLOCK or y1 - y0 < 3 * stack.BLOCK:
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
        where = np.stack([py - y0, px - x0])
        out = [map_coordinates(m, where, order=k, cval=0.0).astype(np.float32) for m, k in ((top, 3), (weight, 1))]
        finite = scatter[np.isfinite(scatter)]
        typical = np.median(finite) if finite.size else np.inf
        empty = out[1] <= 1e-3 * self.scale**2 * (self.psf**2).sum() / typical**2
        for m in out:
            m[empty] = 0.0
        return out[0], out[1]


def patches(task: tuple[Path, dict[str, str], Any, list[tuple[np.ndarray, float | None]]]) -> np.ndarray | None:
    """The patches of one image, [body, (numerator, weight), row, column], each with its own body alone."""
    store, row, corner, wanted = task
    if not read.stacked(store, row):
        return None
    image = Image(store, row, corner)
    out = np.zeros((len(wanted), 2, 2 * HALF + 1, 2 * HALF + 1), np.float32)
    for k, (center, magnitude) in enumerate(wanted):
        found = image.patch(center, [] if magnitude is None else [(center, magnitude)])
        if found is not None:
            out[k] = found
    return out


def nights_stage(binned: dict[str, Path], store: Path, work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    for label in dict.fromkeys([*places(), *(p for p, _ in HIGH)]):
        path = work / f"{label}.json"
        if path.exists():
            continue
        factors: list[float] = []
        shares: list[float] = []

        def spread(top: Any, weight: Any, factors: list[float] = factors, plain: Any = stack.spread_of) -> float:
            factors.append(plain(top, weight))
            return factors[-1]

        with driver.once():
            geo = driver.geometry(label, store, binned)
            with driver.stage(geo, store / label):
                made = stack.all_maps

                def kept(tasks: list[Any], shares: list[float] = shares, made: Any = made) -> Any:
                    maps = made(tasks)
                    shares.extend(0.0 if m is None else float(m[2]) for m in maps)
                    return maps

                maps = store / label / "sky-maps.npz"
                with (
                    mock.patch.object(stack, "spread_of", spread),
                    mock.patch.object(stack, "all_maps", kept),
                    mock.patch.object(stack, "tag", lambda geo, args: "sky"),
                ):
                    driver.in_memory(maps)
                    stack.prepare_stage(geo, driver.options())
                times = np.load(maps)["times"].tolist()
                driver.drop(maps)
        path.write_text(json.dumps({"spread": factors, "images": shares, "times": times}))
        print(label, len(times), "nights, widest", f"{max(factors):.2f}", flush=True)


class Place:
    """A place with its images grouped into the nights of the stack and the factor of each night."""

    def __init__(self, label: str, store: Path, binned: dict[str, Path], work: Path) -> None:
        held = json.loads((work / f"{label}.json").read_text())
        self.label, self.frames = label, store / label / "frames"
        self.geo = driver.geometry(label, store, binned)
        self.rows = stack.load_rows(self.geo, "forward")
        self.stamps = np.array([float(r["btjd"]) for r in self.rows])
        groups = [[i for i in g if held["images"][i] > 0] for g in stack.nights_of(self.rows)]
        self.nights = [g for g in groups if g]
        self.times = np.array(held["times"])
        self.divide = np.maximum(np.array(held["spread"]), 1.0) ** 2
        if not len(self.nights) == len(self.times) == len(self.divide):
            raise SystemExit(f"the nights of {label} are not those of its maps")
        self.reference = self.geo.ground(self.geo.reference, self.times)
        _, self.kept, paths = self.geo.family(self.times)
        self.offsets = paths - self.reference

    def track(self, state: Any, at: np.ndarray, rate: np.ndarray, times: np.ndarray) -> np.ndarray:
        """The places of a body in the plane over the times."""
        out: np.ndarray = self.geo.ground(state, times) + at + np.outer(times - stack.T0, rate)
        return out

    def maps(self, wanted: list[tuple[Any, np.ndarray, np.ndarray, float | None]]) -> np.ndarray:
        """The nightly patches along each body's track, [body, (numerator, weight), night, row, column]."""
        corner = (self.geo.n0, self.geo.east, self.geo.north)
        tracks = [self.track(state, at, rate, self.stamps) for state, at, rate, _ in wanted]
        tasks = [
            (self.frames, r, corner, [(t[i], w[3]) for t, w in zip(tracks, wanted, strict=True)])
            for i, r in enumerate(self.rows)
        ]
        side = 2 * HALF + 1
        out = np.zeros((len(wanted), 2, len(self.nights), side, side), np.float32)
        night = {i: n for n, g in enumerate(self.nights) for i in g}
        # an image at a time, so that no more than a pool's worth of patches is held
        for start in range(0, len(tasks), 24):
            for i, found in enumerate(parallel.ordered_map(patches, tasks[start : start + 24], min_items=2), start):
                if found is not None and i in night:
                    out[:, :, night[i]] += found / self.divide[night[i]]
        return out

    def trials(self, state: Any, at: np.ndarray, rate: np.ndarray) -> np.ndarray:
        """How far the trials that stay near a body run from it over the nights, [trial, night, axis]."""
        dt, axis = self.times - stack.T0, stack.rate_axis()
        gap = self.offsets - (self.geo.ground(state, self.times) - self.reference) - np.outer(dt, rate)
        fit = np.einsum("t,ktj->kj", dt, gap) / (dt @ dt)
        near = np.rint((-fit - axis[0]) / stack.RATE_STEP).astype(int)
        steps = np.arange(-TURN, TURN + 1)
        out = []
        for k, (i, j) in enumerate(near):
            for a in steps[(steps + i >= 0) & (steps + i < len(axis))] + i:
                for b in steps[(steps + j >= 0) & (steps + j < len(axis))] + j:
                    out.append(gap[k] + np.outer(dt, [axis[a], axis[b]]))
        found = np.array(out).reshape(-1, len(dt), 2)
        # the places tried are whole arcsec about the reference path, and the body lies between them
        x, y = (np.arange(math.ceil(c - CLOSE), math.floor(c + CLOSE) + 1) for c in at)
        spots = np.array([(p, q) for p in x for q in y if math.hypot(p - at[0], q - at[1]) <= CLOSE]) - at
        every = (found[:, None] + spots[None, :, None]).reshape(-1, len(dt), 2)
        return np.asarray(every[np.abs(every).max((1, 2)) <= STRAY])


def best_along(maps: np.ndarray, tracks: np.ndarray) -> float:
    """The largest S of the trials on the nightly patches of one body; 0 where no trial is near or holds weight."""
    if not len(tracks):
        return 0.0
    at = np.rint(tracks).astype(int) + HALF
    k = np.arange(maps.shape[1])
    top, weight = (m[k, at[..., 1], at[..., 0]].sum(1) for m in maps)
    good = weight > 0
    return float(max((top[good] / np.sqrt(weight[good])).max(initial=0.0), 0.0))


def bodies_stage(binned: dict[str, Path], store: Path, work: Path) -> None:
    out = []
    for label in places():
        with driver.once():
            place = Place(label, store, binned, work)
            for magnitude in driver.BODIES:
                drawn = stack.bodies_for(place.geo, magnitude)
                sites = [(np.array(c) + o, o) for c, o, _, _ in drawn]
                wanted = [(s, at, r, magnitude) for (_, _, r, s), pair in zip(drawn, sites, strict=True) for at in pair]
                maps = place.maps(wanted)
                found = [best_along(m, place.trials(s, at, r)) for m, (s, at, r, _) in zip(maps, wanted, strict=True)]
                for name, scores in (("null", found[::2]), ("target", found[1::2])):
                    text = " ".join(f"{v:.3f}" for v in scores)
                    out.append({"place": label, "r": magnitude, "sky": name, "largest_S": text})
                print(label, magnitude, *(f"{np.median(found[k::2]):.2f}" for k in (0, 1)), flush=True)
    depth.write(BODIES, out)


def main(argv: list[str]) -> int:
    stages = {"nights": nights_stage, "bodies": bodies_stage}
    if len(argv) == 5 and argv[0] in stages:
        stages[argv[0]]({"ccd3": Path(argv[1]), "ccd4": Path(argv[2])}, Path(argv[3]), Path(argv[4]))
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
