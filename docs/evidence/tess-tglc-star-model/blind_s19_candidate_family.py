"""Orbit family of the stage 3 sector 19 candidate and the TESS sectors that could hold it on science pixels.

Usage: blind_s19_candidate_family.py BINNED STAGE2 OUT [--candidate=NAME]

--speed=F admits members up to F times the local escape speed (F above 1 admits unbound orbits; the default keeps
them bound) and --distances=A,B,C replaces the candidate's family distances; both widen the census beyond the bound
and shell limits of the sector 19 fit. With --distances the tangential velocity at each distance d is d * mu plus the
tangential velocity of TESS, where mu is the candidate's angular rate relative to TESS at t0, so every distance
reproduces the observed sky rate; the default keeps one heliocentric velocity, valid only within half a grid step.

NAME selects a row of CANDIDATES: ccd4-0,7 (the default, described below) or ccd3-5,7, the CCD 3 core 5,7 peak of
blind-s19-ccd3/V4/peaks-forward.tsv.gz at raw column 1433, row 1998, 36.3 au, with distances of 34.65, 36.3 and
38.115 au (half a grid step on each side, as for the CCD 4 candidate). BINNED is then the binned CCD 3 field.

The candidate of blind-s19-ccd-stage3/admission.tsv sits at raw column 117, row 1901 of sector 19 camera 1 CCD 4 at
t0, the midpoint of the binned times, 33 au from TESS, with tangential heliocentric ICRF velocity (east, north)
from the same row. The 25-day arc fixes the tangential velocity to one grid step (21 arcsec over the span at the
distance) and the distance to its shell (30 and 36.3 au neighbour 33 au on the 1.1 ratio grid); it leaves the radial
velocity free inside the escape speed. Each family member combines a distance (31.5, 33.0, 34.65 au), a tangential
offset of -1/2, 0 or +1/2 step on each axis and a radial velocity on an even grid inside the bound limit, and
propagates as a heliocentric two-body orbit. A daily JPL Horizons vector table of TESS (500@10, ICRF) gives each
line of sight on five days of each sector (its start, quarters and end), tess-point maps it onto each sector's
pointing in one worker per member, and a day counts for a sector inside that sector's span in the TESS
orbit-times table and on the science area (columns 45 to 2092, rows 1 to 2048, one-based),
as in tess_footprint_census.py. The member at 33 au with zero offsets and zero radial velocity must land on the
candidate pixel in sector 19, which checks the frames.

OUT receives the Horizons table, the orbit-times table and family-census.tsv: sector, camera, CCD, members with at
least one science day, the total of members, and the range of columns and rows the members cover at the sector's
midpoint day, and family-samples.tsv: each member's one-based pixel on each sampled science day.
"""

import csv
import hashlib
import io
import json
import math
import sys
import urllib.parse
import urllib.request
import warnings
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS, FITSFixedWarning
from scipy.integrate import solve_ivp
from tess_stars2px import tess_stars2px_function_entry

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402

HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
ORBIT_TIMES = "https://tess.mit.edu/public/files/TESS_orbit_times.csv"
SPAN = ("2018-07-18", "2027-02-10")
# name: (raw column, row), distance au, (east, north) tangential velocity au/day, family distances au
CANDIDATES = {
    "ccd4-0,7": ((117.0, 1901.0), 33.0, (3.498489e-03, 1.345573e-04), (31.5, 33.0, 34.65)),
    "ccd3-5,7": ((1433.0, 1998.0), 36.3, (3.846817e-03, 2.959090e-04), (34.65, 36.3, 38.115)),
    "cam3-ccd2-0,7": ((213.0, 1966.0), 77.812, (-3.172789e-04, 6.345577e-04), (74.107, 77.812, 81.703)),
}
CANDIDATE, DELTA_AU, (V_EAST, V_NORTH), _DEFAULT_DISTANCES = CANDIDATES["ccd4-0,7"]
DISTANCES: tuple[float, ...] = _DEFAULT_DISTANCES
OFFSETS = (-0.5, 0.0, 0.5)
RADIAL_STEPS = 9
SPEED = 1.0
SCALE_RATE = False
SECTOR_SAMPLES = 5
GM_SUN = 2.9591220828559115e-04
ARCSEC_PER_RAD = 180.0 * 3600.0 / math.pi
PIXEL_ARCSEC = 21.0


def fetch(url, timeout=300):
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310
        return response.read()


def save(path, body):
    path.write_bytes(body)
    return hashlib.sha256(body).hexdigest()


