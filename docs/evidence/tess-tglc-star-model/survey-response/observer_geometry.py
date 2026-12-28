"""Replay the CCD 4 orbit against TESS positions and exposure clocks with fixed three-hour bins.

Use the eight-season state sample, S19/1/4 full-frame headers, binned times and WCS, and the
hourly heliocentric Horizons vectors. Arithmetic uses float64 and the built-in Astropy ephemeris.
The median state and planetary correction follow the published fit. The replay draws no samples.

    "$PYTHON" observer_geometry.py --data DATA --out observer-geometry.json
    "$PYTHON" observer_geometry.py --data DATA --check observer-geometry.json

DATA contains ffi/, binned/ and stage2/19/. The replay reads headers only and never calls CUDA.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

EVIDENCE = Path(__file__).resolve().parents[1]
BODY = EVIDENCE / "blind-s19-ccd4"
ORBITS = BODY / "astrometry/orbits-eight.tsv.gz"
FLUX = BODY / "astrometry/tess-flux.txt"
OFFSET = 2457000
SECONDS = 86400
CLOCK = {
    "CAMERA": 1,
    "CCD": 4,
    "TIMESYS": "TDB",
    "TIMEREF": "SOLARSYSTEM",
    "TASSIGN": "SPACECRAFT",
    "TIMEUNIT": "d",
    "BJDREFI": OFFSET,
    "BJDREFF": 0,
    "TIMEPIXR": 0.5,
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def exposure(header):
    """Read the TESS clock convention checked by gaia_support.reference, retaining rejected rows for accounting."""
    require(all(header.get(k) == v for k, v in CLOCK.items()), "wrong detector or clock")
    start, stop, correction = (float(header[k]) for k in ("TSTART", "TSTOP", "BARYCORR"))
    require(np.isfinite([start, stop, correction]).all() and stop > start, "invalid exposure interval")
    return (start + stop) / 2, int(header["DQUALITY"]), correction


def read_exposure(path):
    from astropy.io import fits

    return exposure(fits.getheader(path, 1))


def corrected_bins(rows, stored, bin_edges):
    """Assign the original clock's labels once, then remove the light-time correction within each bin."""
    require(len(rows) > 0, "empty exposure list")
    t, quality, correction = np.asarray(sorted(rows), float).T
    good = quality == 0
    require(good.any() and np.all(np.diff(t) > 0), "empty or duplicate exposure times")
    _, group, count = np.unique(bin_edges(t, good)[good], return_inverse=True, return_counts=True)
    means = np.bincount(group, weights=t[good]) / count
    require(means.shape == stored.shape and np.allclose(means, stored, rtol=0, atol=1e-12), "bin times disagree")
    return stored - np.bincount(group, weights=correction[good]) / count, int(good.sum())


def displacements(reference, trial):
    require(reference.shape == trial.shape and reference.shape[1:] == (2,) and len(reference), "invalid tracks")
    delta = trial - reference
    require(np.isfinite(delta).all(), "nonfinite track")
    length = np.linalg.norm(delta, axis=1)
    return {
        "median_pixels": round(float(np.median(length)), 10),
        "maximum_pixels": round(float(length.max()), 10),
        "median_column_row_pixels": np.median(delta, axis=0).round(10).tolist(),
        "changed_nearest_bins": int((np.rint(reference) != np.rint(trial)).any(axis=1).sum()),
    }


def common_origin(state, times, spacecraft, sun, orbit):
    """Translate the target into the observer's heliocentric coordinates at the reception epoch.

    Both light-time evaluations subtract the same Sun vector. The production sky routine
    translates the observer into barycentric coordinates instead. Both use the fit's dynamics.
    """
    grid, _ = orbit.planets()
    correction = orbit.correction()

    def line(dt):
        require(np.min(dt) >= grid[0] and np.max(dt) <= grid[-1], "outside planetary correction grid")
        shift = np.column_stack([np.interp(dt, grid, c) for c in correction.T])
        return (orbit.seasons.kepler(state[:3], state[3:], dt) + shift - sun) - spacecraft

    elapsed = times - orbit.T0
    delay = np.linalg.norm(line(elapsed), axis=1) / orbit.seasons.LIGHT
    return line(elapsed - delay)


