"""Complete-support bins of the matched cleaner from the path geometry alone.

Usage:
    support_geometry.py ed138 SECTOR        (from a retained ED138 sector directory)
    support_geometry.py tno2 OUT SECTOR     (TNO-2 forced-recovery inputs)

matched_patch (gororoba_quantum/tess/path_photometry.py) blanks a radius-3 disk about the path at every background
bin 1.5 to 3 days away and needs, for each pixel of the 11-pixel patch, a finite background on both sides. On an
all-finite image with no pixel mask the same rule depends only on the bin times and the projected path;
support_geometry.py applies it there and prints, for the forward target track, the bins inside the square, the
complete-support bins, the partial-support bins (at least 60 valid pixels), the same two counts with the pixel mask
applied, the median rate in pixels per day and the track angle.
"""

import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def valid_counts(t, path, size, mask=None):
    yy, xx = np.indices((11, 11))
    complete = partial = inside = 0
    for index, (u, v) in enumerate(path):
        i, j = round(u), round(v)
        if not (5 <= i < size - 5 and 5 <= j < size - 5):
            continue
        inside += 1
        dt = t - t[index]
        use = (abs(dt) >= 1.5) & (abs(dt) <= 3)
        left = dt[use] < 0
        if not left.any() or left.all():
            continue
        pos = path[use]
        blank = (xx + i - 5 - pos[:, 0, None, None]) ** 2 + (yy + j - 5 - pos[:, 1, None, None]) ** 2 <= 9
        ok = np.ones((11, 11), bool)
        if mask is not None:
            blank |= mask[use, j - 5 : j + 6, i - 5 : i + 6]
            ok = ~mask[index, j - 5 : j + 6, i - 5 : i + 6]
        ok &= (~blank[left]).any(0) & (~blank[~left]).any(0)
        complete += bool(ok.all())
        partial += bool(ok.sum() >= 60)
    return inside, complete, partial


def report(label, t, path, size, mask):
    inside, complete, partial = valid_counts(t, path, size)
    _, masked_complete, masked_partial = valid_counts(t, path, size, np.broadcast_to(mask, (len(t), size, size)))
    step = np.diff(path, axis=0) / np.diff(t)[:, None]
    rate = float(np.median(np.hypot(step[:, 0], step[:, 1])))
    along = path[-1] - path[0]
    angle = float(np.degrees(np.arctan2(along[1], along[0])))
    print(label, inside, complete, partial, masked_complete, masked_partial, round(rate, 3), round(angle, 1), sep="\t")


def ed138(n):
    from paired_fields import ephemeris, prepare

    if n == 39:
        from sector39 import load_source

        here = Path.cwd()
        os.chdir(here.parent.parent)
        try:
            src = load_source()
            times, pos = ephemeris(n)
        finally:
            os.chdir(here)
        t, w, size, mask = src.time, src.wcs, src.flux.shape[1], src.pixel_mask
    else:
        size = 108 if n == 93 else 140
        field = prepare(n, size)
        if field is None:
            raise SystemExit(f"{n} excluded")
        data, w = field
        t, mask = data["time"], data["mask"]
        times, pos = ephemeris(n)
    path = w.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0)
    report(f"ed138-{n}", t, path, size, mask)


def tno2(out, n):
    import tno2_forced_recovery as tf

    src = tf.source(out, n)
    if src is None:
        raise SystemExit(f"{n} excluded")
    times, pos = tf.ephemeris(out / str(n) / "ephem.json")
    path = src.wcs.all_world2pix(np.stack([np.interp(src.time, times, c) for c in pos.T], 1), 0)
    report(f"tno2-{n}", src.time, path, tf.SIZE, src.pixel_mask)


if __name__ == "__main__":
    if not (sys.argv[1:2] == ["ed138"] and len(sys.argv) == 3 or sys.argv[1:2] == ["tno2"] and len(sys.argv) == 4):
        raise SystemExit("usage: support_geometry.py ed138 SECTOR | support_geometry.py tno2 OUT SECTOR")
    print("field\tbins_inside\tcomplete\tpartial\tmasked_complete\tmasked_partial\trate_px_per_day\tangle_deg")
    if sys.argv[1] == "ed138":
        ed138(int(sys.argv[2]))
    else:
        tno2(Path(sys.argv[2]), int(sys.argv[3]))
