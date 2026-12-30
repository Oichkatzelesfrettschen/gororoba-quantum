"""How much of the open weight each SDSS null place has, beside the body's place.

    coverage.py SDSS_WORK PLACES_DIR

A null place that sees less of the image could read lower S by construction; the noise is divided out, so it should not.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_sdss as d  # noqa: E402


def main(work, out):
    spots = np.loadtxt(out / "sdss-places.tsv", skiprows=1)
    held = [d.maps_of(work, band) for band in ("r", "g")]
    tracks = []
    for k, one in enumerate(held):
        ra, dec = spots[2:].T + (spots[k] - spots[0])[:, None]
        drawn = np.stack(one[5].all_world2pix(ra, dec, 0), 1)
        tracks.append(np.vstack([np.array(one[5].all_world2pix(*spots[k], 0))[None], drawn]))
    stacks = [d.layers(one) for one in held]
    full = sum(float(w.max()) for _, w in stacks)

    def share(down):
        at = [
            d.map_coordinates(w, [t[:, 1] + down, t[:, 0]], order=1) for (_, w), t in zip(stacks, tracks, strict=True)
        ]
        return sum(at) / full

    home, rows = tracks[0][0, 1], held[0][0].shape[0]
    downs = [v for v in np.arange(-1500, 1500, 25.0) if 40 < home + v < rows - 40 and abs(v) >= 50]
    table = []
    for v in downs:
        s, k, seen = d.score(stacks, tracks, v)
        table.append((s, seen, share(v)[k] if np.isfinite(s) else 0.0, share(v).mean()))
    table = np.array(table)
    s, k, seen = d.score(stacks, tracks, 0.0)
    print(f"body: S {s:.2f}, draws covered {seen:.2f}, weight at the peak {share(0.0)[k]:.2f},", end=" ")
    print(f"mean {share(0.0).mean():.2f}")
    kept = table[table[:, 1] > 0.2]
    print(f"places {len(table)}, kept {len(kept)}; weight at the peak of the kept ones: ", end="")
    print("least {:.2f}, middle {:.2f}, most {:.2f}".format(*np.quantile(kept[:, 2], (0, 0.5, 1))))
    alike = kept[kept[:, 3] > 0.8 * share(0.0).mean()]
    print(f"kept places with at least 0.8 of the body's mean weight: {len(alike)}, largest S {alike[:, 0].max():.2f}")
    rank = spearmanr(kept[:, 3], kept[:, 0])
    print(f"rank correlation of S with weight among kept places: {rank.statistic:.2f}, p {rank.pvalue:.2f}")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
