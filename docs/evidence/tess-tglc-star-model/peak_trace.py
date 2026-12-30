"""Where the score of a listed peak comes from: every trial motion at its place, and its signal along two of them.

Usage: peak_trace.py run SECTOR BINNED STAGE2
       peak_trace.py joint [--check]    the orbit that both score surfaces of a pair like best, and the lead without the
                                        bins near a star; peak-trace/joint.tsv and stars.tsv

For each peak of PEAKS the core is prepared as the forward pass of V4 was, and every trial is scored at the 3 by 3
pixels about the place of the peak, with the null of the core. The table peak-trace/SECTOR.json holds, for the trial of
the peak and, for a catalogued body, for the trial nearest its true motion, the clipped score and the weight of every
bin with its pixel. Exploratory: no record fixed what these numbers would be.
The losses of planted bodies, which say how much a real one loses, are in faint-motion/ under a record of their own.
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
from scipy.ndimage import map_coordinates  # noqa: E402

from tess import sector_link  # noqa: E402
from tess.blind_search import huber_kappa  # noqa: E402

OUT = HERE / "peak-trace"
WHERE = {"19": "ccd4", "45": "45"}
HALF = 12  # squares of 1 arcsec a day on either side of the best trial
SHARES = np.linspace(-0.98, 0.98, 81)  # radial speed over the escape speed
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


def scores_about(prep: Any, spot: tuple[int, int], null: tuple[Any, Any], kappa: float) -> tuple[Any, Any]:
    """The score of every trial at the best of the 3 by 3 pixels about a place of the core, and that pixel.

    As in the search, a path reads zero outside the images and a trial with too few bins has no score."""
    every, k = np.stack([s for *_, s in prep.trials]), np.arange(len(prep.times))
    height, width = prep.u.shape[1:]
    cover = ccd.s19.MIN_COVERAGE * len(prep.times)
    mean, scale = null
    best, spots = np.full(len(every), -np.inf), np.zeros((len(every), 2), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            x, y = spot[0] + dx, spot[1] + dy
            if not (0 <= x < ccd.CORE and 0 <= y < ccd.CORE):
                continue
            px, py = x + prep.window[2] + every[..., 0], y + prep.window[0] + every[..., 1]
            held = (px >= 0) & (py >= 0) & (px < width) & (py < height)
            px, py = np.where(held, px, 0), np.where(held, py, 0)
            u, w = (np.where(held, a[k, py, px], 0.0) for a in (prep.u, prep.w))
            good = (w > 0).sum(1) >= cover
            u, w = u.sum(1)[good], w.sum(1)[good]
            score = np.full(len(every), -np.inf)
            score[good] = (u / np.sqrt(kappa * w) - mean[y, x]) / scale[y, x]
            better = score > best
            best[better], spots[better] = score[better], (x, y)
    return best, spots


def rates_at(prep: Any, row: dict[str, str], where: str) -> np.ndarray:
    """The mean motion of every trial at the place of a peak, by the formula of the linker."""
    rows = [
        {**row, "delta_au": str(d), "v_east_au_day": str(v @ prep.east), "v_north_au_day": str(v @ prep.north)}
        for d, v, _ in prep.trials
    ]
    return one.of_peaks(rows, where)[1]


def squares(best: np.ndarray, rates: np.ndarray, half: int = HALF) -> np.ndarray:
    """The best score in each square of 1 arcsec a day of motion about the best trial, [north, east]; 0 without one."""
    gap = np.rint(rates - rates[best.argmax()]).astype(int) + half
    out = np.zeros((2 * half + 1, 2 * half + 1))
    held = ((gap >= 0) & (gap <= 2 * half)).all(1)
    np.maximum.at(out, (gap[held, 1], gap[held, 0]), best[held])
    return out


def read_at(surface: np.ndarray, shifts: np.ndarray) -> np.ndarray:
    """The surface at motions [n, (east, north)] off its best trial, linear between squares and 0 outside."""
    half = len(surface) // 2
    return np.asarray(map_coordinates(surface, [shifts[:, 1] + half, shifts[:, 0] + half], order=1, cval=0.0))


def nulls_of(prep: Any, kappa: float) -> tuple[Any, Any]:
    shifts = [s for *_, s in prep.trials]
    gpu = ccd.GpuStack(prep.u, prep.f, prep.w, (prep.w > 0).astype(np.float64), prep.split, prep.pad)
    cover = ccd.s19.MIN_COVERAGE * len(prep.times)
    null: tuple[Any, Any] = ccd.empirical_null(gpu, shifts, prep.window, kappa, cover, seed=ccd.null_track_seed())
    del gpu
    ccd.release_gpu()
    return null


def trace(name: str, spot: tuple[str, str] | None, sector: str, binned: Path, stage2: Path) -> dict[str, Any]:
    where = WHERE[sector]
    listed = one.peaks(where, "forward")
    row = one.peak_of(name, where)[0] if spot is None else next(r for r in listed if (r["column"], r["row"]) == spot)
    i, j = map(int, row["core"].split(","))
    prep = ccd.prepare_core(binned, stage2, "forward", i, j, "stage3", "V4", batch_wcs=True)
    kappa = huber_kappa()
    mean, scale = nulls_of(prep, kappa)
    at_core = int(row["column"]) - prep.column0, int(row["row"]) - prep.row0
    best, spots = scores_about(prep, at_core, (mean, scale), kappa)
    rates = rates_at(prep, row, where)
    chosen = {"peak": int(best.argmax())}
    out: dict[str, Any] = {"row": row, "split": prep.split, "times": prep.times.round(5).tolist()}
    if name in one.BODIES:
        true = one.true_motions(name, "ccd3" if name == one.BODIES[2] else "ccd4")
        true = true[:2] if sector == "19" else true[2:]
        off = np.linalg.norm(rates - true, axis=1)
        chosen["true"] = int(np.where(off < 0.8, best, -np.inf).argmax())
        out["true_motion"] = true.round(3).tolist()
    out["around"] = squares(best, rates).round(4).tolist()
    for label, at in chosen.items():
        x, y = spots[at]
        out[label] = {"score": round(float(best[at]), 4), "motion": rates[at].round(3).tolist()}
        out[label] |= {"mean": float(mean[y, x]), "scale": float(scale[y, x]), "kappa": kappa}
        out[label] |= {"at": [int(x + prep.column0), int(y + prep.row0)], "trial_au": prep.trials[at][0]}
        out[label] |= bins_along(prep, int(x + prep.window[2]), int(y + prep.window[0]), prep.trials[at][2])
    return out


def orbits_of(name: str, held: dict[str, Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Distances of orbits through both places, their motions less those of the two peaks, and the motions of these."""
    pairs = [one.of_peaks([held[s][name]["row"]], WHERE[s]) for s in WHERE]
    peaks = np.concatenate([rate[0] for _, rate in pairs])
    near, share = (v.ravel() for v in np.meshgrid(np.linspace(1 / 200, 1 / 20, 1200), SHARES, indexing="ij"))
    x = np.stack([near, share * np.sqrt(2 * sector_link.GM * near)], 1)
    u = np.broadcast_to(np.stack([line[0] for line, _ in pairs]), (len(x), 2, 3))
    sectors = one.sectors()
    with np.errstate(all="ignore"):
        r, v, *_ = sector_link.orbit(x, u, sectors)
        gap = sector_link.motions(x, u, sectors) - peaks
        good = sector_link.allowed(r, v) & np.isfinite(gap).all(1)
    return 1 / near[good], gap[good], peaks