def tess_daily(out):
    query = urllib.parse.urlencode(
        {
            "format": "json",
            "COMMAND": "'-95'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "VECTORS",
            "CENTER": "'500@10'",
            "REF_PLANE": "FRAME",
            "VEC_TABLE": "1",
            "OUT_UNITS": "AU-D",
            "CSV_FORMAT": "YES",
            "START_TIME": f"'{SPAN[0]}'",
            "STOP_TIME": f"'{SPAN[1]}'",
            "STEP_SIZE": "'1 d'",
        }
    )
    body = fetch(f"{HORIZONS}?{query}")
    result = json.loads(body)["result"]
    if "Target body name: TESS (spacecraft) (-95)" not in result or "Center body name: Sun (10)" not in result:
        raise ValueError("Horizons answered for another target or center")
    sha = save(out / "tess-vectors-daily.json", body)
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    jd = np.array([float(r[0]) for r in rows]) - 2457000.0
    return jd, np.array([[float(r[2]), float(r[3]), float(r[4])] for r in rows]), sha


def sector_spans(out):
    body = fetch(ORBIT_TIMES)
    sha = save(out / "TESS_orbit_times.csv", body)
    spans = {}
    for row in csv.reader(io.StringIO(body.decode())):
        if not row or not row[0].strip().isdigit():
            continue
        start, end = (datetime.strptime(v.strip(), "%Y-%m-%d %H:%M:%S") for v in row[2:4])
        first, last = spans.get(int(row[0]), (start, end))
        spans[int(row[0])] = (min(first, start), max(last, end))
    return spans, sha


def unit(ra_deg, dec_deg):
    ra, dec = np.radians(ra_deg), np.radians(dec_deg)
    return np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def tangent_basis(n):
    east = np.cross([0.0, 0.0, 1.0], n)
    east /= np.linalg.norm(east)
    return east, np.cross(n, east)


def two_body(t, y):
    r = y[:3]
    return np.concatenate([y[3:], -GM_SUN * r / np.linalg.norm(r) ** 3])


def propagate(t0, r0, v0, days):
    later, earlier = days[days >= t0], days[days < t0][::-1]
    path = np.empty((len(days), 3))
    for chunk in (later, earlier):
        if len(chunk) == 0:
            continue
        end = chunk[-1]
        sol = solve_ivp(
            two_body, (t0, end), np.concatenate([r0, v0]), method="DOP853", t_eval=chunk, rtol=1e-11, atol=1e-14
        )
        if not sol.success:
            raise RuntimeError(sol.message)
        index = np.searchsorted(days, chunk)
        path[index] = sol.y[:3].T
    return path


def _member_pixels(item):
    """One member's (member, sample, sector, camera, ccd, column, row) rows from tess-point."""
    m, t0, r0, v0, days, tess = item
    p = propagate(t0, r0, v0, days) - tess
    ra = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360.0
    dec = np.degrees(np.arcsin(p[:, 2] / np.linalg.norm(p, axis=1)))
    star, _, _, sector, camera, ccd, column, row = tess_stars2px_function_entry(np.arange(len(days)), ra, dec)[:8]
    return [
        (m, int(i), int(s), int(c), int(d), float(x), float(y))
        for i, s, c, d, x, y in zip(star, sector, camera, ccd, column, row, strict=True)
    ]


