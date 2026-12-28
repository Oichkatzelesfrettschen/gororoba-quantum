"""Small clock, origin and detector controls without external image files."""

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/survey-response"))
import observer_geometry as geometry  # noqa: E402


def test_clock_header():
    header = dict(geometry.CLOCK, TSTART=1, TSTOP=2, BARYCORR=0.003, DQUALITY=0)
    np.testing.assert_equal(geometry.exposure(header), (1.5, 0, 0.003))
    for bad in (dict(CCD=3), dict(TIMEREF="LOCAL"), dict(BARYCORR=np.nan), dict(TSTOP=1)):
        with pytest.raises(ValueError):
            geometry.exposure(header | bad)


def test_bin_membership_precedes_clock_change():
    # Subtracting the last correction before assigning bins moves that frame across a boundary.
    rows = [(1.126, 0, 0.004), (1.0, 0, 0.0), (1.05, 1, 0.003), (1.1, 0, 0.002)]

    def edges(t, good):
        return np.floor((t - t[good][0]) * 8)

    fixed, accepted = geometry.corrected_bins(rows, np.array([1.05, 1.126]), edges)
    np.testing.assert_equal(accepted, 3)
    np.testing.assert_allclose(fixed, [1.049, 1.122])
    with pytest.raises(ValueError, match="bin times"):
        geometry.corrected_bins(rows, np.array([1.051, 1.126]), edges)
    with pytest.raises(ValueError, match="duplicate"):
        geometry.corrected_bins(rows + rows, np.array([1.05, 1.126]), edges)


def test_origin_at_reception_and_light_time():
    def position(place, velocity, days):
        return place + np.outer(days, velocity)

    orbit = SimpleNamespace(
        planets=lambda: (np.array([-1.0, 1.0]), {}),
        correction=lambda: np.zeros((2, 3)),
        seasons=SimpleNamespace(kepler=position, LIGHT=10.0),
        T0=0,
    )
    state = np.array([6.0, 4.0, 0.0, 1.0, 0.0, 0.0])
    craft, sun = np.array([[2.0, 0, 0]]), np.array([[1.0, 0, 0]])
    # Reception line (3,4,0) has a half-day delay.
    line = geometry.common_origin(state, np.array([0.0]), craft, sun, orbit)
    np.testing.assert_allclose(line, [[2.5, 4, 0]])
    with pytest.raises(ValueError, match="grid"):
        geometry.common_origin(state, np.array([-0.99]), craft, sun, orbit)


def test_detector_control_rejects_a_frame_mismatch():
    raw = np.array([[1.49, 2.0], [4.1, 3.0]])
    shift = geometry.displacements(raw, raw + [0.02, 0])
    np.testing.assert_equal(shift["changed_nearest_bins"], 1)
    good, wrong = geometry.displacements(raw, raw), geometry.displacements(raw, raw + [1.0, -1.0])
    record = dict(
        mid_bin_raw_column_row=raw[0],
        retained=dict(mid_bin_raw_column_row=raw[0], zero_offset_score=7.7),
        same_origin=good,
        omit_sun_from_spacecraft=wrong,
    )
    geometry.validate(record)
    with pytest.raises(ValueError, match="translation"):
        geometry.validate(dict(record, same_origin=wrong))
    with pytest.raises(ValueError, match="insensitive"):
        geometry.validate(dict(record, omit_sun_from_spacecraft=good))
    with pytest.raises(ValueError, match="historical"):
        geometry.validate(dict(record, mid_bin_raw_column_row=raw[0] + 1))
