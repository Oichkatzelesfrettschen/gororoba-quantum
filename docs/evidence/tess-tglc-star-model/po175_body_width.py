"""The blur width of known slow bodies in TESS sector 86, beside planted stars that move and smear as they do."""

from __future__ import annotations

import csv
import gzip
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_height_width as hw  # noqa: E402
import po175_map_null as mn  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_sector86_null as s86  # noqa: E402

# Room around a track: the farthest control and its map, the filter's edge, and one px of rounding.
MARGIN = (8 + 5 + ps.EDGE_PX + 2, 20 + 5 + ps.EDGE_PX + 2)
# Parts of a bin whose mean times place the light of a moving source.
PARTS = 6
# Measured flux over that of a V magnitude, asteroid-calibration/RESULT.md.
FLUX_SCALE, ZERO, COLOR = 0.760, 20.44, 0.75
WIDTHS = np.arange(0.6, 3.01, 0.05)


def flux_of(v: float) -> float:
    return FLUX_SCALE * 10 ** (0.4 * (ZERO - v + COLOR))


@dataclass
class Path86:
    """The detector (column, row), one-based, of a body at any time of the sector."""

    name: str
    v: float
    at: Any


def bodies() -> dict[str, Path86]:
    from scipy.interpolate import CubicSpline

    with (hw.OUT / "known-bodies-86.tsv").open(newline="") as handle:
        v = {r["name"]: float(r["V"]) for r in csv.DictReader(handle, delimiter="\t")}
    with (hw.OUT / "known-body-paths-86.tsv").open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    found = {}
    for name in v:
        p = np.array([(r["btjd"], r["column"], r["row"]) for r in rows if r["name"] == name], float)
        found[name] = Path86(name, v[name], CubicSpline(p[:, 0], p[:, 1:]))
    return found


@dataclass
class Bins:
    """The live bins of a strip: their nominal times, and the mean time of each of PARTS runs of their frames."""

    live: np.ndarray
    times: np.ndarray
    parts: np.ndarray


def load_bins(directory: Path) -> Bins:
    with gzip.open(directory / "frames.tsv.gz", "rt") as handle:
        rows = [(float(r["tstart"]) + float(r["tstop"]), int(r["bin"])) for r in csv.DictReader(handle, delimiter="\t")]
    middle, label = np.array([r[0] / 2 for r in rows]), np.array([r[1] for r in rows])
    live = np.unique(label[label >= 0])
    share = (np.arange(PARTS) + 0.5) / PARTS
    parts = [np.quantile(middle[label == b], share) for b in live]
    return Bins(live, np.load(directory / "time.npy")[live], np.array(parts))


def width_of(z: np.ndarray, peak: np.ndarray) -> float:
    """The sigma of the round Gaussian that fits the map best within 1.75 px of the peak, as po175_peak_shape reads."""
    squared = ((ps.GRID - peak) ** 2).sum(1)
    near = squared <= 1.75**2 + 1e-9
    models = np.exp(-squared[near][None] / (2 * WIDTHS[:, None] ** 2))
    gains = (models * z[near]).sum(1) / (models**2).sum(1)
    return float(WIDTHS[int(np.argmin(((z[near] - gains[:, None] * models) ** 2).mean(1)))])


@dataclass
class Sums:
    """Numerator and weight of one place, summed over its bins: at the points of the map and at the 64 controls."""

    u: np.ndarray
    w: np.ndarray
    cu: np.ndarray
    cw: np.ndarray

    def z(self) -> np.ndarray:
        k = ps.kappa()
        controls = self.cu / np.sqrt(k * self.cw)
        return np.asarray((self.u / np.sqrt(k * self.w) - controls.mean()) / controls.std(ddof=1))


def stack(sums: list[Sums], light: list[float]) -> Sums:
    """The sums of several places as those of one source, each weighed by the light expected of it."""
    f = np.array(light)
    return Sums(*(np.tensordot(f**p, np.stack([getattr(s, k) for s in sums]), 1) for k, p in
                  (("u", 1), ("w", 2), ("cu", 1), ("cw", 2))))


def measure(sums: Sums, reach: float) -> dict[str, float]:
    """Height, place and width of the highest point within reach px of the expected place."""
    z = sums.z()
    inside = np.flatnonzero((np.abs(ps.GRID) <= reach + 1e-9).all(1))
    best = inside[int(np.argmax(z[inside]))]
    peak = ps.GRID[best]
    return {"height": float(z[best]), "width": width_of(z, peak), "gx": float(peak[0]), "gy": float(peak[1])}


@dataclass
class Place:
    """A body's motion on a strip, moved by whole pixels."""

    directory: Path
    bins: Bins
    path: Path86
    move: tuple[float, float] = (0.0, 0.0)

    def cut(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Pixels of the box around the moved path, the track in it at the nominal times, and the light's track by
        parts of a bin."""
        origin = json.loads((self.directory / "origin.json").read_text())
        home = np.array([origin["column0"], origin["row0"]]) - np.array(self.move)
        track = self.path.at(self.bins.times) - home
        light = self.path.at(self.bins.parts) - home
        low = np.floor(track.min(0)).astype(int) - MARGIN
        high = np.ceil(track.max(0)).astype(int) + MARGIN + 1
        data = np.load(self.directory / "cube.npy", mmap_mode="r")
        if (low < 0).any() or high[0] > data.shape[2] or high[1] > data.shape[1]:
            raise ValueError("the box leaves the strip")
        cube = np.array(data[:, low[1] : high[1], low[0] : high[0]][self.bins.live], float)
        return cube, track - low, light - low


def plant(cube: np.ndarray, light: np.ndarray, flux: float, blur: float = 0.0) -> np.ndarray:
    """A star of the light given, smeared over the parts of each bin and blurred by a further round Gaussian."""
    import blind_s19_cross_search as xs

    for share, sigma in ((hw.STAR_SHARE, hw.STAR_CORE), (1 - hw.STAR_SHARE, hw.STAR_WING)):
        cube = xs.gaussian_inject(cube, light.transpose(1, 0, 2), flux * share / light.shape[1], float(np.hypot(sigma, blur)))
    return cube


def read(cube: np.ndarray, times: np.ndarray, track: np.ndarray) -> Sums:
    images, _ = s86.filtered(cube, times)
    shifts = np.vstack([ps.GRID, s86.OFFSETS_86])
    uw = ps.sample(images, track, np.arange(len(track)), shifts)
    good = (uw[..., 1] > 0).all(0)
    if good.sum() < 0.5 * len(track):
        raise ValueError("a map keeps under half of its bins")
    u, w = np.moveaxis(uw[:, good].sum(1), -1, 0)
    n = len(ps.GRID)
    return Sums(u[:n], w[:n], u[n:], w[n:])
