"""Link two TESS sectors by the score surfaces of their peaks, and count the pairs that chance links.

Usage: surface_link.py passes FIELD BINNED STAGE2 WORK [CORES]
       surface_link.py plants SECTOR BINNED STAGE2 WORK [CORES]
       surface_link.py gather WORK
       surface_link.py pairs
       surface_link.py report [--check]

passes  both passes of a field of WHERE, one core after another. For every listed peak the best score of each square
        of 1 arcsec a day of motion about its best trial, and the bins of that trial; beside them the search under a
        null of its own for each distance shell, which PREDICTIONS-reversed-peak-causes.md reads. One file a core and
        pass in WORK. CORES is a list like 0,0;3,5
plants  the bodies of faint_motion.py moving, with the surface of each found one of score 5 and more
gather  those files; surface-link/FIELD-PASS.npz and plants-SECTOR.npz
pairs   every pair of listed peaks of CCD 4 of sector 19 and of sector 45, and the known bodies: the least loss of
        squared score of an orbit through both places, and the least chi-square of the present linker
report  the share of planted pairs and the number of chance pairs that both linkers keep; surface-link/reading.txt

The loss of a pair is what the two squared scores together drop from their peaks to the best allowed orbit through
both places. No random number is drawn. The record is PREDICTIONS-surface-link.md.
"""

from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_search_ccd as ccd  # noqa: E402
import faint_motion  # noqa: E402
import one_sector_set as one  # noqa: E402
import peak_trace  # noqa: E402
import sector_link_control as control  # noqa: E402

import parallel  # noqa: E402
from tess.blind_search import huber_kappa  # noqa: E402

OUT = HERE / "surface-link"
WHERE = {"ccd3": ("19", "3"), "ccd4": ("19", "4"), "45": ("45", "3")}  # sector and CCD of camera 1
DEPTH = {"ccd3": 250, "ccd4": 250, "45": 1000}  # peaks of a list; the linker of record reads 250 of each
PASSES = ("forward", "reverse")
SHELL = "V4-shell"
CORES = [(i, j) for j in range(8) for i in range(8)]
GRID = np.arange(8, ccd.CORE, 16)  # pixels of a core where the scales of the nulls are kept
STORED = ("mosaic.npy", "grids.npy", "tiles.json", "tiles")


def cores_of(text: str | None) -> list[tuple[int, int]]:
    return CORES if text is None else [(int(c.split(",")[0]), int(c.split(",")[1])) for c in text.split(";")]


def listed(field: str, name: str, extra: bool = True) -> list[dict[str, str]]:
    """The highest peaks of a pass, and with `extra` the peaks of the known bodies that stand below them."""
    rows = one.peaks(field, name)
    out = rows[: DEPTH[field]]
    if extra and name == "forward":
        for body in one.BODIES:
            if field == ("ccd3" if body == one.BODIES[2] else "ccd4") or field == "45":
                row = one.peak_of(body, field)[0]
                out += [row] if row not in out else []
    return out


def aim(field: str) -> None:
    sector, chip = WHERE[field]
    ccd.set_sector(sector)
    ccd.set_camera("1")
    ccd.set_ccd(chip)


def linked_work(work: Path, stage2: Path, sector: str) -> None:
    work.mkdir(parents=True, exist_ok=True)
    for name in (*STORED, sector):
        if not (work / name).exists():
            (work / name).symlink_to((stage2 / name).resolve())


def shell_scales(prep: Any, kappa: float) -> np.ndarray:
    """The null scale of each distance shell on GRID, [shell, row, column], by the sampling of the engine."""
    gpu = ccd.GpuStack(prep.u, prep.f, prep.w, (prep.w > 0).astype(np.float64), prep.split, prep.pad)
    cover = ccd.s19.MIN_COVERAGE * len(prep.times)
    shifts = [s for *_, s in prep.trials]
    _, scale = ccd.stratified_null(gpu, shifts, prep.window, kappa, cover, prep.shells, balanced=False)
    del gpu
    ccd.release_gpu()
    return np.asarray(scale)


