"""Checks of the signed-field conventions and of the fit on noiseless disks.

The module under test lives in docs/evidence/signed-field-control; it is loaded by path.
Seeds come from the retained ANU draw, not from literals.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "docs" / "evidence" / "signed-field-control" / "signed_field.py"


def load_module():
    spec = importlib.util.spec_from_file_location("signed_field", MODULE)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {MODULE}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def wrap(delta: float) -> float:
    return (delta + 180.0) % 360.0 - 180.0


def test_header_puts_east_to_the_left():
    sf = load_module()
    east, north = sf.sky_offsets(sf.make_wcs(40), 40)
    if not east[0, 0] > east[0, -1]:
        raise AssertionError("columns must increase to the west when CDELT1 is negative")
    if not north[-1, 0] > north[0, 0]:
        raise AssertionError("rows must increase to the north")


def test_receding_side_lies_at_position_angle():
    sf = load_module()
    pa = math.radians(70.0)
    east = np.array([10.0 * math.sin(pa)])
    north = np.array([10.0 * math.cos(pa)])
    v, _ = sf.disk_geometry(0.0, pa, math.radians(50.0), 200.0, 5.0, east, north)
    if not v[0] > 0.0:
        raise AssertionError("the point on the receding side must have positive velocity")


def test_noiseless_fit_recovers_angle_and_flip_turns_it_by_180():
    sf = load_module()
    east, north = sf.sky_offsets(sf.make_wcs(), sf.NPIX)
    value = sf.draw_values(1)[0]
    disk = sf.make_truth(0, value)
    clean = sf.model_map(disk, east, north)
    truth = math.degrees(disk.pa_rad) % 360.0
    fit = sf.fit_disk(clean, np.zeros_like(clean, dtype=bool), disk.beam_fwhm, east, north)
    if abs(wrap(fit["pa_deg"] - truth)) > 1.0:
        raise AssertionError(f"noiseless fit angle {fit['pa_deg']:.2f} differs from truth {truth:.2f}")
    flipped = sf.fit_disk(2.0 * disk.vsys - clean, np.zeros_like(clean, dtype=bool), disk.beam_fwhm, east, north)
    if abs(wrap(flipped["pa_deg"] - truth - 180.0)) > 1.0:
        raise AssertionError("a velocity flip must turn the position angle by 180 degrees")


def test_held_and_drawn_inclination():
    sf = load_module()
    east, north = sf.sky_offsets(sf.make_wcs(60), 60)
    clean, _ = sf.disk_geometry(0.0, 1.0, math.radians(40.0), 200.0, 5.0, east, north)
    mask = np.zeros_like(clean, dtype=bool)

    def tilt(width):
        given = None if width is None else (math.radians(60.0), width)
        return sf.fit_disk(clean, mask, 1.0, east, north, inclination=given)

    held, tight, loose, free = tilt(0.0), tilt(1e-5), tilt(1e3), tilt(None)
    if abs(held["inc_deg"] - 60.0) > 1e-9 or held["at_bound"]:
        raise AssertionError("a held inclination must stay at the value given and count as no bound")
    if abs(tight["inc_deg"] - 60.0) > 0.1:
        raise AssertionError("a narrow width must hold the inclination")
    if abs(loose["inc_deg"] - free["inc_deg"]) > 0.01 or abs(free["inc_deg"] - 60.0) < 5.0:
        raise AssertionError("a wide width must leave the free fit, which differs from the value given")
    # Where a finite width balances the data, the slope of the misfit cost cancels that of the Gaussian term.
    width, step = 0.02, 0.003
    drawn = math.radians(tilt(width)["inc_deg"])
    costs = [
        sf.fit_disk(clean, mask, 1.0, east, north, inclination=(drawn + move, 0.0))["cost"] for move in (-step, step)
    ]
    slope, pull = (costs[1] - costs[0]) / (2 * step), (math.radians(60.0) - drawn) / width**2
    if not pull > 0.5 or abs(slope - pull) > 0.01 * pull:
        raise AssertionError(f"the misfit slope {slope:.3f} must balance the pull {pull:.3f} of the Gaussian term")
    if not held["cost"] > free["cost"]:
        raise AssertionError("a wrong held inclination must cost fit quality")
    if abs(wrap(held["pa_deg"] - math.degrees(1.0))) > 1.0:
        raise AssertionError("a wrong held inclination must leave the position angle of a clean disk")


def test_robust_loss_and_the_bound_count():
    sf = load_module()
    east, north = sf.sky_offsets(sf.make_wcs(60), 60)
    clean, _ = sf.disk_geometry(0.0, 1.0, math.radians(50.0), 200.0, 5.0, east, north)
    mask = np.zeros_like(clean, dtype=bool)
    spoiled = clean.copy()
    spoiled[5:20, 5:20] += 1500.0
    plain = sf.fit_disk(spoiled, mask, 1.0, east, north)
    robust = sf.fit_disk(spoiled, mask, 1.0, east, north, robust=2.0)
    away = [abs(wrap(fit["pa_deg"] - math.degrees(1.0))) for fit in (plain, robust)]
    if not (away[0] > 10.0 and away[1] < 2.0):
        raise AssertionError(f"a patch of extreme pixels must turn the plain fit alone, got {away}")
    spec = importlib.util.spec_from_file_location("held_inclination", MODULE.with_name("held_inclination.py"))
    if spec is None or spec.loader is None:
        raise ImportError("cannot load held_inclination.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    fit = {"vsys": 0.0, "inc_deg": 85.0, "vmax": 999.992, "rturn": 25.0}
    if module.bounds_met(fit, held=False) != ["inc", "vmax"] or module.bounds_met(fit, held=True) != ["vmax"]:
        raise AssertionError("a fit just short of a wall counts, and a held inclination does not")
    for radius, met in ((49.9998, ["rturn"]), (0.50003, ["rturn"]), (49.9, [])):
        if module.bounds_met({**fit, "vmax": 200.0, "rturn": radius}, held=True) != met:
            raise AssertionError(f"a turnover radius of {radius} must give the bounds {met}")


def test_an_impossible_width_is_refused():
    sf = load_module()
    east, north = sf.sky_offsets(sf.make_wcs(20), 20)
    flat, mask = np.zeros((20, 20)), np.zeros((20, 20), dtype=bool)
    for width, robust in ((-0.1, None), (0.1, 2.0)):
        with pytest.raises(ValueError, match="width"):
            sf.fit_disk(flat, mask, 1.0, east, north, inclination=(0.8, width), robust=robust)
