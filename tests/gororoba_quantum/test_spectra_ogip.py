"""The OGIP reader on files written here, and the two error ratios on numbers whose answer is known."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[2]
for part in ("gororoba_quantum", "docs/evidence/spectra-record-types"):
    sys.path.insert(0, str(ROOT / part))

import energy_scatter  # noqa: E402

from spectra import ogip  # noqa: E402


def write_pha(path: Path, values: np.ndarray, exposure: float, area: float, first: int = 0, **extra: float) -> Path:
    columns = [
        fits.Column("CHANNEL", "J", array=np.arange(first, first + len(values))),
        fits.Column("COUNTS", "E" if values.dtype.kind == "f" else "J", array=values),
    ]
    hdu = fits.BinTableHDU.from_columns(columns, name="SPECTRUM")
    for name, value in {"EXPOSURE": exposure, "BACKSCAL": area, "AREASCAL": 1.0, **extra}.items():
        hdu.header[name] = value
    fits.HDUList([fits.PrimaryHDU(), hdu]).writeto(path)
    return path


def write_bounds(path: Path, count: int, unit: str = "keV") -> Path:
    edges = 5.0 + 0.1 * np.arange(count + 1)
    columns = [
        fits.Column("CHANNEL", "J", array=np.arange(count)),
        fits.Column("E_MIN", "E", unit=unit, array=edges[:-1]),
        fits.Column("E_MAX", "E", unit=unit, array=edges[1:]),
    ]
    fits.HDUList([fits.PrimaryHDU(), fits.BinTableHDU.from_columns(columns, name="EBOUNDS")]).writeto(path)
    return path


def test_channels_sum_in_groups_and_the_scale_holds_exposure_and_area(tmp_path: Path) -> None:
    source = write_pha(tmp_path / "s", np.arange(10), 100.0, 2.0)
    behind = write_pha(tmp_path / "b", np.arange(10) * 3, 400.0, 10.0)
    record = ogip.read_ogip(source, behind, write_bounds(tmp_path / "r", 10), low=5.15, high=5.95, group=2)
    np.testing.assert_array_equal(record.counts, [2 + 3, 4 + 5, 6 + 7])
    np.testing.assert_array_equal(np.asarray(record.background), [15, 27, 39])
    np.testing.assert_allclose(record.emin, [5.2, 5.4, 5.6], atol=1e-6)
    np.testing.assert_allclose(record.emax, [5.4, 5.6, 5.8], atol=1e-6)
    # A scale without the exposures would be 0.2, one without the areas 0.25.
    np.testing.assert_allclose(np.asarray(record.background_scale, dtype=float), 0.05)


def test_files_that_would_move_the_scale_are_refused(tmp_path: Path) -> None:
    good = write_pha(tmp_path / "good", np.arange(10), 100.0, 2.0)
    bounds = write_bounds(tmp_path / "r", 10)
    bad = {
        "AREASCAL": write_pha(tmp_path / "a", np.arange(10), 100.0, 2.0, AREASCAL=0.5),
        "no counts": write_pha(tmp_path / "c", np.arange(10) + 0.5, 100.0, 2.0),
        "different channels": write_pha(tmp_path / "d", np.arange(10), 100.0, 2.0, first=1),
        "BACKSCAL": write_pha(tmp_path / "e", np.arange(10), 100.0, 0.0),
    }
    for message, path in bad.items():
        with pytest.raises(ValueError, match=message):
            ogip.read_ogip(good, path, bounds, low=5.0, high=6.1, group=1)
    with pytest.raises(ValueError, match="not keV"):
        ogip.read_ogip(good, good, write_bounds(tmp_path / "ev", 10, "eV"), low=5.0, high=6.1, group=1)
    with pytest.raises(ValueError, match="lacks 2 channels"):
        ogip.read_ogip(good, good, write_bounds(tmp_path / "short", 8), low=5.0, high=6.1, group=1)


def test_right_errors_that_differ_give_a_median_ratio_below_one() -> None:
    # Half the draws have error 1 and half error 3, each scattered by exactly its own error.
    error = np.tile([1.0, 1.0, 3.0, 3.0, 1.0, 1.0], 200)
    energy = energy_scatter.rt.ENERGY + error * np.tile([1.0, -1.0], 600)
    found = energy_scatter.ratios(energy, error)
    np.testing.assert_allclose(found["rms_over_spread"], 1.0, atol=1e-3)
    np.testing.assert_allclose(found["median_over_spread"], 1.0 / np.sqrt(11.0 / 3.0), atol=1e-3)
    np.testing.assert_array_less(energy_scatter.ratios(energy, 0.8 * error)["rms_over_spread"], energy_scatter.RANGE[0])


def test_the_profile_error_meets_the_curvature_error_at_many_counts() -> None:
    # Seed value 1 of an earlier record, opened there.
    pairs = energy_scatter.planted(energy_scatter.rt.ACCEPTANCE_SEED, 3, 400.0)
    for pair in pairs:
        _, stated, profile = energy_scatter.measure(pair, energy_scatter.rt.EXPOSURE * 400.0)
        np.testing.assert_allclose(profile, stated, rtol=0.03)
