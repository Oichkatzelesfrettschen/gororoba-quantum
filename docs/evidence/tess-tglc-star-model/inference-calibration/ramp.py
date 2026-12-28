"""Compare masked smooth backgrounds and reverse-track stamp peaks on Sector 19."""

import json
import sys
from itertools import product
from pathlib import Path

import numpy as np

import parallel
from tess import moving_plants as mp


def sample(job):
    root, x, y = job
    flux = np.load(root / "flux.npy", mmap_mode="r")
    frames = flux[:, y - 32 : y + 32, x - 32 : x + 32].astype(float)
    if frames.shape != (190, 64, 64) or not np.isfinite(frames).all():
        return None
    static = np.median(frames, axis=0)
    residual = frames - static
    row, col = (np.indices(static.shape) - 32) / 32
    design = np.stack((np.ones_like(row), row, col, row * col, row**2, col**2, row**3, col**3), axis=-1)
    off = np.abs(row) > 0.25
    basis = np.linalg.pinv(design[off])
    fit = (residual[:, off] @ basis.T) @ design.reshape(-1, 8).T
    clean = residual - fit.reshape(residual.shape)

    def spread(a):
        center = np.median(a, axis=(1, 2), keepdims=True)
        return np.median(np.abs(a - center), axis=(1, 2))

    t = np.load(root / "time.npy")
    if not (len(t) == 190 and np.argmax(np.diff(t)) == 95):
        raise ValueError("unexpected bin schedule")
    segment = t[64:96]
    path = np.column_stack((32 - 4 * (segment - segment.mean()), np.full(32, 32)))
    images = mp.plant(clean[64:96], path, 3.64)
    tracks = np.concatenate((path[None], path[None, ::-1] + np.column_stack((np.arange(-4, 5), np.zeros(9)))[:, None]))
    centers = np.rint(tracks).astype(int)
    axis = np.arange(-3, 4)
    stamps = images[
        np.arange(32)[:, None, None], centers[..., 1, None, None] + axis[:, None], centers[..., 0, None, None] + axis
    ]
    weights = np.exp(-(axis**2 + axis[:, None] ** 2) / (2 * 0.8**2))
    weights -= weights.mean()
    hits = []
    for stack in (np.mean, np.median):
        scores = np.sum(stack(stamps, axis=1) * weights, axis=(1, 2))
        hits.append(bool(scores[0] > scores[1:].max()))
    ramp = (t >= 1826.5) & (t < 1828)
    ratios = [np.median(spread(a[ramp])) / np.median(spread(a[:64])) for a in (residual, clean)]
    return ratios, hits


if __name__ == "__main__":
    jobs = [(Path(sys.argv[1]), x, y) for x, y in product(range(256, 2048, 512), repeat=2)]
    results = [r for r in parallel.ordered_map(sample, jobs, min_items=2) if r is not None]
    if not results:
        raise ValueError("empty sample")
    print(
        json.dumps(
            dict(
                usable=len(results),
                ramp_to_early=np.median([r[0] for r in results], axis=0).tolist(),
                mean_median_wins=np.sum([r[1] for r in results], axis=0).tolist(),
            ),
            indent=2,
            allow_nan=False,
        )
    )
