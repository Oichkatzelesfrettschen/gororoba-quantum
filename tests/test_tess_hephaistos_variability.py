"""The plane-fit pass of the Hephaistos TESS script reads a planted dip, flare and moving source."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "docs/evidence/hephaistos-dyson-candidates/hephaistos_tess.py"
YY, XX = np.indices((11, 11))


def _script() -> Any:
    spec = importlib.util.spec_from_file_location("hephaistos_tess", SCRIPT)
    if spec is None or spec.loader is None:
        raise ImportError(f"{SCRIPT} has no loader")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _require(holds: bool, row: dict[str, Any]) -> None:
    if not holds:
        raise AssertionError(row)


def _source(x: float, y: float, flux: float) -> np.ndarray:
    profile = np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (2 * 0.6**2))
    return np.asarray(flux * profile / profile.sum())


def _cutout(days: float, minutes: float) -> tuple[np.ndarray, np.ndarray]:
    """A 100 e/s star at (5, 5) on a sloping, drifting sky, with a gap after day 8."""
    t = np.arange(0.0, days, minutes / 1440)
    t[t > 8] += 1.3
    # Seedless noise of unit variance, so the cutout needs no random seed.
    phase = np.arange(len(t) * 121, dtype=float).reshape(len(t), 11, 11)
    noise = np.sqrt(12) * (np.mod(np.sin(12.9898 * phase) * 43758.5453, 1) - 0.5)
    drift = 1 + 0.5 * np.sin(t)
    sky = 200 + drift[:, None, None] * (3.0 * XX + 2.0 * YY)
    return t, sky + _source(5, 5, 100.0) + noise


def test_dip_reads_below_every_control_at_30_minutes() -> None:
    script = _script()
    t, flux = _cutout(16.0, 30.0)
    flux[(t >= 4.0) & (t < 4.25)] -= _source(5, 5, 40.0)
    # A missing pixel on a faint star of a control aperture must not read as a dip of that control.
    flux += _source(1, 1, 60.0)
    flux[200:212, 1, 1] = np.nan
    row = script.measure_cube(t, flux, 5.0, 5.0)
    _require(row["eligible_controls"] == row["controls"] == 8, row)
    _require(row["dip_sigma"] < -20, row)
    _require(row["dip_sigma"] < row["control_dip_min"], row)
    _require(row["control_dip_min"] > -10, row)
    _require(row["flare_pairs"] == 0, row)


def test_flare_and_moving_source_are_told_apart_at_200_seconds() -> None:
    script = _script()
    t, flux = _cutout(12.0, 200 / 60)
    flare = int(np.searchsorted(t, 3.0))
    flux[flare : flare + 6] += _source(5, 5, 60.0)
    flare_row = script.measure_cube(t, flux, 5.0, 5.0)
    _require(flare_row["flare_pairs_unexplained"] == 5, flare_row)
    _require(flare_row["flare_pairs_moving"] == 0, flare_row)

    # One pixel per hour along the row of the star, on the target for part of the crossing.
    crossing = np.flatnonzero((t >= 6.0) & (t < 6.0 + 8 / 24))
    for n in crossing:
        flux[n] += _source(1.0 + (t[n] - 6.0) * 24, 5, 60.0)
    row = script.measure_cube(t, flux, 5.0, 5.0)
    _require(row["flare_pairs_moving"] > 10, row)
    _require(row["flare_pairs_unexplained"] == 5, row)
