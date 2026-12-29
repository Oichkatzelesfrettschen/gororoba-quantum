"""Stack the fetched ZTF cutouts of admitted TESS places, the card on one place while the processor prepares the next.

Usage: ztf_second_stage_stack.py nulls BINNED3 BINNED4 STORE CCD-NNN...
       ztf_second_stage_stack.py bodies BINNED3 BINNED4 STORE CCD-NNN...
       ztf_second_stage_stack.py replay BINNED3 WORK

nulls   the maps and the search of each place, from STORE/CCD-NNN as ztf_second_stage_fetch.py leaves it; writes its
        place-cells.tsv and place-best.npz there. The target's cell stays withheld: its score is written nowhere
bodies  the same with 64 injected bodies in the null cells, once at each magnitude of BODIES; place-injectM-bodies.tsv
replay  the body of CCD 3 from its retained images in WORK, a folder with frames, target-frames.csv and
        tess-vectors.json, against the tracked ztf-second-stage/tail-dated.tsv

The arithmetic is that of blind_s19_ccd3_ztf_stack.py. Four things around it differ, and none changes a number: the
search is orbit_scan.scan, the orbit family is covered by orbit_family.cover from refits made once a place, each image's
map reaches as far as its cutout, and pixels the archive masked, which its cutouts return as numbers, are masked
again. Two rules differ for a place: every night is divided by the spread its own map shows where that is above 1, and
the cell of the target is withheld.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import multiprocessing
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_checks as checks  # noqa: E402
import ztf_second_stage_depth as depth  # noqa: E402
import ztf_second_stage_fetch as fetch  # noqa: E402
import ztf_second_stage_tail as tail  # noqa: E402

import parallel  # noqa: E402
from tess import orbit_family, orbit_scan, reuse  # noqa: E402

BODIES = (21.4, 21.8, 22.2)
FILL_WIDTH, FILL_GAP = 0.51, 4.49
# half-width in arcsec of the grid that holds the target's disc of 24; an even number of weight blocks inside the whole
# grid's 320, so that an index halfway between two blocks rounds to the same one in both
HOME = 40

SHARED = Path("/dev/shm")  # noqa: S108

Job = tuple[str, float | None]


def once_a_time(function: Any) -> Any:
    """The function of an array of times, computed once for each array."""
    held: dict[tuple[Any, ...], np.ndarray] = {}

    def cached(times: Any) -> np.ndarray:
        times = np.asarray(times)
        key = (times.shape, times.dtype.str, times.tobytes())
        if key not in held:
            held[key] = function(times)
            held[key].flags.writeable = False
        return held[key]

    return cached


def path(self: Any, state: Any, times: Any, observer: np.ndarray, plain: Any = stack.Geometry.path) -> np.ndarray:
    """Geometry.path for one orbit or a table of them, [orbit, time, axis]; the same arithmetic in the same order.

    Least of nine runs on a Ryzen 5 5600X3D for 1,827 orbits at 323 times: 0.05 s, and 0.07 s one orbit at a time. A warm
    pool of processes takes 0.4 s for 1,395 orbits, most of it spent on moving the arrays."""
    if np.ndim(state) == 1:
        alone: np.ndarray = plain(self, state, times, observer)
        return alone
    dt = (np.asarray(times) - stack.T0)[:, None]
    starts, drifts, pulls = [], [], []
    for x, y, ve, vn, d, vr in state:
        n = self.n0 + (x * self.east + y * self.north) / stack.AS
        n /= np.linalg.norm(n)
        starts.append(self.tess0 + d * n)
        drifts.append(ve * self.east + vn * self.north + vr * n)
        pulls.append(-stack.GM * starts[-1] / np.linalg.norm(starts[-1]) ** 3)
    start, drift, pull = (np.array(v)[:, None] for v in (starts, drifts, pulls))
    many: np.ndarray = self.plane(start + drift * dt + 0.5 * pull * dt * dt - observer)
    return many


# the refits of each geometry, by its field and folder; the process that makes the maps hands them to the search
REFITS: dict[tuple[str, str], list[Any]] = {}


def family(self: Any, times: np.ndarray, reverse: bool = False) -> Any:
    """Geometry.family with its refits made once a place and its cover compiled; the same orbits and paths."""
    key = (self.field, str(self.work))
    if key not in REFITS:
        tasks = [(self, d) for d in np.arange(self.near, self.far + 0.01, self.step)]
        REFITS[key] = [s for row in parallel.ordered_map(stack.members_at, tasks, min_items=2) for s in row]
    states = REFITS[key]
    if reverse:
        raise ValueError("the places are searched on their forward tracks alone")
    paths = self.ground(np.array(states), times)
    # the bounds of Geometry.family: 1 arcsec of shift, 4 arcsec of rate over the half-window
    kept = orbit_family.cover(paths, np.asarray(times) - stack.T0, 1.0, 4.0 / stack.WINDOW, stack.TOLERANCE)
    return states, [states[k] for k in kept], paths[kept]


@contextmanager
def once() -> Iterator[None]:
    """The position of the Earth held for each set of times, the refits for each place; dropped at the end."""
    with (
        mock.patch.object(stack, "palomar", once_a_time(stack.palomar)),
        mock.patch.object(stack.Geometry, "path", path),
        mock.patch.object(stack.Geometry, "family", family),
    ):
        try:
            yield
        finally:
            REFITS.clear()


def noise_map(data: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """noise_map of the stack, its medians read from sorted blocks and not one block at a time; the same bits."""
    size = stack.BLOCK
    ny, nx = (s // size * size for s in data.shape)
    cut = data[:ny, :nx].reshape(ny // size, size, nx // size, size).swapaxes(1, 2)
    blocks = cut.reshape(ny // size, nx // size, -1)
    count = (~np.isnan(blocks)).sum(2)

    def middle_of(values: np.ndarray) -> np.ndarray:
        ranked = np.sort(values, 2)  # NaN goes last
        low, high = (
            np.take_along_axis(ranked, k[..., None], 2)[..., 0] for k in (np.maximum(count - 1, 0) // 2, count // 2)
        )
        return np.where(count > 0, (low + high) / 2, np.nan)

    middle = middle_of(blocks)
    scatter = 1.4826 * middle_of(np.abs(blocks - middle[..., None]))
    with np.errstate(invalid="ignore"):
        scatter[~np.isfinite(scatter) | (scatter <= 0) | (np.isfinite(blocks).mean(2) < 0.5)] = np.inf
    middle[~np.isfinite(middle)] = 0.0
    y = np.minimum(np.arange(data.shape[0]) // size, ny // size - 1)
    x = np.minimum(np.arange(data.shape[1]) // size, nx // size - 1)
    return middle[np.ix_(y, x)], scatter[np.ix_(y, x)]


def scan(top: Any, weight: Any, times: Any, offsets: Any, rates: Any) -> tuple[np.ndarray, np.ndarray]:
    grid = orbit_scan.Grid(stack.HALF, stack.WINDOW, stack.T0, stack.GROUP_DAYS, stack.GROUP_RATE, stack.COARSE)
    return orbit_scan.scan(top, weight, times, offsets, rates, grid)


def without_fill(data: np.ndarray) -> np.ndarray:
    """The pixels of a cutout, those the archive masked set to NaN; an image that holds NaN is returned as it is.

    A quadrant codes a masked pixel as one integer, ten steps of its scale of 0.5 below the least pixel. The cutout
    service scales that integer as if it were data, so masked pixels fill a band 0.5 wide with 4.5 or more free above
    it. On 100 quadrants decoded the same way the band is the mask, pixel for pixel. A lone lowest pixel with such a gap
    above it is masked too: it lies far outside the clip of the maps."""
    if np.isnan(data).any():
        return data
    band = data <= data.min() + FILL_WIDTH
    # an image no wider than the band holds no sky
    if not band.all() and data[~band].min() - data[band].max() < FILL_GAP:
        return data
    return np.where(band, np.nan, data)


def cutout_maps(task: Any) -> Any:
    """frame_maps of the stack with the masked pixels of a cutout restored; it runs in the workers of the pool."""
    plain = stack.fits.open

    @contextmanager
    def restored(path: Path) -> Iterator[Any]:
        with plain(path) as hdus:
            for h in hdus:
                if h.data is not None and h.data.ndim == 2:
                    h.data = without_fill(h.data)
            yield hdus

    with mock.patch.object(stack.fits, "open", restored), mock.patch.object(stack, "noise_map", noise_map):
        return stack.frame_maps(task)


def cutouts(tasks: list[Any]) -> list[Any]:
    found: list[Any] = reuse.maps(cutout_maps, tasks, stack.map_files)
    return found


@contextmanager
def stage(geo: Any, folder: Path) -> Iterator[None]:
    """The stack's module with the search, the maps by date and the rules of a place; restored at the end."""
    changes = {
        "scan": scan,
        "all_maps": lambda tasks: tail.dated_maps(geo, cutouts, tasks),
        "MEASURED": (*stack.MEASURED, "place"),
        "BLIND": (*stack.BLIND, "place"),
    }
    if not folder.is_dir():
        raise SystemExit(f"{folder} is no folder of a place")
    with mock.patch.multiple(stack, **changes):  # type: ignore[call-overload]
        yield