def faces_of(prep: Any, field: str, rows: list[dict[str, str]]) -> dict[str, np.ndarray]:
    """The surfaces and the bins of the peaks of one core, and the scales of the nulls."""
    kappa = huber_kappa()
    null, scales = peak_trace.nulls_of(prep, kappa), shell_scales(prep, kappa)
    held: dict[str, list[Any]] = {
        k: []
        for k in ("place", "value", "best", "motion", "face", "bins", "path", "shell", "scale", "shell_scale", "typical")
    }
    for row in rows:
        spot = int(row["column"]) - prep.column0, int(row["row"]) - prep.row0
        best, spots = peak_trace.scores_about(prep, spot, null, kappa)
        rates, at = peak_trace.rates_at(prep, row, field), int(best.argmax())
        x, y = spots[at]
        path = peak_trace.bins_along(prep, int(x + prep.window[2]), int(y + prep.window[0]), prep.trials[at][2])
        shifts = prep.trials[at][2]
        # the weight the same path gathers at the places of GRID, for how thin the peak's own is
        gx, gy = (v.ravel() + o for v, o in zip(np.meshgrid(GRID, GRID), (prep.window[2], prep.window[0]), strict=True))
        px, py = gx[:, None] + shifts[:, 0], gy[:, None] + shifts[:, 1]
        inside = (px >= 0) & (py >= 0) & (px < prep.w.shape[2]) & (py < prep.w.shape[1])
        weight = np.where(inside, prep.w[np.arange(len(shifts)), np.where(inside, py, 0), np.where(inside, px, 0)], 0.0)
        held["place"].append([int(row["column"]), int(row["row"])])
        held["value"].append(float(row["value"]))
        held["best"].append(best[at])
        held["motion"].append(rates[at])
        held["face"].append(peak_trace.squares(best, rates))
        held["bins"].append([path["u"], path["w"]])
        held["path"].append([path["column"], path["row"]])
        held["shell"].append(prep.shells[at])
        held["scale"].append(null[1][y, x])
        held["shell_scale"].append(scales[:, y, x])
        held["typical"].append(np.median(weight.sum(1)))
    kinds: dict[str, Any] = {"place": np.int16, "path": np.int16, "shell": np.int8}
    out = {k: np.asarray(v, kinds.get(k, np.float32)) for k, v in held.items()}
    grid = np.ix_(GRID, GRID)
    # inside the window of the core, whose rows and columns the maps of the nulls hold
    out["pooled_grid"] = np.asarray(null[1][grid], np.float32)
    out["shell_grid"] = np.stack([s[grid] for s in scales]).astype(np.float32)
    out["times"], out["split"], out["kappa"] = prep.times, np.array(prep.split), np.array(kappa)
    return out


def passes(field: str, binned: Path, stage2: Path, work: Path, cores: list[tuple[int, int]]) -> None:
    aim(field)
    linked_work(work, stage2, WHERE[field][0])
    lists = {name: listed(field, name) for name in PASSES}
    todo = [
        (i, j, name) for i, j in cores for name in PASSES if not (work / f"faces-{field}-{name}-{i}-{j}.npz").exists()
    ]

    def prepare(unit: tuple[int, int, str]) -> Any:
        i, j, name = unit
        # the background and the trials of V4; the shell variant keeps a path once in each shell it serves
        return ccd.prepare_core(binned, work, name, i, j, "stage3", SHELL, batch_wcs=True)

    with ThreadPoolExecutor(1) as pool:  # the processor prepares the next core while the card scores this one
        ahead = pool.submit(prepare, todo[0]) if todo else None
        for k, (i, j, name) in enumerate(todo):
            began = time.time()
            prep = ahead.result()  # type: ignore[union-attr]
            ahead = pool.submit(prepare, todo[k + 1]) if k + 1 < len(todo) else None
            ccd.score_unit(prep, work, [name], i, j, "stage3", SHELL)
            plain = once_each(prep)
            out = faces_of(plain, field, [r for r in lists[name] if r["core"] == f"{i},{j}"])
            np.savez_compressed(work / f"faces-{field}-{name}-{i}-{j}.npz", **out)
            print(f"{field} {name} {i},{j}: {len(out['value'])} peaks, {time.time() - began:.0f} s", flush=True)


def once_each(prep: Any) -> Any:
    """The preparation of V4 itself: each path once, at the first distance that has it."""
    import dataclasses

    seen: set[bytes] = set()
    keep = []
    for k, (_, _, shifts) in enumerate(prep.trials):
        key = shifts.tobytes()
        if key not in seen:
            seen.add(key)
            keep.append(k)
    return dataclasses.replace(prep, trials=[prep.trials[k] for k in keep], shells=[prep.shells[k] for k in keep])


def plants(sector: str, binned: Path, stage2: Path, work: Path, cores: list[tuple[int, int]]) -> None:
    linked_work(work, stage2, sector)
    with mock.patch.object(faint_motion, "SCORES", {s: (faint_motion.LEAST, np.inf) for s in faint_motion.NAMES}):
        faint_motion.moving(sector, binned, stage2, work, cores)


def main(argv: list[str]) -> int:
    if argv[:1] in (["passes"], ["plants"]) and len(argv) in (5, 6):
        cores = cores_of(argv[5] if len(argv) == 6 else None)
        if argv[0] == "plants" and len(argv) == 5:
            cores = faint_motion.EVERY
        (passes if argv[0] == "passes" else plants)(argv[1], Path(argv[2]), Path(argv[3]), Path(argv[4]), cores)
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
