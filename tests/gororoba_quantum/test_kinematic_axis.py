"""Checks of the model-free kinematic axis, its three-way verdict and the seal on five galaxies.

The module under test lives in docs/evidence/signed-field-control; it is loaded by path.
Seeds come from the retained ANU draw, not from literals.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "docs" / "evidence" / "signed-field-control"
NPIX = 60


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


sf = load("signed_field")
ka = load("kinematic_axis")


@pytest.fixture(scope="module")
def scene():
    """A small masked disk with a 2.5 arcsec beam, parameters from index 0 of the draw."""
    value = sf.draw_values(1)[0]
    drawn = sf.make_truth(0, value)
    east, north = sf.sky_offsets(sf.make_wcs(NPIX), NPIX)
    rng = np.random.default_rng(value)
    mask = (rng.random((NPIX, NPIX)) < sf.MASK_FRACTION) | (np.hypot(east, north) > 12.0)
    disk = replace(drawn, beam_fwhm=2.5, mask=mask)
    clean = sf.model_map(disk, east, north)
    return disk, east, north, clean + rng.normal(0.0, 3.0, clean.shape), rng


def measure(scene, data, east=None, mask=None):
    disk, x, north, _, _ = scene
    mask = disk.mask if mask is None else mask
    sigma = np.full(data.shape, 3.0)
    return ka.axis_of_field(data, mask, sigma, x if east is None else east, north, 2.5)


def test_axis_follows_flip_and_mirror(scene):
    disk, _, _, data, _ = scene
    truth = math.degrees(disk.pa_rad) % 360.0
    plain = measure(scene, data)
    if ka.turn_between(plain["pa_deg"], truth) > 3.0 or plain["failed"] or plain["short"]:
        raise AssertionError(f"the axis of an ordered disk must be {truth:.1f} with no failed check, got {plain}")
    if abs(plain["vsys_kms"] - disk.vsys) > 3.0:
        raise AssertionError("the fitted systemic velocity must be the disk's")
    flipped = measure(scene, 2.0 * disk.vsys - data)
    if ka.turn_between(flipped["pa_deg"], truth + 180.0) > 3.0:
        raise AssertionError("a velocity flip must turn the axis by 180 degrees, not leave it")
    mirrored = measure(scene, data[:, ::-1], mask=disk.mask[:, ::-1])
    if ka.turn_between(mirrored["pa_deg"], -truth) > 3.0:
        raise AssertionError("mirrored columns must give minus the angle")


def test_noise_and_wild_pixels_fail_the_order_checks(scene):
    disk, _, _, data, rng = scene
    noise = measure(scene, rng.normal(0.0, 100.0, data.shape))
    if "odd_share" not in noise["failed"]:
        raise AssertionError(f"pure noise splits its variance between odd and even parts, got {noise}")
    wild = data.copy()
    wild[20:32, 20:32] = 1500.0
    spoiled = measure(scene, wild)
    if "extreme_share" not in spoiled["failed"] or spoiled["extreme_place"] is None:
        raise AssertionError(f"a block of wild pixels must fail the extreme share and have a place, got {spoiled}")


GOOD = {"beams": 9.0, "entered": 0.9, "twist_deg": 5.0, "odd_share": 0.9, "residual_ratio": 0.1}
GOOD |= {"amplitude_kms": 90.0, "extreme_share": 0.0}


@pytest.mark.parametrize(
    ("key", "value", "failed", "short"),
    [
        ("beams", 7.9, [], ["beams"]),
        ("entered", 0.29, [], ["entered"]),
        ("twist_deg", None, [], ["annuli"]),
        ("twist_deg", 30.1, ["twist"], []),
        ("odd_share", 0.74, ["odd_share"], []),
        ("residual_ratio", 0.51, ["residual_ratio"], []),
        ("amplitude_kms", 19.9, ["amplitude"], []),
        ("extreme_share", 0.051, ["extreme_share"], []),
    ],
)
def test_each_check_alone_fails_or_shortens_a_field(key, value, failed, short):
    if ka.order_checks(GOOD) != ([], []) or ka.order_checks(GOOD | {key: value}) != (failed, short):
        raise AssertionError(f"{key} = {value} must give failed {failed} and short {short}")


def test_a_straight_gradient_passes_as_rotation(scene):
    _, east, _, _, rng = scene
    found = measure(scene, 10.0 * east + rng.normal(0.0, 3.0, east.shape))
    if found["failed"] or ka.turn_between(found["pa_deg"], 90.0) > 3.0:
        raise AssertionError(f"the axis cannot tell a gradient from rotation, a stated limit; got {found}")


def test_no_verdict_t_unless_both_fields_pass():
    def field(pa, spread=2.0, failed=(), short=()):
        return {"pa_deg": pa, "spread_deg": spread, "failed": list(failed), "short": list(short)}

    cases = (
        ("T", field(10.0), field(100.0)),
        ("T", field(10.0), field(190.0)),
        ("D", field(10.0), field(12.0)),
        ("D", field(10.0), field(100.0, failed=["odd_share"])),
        ("undecided", field(10.0), field(100.0, short=["beams"])),
        ("undecided", field(10.0), field(100.0, failed=["odd_share"], short=["beams"])),
        ("undecided", field(10.0, spread=20.0), field(50.0, spread=20.0)),
    )
    for expected, stars, gas in cases:
        got = ka.decide(stars, gas)
        if got["verdict"] != expected:
            raise AssertionError(f"{stars} with {gas} must give {expected}, got {got}")
        if expected == "undecided" and not got["would_decide"]:
            raise AssertionError("an undecided case names the reading that would decide it")


def test_the_five_stay_sealed(tmp_path, monkeypatch):
    held = json.loads((HERE / "held_record.json").read_text(encoding="utf-8"))
    if list(ka.SEALED) != held["summary"]["agree_under_no_fit"]:
        raise AssertionError("the sealed list must be the galaxies that agree under no fit")
    monkeypatch.setattr(sf, "MAPS_ROOT", tmp_path)  # no file there: the seal must raise before an open is tried
    for key in ka.SEALED:
        name = f"maps/manga-{key}-MAPS-SPX-MILESHC-MASTARSSP.fits.gz"
        for plateifu, file in ((key, "other.fits.gz"), ("10001-12702", name)):
            with pytest.raises(ka.SealedError):
                ka.read_fields(plateifu, file, unseal=False)
        with pytest.raises(FileNotFoundError):
            ka.read_fields(key, name, unseal=True)
