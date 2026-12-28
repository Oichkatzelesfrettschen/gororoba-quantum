"""The orbit of 2018 PO175 from its published ZTF places alone and with the Pan-STARRS1 season places, by two fitters.

    po175_orbit_fit.py WORK OUT

WORK holds mpc.tsv of po175_orbit_data.py; OUT holds places.tsv of po175_orbit_stack.py and receives the tables.
Fitter A moves the body with the leapfrog and planet places of blind_s19_ccd4_astrometry.integrate; fitter B with
REBOUND through second_fit.system and second_fit.places. They differ in the motion, the planets, the light time and
the code that places the telescopes. They share this file's residual, start, least squares, covariance and element
conversion, the table of observations and astropy's place of the Earth. The record is PREDICTIONS-po175-orbit.md.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import EarthLocation, get_body_barycentric
from astropy.time import Time
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, least_squares
from scipy.stats import chi2

# before any import that puts gororoba_quantum on the path, which holds a rebound.py of its own
import rebound

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "blind-s19-ccd4" / "astrometry"))
import blind_s19_ccd4_astrometry as a  # noqa: E402
import blind_s19_ccd4_ps1_stack as q  # noqa: E402
import second_fit as b  # noqa: E402

import parallel  # noqa: E402

AS = 180.0 * 3600.0 / math.pi
FLOOR, UNREPORTED = 0.10, 0.30  # arcsec, the weights the record fixes for the published places
TILT = math.radians(23.4392911)
ELEMENTS = ("a_au", "e", "i_deg", "node_deg", "peri_deg", "anomaly_deg", "q_au")
DISTANCE = 39.6  # au, the start of both fits
PALOMAR, HALEAKALA = (-116.8650, 33.3563, 1712.0), (-156.2559, 20.7075, 3055.0)


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def published(path):
    """The Minor Planet Center places with the weights of the record."""
    out = []
    for r in table(path):
        sigma = [max(float(r[k]), FLOOR) if r[k] else UNREPORTED for k in ("rmsra", "rmsdec")]
        out.append(
            {
                "data": "ZTF",
                "station": r["stn"],
                "mjd": float(Time(r["obstime"].rstrip("Z"), scale="utc").mjd),
                "ra": float(r["ra"]),
                "dec": float(r["dec"]),
                "se": sigma[0],
                "sn": sigma[1],
            }
        )
    return out


def stacked(path):
    """The Pan-STARRS1 season places of the body."""
    return [
        {
            "data": "PS1",
            "station": "F51",
            "mjd": float(r["mjd"]),
            "ra": float(r["ra"]),
            "dec": float(r["dec"]),
            "se": float(r["sigma_east"]),
            "sn": float(r["sigma_north"]),
            "season": r["season"],
        }
        for r in table(path)
        if r["body"] == "po175"
    ]


def frame(obs):
    """Unit vectors of the observed directions with their east and north."""
    ra, dec = np.radians([o["ra"] for o in obs]), np.radians([o["dec"] for o in obs])
    seen = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], 1)
    east = np.stack([-np.sin(ra), np.cos(ra), 0 * ra], 1)
    north = np.stack([-np.sin(dec) * np.cos(ra), -np.sin(dec) * np.sin(ra), np.cos(dec)], 1)
    return seen, east, north


def sites_a(obs):
    times = np.array([o["mjd"] for o in obs]) + 2400000.5 - 2457000.0
    both = {"I41": a.seasons.observer(times), "F51": q.haleakala(times)}
    return times, np.array([both[o["station"]][k] for k, o in enumerate(obs)])


def lines_a(state, times, site):
    """Fitter A's directions from the sites to the body, light's travel time included."""
    grid, _ = a.planets()
    path = CubicSpline(grid, a.integrate(state))
    dt = times - a.T0
    line = path(dt) - site
    for _ in range(2):
        line = path(dt - np.linalg.norm(line, axis=1) / a.seasons.LIGHT) - site
    return line / np.linalg.norm(line, axis=1)[:, None]


def sites_b(obs):
    time = Time([o["mjd"] for o in obs], format="mjd", scale="utc")
    earth = get_body_barycentric("earth", time).xyz.to_value(u.au).T
    out = earth.copy()
    for station, (lon, lat, height) in (("I41", PALOMAR), ("F51", HALEAKALA)):
        on = np.array([o["station"] == station for o in obs])
        place = EarthLocation.from_geodetic(lon * u.deg, lat * u.deg, height * u.m)
        out[on] += place.get_gcrs_posvel(time[on])[0].xyz.to_value(u.au).T
    return (time.tdb - b.START).to_value(u.day), out


FITTERS = {"A": (sites_a, lines_a, a.seasons.GM), "B": (sites_b, b.places, b.GAUSS)}


def start(obs, times, site, gm):
    """A circular-speed orbit through the observed direction nearest the fit's epoch, along the arc's motion."""
    seen = frame(obs)[0]
    order = np.argsort([o["mjd"] for o in obs])
    ztf = [k for k in order if obs[k]["data"] == "ZTF"]
    epoch = 2458829.0 - 2400000.5
    k = min(ztf, key=lambda i: abs(obs[i]["mjd"] - epoch))
    place = site[k] + DISTANCE * seen[k]
    motion = seen[ztf[-1]] - seen[ztf[0]]
    motion -= (motion @ place) * place / (place @ place)
    speed = math.sqrt(gm / np.linalg.norm(place))
    return np.concatenate([place, motion / np.linalg.norm(motion) * speed])


def fit(fitter, obs):
    """State, covariance, chi-square and residuals (arcsec, east and north) of one fitter on the observations."""
    sites, lines, gm = FITTERS[fitter]
    times, site = sites(obs)
    seen, east, north = frame(obs)
    sigma = np.array([[o["se"], o["sn"]] for o in obs])

    def residual(state):
        miss = (seen - lines(state, times, site)) * AS
        return np.stack([(miss * east).sum(1), (miss * north).sum(1)], 1)

    def gaps(state):
        return (residual(state) / sigma).ravel()

    first = start(obs, times, site, gm)
    scale = np.array([1e-2] * 3 + [1e-5] * 3)
    solved = least_squares(lambda z: gaps(first + z * scale), np.zeros(6), method="lm", diff_step=1e-6, x_scale="jac")
    state = first + solved.x * scale
    step = np.diag(scale) * 1e-3
    jac = np.stack([(gaps(state + h) - gaps(state - h)) / (2 * np.linalg.norm(h)) for h in step], 1)
    norm = np.linalg.norm(jac, axis=0)
    cov = np.linalg.inv((jac / norm).T @ (jac / norm)) / np.outer(norm, norm)
    return {"state": state, "cov": cov, "chi2": float((gaps(state) ** 2).sum()), "residual": residual(state)}


def at_epoch(fitter, state):
    """The state at fitter A's epoch: fitter B integrates its own the 0.4 days between the two."""
    if fitter == "A":
        return state
    sim = b.system(state)
    sim.integrate(float((Time(a.T0 + 2457000.0, format="jd", scale="utc").tdb - b.START).to_value(u.day)))
    body = sim.particles[len(b.PLANETS) + 1]
    return np.array([*body.xyz, *body.vxyz])


