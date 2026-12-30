"""Where the score of a listed peak comes from: every trial motion at its place, and its signal along two of them.

Usage: peak_trace.py run SECTOR BINNED STAGE2

For each peak of PEAKS the core is prepared as the forward pass of V4 was, and every trial is scored at the 3 by 3
pixels about the place of the peak, with the null of the core. The table peak-trace/SECTOR.json holds, for the trial of
the peak and, for a catalogued body, for the trial nearest its true motion, the clipped score and the weight of every
bin with its pixel. Exploratory: no record fixed what these numbers would be.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_search_ccd as ccd  # noqa: E402
import one_sector_set as one  # noqa: E402

from tess.blind_search import huber_kappa  # noqa: E402

OUT = HERE / "peak-trace"
WHERE = {"19": "ccd4", "45": "45"}
PEAKS: dict[str, dict[str, tuple[str, str] | None]] = {
    "19": {one.BODIES[3]: None, one.BODIES[0]: None, one.BODIES[1]: None, "pair": ("827", "446")},
    "45": {
        "lead": one.LEAD,
        "pair": ("714", "978"),
        one.BODIES[3]: None,
        one.BODIES[2]: None,
        one.BODIES[1]: None,
        one.BODIES[0]: None,
    },
}


def bins_along(prep: Any, x: int, y: int, shifts: np.ndarray) -> dict[str, list[Any]]:
    k, px, py = np.arange(len(shifts)), x + shifts[:, 0], y + shifts[:, 1]
    held = (px >= 0) & (py >= 0) & (px < prep.u.shape[2]) & (py < prep.u.shape[1])
    px, py = np.where(held, px, 0), np.where(held, py, 0)
    corner = prep.column0 - prep.window[2], prep.row0 - prep.window[0]
    return {
        "u": np.where(held, prep.u[k, py, px], 0.0).round(6).tolist(),
        "w": np.where(held, prep.w[k, py, px], 0.0).round(6).tolist(),
        "column": (px + corner[0]).tolist(),
        "row": (py + corner[1]).tolist(),
    }


def trace(name: str, spot: tuple[str, str] | None, sector: str, binned: Path, stage2: Path) -> dict[str, Any]:
    where = WHERE[sector]
    listed = one.peaks(where, "forward")
    row = one.peak_of(name, where)[0] if spot is None else next(r for r in listed if (r["column"], r["row"]) == spot)
    i, j = map(int, row["core"].split(","))
    prep = ccd.prepare_core(binned, stage2, "forward", i, j, "stage3", "V4", batch_wcs=True)
    shifts = [s for *_, s in prep.trials]
    kappa, cover = huber_kappa(), ccd.s19.MIN_COVERAGE * len(prep.times)
    gpu = ccd.GpuStack(prep.u, prep.f, prep.w, (prep.w > 0).astype(np.float64), prep.split, prep.pad)
    mean, scale = ccd.empirical_null(gpu, shifts, prep.window, kappa, cover, seed=ccd.null_track_seed())
    del gpu
    ccd.release_gpu()
    x0, y0 = int(row["column"]) - prep.column0, int(row["row"]) - prep.row0
    every, k = np.stack(shifts), np.arange(len(prep.times))
    best = np.full(len(every), -np.inf)
    spots = np.zeros((len(every), 2), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            x, y = x0 + dx, y0 + dy
            if not (0 <= x < ccd.CORE and 0 <= y < ccd.CORE):
                continue
            px, py = x + prep.window[2] + every[..., 0], y + prep.window[0] + every[..., 1]
            u, w = (a[k, py, px].sum(1) for a in (prep.u, prep.w))
            score = (u / np.sqrt(kappa * w) - mean[y, x]) / scale[y, x]
            better = score > best
            best[better], spots[better] = score[better], (x, y)
    # the mean motion of every trial at the place, by the formula of the linker
    rows = [
        {**row, "delta_au": str(d), "v_east_au_day": str(v @ prep.east), "v_north_au_day": str(v @ prep.north)}
        for d, v, _ in prep.trials
    ]
    rates = one.of_peaks(rows, where)[1]
    chosen = {"peak": int(best.argmax())}
    out: dict[str, Any] = {"row": row, "split": prep.split, "times": prep.times.round(5).tolist()}
    if name in one.BODIES:
        true = one.true_motions(name, "ccd3" if name == one.BODIES[2] else "ccd4")
        true = true[:2] if sector == "19" else true[2:]
        off = np.linalg.norm(rates - true, axis=1)
        chosen["true"] = int(np.where(off < 0.8, best, -np.inf).argmax())
        out["true_motion"] = true.round(3).tolist()
    # the best score of the trials in each square of 1 arcsec a day of motion about the peak's
    gap = np.rint(rates - rates[chosen["peak"]]).astype(int)
    near = np.abs(gap).max(1) <= 6
    out["around"] = [
        [max((float(s) for s in best[near & (gap == (e, n)).all(1)]), default=None) for e in range(-6, 7)]
        for n in range(-6, 7)
    ]
    for label, at in chosen.items():
        x, y = spots[at]
        out[label] = {"score": round(float(best[at]), 4), "motion": rates[at].round(3).tolist()}
        out[label] |= {"mean": float(mean[y, x]), "scale": float(scale[y, x]), "kappa": kappa}
        out[label] |= {"at": [int(x + prep.column0), int(y + prep.row0)], "trial_au": prep.trials[at][0]}
        out[label] |= bins_along(prep, int(x + prep.window[2]), int(y + prep.window[0]), shifts[at])
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 4 or argv[0] != "run":
        raise SystemExit(__doc__)
    sector, binned, stage2 = argv[1], Path(argv[2]), Path(argv[3])
    ccd.set_sector(sector)
    ccd.set_camera("1")
    ccd.set_ccd("4" if sector == "19" else "3")
    OUT.mkdir(exist_ok=True)
    out = {}
    for name, spot in PEAKS[sector].items():
        out[name] = trace(name, spot, sector, binned, stage2)
        found = {k: (out[name][k]["score"], out[name][k]["motion"]) for k in ("peak", "true") if k in out[name]}
        print(sector, name, "listed", out[name]["row"]["value"], found, out[name].get("true_motion"), flush=True)
    (OUT / f"{sector}.json").write_text(json.dumps(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
