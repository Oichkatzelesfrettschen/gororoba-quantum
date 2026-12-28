"""Planted radio lines in correlated and white noise: coverage of the stated errors. Writes planted.json.

"$PYTHON" docs/evidence/spectra-radio/planted.py --out docs/evidence/spectra-radio/planted.json
"$PYTHON" docs/evidence/spectra-radio/planted.py --check docs/evidence/spectra-radio/planted.json
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from astropy import units as u

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402
from spectra.radio import HI_REST, RadioLine, RadioSpectrum, frequency_of, make_radio, measure_line  # noqa: E402

# Value 1 of docs/evidence/anu_qrng/draw-2026-12-28T174219Z.json.
ACCEPTANCE_SEED = 32601
DRAWS = 500
CHANNELS = 512
STEP = 5.0  # km/s
CENTER = 1500.0  # km/s, radio convention
BOXCAR = 4  # channels averaged for correlated noise: noise factor 2
PEAK = 10.0  # noise units
WINDOW = (CENTER - 300.0, CENTER + 300.0)
PROFILES = ("gaussian", "horned")


def signal(profile: str, velocity: np.ndarray) -> np.ndarray:
    """Planted line, symmetric about CENTER, with peak PEAK."""
    x = velocity - CENTER
    if profile == "gaussian":
        shape = np.exp(-0.5 * (x / 64.0) ** 2)
    else:
        horns = np.exp(-0.5 * ((x - 120.0) / 25.0) ** 2) + np.exp(-0.5 * ((x + 120.0) / 25.0) ** 2)
        shape = horns + 0.5 / (1.0 + np.exp((np.abs(x) - 120.0) / 8.0))
    return PEAK * shape / shape.max()


def axis() -> np.ndarray:
    return CENTER + STEP * (np.arange(CHANNELS) - CHANNELS / 2 + 0.5)


def template(frame: str = "barycentric", convention: str = "radio") -> RadioSpectrum:
    velocity = axis() * u.km / u.s
    return make_radio(
        frequency=frequency_of(velocity, HI_REST, "radio"),
        flux=np.zeros(CHANNELS) * u.Jy,
        rest_frequency=HI_REST,
        convention=convention,
        frame=frame,
        ra=271.0 * u.deg,
        dec=30.0 * u.deg,
    )


def noise(seed: int, draws: int, correlated: bool) -> np.ndarray:
    """Unit-variance channel noise, one row per draw."""
    width = BOXCAR if correlated else 1
    white = np.random.default_rng([seed, width]).standard_normal((draws, CHANNELS + width - 1))
    rows = np.lib.stride_tricks.sliding_window_view(white, width, axis=1).sum(axis=2)
    return np.asarray(rows / np.sqrt(width))


def measure(row: np.ndarray, record: RadioSpectrum, correlated: bool) -> RadioLine:
    spectrum = RadioSpectrum(record.spectral, row * u.Jy, record.frame)
    return measure_line(spectrum, WINDOW, correlated=correlated)


def arm(profile: str, rows: np.ndarray, estimate: bool) -> dict[str, Any]:
    """Coverage of one profile on the noise rows; `estimate` False forces the noise factor to 1."""
    record = template()
    truth = signal(profile, record.velocity)
    lines = ordered_map(partial(measure, record=record, correlated=estimate), list(truth + rows))
    true = {"flux": float(np.sum(truth) * STEP), "centroid": CENTER, "midpoint": CENTER}
    out: dict[str, Any] = {"refused": sum(bool(line.refusal or line.width_refusal) for line in lines)}
    for name, value in true.items():
        measured = np.array([getattr(line, name) for line in lines])
        stated = np.array([getattr(line, f"{name}_error") for line in lines])
        # A refused quantity is NaN and counts as not covered; a width refusal leaves flux and centroid measured.
        out[f"{name}_coverage"] = float(np.mean(np.abs(measured - value) <= stated))
        out[f"{name}_scatter"] = float(np.nanstd(measured - value))
        out[f"{name}_median_error"] = float(np.nanmedian(stated))
    out["median_noise_factor"] = float(np.median([line.noise_factor for line in lines]))
    out["median_width"] = float(np.nanmedian([line.width for line in lines]))
    return out


def record_of(seed: int = ACCEPTANCE_SEED, draws: int = DRAWS) -> dict[str, Any]:
    boxcar, white = noise(seed, draws, True), noise(seed, draws, False)
    arms = {}
    for profile in PROFILES:
        arms[f"{profile}/correlated"] = arm(profile, boxcar, True)
        arms[f"{profile}/correlated-forced-1"] = arm(profile, boxcar, False)
        arms[f"{profile}/white"] = arm(profile, white, True)
    return {"seed": seed, "draws": draws, "channel_kms": STEP, "peak": PEAK, "true_noise_factor": 2.0, "arms": arms}


def swaps() -> dict[str, Any]:
    """Size of a wrong convention and of a wrong frame, each beside its closed form and the stated error."""
    rows = noise(ACCEPTANCE_SEED, 1, True)
    wide = 299792.458
    out: dict[str, Any] = {}

    # Convention: a line at 5000 km/s in the optical convention, read from one set of frequencies both ways.
    optical = (5000.0 + STEP * (np.arange(CHANNELS) - CHANNELS / 2 + 0.5)) * u.km / u.s
    frequency = frequency_of(optical, HI_REST, "optical")
    frequency = np.linspace(frequency[0].value, frequency[-1].value, CHANNELS) * u.MHz
    flux = (PEAK * np.exp(-0.5 * ((optical.value - 5000.0) / 64.0) ** 2) + rows[0]) * u.Jy
    found = {}
    for convention in ("optical", "radio"):
        record = make_radio(
            frequency=frequency, flux=flux, rest_frequency=HI_REST, convention=convention, frame="barycentric",
            ra=271.0 * u.deg, dec=30.0 * u.deg,
        )  # fmt: skip
        center = 5000.0 if convention == "optical" else 5000.0 / (1 + 5000.0 / wide)
        found[convention] = measure_line(record, (center - 300.0, center + 300.0))
    difference = found["optical"].midpoint - found["radio"].midpoint
    out["convention"] = {
        "difference_kms": difference,
        "closed_form_kms": found["optical"].midpoint * found["radio"].midpoint / wide,
        "midpoint_error_kms": found["optical"].midpoint_error,
        # The same form at the planted velocity, and its change for one midpoint error.
        "planted_closed_form_kms": 5000.0**2 / (wide + 5000.0),
        "midpoint_error_in_closed_form_kms": found["optical"].midpoint_error
        * (found["optical"].midpoint + found["radio"].midpoint)
        / wide,
    }

    # Frame: the same numbers declared LSRK and declared barycentric, each converted to barycentric.
    values = (signal("gaussian", axis()) + rows[0]) * u.Jy
    moved = {}
    for frame in ("barycentric", "lsrk"):
        record = template(frame)
        record = RadioSpectrum(record.spectral, values, frame).in_frame("barycentric")
        moved[frame] = measure_line(record, (WINDOW[0] - 30.0, WINDOW[1] + 30.0))
    out["frame"] = {
        "difference_kms": moved["lsrk"].midpoint - moved["barycentric"].midpoint,
        # The LSRK definition: 20 km/s toward RA 18h, Dec +30 (B1900), ICRS 270.96, 30.00; the target is 0.03 deg off.
        "closed_form_kms": -20.0,
        "midpoint_error_kms": moved["barycentric"].midpoint_error,
    }
    return out


def same(left: Any, right: Any) -> bool:
    """Equal structure with floats within 1e-6 relative, since BLAS kernels differ between hosts."""
    if isinstance(left, dict):
        return isinstance(right, dict) and left.keys() == right.keys() and all(same(left[k], right[k]) for k in left)
    if isinstance(left, float):
        return bool(np.isclose(left, right, rtol=1e-6, atol=1e-9))
    return bool(left == right)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
    result = {**record_of(), "swaps": swaps()}
    if args.out:
        args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=1, sort_keys=True))
        return 0
    held = json.loads(args.check.read_text(encoding="utf-8"))
    if not same(held, result):
        print("the record differs from a fresh run", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