def elements(state):
    """Barycentric ecliptic elements by REBOUND's conversion."""
    c, s = math.cos(TILT), math.sin(TILT)
    turn = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    r, v = turn @ state[:3], turn @ state[3:]
    sim = rebound.Simulation()
    sim.G = b.GAUSS
    sim.add(m=1 + b.INNER + sum(b.PLANETS.values()))
    sim.add(x=r[0], y=r[1], z=r[2], vx=v[0], vy=v[1], vz=v[2])
    o = sim.particles[1].orbit(primary=sim.particles[0])
    angles = [math.degrees(x) % 360.0 for x in (o.Omega, o.omega, o.M)]
    return np.array([o.a, o.e, math.degrees(o.inc), *angles, o.a * (1 - o.e)])


def element_errors(fitter, result):
    state, scale = result["state"], np.sqrt(np.diag(result["cov"]))
    value = elements(at_epoch(fitter, state))
    slope = []
    for h in np.diag(scale) * 0.1:
        gap = elements(at_epoch(fitter, state + h)) - elements(at_epoch(fitter, state - h))
        gap[3:6] = (gap[3:6] + 180.0) % 360.0 - 180.0
        slope.append(gap / (2 * np.linalg.norm(h)))
    slope = np.stack(slope, 1)
    return value, np.sqrt(np.diag(slope @ result["cov"] @ slope.T))