def options(magnitude: float | None = None, unblind: bool = False) -> argparse.Namespace:
    return argparse.Namespace(reverse=False, inject=magnitude, unblind=unblind)


def geometry(label: str, store: Path, binned: dict[str, Path]) -> Any:
    ccd, number = label.split("-")
    row = checks.read(depth.TABLES / f"places-{ccd}-forward.tsv")[int(number)]
    return fetch.geometry(row, store / label, binned[ccd])


def maps_of(job: Job, store: Path) -> Path:
    return store / job[0] / f"place{'' if job[1] is None else f'-inject{job[1]}'}-maps.npz"


def output(job: Job, store: Path) -> Path:
    """The last file the search of a job writes that this module reads; its presence ends the job."""
    name = maps_of(job, store).name
    return store / job[0] / name.replace("maps.npz", "cells.tsv" if job[1] is None else "bodies.tsv")


def in_memory(maps: Path) -> None:
    """Point the maps file at shared memory where the host has it: it holds up to 0.8 GB and lives for a minute."""
    maps.unlink(missing_ok=True)
    if SHARED.is_dir():
        maps.symlink_to(SHARED / f"{maps.parent.name}-{maps.name}")


def drop(maps: Path) -> None:
    maps.resolve().unlink()
    maps.unlink(missing_ok=True)