def project(frame, state, times, corrected, stage, orbit, search):
    from astropy.coordinates import get_body_barycentric
    from astropy.time import Time

    # Keep the clock and frame interventions separate. The last pair gives the local rate per second.
    epochs = np.concatenate((times, corrected, times - 1 / SECONDS, times + 1 / SECONDS))
    craft = search.tess_positions(stage, 19, epochs)
    sun = get_body_barycentric("sun", Time(epochs + OFFSET, format="jd", scale="tdb")).xyz.to_value("au").T
    site = craft + sun
    n = len(times)
    lines = orbit.sky(state, epochs, site)
    omitted = orbit.sky(state, times, craft[:n])
    directions = np.vstack((lines, omitted))
    ra = np.degrees(np.arctan2(directions[:, 1], directions[:, 0])) % 360
    dec = np.degrees(np.arcsin(directions[:, 2] / np.linalg.norm(directions, axis=1)))
    pixels = frame.all_world2pix(np.column_stack((ra, dec)), 0) + 1
    baseline, clock, early, late, wrong = np.split(pixels, 5)

    # The second projection uses one-based raw pixels directly and declination from atan2.
    x, y, z = common_origin(state, times, craft[:n], sun[:n], orbit).T
    angles = np.degrees(np.column_stack((np.arctan2(y, x), np.arctan2(z, np.hypot(x, y)))))
    translated = frame.all_world2pix(angles, 1)
    rate = (late - early) / 2
    linear = baseline + rate * ((corrected - times) * SECONDS)[:, None]
    return {
        "mid_bin_raw_column_row": baseline[n // 2].round(10).tolist(),
        "same_origin": displacements(baseline, translated),
        "omit_sun_from_spacecraft": displacements(baseline, wrong),
        "subtract_barycorr": displacements(baseline, clock),
        "median_rate_pixels_per_day": np.median(rate * SECONDS, axis=0).round(8).tolist(),
        "clock_linearization_max_error_pixels": displacements(clock, linear)["maximum_pixels"],
    }


def validate(record):
    """Distinguish the historical replay invariants from predictions that may fail."""
    require(record["same_origin"]["maximum_pixels"] < 0.001, "origin translation changes the track")
    require(record["omit_sun_from_spacecraft"]["median_pixels"] > 0.001, "omitted-origin control is insensitive")
    archive = record["retained"]
    require(
        np.allclose(record["mid_bin_raw_column_row"], archive["mid_bin_raw_column_row"], rtol=0, atol=0.001),
        "historical midpoint mismatch",
    )
    require(archive["zero_offset_score"] == 7.70, "wrong retained score")


def build_result(data):
    from astropy.io import fits
    from astropy.utils import iers

    iers.conf.auto_download = False
    sys.path.insert(0, str(EVIDENCE))
    import blind_s19_ccd4_astrometry as orbit
    import blind_search_s19 as search

    from tess.ffi_field import frame_wcs
    from tess.field_reader import bin_edges

    binned, stage = data / "binned", data / "stage2"
    files = {
        "bins": binned / "bins.json",
        "field": binned / "field.json",
        "times": binned / "time.npy",
        "wcs": binned / "wcs.txt",
        "vectors": stage / "19/tess-vectors.json",
        "eight_seasons": ORBITS,
        "three_seasons": orbit.SAMPLE,
        "flux_record": FLUX,
    }
    require(json.loads(files["field"].read_text()) == {"sector": 19, "camera": 1, "ccd": 4}, "wrong TESS field")
    vector_text = json.loads(files["vectors"].read_text())["result"]
    for marker in ("TESS (spacecraft) (-95)", "Center body name: Sun (10)", "ICRF", "JDTDB", "AU-D", "GEOMETRIC"):
        require(marker in vector_text, f"missing Horizons marker {marker}")
    metadata = json.loads(files["bins"].read_text())
    paths = sorted((data / "ffi").glob("*-s0019-1-4-*_ffic.fits"))
    require(len(paths) == metadata["frames"], "frame count mismatch")
    rows = orbit.parallel.ordered_map(read_exposure, paths)
    times = np.load(files["times"])
    fixed, accepted = corrected_bins(rows, times, bin_edges)
    require(accepted == metadata["accepted"] and len(times) == metadata["bins"], "bin support mismatch")
    states = np.loadtxt(ORBITS, skiprows=1)
    require(states.shape == (400, 6) and np.isfinite(states).all(), "wrong orbit sample")
    frame = frame_wcs(fits.Header.fromstring(files["wcs"].read_text()))
    result = project(frame, np.median(states, 0), times, fixed, stage, orbit, search)
    lines = FLUX.read_text().splitlines()
    mid = next(row for row in lines if row.startswith("real orbit at mid sector, raw "))
    score = next(row for row in lines if row.startswith("no offset flux "))
    result["retained"] = {
        "mid_bin_raw_column_row": list(map(float, mid.split()[-2:])),
        "zero_offset_score": float(score.split()[-1]),
        "flux_replay": "not run, V4 box median requires CUDA",
    }
    result["frames"], result["accepted"], result["bins"] = len(paths), accepted, len(times)
    result["barycorr_seconds_min_median_max"] = np.percentile((times - fixed) * SECONDS, [0, 50, 100]).round(6).tolist()
    result["sha256"] = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in files.items()}
    result["sha256"]["exposure_clock_rows"] = hashlib.sha256(json.dumps(rows, allow_nan=False).encode()).hexdigest()
    omission = result["omit_sun_from_spacecraft"]["median_pixels"]
    result["predictions"] = {
        "omission_between_one_and_three_pixels": 1 <= omission <= 3,
        "clock_shift_smaller_than_omission": result["subtract_barycorr"]["median_pixels"] < omission,
    }
    validate(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    modes.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        raw = np.array([[1.49, 2.0], [4.1, 3.0]])
        require(displacements(raw, raw + [0.02, 0])["changed_nearest_bins"] == 1, "rounding control failed")
        header = dict(CLOCK, TSTART=1, TSTOP=2, BARYCORR=0.003, DQUALITY=0)
        require(exposure(header) == (1.5, 0, 0.003), "clock control failed")
        try:
            exposure(dict(header, TIMEREF="LOCAL"))
        except ValueError:
            return
        raise ValueError("wrong clock accepted")
    if args.data is None:
        parser.error("--data is required for replay")
    payload = (json.dumps(build_result(args.data), indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        require(args.check.read_bytes() == payload, "observer geometry differs")
        print("observer geometry matches")
    else:
        args.out.write_bytes(payload)


if __name__ == "__main__":
    main()