def predicted(fitter, result, obs):
    """Residuals of observations the fit has not seen, and the covariance of its prediction of them, arcsec."""
    sites, lines, _ = FITTERS[fitter]
    times, site = sites(obs)
    seen, east, north = frame(obs)

    def residual(state):
        miss = (seen - lines(state, times, site)) * AS
        return np.stack([(miss * east).sum(1), (miss * north).sum(1)], 1).ravel()

    scale = np.sqrt(np.diag(result["cov"]))
    jac = np.stack(
        [(residual(result["state"] + h) - residual(result["state"] - h)) / (2 * h.sum()) for h in np.diag(scale) * 0.1],
        1,
    )
    return residual(result["state"]), jac @ result["cov"] @ jac.T


def timing(offset, sigma, rate):
    """Chi-square of the north offsets as one constant, and as one time error times each season's north rate."""
    w = 1 / sigma**2
    constant = (w * offset).sum() / w.sum()
    hours = (w * rate * offset).sum() / (w * rate**2).sum()
    return (
        (float(constant), float(w.sum() ** -0.5), float((w * (offset - constant) ** 2).sum())),
        (float(hours), float((w * rate**2).sum() ** -0.5), float((w * (offset - hours * rate) ** 2).sum())),
    )


def fit_one(task):
    """One fitter on one set of observations, with its elements and their errors."""
    fitter, obs = task
    result = fit(fitter, obs)
    result["elements"], result["errors"] = element_errors(fitter, result)
    return result


def control_floor(rows):
    """The error floor, added in quadrature, at which the control's offsets give chi-square equal to their number."""
    offset = np.array([float(r[f"offset_{axis}"]) for r in rows for axis in ("east", "north")])
    sigma = np.array([float(r[f"sigma_{axis}"]) for r in rows for axis in ("east", "north")])

    def excess(floor):
        return float((offset**2 / (sigma**2 + floor**2)).sum()) - len(offset)

    return float((offset**2 / sigma**2).sum()), len(offset), float(brentq(excess, 0.0, 1.0)) if excess(0.0) > 0 else 0.0


def derived(out, results, ztf, ps1, jpl):
    """What the results derive from the tables: changes, colors, the control, and after the opening a floor."""
    rows: list[dict[str, str]] = []

    def put(name, value, digits=4):
        rows.append({"name": name, "value": f"{value:.{digits}g}"})

    one, two = results["A", "ZTF"], results["A", "ZTF+PS1"]
    for k, name in enumerate(ELEMENTS):
        change = two["elements"][k] - one["elements"][k]
        put(f"{name} change", change)
        put(f"{name} change over ZTF error", change / one["errors"][k])
        put(f"{name} error ratio", one["errors"][k] / two["errors"][k])
        put(f"{name} JPL less ZTF over ZTF error", (jpl[name] - one["elements"][k]) / one["errors"][k])
        for data in ("ZTF", "ZTF+PS1"):
            gap = results["A", data]["elements"][k] - results["B", data]["elements"][k]
            put(f"{name} A less B over error, {data}", gap / min(results[f, data]["errors"][k] for f in FITTERS))
    mags = {r["band"]: (float(r["magnitude"]), float(r["error"])) for r in table(out / "photometry.tsv")}
    for blue, red in (("g", "r"), ("r", "i"), ("i", "z")):
        put(f"{blue}-{red}", mags[blue][0] - mags[red][0])
        put(f"{blue}-{red} error", math.hypot(mags[blue][1], mags[red][1]))
    control = [r for r in table(out / "places.tsv") if r["body"] == "xv50" and r["sigma_east"] != "nan"]
    for label, chosen in (("all seasons", control), ("2010 to 2014", [r for r in control if r["season"] != "2009"])):
        for axis in ("east", "north"):
            put(f"control mean {axis}, {label}", float(np.mean([float(r[f"offset_{axis}"]) for r in chosen])))
        value, count, floor = control_floor(chosen)
        put(f"control chi-square, {label}", value)
        put(f"control values, {label}", count)
        put(f"control floor arcsec, {label}", floor)
    later = [r for r in control if r["season"] != "2009"]
    worst = max(later, key=lambda r: abs(float(r["offset_east"]) / float(r["sigma_east"])))
    share = (float(worst["offset_east"]) / float(worst["sigma_east"])) ** 2
    put("control largest term, season", float(worst["season"]))
    put("control largest term, chi-square", share)
    floor = control_floor(later)[2]
    wide = [{**o, "se": math.hypot(o["se"], floor), "sn": math.hypot(o["sn"], floor)} for o in ps1]
    loose = fit_one(("A", ztf + wide))
    put("floored joint chi-square", loose["chi2"])
    for k, name in enumerate(ELEMENTS):
        put(f"{name} floored joint value", loose["elements"][k], 10)
        put(f"{name} floored error ratio", one["errors"][k] / loose["errors"][k])
    exposures = [r for r in table(out / "exposures.tsv") if r["body"] == "po175"]
    for axis in ("east", "north"):
        put(f"exact less daily track {axis}", -float(np.mean([float(r[f"spline_{axis}"]) for r in exposures])))
    write(out / "derived.tsv", rows)
    for r in rows:
        if "control" in r["name"] or "floored" in r["name"]:
            print(r["name"], r["value"])


