"""Stack the fetched ZTF cutouts of admitted TESS places, the card on one place while the processor prepares the next.

Usage: ztf_second_stage_stack.py nulls BINNED3 BINNED4 STORE CCD-NNN...
       ztf_second_stage_stack.py replay BINNED3 WORK

nulls   the maps and the search of each place, from STORE/CCD-NNN as ztf_second_stage_fetch.py leaves it; writes its
        place-cells.tsv and place-best.npz there. The target's cell stays withheld: its score is written nowhere
replay  the body of CCD 3 from its retained images in WORK, a folder with frames, target-frames.csv and
        tess-vectors.json, against the tracked ztf-second-stage/tail-dated.tsv

The arithmetic is that of blind_s19_ccd3_ztf_stack.py. Three things around it differ, and none changes a number: the
search is orbit_scan.scan, the position of the Earth and the orbit family are computed once for each set of times, and
each image's map reaches as far as its cutout. Two rules differ for a place: every night is divided by the spread its
own map shows where that is above 1, and the cell of the target is withheld.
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
import ztf_second_stage_tail as tail  # noqa: E402

from tess import orbit_scan  # noqa: E402

OPTIONS = argparse.Namespace(reverse=False, inject=None, unblind=False)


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


def family_once(plain: Any) -> Any:
    """Geometry.family, computed once for each geometry and set of times: the maps and their sizes both ask for it."""
    # the geometry is held with its result, since the id of a freed one can return as the id of the next place
    held: dict[tuple[int, bool, bytes], tuple[Any, Any]] = {}

    def family(self: Any, times: np.ndarray, reverse: bool = False) -> Any:
        key = (id(self), reverse, np.asarray(times).tobytes())
        if key not in held:
            held[key] = self, plain(self, times, reverse)
        return held[key][1]

    return family


@contextmanager
def once() -> Iterator[None]:
    """The position of the Earth and the orbit families held, for as long as the geometries inside are."""
    with (
        mock.patch.object(stack, "palomar", once_a_time(stack.palomar)),
        mock.patch.object(stack.Geometry, "family", family_once(stack.Geometry.family)),
    ):
        yield


def scan(top: Any, weight: Any, times: Any, offsets: Any, rates: Any) -> tuple[np.ndarray, np.ndarray]:
    grid = orbit_scan.Grid(stack.HALF, stack.WINDOW, stack.T0, stack.GROUP_DAYS, stack.GROUP_RATE, stack.COARSE)
    return orbit_scan.scan(top, weight, times, offsets, rates, grid)


@contextmanager
def stage(geo: Any, folder: Path) -> Iterator[None]:
    """The stack's module with the search, the maps by date and the rules of a place; restored at the end."""
    whole = stack.all_maps
    changes = {
        "scan": scan,
        "all_maps": lambda tasks: tail.dated_maps(geo, whole, tasks),
        "MEASURED": (*stack.MEASURED, "place"),
        "BLIND": (*stack.BLIND, "place"),
    }
    if not folder.is_dir():
        raise SystemExit(f"{folder} is no folder of a place")
    with mock.patch.multiple(stack, **changes):  # type: ignore[call-overload]
        yield


def geometry(label: str, store: Path, binned: dict[str, Path]) -> Any:
    ccd, number = label.split("-")
    row = checks.read(depth.TABLES / f"places-{ccd}-forward.tsv")[int(number)]
    return depth.geometry(row, store / label, binned[ccd])


def prepare(task: tuple[str, Path, dict[str, Path]]) -> tuple[str, float]:
    """The nightly maps of one place, in a process of their own."""
    label, store, binned = task
    began, folder = time.time(), store / label
    with once():
        geo = geometry(label, store, binned)
        with stage(geo, folder):
            stack.prepare_stage(geo, OPTIONS)
    return label, time.time() - began


def search(label: str, store: Path, binned: dict[str, Path]) -> float:
    began = time.time()
    geo = geometry(label, store, binned)
    with stage(geo, store / label):
        stack.search_stage(geo, OPTIONS)
    return time.time() - began


def nulls_stage(labels: list[str], store: Path, binned: dict[str, Path]) -> None:
    waiting = [label for label in labels if not (store / label / "place-cells.tsv").exists()]
    context = multiprocessing.get_context("spawn")
    with (
        concurrent.futures.ProcessPoolExecutor(1, mp_context=context) as pool,
        once(),
    ):
        # one place ahead of the card and no more, since the maps of a place take up to 600 MB of disk
        ahead = [pool.submit(prepare, (label, store, binned)) for label in waiting[:1]]
        for following in [*waiting[1:], None]:
            label, spent = ahead.pop().result()
            if following is not None:
                ahead.append(pool.submit(prepare, (following, store, binned)))
            print(f"{label}: maps {spent:.0f} s, search {search(label, store, binned):.0f} s", flush=True)
            (store / label / "place-maps.npz").unlink()


def replay_stage(binned: Path, work: Path) -> int:
    folder = work / "replay"
    folder.mkdir(exist_ok=True)
    for name in ("tess-vectors.json", "target-frames.csv", "frames"):
        if not (folder / name).exists():
            (folder / name).symlink_to((work / name).resolve())
    options = argparse.Namespace(reverse=False, inject=None, unblind=True)
    began = time.time()
    with once():
        geo = tail.Moved((0.0, 0.0), folder, binned)
        with stage(geo, folder):
            stack.prepare_stage(geo, options)
            maps = time.time() - began
            stack.search_stage(geo, options)
    same = (folder / "target-cells.tsv").read_text() == (tail.TABLES / "tail-dated.tsv").read_text()
    verdict = "every cell, score and orbit is the tracked one" if same else "NOT the tracked table"
    print(f"{verdict}; maps {maps:.0f} s, all {time.time() - began:.0f} s")
    return int(not same)


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "replay":
        return replay_stage(Path(argv[1]), Path(argv[2]))
    if len(argv) < 5 or argv[0] != "nulls":
        raise SystemExit(__doc__)
    nulls_stage(argv[4:], Path(argv[3]), {"ccd3": Path(argv[1]), "ccd4": Path(argv[2])})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
