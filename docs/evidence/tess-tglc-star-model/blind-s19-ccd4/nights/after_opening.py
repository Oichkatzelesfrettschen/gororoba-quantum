"""After the opening of the single nights: a null for the motion test, and the night-to-night flux of the body.

    after_opening.py FRAMES_WORK ZTF_WORK CUTOUTS_WORK OUT

No prediction precedes it. OUT receives nightly-flux.tsv: per ZTF night the flux on the orbit in units of r = 22.5, its
error times the spread of the night's null cells, and the fluxes of the null cells' own scatter.
"""

import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2, norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_nights as z  # noqa: E402


def motion_null(frames, old, cutouts):
    for survey, day in (("ztf", 2906.84), ("ps1", 56624)):
        night = z.Night(survey, day, frames, old, cutouts)
        maps = night.maps()
        spread, _ = z.night_spread(night, maps)
        reach = night.motion() + z.DISC
        found = []
        for c in np.concatenate([np.zeros((1, 2)), night.cells]):
            try:
                along = z.peak(*night.stamp(maps, c), spread)[0]
                still = z.peak(*night.stamp(maps, c, still=0, reach=reach), spread, reach)[0]
            except ValueError:
                continue
            found.append((along, still))
        found = np.array(found)
        gap = found[:, 0] - found[:, 1]
        print(f"{survey} {day}: body along {found[0, 0]:.2f}, still {found[0, 1]:.2f}, gap {gap[0]:.2f};", end=" ")
        print(f"null cells {len(gap) - 1}: gap median {np.median(gap[1:]):.2f}, largest {gap[1:].max():.2f},", end=" ")
        both = (gap[1:] >= 1) & (found[1:, 0] >= found[0, 0])
        print(f"at 1 or more {(gap[1:] >= 1).sum()}, of these as loud as the body {both.sum()}")


def flux_table(frames, old, out):
    state = np.median(z.draws(), 0)
    lines = ["season\tbtjd\tfilters\timages\tflux\terror\tspread"]
    everything = []
    for year in ("2018", "2019", "2020", *z.season_code.YEARS):
        store, rows = z.ztf_rows(frames, old, year)
        times = np.array([float(r["btjd"]) for r in rows])
        corner, path = z.path_of(state, times, z.seasons.observer(times))
        tasks = [(store / "frames", r, path[i], z.season_code.HALF, corner, []) for i, r in enumerate(rows)]
        maps = z.parallel.ordered_map(z.stack.frame_maps, tasks, min_items=2)
        cells = np.concatenate([np.zeros((1, 2)), z.null_cells()]).astype(int) + z.season_code.HALF
        for group in z.stack.nights_of(rows):
            have = [i for i in group if maps[i] is not None and maps[i][1][cells[0, 1], cells[0, 0]] > 0]
            if not have:
                continue
            top, weight = (sum(maps[i][k][cells[:, 1], cells[:, 0]].astype(float) for i in have) for k in (0, 1))
            s = np.where(weight > 0, top / np.sqrt(np.maximum(weight, 1e-30)), np.nan)
            spread = max(float(np.nanstd(s[1:])), 1.0)
            flux, error = top[0] / weight[0], spread / math.sqrt(weight[0])
            names = "".join(sorted({rows[i]["filtercode"][1] for i in have}))
            lines.append(
                f"{year}\t{times[have].mean():.3f}\t{names}\t{len(have)}\t{flux:.4f}\t{error:.4f}\t{spread:.3f}"
            )
            everything.append((year, times[have].mean(), names, flux, error))
    (out / "nightly-flux.tsv").write_text("\n".join(lines) + "\n")
    flux, error = (np.array([e[k] for e in everything]) for k in (3, 4))
    late = np.array([e[0] >= "2021" for e in everything])
    for name, use in (("2018 to 2020", ~late), ("2021 to 2025", late), ("all", late | ~late)):
        f, e = flux[use], error[use]
        w = 1 / e**2
        mean = (f * w).sum() / w.sum()
        chi = (((f - mean) / e) ** 2).sum()
        n = len(f)
        expected = norm.sf(z.BAR - mean / e)
        print(
            f"{name}: nights {n}, mean flux {mean:.3f} +- {w.sum() ** -0.5:.3f}, S {mean * w.sum() ** 0.5:.1f},",
            end=" ",
        )
        print(f"chi-square {chi:.1f} on {n - 1}, p {chi2.sf(chi, n - 1):.3f}; positive {(f > 0).sum()}")
        print(f"  a steady source: nights at S 5 {expected.sum():.1f}, median S {np.median(mean / e):.2f};", end=" ")
        print(f"read {(f / e >= z.BAR).sum()}, {np.median(f / e):.2f}")
        top = np.sort(f / e)[::-1]
        keep = np.argsort(-f / e)[10:]
        rest = (f[keep] * w[keep]).sum() / math.sqrt(w[keep].sum())
        print(f"  five largest {', '.join(f'{v:.2f}' for v in top[:5])}; S without the ten strongest {rest:.1f}")


if __name__ == "__main__":
    frames, old, cutouts, out = (Path(v) for v in sys.argv[1:5])
    motion_null(frames, old, cutouts)
    flux_table(frames, old, out)