def prepare(task: tuple[Job, Path, dict[str, Path]]) -> tuple[float, list[Any]]:
    """The nightly maps of one job, in a process of their own; the seconds they took and the refits of the place."""
    (label, magnitude), store, binned = task
    began = time.time()
    in_memory(maps_of((label, magnitude), store))
    with once():
        geo = geometry(label, store, binned)
        with stage(geo, store / label):
            stack.prepare_stage(geo, options(magnitude))
        return time.time() - began, REFITS[geo.field, str(geo.work)]


def prepared(jobs: list[Job], store: Path, binned: dict[str, Path]) -> Iterator[tuple[Job, float, list[Any]]]:
    """Each job once its maps stand, with its seconds and refits, the next one's in the making; the maps go when the
    caller asks for the next."""
    context = multiprocessing.get_context("spawn")
    with concurrent.futures.ProcessPoolExecutor(1, mp_context=context) as pool:
        # one job ahead and no more, since the maps of a place take up to 0.8 GB of shared memory
        ahead = [pool.submit(prepare, (job, store, binned)) for job in jobs[:1]]
        for k, job in enumerate(jobs):
            spent, refits = ahead.pop().result()
            ahead += [pool.submit(prepare, (following, store, binned)) for following in jobs[k + 1 : k + 2]]
            yield job, spent, refits
            drop(maps_of(job, store))