def main(binned, stage2, out):
    out.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        wcs = WCS(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    times = np.load(binned / "time.npy")
    t0, span = 0.5 * (times[0] + times[-1]), float(times[-1] - times[0])
    ra0, dec0 = wcs.all_pix2world([[CANDIDATE[0] - 1.0, CANDIDATE[1] - 1.0]], 0)[0]
    n0 = unit(ra0, dec0)
    east, north = tangent_basis(n0)
    jd, tess, tess_sha = tess_daily(out)
    spans, orbit_sha = sector_spans(out)
    tess0 = np.array([np.interp(t0, jd, tess[:, k]) for k in range(3)])
    print("t0", f"{t0:.4f}", "ra0", f"{ra0:.5f}", "dec0", f"{dec0:.5f}", sep="\t", file=sys.stderr)
    print("tess_vectors", tess_sha, "orbit_times", orbit_sha, sep="\t", file=sys.stderr)
    base = Time("2000-01-01T12:00:00", scale="tdb")
    day_dates = [base.datetime + timedelta(days=float(d) + 2457000.0 - 2451545.0) for d in jd]
    # Five daily samples per sector (start, quarter, middle, three quarters, end) carry the census: whether a member
    # lands on the science area, and its box near the sector midpoint.
    picks = set()
    for a, b in spans.values():
        for q in np.linspace(0.0, 1.0, SECTOR_SAMPLES):
            target = a + (b - a) * q
            picks.add(int(np.argmin([abs((d - target).total_seconds()) for d in day_dates])))
    keep = np.array(sorted(picks))
    days = jd[keep]
    dates = [day_dates[k] for k in keep]
    tess_v = np.array([np.interp(t0, jd, np.gradient(tess[:, k], jd)) for k in range(3)])
    tess_east, tess_north = float(tess_v @ east), float(tess_v @ north)
    members = []
    for delta in DISTANCES:
        v_east, v_north = V_EAST, V_NORTH
        if SCALE_RATE:
            v_east = tess_east + (V_EAST - tess_east) * delta / DELTA_AU
            v_north = tess_north + (V_NORTH - tess_north) * delta / DELTA_AU
        r0 = tess0 + delta * n0
        step = (PIXEL_ARCSEC / ARCSEC_PER_RAD) * delta / span
        v_esc = math.sqrt(2.0 * GM_SUN / float(np.linalg.norm(r0)))
        for a in OFFSETS:
            for b in OFFSETS:
                vt = (v_east + a * step) * east + (v_north + b * step) * north
                room = (SPEED * v_esc) ** 2 - float(vt @ vt)
                if room <= 0:
                    continue
                for vr in np.linspace(-1.0, 1.0, RADIAL_STEPS) * math.sqrt(room) * (1.0 - 1e-6):
                    members.append((delta, a, b, float(vr), r0, vt + vr * n0))
    print("members", len(members), "days", len(days), sep="\t", file=sys.stderr)
    items = [(m, t0, r0, v0, days, tess[keep]) for m, (_, _, _, _, r0, v0) in enumerate(members)]
    found = [row for rows in parallel.ordered_map(_member_pixels, items) for row in rows]
    hits, check = {}, []
    mid = {s: a + (b - a) / 2 for s, (a, b) in spans.items()}
    for m, i, s, c, d, x, y in found:
        if s not in spans or not (spans[s][0] <= dates[i] <= spans[s][1]):
            continue
        if not (45 <= x + 1 <= 2092 and 1 <= y + 1 <= 2048):
            continue
        cell = hits.setdefault((int(s), int(c), int(d)), {"members": set(), "xy": []})
        cell["members"].add(m)
        if abs((dates[i] - mid[s]).total_seconds()) <= 43200:
            cell["xy"].append((x + 1, y + 1))
        delta, a, b, vr, _, _ = members[m]
        if s == 19 and delta == DELTA_AU and a == 0 and b == 0 and abs(vr) < 1e-12 and abs(days[i] - t0) <= 0.5:
            check.append((x + 1, y + 1, int(c), int(d)))
    print("sector19_check", check, sep="\t", file=sys.stderr)
    lines = ["sector\tcamera\tccd\tmembers_on_science\tmembers\tcolumn_min\tcolumn_max\trow_min\trow_max"]
    for (s, c, d), cell in sorted(hits.items()):
        xy = np.array(cell["xy"]) if cell["xy"] else np.full((1, 2), np.nan)
        box = (np.nanmin(xy[:, 0]), np.nanmax(xy[:, 0]), np.nanmin(xy[:, 1]), np.nanmax(xy[:, 1]))
        lines.append(f"{s}\t{c}\t{d}\t{len(cell['members'])}\t{len(members)}\t" + "\t".join(f"{v:.0f}" for v in box))
    samples = ["member\tdelta_au\toffset_east\toffset_north\tv_radial_au_day\tsector\tcamera\tccd\tdate\tcolumn\trow"]
    for m, i, s, c, d, x, y in found:
        if s in spans and spans[s][0] <= dates[i] <= spans[s][1] and 45 <= x + 1 <= 2092 and 1 <= y + 1 <= 2048:
            delta, a, b, vr, _, _ = members[m]
            stamp = dates[i].strftime("%Y-%m-%dT%H:%M:%S")
            samples.append(f"{m}\t{delta}\t{a}\t{b}\t{vr:.6e}\t{s}\t{c}\t{d}\t{stamp}\t{x + 1:.2f}\t{y + 1:.2f}")
    (out / "family-samples.tsv").write_text("\n".join(samples) + "\n")
    partial = out / "family-census.tsv.partial"
    partial.write_text("\n".join(lines) + "\n")
    partial.replace(out / "family-census.tsv")
    print("\n".join(lines))


if __name__ == "__main__":
    flags = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 3 or set(flags) - {"--candidate", "--speed", "--distances"}:
        raise SystemExit(__doc__)
    if "--candidate" in flags:
        if flags["--candidate"] not in CANDIDATES:
            raise SystemExit(__doc__)
        CANDIDATE, DELTA_AU, (V_EAST, V_NORTH), _DEFAULT_DISTANCES = CANDIDATES[flags["--candidate"]]
        DISTANCES = _DEFAULT_DISTANCES
    if "--speed" in flags:
        SPEED = float(flags["--speed"])
    if "--distances" in flags:
        DISTANCES = tuple(float(v) for v in flags["--distances"].split(","))
        SCALE_RATE = True
    main(Path(args[0]), Path(args[1]), Path(args[2]))
