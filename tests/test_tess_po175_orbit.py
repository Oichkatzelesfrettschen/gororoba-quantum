"""Synthetic checks of the Pan-STARRS1 places and the two orbit fits of 2018 PO175.

Scripts under docs/evidence/tess-tglc-star-model: po175_orbit_data.py, po175_orbit_stack.py and po175_orbit_fit.py.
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
import po175_orbit_data as data  # noqa: E402
import po175_orbit_stack as stack  # noqa: E402
import po175_ps1_stack as ps1  # noqa: E402

RA, DEC = 56.0, 38.0


def require(holds):
    if not holds:
        raise AssertionError


def test_peak_is_read_below_the_grid():
    # a saddle and a bowl have no top; a top two steps away is held to one step
    row, column = np.mgrid[-1:2, -1:2]
    require(np.all(stack.vertex(column**2 - row**2) == 0))
    require(np.all(stack.vertex(column**2 + row**2) == 0))
    require(np.allclose(stack.vertex(-((column - 2.0) ** 2) - row**2), [1.0, 0.0]))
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
    # fitted on every other miss and read on the misses it did not see
    k = stack.error_scale(miss[::2], unit[::2])
    require(0.66 <= stack.coverage(miss[1::2], k * unit[1::2]) <= 0.71)
    require(stack.coverage(miss[1::2], k / 2 * unit[1::2]) < 0.55)


def test_the_list_time_is_tai_at_the_middle_of_the_exposure():
    # TAI less UTC is 34 s before the leap second of 2012-07-01 and 35 s after it
    for mjd, seconds in ((56000.3, 34.0), (56300.3, 35.0)):
        require(abs((mjd - data.utc(mjd)) * 86400 - seconds) < 1e-3)
    middle = 56000.3
    require(stack.checked_start(middle, middle - 15.0 / 86400, 30.0) == middle - 15.0 / 86400)
    # the planted defect: the list's time taken as the start of the exposure
    with pytest.raises(ValueError, match="middle of the exposure"):
        stack.checked_start(middle, middle, 30.0)


def test_the_season_epoch_leaves_out_an_exposure_of_no_weight_and_cancels_a_drift():
    times = np.array([56000.0, 56010.0, 56030.0, 56100.0])
    share = np.array([0.25, 0.25, 0.5, 0.0])
    epoch = stack.epoch_of(share, times)
    require(epoch == 56017.5)
    drift = 0.003 * (times - 56000.0)
    require(abs((share * drift).sum() / share.sum() - 0.003 * (epoch - 56000.0)) < 1e-12)
    # the planted defect: the exposure nearest the mean time, here one the drift has moved
    require(abs(times[np.argmin(np.abs(times - epoch))] - epoch) > 5.0)


def test_the_tie_takes_the_scatter_between_exposures():
    spread = np.array([[-0.01, 0.0], [0.0, -0.01], [0.01, 0.01], [0.0, 0.0]])
    stars = [spread + [shift, 0.0] for shift in (-0.2, 0.0, 0.2)] + [spread[:2], spread + [5.0, 5.0]]
    share = np.array([1.0, 1.0, 1.0, 1.0, 0.0])
    tie = stack.tie_of(share, stars)
    require(np.abs(tie["tie"]).max() < 0.01 and tie["exposures"] == 3 and tie["stars"] == 12)
    require(abs(tie["weight"] - 0.75) < 1e-12)
    require(abs(tie["error"][0] - 0.2 / math.sqrt(3)) < 1e-3)
    # the planted defect: the error from the stars within each exposure alone
    require(tie["formal"][0] < 0.01)
    # where the exposures agree, the formal error stands
    require(stack.tie_of(share[:3], [spread] * 3)["error"][0] == stack.tie_of(share[:3], [spread] * 3)["formal"][0])
    with pytest.raises(ValueError, match="no weight"):
        stack.tie_of(np.array([1.0]), [spread[:2]])


def test_a_star_of_one_image_file_enters_once():
    one, two, other = ("stk.a", 1.0, 2.0), ("stk.a", 3.0, 4.0), ("stk.b", 1.0, 2.0)
    parts = [(one, (0.1, 0.1)), (two, (0.2, 0.2)), (one, (0.1, 0.1)), (other, (0.3, 0.3))]
    # a key on the file alone or on the star alone would leave two, and a count of every row four
    require(stack.once(parts) == [(0.1, 0.1), (0.2, 0.2), (0.3, 0.3)])


def test_the_stated_place_is_the_track_less_the_tie_with_both_errors():
    row = {"sigma_psf": "0.5", "S": "10", "east": "1.0", "north": "0.5", "gaia_east": "-0.2", "gaia_north": "0.1"}
    row |= {"gaia_east_error": "0.03", "gaia_north_error": "0.0", "track_ra": "56.0", "track_dec": "60.0"}
    (out,) = stack.finish([row], 1.0)
    require((out["offset_east"], out["offset_north"]) == ("1.200", "0.400"))
    require(abs(float(out["ra"]) - (56.0 + 1.2 / 3600 / 0.5)) < 1e-7)
    require(abs(float(out["dec"]) - (60.0 + 0.4 / 3600)) < 1e-7)
    require(out["sigma_east"] == f"{math.hypot(math.sqrt(2) * 0.05, 0.03):.3f}")
    (tied,) = stack.finish([row | {"gaia_north_error": "0.09"}], 1.0)
    require(tied["sigma_north"] == f"{math.hypot(math.sqrt(2) * 0.05, 0.09):.3f}")
    (faint,) = stack.finish([row | {"S": "2.99"}], 1.0)
    require((faint["sigma_east"], faint["sigma_north"]) == ("nan", "nan"))


def test_the_orbit_fit_takes_the_installed_rebound_with_the_package_on_the_path():
    package = HERE.parents[2] / "gororoba_quantum"
    pytest.importorskip("assist")
    code = f"import sys; sys.path[:0] = [{str(package)!r}, {str(HERE)!r}]; "
    code += "import po175_orbit_fit as f; f.rebound.Simulation()"
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120, check=False)
    require(done.returncode == 0)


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
    # two years after the Gaia epoch, so that each star's proper motion has moved it
    row = {"image": "rings.v3.skycell.0001.001.wrp.r.55500_00000", "filter": "r", "mjd": "58119.0"}
    years, motion_east, motion_north = 2.0, 150.0, -90.0  # mas a year, the east one with cos(dec)
    fits.PrimaryHDU(data.astype(np.float32), header).writeto(tmp_path / ps1.cutouts(row)[0][1])
    gaia = {
        "ra": (RA + (east - motion_east * years / 1e3) / 3600 / math.cos(math.radians(DEC))).tolist(),
        "dec": (DEC + (north - motion_north * years / 1e3) / 3600).tolist(),
        "pmra": [motion_east] * 5,
        "pmdec": [motion_north] * 5,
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
out, fitted = {}, {}
for name in ("A", "B"):
    result = fitted[name] = f.fit(name, obs)
    value, error = f.element_errors(name, result)
    gap = value - want
    gap[3:6] = (gap[3:6] + 180.0) % 360.0 - 180.0
    # the whitened prediction of the fitted places is a projection on the six parameters
    cov = f.predicted(name, result, obs)[1]
    out[name] = {"chi2": result["chi2"], "gap": (gap / error).tolist(), "trace": float(np.trace(cov) / 0.1**2)}
# the planted defect: the early places moved half an arcsec north and south in turn
for k, o in enumerate(obs):
    if o["data"] == "PS1":
        o["dec"] += (-1) ** k * 0.5 / 3600
out["moved"] = f.fit("B", obs)["chi2"]
# places of one night share their error: each error grows by the root of the night's count, and pairs read their product
night = [{"mjd": m, "se": 0.1, "sn": 0.1} for m in (58000.2, 58000.3, 58001.2)]
out["night"] = [o["se"] for o in f.by_night(night)]
out["pairs"] = f.night_correlation(night, np.array([[0.1, 0.1], [0.1, -0.1], [0.1, 0.1]]))[0].tolist()
# the gap from the orbit over a season: a linear one leaves nothing at the weighted mean time, a curved one does
state = fitted["A"]
times = [55450.0, 55480.0, 55570.0]
look = [{"data": "PS1", "station": "F51", "mjd": m, "ra": 0.0, "dec": 0.0, "se": 1.0, "sn": 1.0} for m in times]
model = f.lines_a(state["state"], *f.sites_a(look))
epoch = float(np.mean(times))
for power in (1, 2):
    bend = [0.2 * ((m - times[0]) / 120.0) ** power for m in times + [epoch]]
    mid = f.lines_a(state["state"], *f.sites_a([{**look[0], "mjd": epoch}]))
    rows = [
        {"season": "2010", "share": "1", "mjd_utc": m, "jpl_ra": np.degrees(np.arctan2(n[1], n[0])) % 360,
         "jpl_dec": np.degrees(np.arcsin(n[2])) - d / 3600}
        for m, n, d in zip(times + [epoch], [*model, mid[0]], bend)
    ]
    place = {"season": "2010", "mjd": epoch, "track_ra": rows[-1]["jpl_ra"], "track_dec": rows[-1]["jpl_dec"]}
    got = f.drift(state, rows[:-1], [place])[0]
    out[f"bend{power}"] = [float(got["mean_less_epoch_north"]), float(np.mean(bend[:-1]) - bend[-1])]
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
        require(len(out[name]["gap"]) == 7)
        require(max(abs(v) for v in out[name]["gap"]) < 1.0)
        require(abs(out[name]["trace"] - 6.0) < 0.05)
    require(out["moved"] > 50.0)
    require(np.allclose(out["night"], [0.1 * math.sqrt(2), 0.1 * math.sqrt(2), 0.1]))
    require(np.allclose(out["pairs"], [1.0, -1.0]))
    require(abs(out["bend1"][0]) < 1e-3)
    require(out["bend2"][1] > 0.02 and abs(out["bend2"][0] - out["bend2"][1]) < 1e-3)