def search(job: Job, store: Path, binned: dict[str, Path], refits: list[Any]) -> float:
    label, magnitude = job
    began = time.time()
    with once():
        geo = geometry(label, store, binned)
        REFITS[geo.field, str(geo.work)] = refits
        with stage(geo, store / label):
            stack.search_stage(geo, options(magnitude))
    return time.time() - began


def search_stage(jobs: list[Job], store: Path, binned: dict[str, Path]) -> None:
    waiting = [job for job in jobs if not output(job, store).exists()]
    for job, spent, refits in prepared(waiting, store, binned):
        took = search(job, store, binned, refits)
        print(f"{job[0]} {job[1] or 'nulls'}: maps {spent:.0f} s, search {took:.0f} s", flush=True)


def home(geo: Any) -> dict[str, str]:
    """The largest S in the disc of the target's cell and the trial that gave it, from the maps on disk.

    The grid is cut to the disc, so nothing else is searched; its scores have the bits of the whole search."""
    held = np.load(geo.work / f"{geo.field}-maps.npz")
    times, rates = held["times"], stack.rate_axis()
    _, kept, paths = geo.family(times)
    grid = orbit_scan.Grid(HOME, stack.WINDOW, stack.T0, stack.GROUP_DAYS, stack.GROUP_RATE, stack.COARSE)
    offsets = paths - geo.ground(geo.reference, times)
    best, argument = orbit_scan.scan(held["top"], held["weight"], times, offsets, rates, grid)
    x, y = np.meshgrid(*2 * [np.arange(2 * HOME) - HOME])
    best = np.where(np.hypot(x, y) <= stack.RADIUS, best, -np.inf)
    at, count = int(best.argmax()), len(rates)
    names = ("largest_S", "x", "y", "distance_au", "radial_au_day", "rate_east", "rate_north")
    if not np.isfinite(best.flat[at]):
        return dict.fromkeys(names, "-") | {"largest_S": "uncovered"}
    code = int(argument.flat[at])
    state = kept[code // count**2]
    trial = (rates[code % count], rates[code // count % count])
    return {
        "largest_S": f"{best.flat[at]:.3f}",
        "x": str(x.flat[at]),
        "y": str(y.flat[at]),
        "distance_au": f"{state[4]:.2f}",
        "radial_au_day": f"{state[5]:.6f}",
        "rate_east": f"{trial[0]:.2f}",
        "rate_north": f"{trial[1]:.2f}",
    }


def replay_stage(binned: Path, work: Path) -> int:
    folder = work / "replay"
    folder.mkdir(exist_ok=True)
    for name in ("tess-vectors.json", "target-frames.csv", "frames"):
        if not (folder / name).exists():
            (folder / name).symlink_to((work / name).resolve())
    began = time.time()
    with once():
        geo = tail.Moved((0.0, 0.0), folder, binned)
        with stage(geo, folder):
            stack.prepare_stage(geo, options(unblind=True))
            maps = time.time() - began
            stack.search_stage(geo, options(unblind=True))
            alone = home(geo)
    same = (folder / "target-cells.tsv").read_text() == (tail.TABLES / "tail-dated.tsv").read_text()
    whole = next(r for r in checks.read(folder / "target-cells.tsv") if (r["cell_x"], r["cell_y"]) == ("0", "0"))
    same &= alone == {k: whole[k] for k in alone}
    verdict = "every cell, score and orbit is the tracked one" if same else "NOT the tracked table"
    print(f"{verdict}; maps {maps:.0f} s, all {time.time() - began:.0f} s")
    return int(not same)


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "replay":
        return replay_stage(Path(argv[1]), Path(argv[2]))
    if len(argv) < 5 or argv[0] not in ("nulls", "bodies"):
        raise SystemExit(__doc__)
    jobs = [(label, m) for label in argv[4:] for m in ((None,) if argv[0] == "nulls" else BODIES)]
    search_stage(jobs, Path(argv[3]), {"ccd3": Path(argv[1]), "ccd4": Path(argv[2])})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