def joint(name: str, held: dict[str, Any]) -> dict[str, Any]:
    """The orbit through both places with the largest sum of the two squared scores, and what it loses of the sum."""
    surfaces = [np.nan_to_num(np.array(held[s][name]["around"], float)) for s in WHERE]
    distance, gap, _ = orbits_of(name, held)
    scores = np.stack([read_at(s, gap[:, k : k + 2]) for s, k in zip(surfaces, (0, 2), strict=True)])
    total = (scores**2).sum(0)
    at = int(total.argmax())
    entry: dict[str, Any] = {"name": name, "peak19": f"{surfaces[0].max():.3f}", "peak45": f"{surfaces[1].max():.3f}"}
    entry |= {"score19": f"{scores[0, at]:.3f}", "score45": f"{scores[1, at]:.3f}"}
    entry |= {"distance_au": f"{distance[at]:.1f}"}
    entry |= {k: f"{g:.2f}" for k, g in zip(("east19", "north19", "east45", "north45"), gap[at], strict=True)}
    return entry | {"loss": f"{sum(s.max() ** 2 for s in surfaces) - total[at]:.3f}"}


def turns(name: str, held: dict[str, Any], reach: float = 15.0) -> np.ndarray:
    """How the four motions of the orbits through both places differ from the true ones, which are those at JPL for a
    body and those of the best orbit for a pair without one; the first row is the true orbit itself."""
    _, gap, peaks = orbits_of(name, held)
    if name in one.BODIES:
        true = one.true_motions(name, "ccd4") - peaks
    else:
        best = joint(name, held)
        true = np.array([float(best[k]) for k in ("east19", "north19", "east45", "north45")])
    out = gap - true
    return np.concatenate([np.zeros((1, 4)), out[(np.abs(out) <= reach).all(1)]])


