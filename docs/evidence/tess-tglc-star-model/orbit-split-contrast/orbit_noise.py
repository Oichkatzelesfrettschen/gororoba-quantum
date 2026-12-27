"""The noise of each pixel in the two orbits of a sector, on the stage 3 residual of a few cores.

Usage, with BINNED a binned field, STAGE2 the folder that holds its star-subtracted mosaic, and TABLES the tables
directory beside this file:
  python orbit_noise.py measure BINNED STAGE2 TABLES NAME   the cores of CORES -> TABLES/noise-NAME.tsv

For a pixel, v_1 and v_2 are the squared scaled median absolute deviations of the residual over the bins of each
orbit, and d = (v_1 - v_2) / (v_1 + v_2). A row gives the median of d over the pixels of a core and its spread, and
the same for the bins split into odd and even, which is the control. The background runs on the card. The script
takes no random input; PREDICTION.md (second read) fixes what is read.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))

import parallel_threads  # noqa: E402

CORES = ((1, 1), (6, 1), (1, 6), (6, 6), (3, 4))
VARIANT = "V4"
MIN_BINS = 20
MAD_TO_SIGMA = 1.4826
NOISE_COLUMNS = (
    "ccd",
    "core",
    "pixels",
    "bins_orbit1",
    "bins_orbit2",
    "orbit_median_d",
    "orbit_spread_d",
    "odd_even_median_d",
    "odd_even_spread_d",
)


def spread(values: np.ndarray) -> float:
    return float(MAD_TO_SIGMA * np.median(np.abs(values - np.median(values))))


def variance_of(residual: np.ndarray) -> np.ndarray:
    """Per pixel, the squared scaled median absolute deviation over the bins; NaN under MIN_BINS finite bins."""
    enough = np.isfinite(residual).sum(0) >= MIN_BINS
    out = np.full(residual.shape[1:], np.nan)
    part = residual[:, enough]
    middle = np.nanmedian(part, 0)
    out[enough] = (MAD_TO_SIGMA * np.nanmedian(np.abs(part - middle), 0)) ** 2
    return out


def ratio(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    keep = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
    return (a[keep] - b[keep]) / (a[keep] + b[keep])


def asymmetry(residual: np.ndarray, first: np.ndarray, second: np.ndarray) -> np.ndarray:
    """d = (v_1 - v_2) / (v_1 + v_2) of the pixels where both variances are positive, over two sets of bins."""
    return ratio(variance_of(residual[first]), variance_of(residual[second]))


def core_cells(residual: np.ndarray, split: int) -> tuple[str, ...]:
    bins = np.arange(residual.shape[0])
    sets = (bins < split, bins >= split, bins % 2 == 1, bins % 2 == 0)
    found: list[np.ndarray | None] = [None] * len(sets)

    def one_set(k: int) -> None:
        found[k] = variance_of(residual[sets[k]])

    parallel_threads.ordered_thread_map(one_set, range(len(sets)), len(sets))
    first, second, odd, even = (v for v in found if v is not None)
    orbit, control = ratio(first, second), ratio(odd, even)
    return (
        str(orbit.size),
        str(split),
        str(residual.shape[0] - split),
        f"{np.median(orbit):+.4f}",
        f"{spread(orbit):.4f}",
        f"{np.median(control):+.4f}",
        f"{spread(control):.4f}",
    )


def measure(binned: Path, stage2: Path, name: str) -> str:
    import blind_search_ccd as engine

    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    times = np.load(binned / "time.npy")
    split = int(np.argmax(np.diff(times))) + 1
    mosaic = np.load(stage2 / "mosaic.npy", mmap_mode="r")
    lines = ["\t".join(NOISE_COLUMNS)]
    for i, j in CORES:
        cx0, cy0, sx0, sx1, sy0, sy1 = engine.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
        cube = np.array(mosaic[:, sy0:sy1, sx0:sx1], dtype=np.float64)
        residual, _ = engine.stage3_background(cube, times, VARIANT)
        window = residual[:, cy0 - sy0 : cy0 - sy0 + engine.CORE, cx0 - sx0 : cx0 - sx0 + engine.CORE]
        lines.append("\t".join((name, f"{i},{j}", *core_cells(window, split))))
        print(lines[-1], flush=True)
    return "\n".join(lines) + "\n"


def main() -> None:
    args = sys.argv[1:]
    if len(args) == 5 and args[0] == "measure":
        text = measure(Path(args[1]), Path(args[2]), args[4])
        Path(args[3]).mkdir(parents=True, exist_ok=True)
        (Path(args[3]) / f"noise-{args[4]}.tsv").write_text(text)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