def main(work, out):
    ztf, ps1 = published(work / "mpc.tsv"), stacked(out / "places.tsv")
    if {o["station"] for o in ztf} != {"I41"}:
        raise ValueError("the published places are not all from ZTF")
    write(out / "mpc-observations.tsv", table(work / "mpc.tsv"))
    write(out / "inputs.tsv", table(work / "inputs.tsv"))
    data = {"ZTF": ztf, "ZTF+PS1": ztf + ps1}
    orbit_rows, fit_rows, residual_rows, results = [], [], [], {}
    tasks = [(fitter, name) for fitter in FITTERS for name in data]
    solved = parallel.ordered_map(fit_one, [(fitter, data[name]) for fitter, name in tasks], min_items=2)
    for (fitter, name), result in zip(tasks, solved, strict=True):
        obs = data[name]
        results[fitter, name] = result
        value, error = result["elements"], result["errors"]
        dof = 2 * len(obs) - 6
        part = {
            d: float(
                ((result["residual"] / np.array([[o["se"], o["sn"]] for o in obs])) ** 2)[
                    [o["data"] == d for o in obs]
                ].sum()
            )
            for d in ("ZTF", "PS1")
        }
        fit_rows.append(
            {
                "fitter": fitter,
                "data": name,
                "places": len(obs),
                "chi2": f"{result['chi2']:.2f}",
                "dof": dof,
                "p": f"{chi2.sf(result['chi2'], dof):.3g}",
                "chi2_ZTF": f"{part['ZTF']:.2f}",
                "chi2_PS1": f"{part['PS1']:.2f}",
            }
        )
        orbit_rows += [
            {"fitter": fitter, "data": name, "element": e, "value": f"{v:.7f}", "error": f"{s:.3g}"}
            for e, v, s in zip(ELEMENTS, value, error, strict=True)
        ]
        residual_rows += [
            {
                "fitter": fitter,
                "data": name,
                "source": o["data"],
                "mjd": f"{o['mjd']:.6f}",
                "east": f"{r[0]:.3f}",
                "north": f"{r[1]:.3f}",
                "sigma_east": f"{o['se']:.3f}",
                "sigma_north": f"{o['sn']:.3f}",
            }
            for o, r in zip(obs, result["residual"], strict=True)
        ]
    jpl = json.loads((work / "jpl-elements.json").read_text())
    orbit_rows += [
        {"fitter": "JPL", "data": "published", "element": e, "value": f"{jpl[e]:.7f}", "error": ""} for e in ELEMENTS
    ]
    write(out / "orbit.tsv", orbit_rows)
    write(out / "fits.tsv", fit_rows)
    write(out / "residuals.tsv", residual_rows)

    # the ZTF orbit against the places it has not seen
    test_rows, reach_rows = [], []
    year2010 = [{"data": "PS1", "station": "F51", "mjd": 55197.0, "ra": 0.0, "dec": 0.0, "se": 1.0, "sn": 1.0}]
    for fitter in FITTERS:
        result = results[fitter, "ZTF"]
        miss, cov = predicted(fitter, result, ps1)
        total = cov + np.diag(np.array([[o["se"], o["sn"]] for o in ps1]).ravel() ** 2)
        value = float(miss @ np.linalg.solve(total, miss))
        for k, o in enumerate(ps1):
            test_rows.append(
                {
                    "fitter": fitter,
                    "season": o["season"],
                    "miss_east": f"{miss[2 * k]:.3f}",
                    "miss_north": f"{miss[2 * k + 1]:.3f}",
                    "orbit_error_east": f"{math.sqrt(cov[2 * k, 2 * k]):.3f}",
                    "orbit_error_north": f"{math.sqrt(cov[2 * k + 1, 2 * k + 1]):.3f}",
                    "place_error_east": f"{o['se']:.3f}",
                    "place_error_north": f"{o['sn']:.3f}",
                    "chi2_all": f"{value:.2f}",
                    "p": f"{chi2.sf(value, 2 * len(ps1)):.3g}",
                }
            )
        sites, lines, _ = FITTERS[fitter]
        line = lines(result["state"], *sites(year2010))[0]
        look = [
            {
                **year2010[0],
                "ra": math.degrees(math.atan2(line[1], line[0])) % 360,
                "dec": math.degrees(math.asin(line[2])),
            }
        ]
        axes = np.sqrt(np.linalg.eigvalsh(predicted(fitter, result, look)[1]))
        reach_rows.append(
            {
                "fitter": fitter,
                "major_2010": f"{axes[1]:.3f}",
                "minor_2010": f"{axes[0]:.3f}",
                "chi2_PS1": f"{value:.2f}",
            }
        )
        print(f"fitter {fitter}: ZTF orbit 1-sigma at 2010.0 {axes[1]:.2f} by {axes[0]:.2f} arcsec")
        print(f"fitter {fitter}: PS1 chi-square {value:.2f} on {2 * len(ps1)}")
    write(out / "ztf-predicts-ps1.tsv", test_rows)
    write(out / "ztf-reach.tsv", reach_rows)

    # the north offset from the JPL track, season by season, and what could make it
    rows = [r for r in table(out / "places.tsv") if r["body"] == "po175"]
    track = [{**o, "ra": float(r["track_ra"]), "dec": float(r["track_dec"])} for o, r in zip(ps1, rows, strict=True)]
    orbit_miss, orbit_cov = predicted("A", results["A", "ZTF"], track)
    joint = results["A", "ZTF+PS1"]["residual"][len(ztf) :]
    north_rows = []
    for k, r in enumerate(rows):
        daily = sum(float(r[key]) for key in ("offset_north", "gaia_north")) - float(r["spline_north"])
        north_rows.append(
            {
                "season": r["season"],
                "alias_north": f"{-float(r['spline_north']):.3f}",
                "gaia_north": r["gaia_north"],
                "offset_north": r["offset_north"],
                "sigma_north": r["sigma_north"],
                "daily_track_offset_north": f"{daily:.3f}",
                "ztf_orbit_less_jpl_north": f"{-orbit_miss[2 * k + 1]:.3f}",
                "ztf_orbit_error_north": f"{math.sqrt(orbit_cov[2 * k + 1, 2 * k + 1]):.3f}",
                "joint_residual_north": f"{joint[k, 1]:.3f}",
                "rate_north": r["rate_north"],
                "hours_needed": f"{daily / float(r['rate_north']):.2f}",
            }
        )
    write(out / "north.tsv", north_rows)
    sigma, rate = (np.array([float(r[k]) for r in north_rows]) for k in ("sigma_north", "rate_north"))
    models = []
    for key in ("daily_track_offset_north", "offset_north"):
        constant, clock = timing(np.array([float(r[key]) for r in north_rows]), sigma, rate)
        models.append(
            {
                "offset": key,
                "constant": f"{constant[0]:.3f}",
                "constant_error": f"{constant[1]:.3f}",
                "constant_chi2": f"{constant[2]:.2f}",
                "hours": f"{clock[0]:.3f}",
                "hours_error": f"{clock[1]:.3f}",
                "hours_chi2": f"{clock[2]:.2f}",
                "dof": len(rows) - 1,
            }
        )
    write(out / "north-models.tsv", models)
    for m in models:
        print(" ".join(f"{k} {v}" for k, v in m.items()))
    for r in fit_rows:
        print(" ".join(f"{k} {v}" for k, v in r.items()))
    for name in data:
        gap = results["A", name]["elements"] - results["B", name]["elements"]
        gap[3:6] = (gap[3:6] + 180.0) % 360.0 - 180.0
        print(name)
        for k, e in enumerate(ELEMENTS):
            sa, sb = results["A", name]["errors"][k], results["B", name]["errors"][k]
            one, two = results["A", name]["elements"][k], results["B", name]["elements"][k]
            print(f"  {e}: A {one:.7f} +- {sa:.2g}  B {two:.7f} +- {sb:.2g}  (A-B)/sigma {gap[k] / min(sa, sb):.3f}")
    derived(out, results, ztf, ps1, jpl)
    print("A check by a.seasons.elements:", np.round(a.seasons.elements(results["A", "ZTF+PS1"]["state"]), 6).tolist())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
