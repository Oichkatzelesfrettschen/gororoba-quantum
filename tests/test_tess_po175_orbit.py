"""Synthetic checks of the Pan-STARRS1 places and the two orbit fits of 2018 PO175.

Scripts under docs/evidence/tess-tglc-star-model: po175_orbit_stack.py and po175_orbit_fit.py.
"""

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("astropy")
pytest.importorskip("scipy")
from astropy.io import fits  # noqa: E402
from astropy.wcs import WCS  # noqa: E402

HERE = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"
sys.path.insert(0, str(HERE))
import po175_orbit_stack as stack  # noqa: E402
import po175_ps1_stack as ps1  # noqa: E402

RA, DEC = 56.0, 38.0


def require(holds):
    if not holds:
        raise AssertionError


def test_peak_is_read_below_the_grid():
    step, half = 0.25, 40
    axis = np.arange(-half, half + 1) * step
    east, north = np.meshgrid(axis, axis)
    top = 10 * np.exp(-((east - 0.37) ** 2 + (north + 0.61) ** 2) / (2 * 0.5**2))
    _, x, y, (row, column) = stack.peak(top, np.ones_like(top), (0.0, 0.0), step=step)
    require(math.hypot(x - 0.37, y + 0.61) < 0.02)
    # the planted defect: the grid point alone misses by more than the refined place
    require(math.hypot(axis[column] - 0.37, axis[row] + 0.61) > 0.1)


def test_error_factor_covers_and_a_halved_one_does_not():
    unit = np.full(1000, 0.2)
    miss = unit * 1.3 * np.linspace(-1.5, 1.5, 1000)
    k = stack.error_scale(miss, unit)
    require(0.55 <= stack.coverage(miss, k * unit) <= 0.80)
    require(stack.coverage(miss, k / 2 * unit) < 0.55)


def test_a_planted_plate_offset_is_read_from_the_stars(tmp_path):
    size = 480
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs.wcs.crval, wcs.wcs.crpix = [RA, DEC], [size / 2 + 1, size / 2 + 1]
    wcs.wcs.cdelt = [-ps1.SCALE / 3600, ps1.SCALE / 3600]
    header = wcs.to_header()
    header["HIERARCH FPA.ZP"], header["EXPTIME"] = 25.0, 40.0
    shift_east, shift_north, fwhm = 0.20, -0.12, 1.2
    rng = np.random.default_rng(57552)
    data = rng.normal(0.0, 1.0, (size, size))
    y, x = np.mgrid[:size, :size]
    east = np.array([-30.0, -10.0, 12.0, 31.0, 5.0])
    north = np.array([20.0, -25.0, 8.0, -12.0, 33.0])
    for e, n in zip(east, north, strict=True):
        cx, cy = wcs.all_world2pix(
            RA + (e + shift_east) / 3600 / math.cos(math.radians(DEC)), DEC + (n + shift_north) / 3600, 0
        )
        data += 3000.0 * stack.moffat((x - float(cx)) ** 2 + (y - float(cy)) ** 2, fwhm / ps1.SCALE)
    row = {"image": "rings.v3.skycell.0001.001.wrp.r.55500_00000", "filter": "r", "mjd": "57388.5"}
    fits.PrimaryHDU(data.astype(np.float32), header).writeto(tmp_path / ps1.cutouts(row)[0][1])
    gaia = {
        "ra": (RA + east / 3600 / math.cos(math.radians(DEC))).tolist(),
        "dec": (DEC + north / 3600).tolist(),
        "pmra": [0.0] * 5,
        "pmdec": [0.0] * 5,
        "phot_g_mean_mag": [17.0] * 5,
        "ruwe": [1.0] * 5,
    }
    found = np.array(stack.gaia_offsets(tmp_path, row, gaia, fwhm))
    require(len(found) == 5)
    require(np.abs(np.median(found, 0) - [shift_east, shift_north]).max() < 0.03)


FITS = """
import json, sys
sys.path.insert(0, sys.argv[1])
import po175_orbit_fit as f
import numpy as np
from astropy.time import Time

truth = np.array([15.0, 33.6, 14.3, -2.85e-3, 1.0e-3, 2.0e-4])
mjds = [55450.3, 55850.4, 56230.3, 56600.4, 57000.3, 58350.4, 58800.3, 58860.2, 59100.4, 59900.2, 60300.3, 60880.4]
obs = [{"data": "PS1" if m < 58000 else "ZTF", "station": "F51" if m < 58000 else "I41", "mjd": m, "ra": 0.0,
        "dec": 0.0, "se": 0.1, "sn": 0.1} for m in mjds]
days, site = f.sites_b(obs)
for o, n in zip(obs, f.b.places(truth, days, site)):
    o["ra"] = float(np.degrees(np.arctan2(n[1], n[0])) % 360)
    o["dec"] = float(np.degrees(np.arcsin(n[2])))
want = f.elements(f.at_epoch("B", truth))
out = {}
for name in ("A", "B"):
    result = f.fit(name, obs)
    value, error = f.element_errors(name, result)
    out[name] = {"chi2": result["chi2"], "gap": ((value - want) / error)[:3].tolist()}
# the planted defect: the early places moved half an arcsec north and south in turn
for k, o in enumerate(obs):
    if o["data"] == "PS1":
        o["dec"] += (-1) ** k * 0.5 / 3600
out["moved"] = f.fit("B", obs)["chi2"]
print(json.dumps(out))
"""


def test_the_two_fitters_recover_one_orbit_and_see_moved_places():
    run = subprocess.run(  # noqa: S603
        [sys.executable, "-c", "import rebound, sys; sys.exit(0 if hasattr(rebound, 'Simulation') else 77)"],
        capture_output=True,
        check=False,
    )
    if run.returncode:
        pytest.skip("astronomy REBOUND is unavailable")
    run = subprocess.run(  # noqa: S603
        [sys.executable, "-c", FITS, str(HERE)], capture_output=True, text=True, check=True, timeout=600
    )
    out = json.loads(run.stdout.strip().splitlines()[-1])
    for name in ("A", "B"):
        require(out[name]["chi2"] < 1.0)
        require(max(abs(v) for v in out[name]["gap"]) < 1.0)
    require(out["moved"] > 50.0)
