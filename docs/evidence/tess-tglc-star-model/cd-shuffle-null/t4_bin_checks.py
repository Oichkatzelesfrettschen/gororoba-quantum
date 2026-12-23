"""Numbers of ERRATUM-T4-bin-count.md and RESULT-T4-controls.md that need the cube: lost images and their time spread,
the mirrored background, the time axis and the lags.

Usage: t4_bin_checks.py BINNED STAGE2
"""

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[3] / "gororoba_quantum")]
UNITS = (9, 37, 83, 121)


def partners(count, unit):
    """Bins whose XOR partner exists, and that partner."""
    q = np.arange(count)
    keep = (q ^ unit) < count
    return q[keep], (q ^ unit)[keep]


def lags(times, supported, unit):
    """Share of supported pairs whose label lag errs by more than 0.06 d, and share of short true lags that survive."""
    label, source = partners(len(times), unit)
    keep = supported[source]
    label, source = label[keep], source[keep]
    i, j = np.triu_indices(len(label), 1)
    true = np.abs(times[source[i]] - times[source[j]])
    error = np.abs(np.abs(times[label[i]] - times[label[j]]) - true)
    return float((error > 0.06).mean()), float((error[true <= 0.5] <= 0.06).mean())


def track_checks(prepared, coverage):
    """Distinct trial tracks on the supported images with and without the ones unit 121 loses, and the share of (track,
    start) pairs that keep enough images without them, over every 40th track and every 16th pixel of a reversed core."""
    shifts = np.array([track for *_, track in prepared.trials])
    on = prepared.w > 0
    supported = on.any(axis=(1, 2))
    kept = supported & np.isin(np.arange(len(on)), partners(len(on), 121)[1])[::-1]
    # Both counts take 60 ms for the 15,946 tracks of a core.
    distinct = [len(set(map(bytes, shifts[:, use].astype(np.int16)))) for use in (supported, kept)]
    y0, y1, x0, x1 = prepared.window
    images, some = np.flatnonzero(kept), shifts[::40][:, kept]
    rows = some[..., 1, None, None] + np.arange(y0, y1, 16)[:, None]
    columns = some[..., 0, None, None] + np.arange(x0, x1, 16)
    count = on[images[:, None, None], rows, columns].sum(axis=1)
    return distinct, int(kept.sum()), float((count >= coverage * len(on)).mean())


@dataclass(frozen=True)
class PixelShifts:
    """Whole-pixel shifts of one trial (distance, velocity) on each time axis of one core."""

    wcs: Any
    center: np.ndarray
    axis: np.ndarray
    middle: float
    earth: np.ndarray
    clocks: tuple[tuple[np.ndarray, np.ndarray], ...]

    def __call__(self, trial):
        import blind_search_ccd as ccd
        import blind_search_s19 as s19

        return [
            np.rint(
                s19.track_pixels(self.wcs, ccd.apparent_radec(times, seen, self.middle, self.earth, self.axis, *trial))
                - self.center
            )
            for times, seen in self.clocks
        ]


def main():
    import blind_search_ccd as ccd
    import blind_search_s19 as s19
    from astropy.io import fits

    import parallel

    binned, stage2 = sys.argv[1:]
    ccd.set_ccd("3")
    for core in ((0, 1), (5, 2)):
        cube, times = ccd._core_cube(binned, stage2, *core)
        mirrored = times[0] + times[-1] - times[::-1]
        forward, _ = ccd.stage3_background(cube, times, "V4")
        backward, _ = ccd.stage3_background(cube[::-1].copy(), mirrored, "V4")
        print(core, "background mirrors bit for bit:", np.array_equal(forward, backward[::-1], equal_nan=True))
        supported = np.isfinite(forward).any(axis=(1, 2))
        prepared = ccd.prepare_core(binned, stage2, "reverse", *core, "stage3", "V4")
        (all_tracks, still), images, passing = track_checks(prepared, s19.MIN_COVERAGE)
        print(
            f"{core} without the bins unit 121 loses: {images} images, {still} of {all_tracks} distinct tracks, "
            f"{passing:.4f} of the (track, start) pairs reach the coverage of {s19.MIN_COVERAGE * len(times)} images"
        )
    count = len(times)
    print(count, "bins,", int(supported.sum()), "supported at core 5,2")
    for unit in UNITS:
        lost = int(supported.sum()) - int(supported[partners(count, unit)[1]].sum())
        print(
            f"unit {unit}: {count - len(partners(count, unit)[0])} bins without a partner, {lost} supported images lost"
        )
    for unit in (37, 121):
        kept = supported & np.isin(np.arange(count), partners(count, unit)[1])
        share = times[kept].var() / times[supported].var()
        print(f"unit {unit}: variance of the times of the kept images over that of all: {share:.3f}")
    wrong, short = lags(times, supported, 127)
    print(
        f"unit 127: {wrong:.3f} of the pairs err by over 0.06 d, {short:.3f} of the pairs within 0.5 d keep their lag"
    )

    apart = np.abs(times - mirrored)
    odd = int(apart.argmax())
    print(f"time axes: bin {odd} differs by {apart[odd]:.3f} d, every other bin by at most {np.sort(apart)[-2]:.3f} d")
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    frame = ccd.frame_wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    middle, span = 0.5 * (times[0] + times[-1]), float(times[-1] - times[0])
    earth = s19.tess_positions(Path(stage2), ccd.SECTOR, np.array([middle]))[0]
    for core in ((3, 3), (0, 0)):
        cx0, cy0, sx0, sx1, sy0, sy1 = ccd.core_geometry(*core, c1 - c0 + 1, r1 - r0 + 1)
        wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
        center = np.array([cx0 - sx0, cy0 - sy0]) + (ccd.CORE - 1) / 2
        axis = ccd._unit(*wcs.all_pix2world(center[None], 0)[0])
        trials = [(d, v) for d in ccd.distance_grid()[::4] for v in ccd.velocity_grid(axis, d, span)[::7]]
        clocks = tuple((clock, s19.tess_positions(Path(stage2), ccd.SECTOR, clock)) for clock in (times, mirrored))
        shifts = np.array(parallel.ordered_map(PixelShifts(wcs, center, axis, middle, earth, clocks), trials))
        gap = np.abs(shifts[:, 0] - shifts[:, 1]).max(axis=2)
        other = np.arange(count) != odd
        print(
            f"{core}: {len(gap)} tracks, shifts differ by at most {gap[:, other].max():.0f} px outside bin {odd}, "
            f"on {(gap[:, other] > 0).mean():.3f} of the bins"
        )


if __name__ == "__main__":
    main()
