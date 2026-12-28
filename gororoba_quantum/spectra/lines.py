"""Line layer: integrated flux above a local linear continuum, its error and a control-window null rate."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from spectra.record import C_KMS, LOG_STEP, Record, vacuum_record

LINE_FILE = Path(__file__).with_name("lines.tsv")
HALF_WIDTH_KMS = {"STAR": 600.0, "GALAXY": 600.0, "QSO": 3000.0}
MIN_GOOD = 0.7


@dataclass(frozen=True)
class Line:
    name: str
    rest: float  # vacuum Angstrom
    flux: float  # 1e-17 erg / (s cm2), positive for emission
    error: float
    null_rate: float
    refusal: str = ""


def line_table(path: Path = LINE_FILE) -> list[tuple[str, float]]:
    with path.open(encoding="utf-8") as handle:
        rows = csv.DictReader((line for line in handle if not line.startswith("#")), delimiter="\t")
        return [(row["name"], float(row["vacuum_angstrom"])) for row in rows]


def window_flux(wave: np.ndarray, flux: np.ndarray, weight: np.ndarray, center: int, half: int) -> tuple[float, float]:
    """Flux and error in pixels center +/- half, with a weighted line fitted to side bands of 2 half."""
    low, high = center - 3 * half, center + 3 * half + 1
    if low < 0 or high > len(wave):
        return np.nan, np.nan
    core = np.zeros(high - low, dtype=bool)
    core[2 * half : 4 * half + 1] = True
    w, f, x = weight[low:high], flux[low:high], wave[low:high] - wave[center]
    side = ~core & (w > 0)
    inside = core & (w > 0)
    if inside.sum() < MIN_GOOD * core.sum() or side.sum() < MIN_GOOD * (~core).sum():
        return np.nan, np.nan
    design = np.stack([np.ones(len(x)), x], axis=1)
    covariance = np.linalg.inv((design[side] * w[side, None]).T @ design[side])
    coefficients = covariance @ (design[side].T @ (w[side] * f[side]))
    step = np.gradient(wave[low:high])
    # Masked core pixels take the mean of the good ones, so the integral keeps its width.
    fill = core.sum() / inside.sum()
    value = fill * np.sum((f[inside] - design[inside] @ coefficients) * step[inside])
    lever = fill * (step[inside] @ design[inside])
    variance = fill**2 * np.sum(step[inside] ** 2 / w[inside]) + lever @ covariance @ lever
    return float(value), float(np.sqrt(variance))


def measure_lines(record: Record, z: float, kind: str) -> list[Line]:
    record = vacuum_record(record)
    wave, flux, weight = record.wavelength, record.flux, record.weight
    half = max(2, int(round(np.log10(1 + HALF_WIDTH_KMS[kind] / C_KMS) / LOG_STEP)))
    table = line_table()
    pixel = {name: int(round((np.log10(rest * (1 + z)) - np.log10(wave[0])) / LOG_STEP)) for name, rest in table}
    # Controls: windows, side bands included, clear of the core of every listed line. Neighbors overlap, so the rate is
    # a rank among correlated windows.
    controls = []
    for center in range(3 * half, len(wave) - 3 * half, half):
        if all(abs(center - at) > 4 * half for at in pixel.values()):
            value, error = window_flux(wave, flux, weight, center, half)
            if np.isfinite(value):
                controls.append(abs(value) / error)
    null = np.asarray(controls)
    lines = []
    for name, rest in table:
        value, error = window_flux(wave, flux, weight, pixel[name], half)
        if not np.isfinite(value):
            lines.append(Line(name, rest, np.nan, np.nan, np.nan, "outside coverage or too many bad pixels"))
        elif not len(null):
            lines.append(Line(name, rest, value, error, np.nan, "no control window"))
        else:
            # The added one counts the line itself, so the rate is never reported as zero.
            rate = (1 + np.sum(null >= abs(value) / error)) / (1 + len(null))
            lines.append(Line(name, rest, value, error, float(rate)))
    return lines
