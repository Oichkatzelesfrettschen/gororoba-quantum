"""Compare extreme-pixel pairs after identical normalization of the sky and first phase field."""

import argparse
from pathlib import Path

import numpy as np

import parallel


def measure(cube, keep, start):
    """Reduce over time in row strips, keeping only the epochs needed for spatial comparisons."""
    n, h, w = cube.shape
    if keep.shape != (n,) or keep.dtype != bool or np.count_nonzero(keep) < 2:
        raise ValueError("invalid epoch mask")
    sample = np.flatnonzero(keep) % 8 == start
    if not sample.any():
        raise ValueError("missing sampled epochs")
    tail = np.empty((int(sample.sum()), h, w))
    energy = np.zeros(int(keep.sum()))
    for row in range(0, h, 32):
        sl = slice(row, row + 32)
        a = cube[keep, sl, :].astype(float)
        good = np.isfinite(a)
        a[~good] = 0
        count = good.sum(0).clip(1)
        a -= a.sum(0) / count
        a[~good] = 0
        scale = np.sqrt(np.einsum("ijk,ijk->jk", a, a) / count)
        a /= np.where(scale > 0, scale, 1)
        energy += np.einsum("ijk,ijk->i", a, a)
        tail[:, sl] = np.abs(a[sample])
    q = np.quantile(tail, 0.999, axis=(1, 2))
    high = tail > q[:, None, None]
    hits = high.sum()
    if hits == 0 or (q <= 0).any() or not np.isfinite(q).all():
        raise ValueError("empty or invalid tail")
    pairs = (high[:, 1:] & high[:, :-1]).sum() + (high[:, :, 1:] & high[:, :, :-1]).sum()
    return np.median(q), pairs / (2 * hits), energy


def compare(job):
    root, chip = job

    def read(path):
        n = {"13": 189, "14": 190, "32": 194}[chip]
        data = np.empty((2, n, 512, 512), dtype=np.float32)
        for first in range(0, n, 16):
            sl = slice(first, first + 16)
            source = np.load(path, mmap_mode="r")
            if source.shape != (n, 2048, 2048) or source.dtype != np.float32:
                raise ValueError("changed input")
            data[0, sl] = source[sl, ::4, ::4]
            data[1, sl] = source[sl, 2::4, 2::4]
            del source
        return data

    sky = read(root / f"c{chip}/stage2/mosaic.npy")
    phase = read(root / f"sim{chip}/mosaic.npy")
    out = []
    for offset in (0, 2):
        a = sky[offset // 2]
        b = phase[offset // 2]
        if not np.array_equal(np.isfinite(a), np.isfinite(b)):
            raise ValueError("changed pixel mask")
        use = np.ones(len(a), bool)
        for omit in (0, 5):
            drop = None
            for label, cube in [("sky", a), ("phase", b)]:
                tail, adj, energy = measure(cube, use, 2 * offset)
                if drop is None:
                    drop = np.flatnonzero(use)[np.argsort(energy)[-5:]]
                out.append((chip, offset, omit, label, f"{tail:.6f}", f"{adj:.6f}"))
            use[drop] = False
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print("field", "offset", "omitted", "image", "tail", "pairs_per_two_hits", sep="\t")
    for block in parallel.ordered_map(compare, [(args.root, c) for c in ("13", "14", "32")], min_items=2):
        for row in block:
            print(*row, sep="\t")