def past_stars(name: str, held: dict[str, Any]) -> list[dict[str, Any]]:
    """The score of a peak of sector 45 without the bins near the bright star its path passes closest, before the null
    is taken off, and what the weight that is left would keep of it."""
    stars = one.control.table(HERE / "sector-45" / "bright-stars.tsv")
    spots = np.array([[float(r["column"]), float(r["row"])] for r in stars])
    path = held["45"][name]["peak"]
    u, w = np.array(path["u"]), np.array(path["w"])
    gap = np.linalg.norm(np.stack([path["column"], path["row"]], 1)[None] - spots[:, None], axis=-1)
    at = int(gap.min(1).argmin())
    rows = []
    for radius in (3, 5, 8):
        kept = gap[at] > radius
        score = u[kept].sum() / np.sqrt(path["kappa"] * w[kept].sum())
        whole = u.sum() / np.sqrt(path["kappa"] * w.sum())
        entry: dict[str, Any] = {
            "name": name,
            "star": stars[at]["star"],
            "g": stars[at]["G"],
            "nearest": f"{gap[at].min():.2f}",
        }
        entry |= {"radius": radius, "bins_left_out": int((~kept).sum()), "whole": f"{whole:.3f}"}
        share = w[~kept].sum() / w.sum()
        entry |= {"weight_left_out": f"{share:.3f}", "without": f"{score:.3f}"}
        # of a body of steady brightness the bins near the star hold their weight's share of the signal
        excess = (u[~kept].sum() - share * u.sum()) / np.sqrt(path["kappa"] * w.sum() * share * (1 - share))
        rows.append(entry | {"expected": f"{whole * np.sqrt(1 - share):.3f}", "excess_near_star": f"{excess:.2f}"})
    return rows


def main(argv: list[str]) -> int:
    if argv[:1] == ["joint"]:
        held = {s: json.loads((OUT / f"{s}.json").read_text()) for s in WHERE}
        tables = {"joint.tsv": [joint(name, held) for name in held["19"]], "stars.tsv": past_stars("lead", held)}
        if argv[1:] == ["--check"]:
            same = all(
                [{k: str(v) for k, v in r.items()} for r in rows] == one.control.table(OUT / name)
                for name, rows in tables.items()
            )
            print("the retained tables" if same else "NOT the retained tables")
            return int(not same)
        for name, rows in tables.items():
            one.control.write(OUT / name, rows)
            for r in rows:
                print(r)
        return 0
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
