"""Screen the full MPC snapshot with nominal heliocentric two-body trajectories."""

import collections
import gzip
import itertools
import os
from pathlib import Path

import detector as dc
import numpy as np
import sky
from astropy.time import Time
from scipy.spatial.transform import Rotation

import parallel

S = Path(os.environ["S"])
X = Path(os.environ["X"])
t, w, control = dc.catalog(X, S)
sun = sky.search.tess_positions(S / "stage2", 19, t)
pole = sky.seasons.stack.unit(np.array([83.677262]), np.array([34.850882]))[0]
rot = Rotation.from_euler("x", 84381.448 / 3600, degrees=True)


def batch(job):
    number, rows = job
    keys = [row[20:25] for row in rows]

    def stamp(k):
        return f"{int(k[0], 36) * 100 + int(k[1:3]):04d}-{int(k[3], 36):02d}-{int(k[4], 36):02d}"

    unknown = collections.Counter()
    table = []
    good = []
    for line, k in zip(rows, keys, strict=True):
        try:
            date = stamp(k)
            vals = [
                float(line[i:j]) for i, j in [(26, 35), (37, 46), (48, 57), (59, 68), (70, 79), (80, 91), (92, 103)]
            ]
            if not (0 <= vals[4] < 1 and vals[6] > 0):
                raise ValueError
        except ValueError:
            unknown["malformed_or_unbound"] += 1
            continue
        table.append(vals)
        good.append((line, date))
    m, g, node, inc, e, n, a = np.array(table).T
    dates, idx = np.unique([x[1] for x in good], return_inverse=True)
    dt = (Time(dates, scale="tt").jd - 2457000)[idx]
    m = np.deg2rad(m)
    n = np.deg2rad(n)
    R = rot * Rotation.from_euler("ZXZ", np.column_stack((node, inc, g)), degrees=True)
    P = R.as_matrix()[:, :, 0] * a[:, None]
    Q = R.as_matrix()[:, :, 1] * (a * np.sqrt(1 - e * e))[:, None]
    count = np.zeros(len(m), int)
    risks = np.full((len(m), len(dc.NAMES)), np.inf)
    shortest = np.full(len(m), np.inf)
    error = np.zeros(len(m), bool)
    # Every epoch enters the same angular prefilter, including fast crossings.
    for i, time in enumerate(t):
        M = (m + n * (time - dt) + np.pi) % (2 * np.pi) - np.pi
        E = M + 0.85 * e * np.sign(M)
        for _ in range(6):
            E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        err = np.abs(E - e * np.sin(E) - M) > 1e-9
        if err.any():
            for _ in range(12):
                E[err] -= (E[err] - e[err] * np.sin(E[err]) - M[err]) / (1 - e[err] * np.cos(E[err]))
            err = np.abs(E - e * np.sin(E) - M) > 1e-9
        error |= err
        r = P * (np.cos(E) - e)[:, None] + Q * np.sin(E)[:, None] - sun[i]
        d = np.sqrt(np.einsum("ij,ij->i", r, r))
        q = np.flatnonzero(((r @ pole) > np.cos(np.deg2rad(12)) * d) & ~err)
        if not len(q):
            continue
        # One light-time iteration on the guard cone.
        L = M[q] - n[q] * d[q] / sky.seasons.LIGHT
        z = E[q]
        for _ in range(3):
            z -= (z - e[q] * np.sin(z) - L) / (1 - e[q] * np.cos(z))
        if np.any(abs(z - e[q] * np.sin(z) - L) > 1e-9):
            raise ValueError("light time anomaly failed")
        v = P[q] * (np.cos(z) - e[q])[:, None] + Q[q] * np.sin(z)[:, None] - sun[i]
        ra = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
        dec = np.degrees(np.arctan2(v[:, 2], np.hypot(v[:, 0], v[:, 1])))
        x, y = w.all_world2pix(ra, dec, 1)
        inside = (x >= 44.5) & (x < 2092.5) & (y >= 0.5) & (y < 2048.5)
        count[q] += inside
        shortest[q] = np.minimum(shortest[q], d[q])
        sep = np.hypot(x[:, None] - control[:, i, 0], y[:, None] - control[:, i, 1])
        risks[q] = np.minimum(risks[q], sep)
    out = []
    for j in np.flatnonzero(count):
        line, date = good[j]
        out.append(
            (
                line[:7].strip(),
                line[166:194].strip(),
                date,
                int(count[j]),
                round(shortest[j], 4),
                line[105:106],
                dc.NAMES[risks[j].argmin()],
                round(min(risks[j]), 4),
            )
        )
    return len(rows), unknown, int(error.sum()), out


def chunks():
    with gzip.open("MPCORB.DAT.gz", "rt", encoding="latin1") as f:
        for line in f:
            if line.startswith("-----"):
                break
        rows = []
        i = 0
        for line in f:
            if not line.strip():
                continue
            rows.append(line)
            if len(rows) == 20000:
                yield i, rows
                i += 1
                rows = []
        if rows:
            yield i, rows


if __name__ == "__main__":
    n = bad = fail = 0

    batches = chunks()
    with open("tracks.tsv", "x") as file:
        for size, skip, err, out in itertools.chain.from_iterable(
            parallel.ordered_map(batch, list(chunk), min_items=2)
            for chunk in itertools.batched(batches, 8, strict=False)
        ):
            n += size
            bad += sum(skip.values())
            fail += err
            for row in out:
                print(*row, sep="\t", file=file)
            file.flush()
            print(n, bad, fail, len(out), flush=True)
    if n != 1604103 or bad or fail:
        raise ValueError("incomplete census")
