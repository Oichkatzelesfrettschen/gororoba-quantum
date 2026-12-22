"""Census of the catalogued bodies of the retained sector 19 camera 1 sb_ident answers against the trial grid.

  known_bodies_by_limit.py fetch CCD CACHE [--max-requests N]
  known_bodies_by_limit.py fetch-comets CACHE
  known_bodies_by_limit.py census

fetch repeats the four sb_ident boxes of a CCD's retained answer (blind-s19-ccd/sb-ident.json.gz for CCD 4,
blind-s19-ccd3/sb-ident.json.gz for CCD 3) with the same centers, half-widths, observation time and magnitude limit
and with req-elem true, which makes the service answer orbital elements in place of positions. CACHE receives one
file per box, and the fourth box assembles search-limits/sb-ident-elements-ccdN.json.gz. The requests are the
read-only JPL Small-Body Identification API, one per second at most; a box answers in about four minutes.
fetch-comets repeats the eight boxes for comets (sb-kind c), which the retained answers lack, once for positions and
once for elements, and assembles search-limits/sb-ident-comets.json.gz.
census reads those files and the retained tables and writes the TSV files beside this script; it runs offline.
"""

from __future__ import annotations

import gzip
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
SB_IDENT = "https://ssd-api.jpl.nasa.gov/sb_ident.api"
PACE_S = 1.0
RETAINED = {3: EVIDENCE / "blind-s19-ccd3" / "sb-ident.json.gz", 4: EVIDENCE / "blind-s19-ccd" / "sb-ident.json.gz"}
ELEMENTS = {3: HERE / "sb-ident-elements-ccd3.json.gz", 4: HERE / "sb-ident-elements-ccd4.json.gz"}
COMETS = HERE / "sb-ident-comets.json.gz"
BOX_KEYS = ("obs-time", "fov-ra-center", "fov-dec-center", "fov-ra-hwidth", "fov-dec-hwidth", "vmag-lim")


def box_url(summary, kind="a", elements=True):
    """The retained box query of SUMMARY for the body kind a or c, answering elements or positions."""
    params = {"sb-kind": kind, "mpc-code": summary["mpc-code"]}
    params.update({k: summary[k] for k in BOX_KEYS})
    params.update({"two-pass": "true", "suppress-first-pass": "true", "req-elem": "true" if elements else "false"})
    return SB_IDENT + "?" + urllib.parse.urlencode(params)


def request(url):
    """The body of one read-only sb_ident request."""
    req = urllib.request.Request(url, headers={"User-Agent": "tess-known-bodies/1"})
    with urllib.request.urlopen(req, timeout=900) as response:  # noqa: S310
        return response.read()


def fetch_comets(cache):
    """Request the comet answers of the eight boxes (positions, then elements) not yet in CACHE; assemble the bundle."""
    cache.mkdir(parents=True, exist_ok=True)
    entries, sent = [], 0
    for ccd in (3, 4):
        with gzip.open(RETAINED[ccd], "rt") as f:
            retained = json.load(f)
        for index, answer in enumerate(retained):
            entry = {"ccd": ccd, "box": index}
            for key, elements in (("positions", False), ("elements", True)):
                path = cache / f"comets-ccd{ccd}-box{index}-{key}.json"
                if not path.exists():
                    if sent:
                        time.sleep(PACE_S)
                    path.write_bytes(request(box_url(answer["summary"], "c", elements)))
                    sent += 1
                entry[key] = json.loads(path.read_text())
            entries.append(entry)
    with gzip.open(COMETS, "wt", compresslevel=9) as f:
        json.dump(entries, f, separators=(",", ":"))
    rows = sum(len(e["positions"].get("data_second_pass", [])) for e in entries)
    print(f"wrote {COMETS.name}: {len(entries)} boxes, {rows} comet rows, {sent} requests")


def fetch(ccd, cache, ceiling):
    """Request the boxes of CCD not yet in CACHE, at most CEILING of them; assemble the bundle when all are there."""
    with gzip.open(RETAINED[ccd], "rt") as f:
        retained = json.load(f)
    cache.mkdir(parents=True, exist_ok=True)
    sent = 0
    for index, answer in enumerate(retained):
        path = cache / f"ccd{ccd}-box{index}.json"
        if path.exists():
            continue
        if sent >= ceiling:
            print(f"request ceiling {ceiling} reached")
            return
        if sent:
            time.sleep(PACE_S)
        body = request(box_url(answer["summary"]))
        sent += 1
        got = json.loads(body)
        path.write_bytes(body)
        print(f"ccd {ccd} box {index}: {len(got['elem_second_pass'])} element rows, {answer['n_second_pass']} retained")
    answers = [json.loads((cache / f"ccd{ccd}-box{i}.json").read_text()) for i in range(len(retained))]
    with gzip.open(ELEMENTS[ccd], "wt", compresslevel=9) as f:
        json.dump(answers, f, separators=(",", ":"))
    print(f"wrote {ELEMENTS[ccd].name}: {sum(len(a['elem_second_pass']) for a in answers)} rows")


# The trial grid and the sector, read from the code they live in.
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402
from tess.blind_search import AU_KM, GM_SUN_KM3_S2, distance_grid  # noqa: E402

GM = GM_SUN_KM3_S2 * 86400.0**2 / AU_KM**3
K_GAUSS = math.sqrt(GM)
ARCSEC_PER_RAD = 180.0 * 3600.0 / math.pi
PIXEL_ARCSEC = 21.0
OBLIQUITY = math.radians(23.4392911)
T0_JD = 2457000.0 + 1828.6360
OBS_JD = 2458829.0
SPAN_DAYS = 24.97
BINS = 190
BIN_HOURS = 3.0
MATCH_PX = 1.5
PSF_CORE_PX = 2.0
CORE_SIDE = 256
FIELD_RA_DEG, FIELD_DEC_DEG = 79.8, 31.8
SCIENCE_COLUMNS = (45, 2092)
SCIENCE_ROWS = (1, 2048)
FLUX_V = 22.0
FLUX_FLOOR_SCORE = 7.0  # the lowest retained overall threshold, R3 = 7.013 of the CCD 4 stage 3 record
NODES = distance_grid()
STEP = 1.1
KNOWN = {3: EVIDENCE / "blind-s19-ccd3" / "known-bodies.tsv", 4: EVIDENCE / "blind-s19-ccd" / "known-bodies.tsv"}
RECOVERED = {
    3: {v: EVIDENCE / "blind-s19-ccd3" / v / "known-bodies-recovered.tsv" for v in ("V2k30", "V4", "V4k3", "V4k10")},
    4: {
        "stage2": EVIDENCE / "blind-s19-ccd" / "known-bodies-recovered.tsv",
        "stage3": EVIDENCE / "blind-s19-ccd-stage3" / "known-bodies-recovered.tsv",
    },
}
OUT_BODIES = HERE / "known-bodies-by-limit.tsv"
OUT_COUNTS = HERE / "known-bodies-by-limit-counts.tsv"
OUT_RATES = HERE / "rates-by-distance.tsv"
OUT_COST = HERE / "grid-cost.tsv"
OUT_OWN = HERE / "own-distance-fit.tsv"
OWN_COLUMNS = "delta_low_au delta_high_au bodies fit_within_match median_rate_arcsec_h".split()
OWN_EDGES = (0.0, 0.6, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0, 10.0, 30.0, math.inf)
COST_COLUMNS = "floor_au ceiling_au disk_factor nodes lattice_points ratio_to_stage_grid reversal_guard_ok".split()
BODY_COLUMNS = (
    "ccd name class a_au e q_au incl_deg V rate_arcsec_h pa_deg column row on_science slow_table delta_au r_au "
    "v_tan_over_vesc node_au mismatch_px mismatch_in_disk_px mismatch_own_delta_px inside_grid limit scored "
    "recovered_in outcome"
).split()
COUNT_COLUMNS = (
    "ccd class in_boxes on_science on_science_v_le_22 slow_table inside_grid outside_below_floor outside_above_ceiling "
    "outside_bound_cut outside_track_model outside_node_spacing no_elements scored recovered"
).split()
RATE_COLUMNS = (
    "delta_au nearest_node_au reflex_arcsec_h px_per_bin hours_per_pixel px_at_lag_1.5d px_at_lag_3d px_at_lag_5d "
    "escape_intrinsic_arcsec_h grid_rate_min_arcsec_h grid_rate_max_arcsec_h window_5d_occupied window_3d_occupied "
    "reversal_guard_ok_at_floor lattice_points core_corner_departure_px"
).split()


def hms(text):
    h, m, s = (float(p) for p in text.split(":"))
    return 15.0 * (h + m / 60.0 + s / 3600.0)


def dms(text):
    sign = -1.0 if text.strip().startswith("-") else 1.0
    d, rest = text.strip().lstrip("+-").split(" ")
    m, s = rest.rstrip('"').split("'")
    return sign * (float(d) + float(m) / 60.0 + float(s) / 3600.0)


def number(text):
    """The float of TEXT; a comet magnitude carries a trailing N (nuclear) or T (total) flag."""
    try:
        return float(text.rstrip("NT"))
    except TypeError, ValueError:
        return math.nan


def classify(a, e, q):
    """JPL SBDB orbit-class code of an asteroid from its elements, with three rules of this record.

    SBDB boundaries: IEO and ATE (a below 1 au, split at aphelion 0.983 au), APO (q below 1.017 au), AMO (q below 1.3
    au), MCA (q 1.3 to 1.666 au, a below 3.2 au), IMB (a below 2.0 au), MBA (a 2.0 to 3.2 au), OMB (a 3.2 to 4.6 au),
    TJN (a 4.6 to 5.5 au, e below 0.3), CEN (a 5.5 to 30.1 au), TNO (a above 30.1 au); AST is the remainder. Rules of
    this record, none an SBDB class: Hilda is an OMB with a of 3.7 to 4.2 au and e at most 0.3; TNO_kuiper has a up to
    50 au and e at most 0.4, TNO_detached the remaining orbits with q at least 38 au, TNO_scattered the rest; e of 1
    or more is unbound.
    """
    if not (math.isfinite(e) and math.isfinite(q) and q > 0):
        return "unclassified"
    if e >= 1.0:
        return "unbound"
    if a < 1.0:
        return "IEO" if a * (1.0 + e) < 0.983 else "ATE"
    if q < 1.017:
        return "APO"
    if q < 1.3:
        return "AMO"
    if q < 1.666 and a < 3.2:
        return "MCA"
    if a < 2.0:
        return "IMB"
    if a < 3.2:
        return "MBA"
    if a < 4.6:
        return "Hilda" if 3.7 <= a <= 4.2 and e <= 0.3 else "OMB"
    if a < 5.5:
        return "TJN" if e < 0.3 else "AST"
    if a < 30.1:
        return "CEN"
    if a <= 50.0 and e <= 0.4:
        return "TNO_kuiper"
    return "TNO_detached" if q >= 38.0 else "TNO_scattered"


def _ellipse(e, q, tp, jd):
    a = q / (1.0 - e)
    n = K_GAUSS / a**1.5
    m = np.mod(n[:, None] * (jd[None, :] - tp[:, None]) + math.pi, 2.0 * math.pi) - math.pi
    ec = e[:, None]
    anomaly = np.where(ec > 0.8, math.pi * np.sign(m), m)
    for _ in range(80):
        anomaly = anomaly - (anomaly - ec * np.sin(anomaly) - m) / (1.0 - ec * np.cos(anomaly))
    ac, nc = a[:, None], n[:, None]
    rate = nc / (1.0 - ec * np.cos(anomaly))
    root = np.sqrt(1.0 - ec * ec)
    return (
        ac * (np.cos(anomaly) - ec),
        ac * root * np.sin(anomaly),
        -ac * np.sin(anomaly) * rate,
        ac * root * np.cos(anomaly) * rate,
    )


def _hyperbola(e, q, tp, jd):
    a = q / (e - 1.0)
    n = K_GAUSS / a**1.5
    m = n[:, None] * (jd[None, :] - tp[:, None])
    ec = e[:, None]
    anomaly = np.arcsinh(m / ec)
    for _ in range(80):
        anomaly = anomaly - (ec * np.sinh(anomaly) - anomaly - m) / (ec * np.cosh(anomaly) - 1.0)
    ac, nc = a[:, None], n[:, None]
    rate = nc / (ec * np.cosh(anomaly) - 1.0)
    root = np.sqrt(ec * ec - 1.0)
    return (
        ac * (ec - np.cosh(anomaly)),
        ac * root * np.sinh(anomaly),
        -ac * np.sinh(anomaly) * rate,
        ac * root * np.cosh(anomaly) * rate,
    )


def kepler_state(elements, jd):
    """Heliocentric equatorial J2000 position and velocity (au, au/day) of each element row at each JD, two-body.

    elements is (n, 6): e, q, tp, node, argument of perihelion, inclination, angles in degrees; jd is (m,). A row with
    e of 1 or more takes the hyperbolic branch and a parabolic or unusable row returns NaN. Both outputs are (n, m, 3).
    """
    e, q, tp = elements[:, 0], elements[:, 1], elements[:, 2]
    node, peri, incl = (np.radians(elements[:, k])[:, None] for k in (3, 4, 5))
    x = np.full((len(e), len(jd)), np.nan)
    y, vx, vy = x.copy(), x.copy(), x.copy()
    good = np.isfinite(e) & np.isfinite(q) & np.isfinite(tp) & (q > 0)
    for mask, branch in ((good & (e < 1.0), _ellipse), (good & (e > 1.0), _hyperbola)):
        if mask.any():
            x[mask], y[mask], vx[mask], vy[mask] = branch(e[mask], q[mask], tp[mask], jd)
    r11 = np.cos(node) * np.cos(peri) - np.sin(node) * np.sin(peri) * np.cos(incl)
    r12 = -np.cos(node) * np.sin(peri) - np.sin(node) * np.cos(peri) * np.cos(incl)
    r21 = np.sin(node) * np.cos(peri) + np.cos(node) * np.sin(peri) * np.cos(incl)
    r22 = -np.sin(node) * np.sin(peri) + np.cos(node) * np.cos(peri) * np.cos(incl)
    r31, r32 = np.sin(peri) * np.sin(incl), np.cos(peri) * np.sin(incl)
    cos_e, sin_e = math.cos(OBLIQUITY), math.sin(OBLIQUITY)

    def rotate(px, py):
        ex, ey, ez = r11 * px + r12 * py, r21 * px + r22 * py, r31 * px + r32 * py
        return np.stack([ex, ey * cos_e - ez * sin_e, ey * sin_e + ez * cos_e], -1)

    return rotate(x, y), rotate(vx, vy)


def earth_heliocentric(jd):
    """Heliocentric ICRS position (m, 3) in au of the Earth-Moon barycenter from astropy's builtin ephemeris."""
    from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
    from astropy.time import Time

    with solar_system_ephemeris.set("builtin"):
        when = Time(np.asarray(jd), format="jd", scale="tdb")
        offset = get_body_barycentric("earth", when) - get_body_barycentric("sun", when)
    return np.stack([offset.x.to_value("au"), offset.y.to_value("au"), offset.z.to_value("au")], -1)


def read_tsv(path):
    lines = Path(path).read_text().splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, line.split("\t"), strict=True)) for line in lines[1:]]


def load_bodies(ccd):
    """Unique bodies, in first-appearance order, of the retained sb_ident answer joined to its elements by position."""
    with gzip.open(RETAINED[ccd], "rt") as f:
        answers = json.load(f)
    with gzip.open(ELEMENTS[ccd], "rt") as f:
        elements = json.load(f)
    pairs = [
        (answer["data_second_pass"], element["elem_second_pass"], "a")
        for answer, element in zip(answers, elements, strict=True)
    ]
    with gzip.open(COMETS, "rt") as f:
        pairs += [
            (e["positions"].get("data_second_pass", []), e["elements"].get("elem_second_pass", []), "c")
            for e in json.load(f)
            if e["ccd"] == ccd
        ]
    bodies = {}
    for data, element, kind in pairs:
        by_name = {row[0]: row for row in element}
        for row in data:
            if row[0] in bodies:
                continue
            elem = by_name.get(row[0], [row[0]] + [""] * 9)
            e, q = number(elem[3]), number(elem[4])
            a = q / (1.0 - e) if e < 1.0 else math.nan
            bodies[row[0]] = {
                "name": row[0],
                "kind": kind,
                "ra": hms(row[1]),
                "dec": dms(row[2]),
                "V": number(row[6]),
                "rate_ra": number(row[7]),
                "rate_dec": number(row[8]),
                "e": e,
                "q": q,
                "a": a,
                "tp": number(elem[5]),
                "node": number(elem[6]),
                "peri": number(elem[7]),
                "incl": number(elem[8]),
            }
    return list(bodies.values())


def gnomonic(ra, dec, ra0, dec0):
    """Standard coordinates (xi, eta) in arcseconds of sky positions about (ra0, dec0), all in degrees."""
    ra, dec, ra0, dec0 = (np.radians(v) for v in (ra, dec, ra0, dec0))
    cos_c = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
    xi = np.cos(dec) * np.sin(ra - ra0) / cos_c
    eta = (np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / cos_c
    return xi * ARCSEC_PER_RAD, eta * ARCSEC_PER_RAD


class PixelMap:
    """Quadratic map from sky to detector (column, row), fitted to the retained known-bodies rows of one CCD.

    Those rows hold the pixels of the real frame WCS, so the fit stands in for the WCS, which the repository does not
    retain; leave_one_out holds the largest error of the fit at a row it did not use.
    """

    def __init__(self, rows):
        ra = np.array([float(r["ra_deg"]) for r in rows])
        dec = np.array([float(r["dec_deg"]) for r in rows])
        self.center = (float(ra.mean()), float(dec.mean()))
        self.target = np.array([[float(r["column"]), float(r["row"])] for r in rows])
        design = self._design(ra, dec)
        self.coef = np.linalg.lstsq(design, self.target, rcond=None)[0]
        self.fit_error = float(np.abs(design @ self.coef - self.target).max())
        loo = 0.0
        for k in range(len(rows)):
            keep = np.arange(len(rows)) != k
            coef = np.linalg.lstsq(design[keep], self.target[keep], rcond=None)[0]
            loo = max(loo, float(np.abs(design[k] @ coef - self.target[k]).max()))
        self.leave_one_out = loo

    def _design(self, ra, dec):
        xi, eta = gnomonic(ra, dec, *self.center)
        xi, eta = xi / 3600.0, eta / 3600.0
        return np.stack([np.ones_like(xi), xi, eta, xi * xi, xi * eta, eta * eta], -1)

    def __call__(self, ra, dec):
        return self._design(ra, dec) @ self.coef


def tangent_frame(vec):
    """Unit line of sight and its east and north tangent vectors for rows of VEC (n, 3)."""
    n0 = vec / np.linalg.norm(vec, axis=-1, keepdims=True)
    east = np.cross([0.0, 0.0, 1.0], n0)
    east /= np.linalg.norm(east, axis=-1, keepdims=True)
    return n0, east, np.cross(n0, east)


def offsets_px(vec, n0, east, north):
    """Detector offsets in pixels, in the tangent plane at n0, of directions vec (n, m, 3)."""
    along = np.einsum("nmk,nk->nm", vec, n0)
    xi = np.einsum("nmk,nk->nm", vec, east) / along
    eta = np.einsum("nmk,nk->nm", vec, north) / along
    return np.stack([xi, eta], -1) * (ARCSEC_PER_RAD / PIXEL_ARCSEC)


LAWSON_STEPS = 30


def node_matches(true_px, frame, tau, shift, delta):
    """Best straight-line trial of distance delta (one value or one per body) for each body: speed and largest miss.

    The trial is the search's model (blind_search.apparent_radec): a body at delta along n0 at t0, moving with a
    constant tangential heliocentric velocity v, seen from the Earth's heliocentric path (shift is its displacement
    from t0).
    v first minimizes the squared pixel misses by Gauss-Newton; Lawson's reweighting (each bin's weight multiplied by
    its miss, then normalized) then moves v toward the smallest largest miss, which the census compares with the
    match cut. The miss returned is the smallest largest miss among the velocities visited, with that velocity's speed,
    so it bounds from above what any lattice velocity could do before the lattice's own spacing.
    """
    n0, east, north = frame
    tau_c = tau[None, :, None]
    delta = np.broadcast_to(np.asarray(delta, dtype=float), (len(n0),))[:, None, None]

    def model(v):
        velocity = v[:, 0, None] * east + v[:, 1, None] * north
        return offsets_px(delta * n0[:, None, :] + tau_c * velocity[:, None, :] - shift[None, :, :], n0, east, north)

    def solve(v, weight, steps):
        step = 1e-5
        for _ in range(steps):
            at_v = model(v)
            base = true_px - at_v
            jac = [(model(v + step * np.eye(2)[k]) - at_v) / step for k in range(2)]
            w = weight[..., None]
            ata = np.array([[np.sum(w * jac[j] * jac[k], axis=(1, 2)) for k in range(2)] for j in range(2)])
            atb = np.stack([np.sum(w * jac[j] * base, axis=(1, 2)) for j in range(2)], -1)
            v = v + np.linalg.solve(ata.transpose(2, 0, 1) + 1e-30 * np.eye(2), atb[..., None])[..., 0]
        return v

    def largest(v):
        return np.linalg.norm(true_px - model(v), axis=-1).max(axis=1)

    weight = np.ones(true_px.shape[:2])
    v = solve(np.zeros((len(n0), 2)), weight, 4)
    best_v, best = v.copy(), largest(v)
    for _ in range(LAWSON_STEPS):
        weight = weight * np.nan_to_num(np.linalg.norm(true_px - model(v), axis=-1))
        total = weight.sum(axis=1, keepdims=True)
        weight = weight / np.where(total > 0, total, 1.0)
        v = solve(v, weight, 2)
        miss = largest(v)
        better = miss < best
        best_v[better], best[better] = v[better], miss[better]
    return np.linalg.norm(best_v, axis=1), best


def node_fit(job):
    """node_matches of one distance node, for parallel.ordered_map."""
    true_px, frame, tau, shift, node = job
    return node_matches(true_px, frame, tau, shift, node)


def census_ccd(ccd, report):
    """Rows of the census of one CCD and the validation figures printed through report."""
    bodies = load_bodies(ccd)
    known = read_tsv(KNOWN[ccd])
    pixel_map = PixelMap(known)
    elements = np.array([[b["e"], b["q"], b["tp"], b["node"], b["peri"], b["incl"]] for b in bodies])
    for b in bodies:
        b["class"] = "COM" if b["kind"] == "c" else classify(b["a"], b["e"], b["q"])
    dt_hours = (T0_JD - OBS_JD) * 24.0
    ra_t0 = np.array([b["ra"] + b["rate_ra"] / math.cos(math.radians(b["dec"])) * dt_hours / 3600.0 for b in bodies])
    dec_t0 = np.array([b["dec"] + b["rate_dec"] * dt_hours / 3600.0 for b in bodies])
    column, row = pixel_map(ra_t0, dec_t0).T
    on_science = (
        (SCIENCE_COLUMNS[0] <= column)
        & (column <= SCIENCE_COLUMNS[1])
        & (SCIENCE_ROWS[0] <= row)
        & (row <= SCIENCE_ROWS[1])
    )
    rate = np.array([math.hypot(b["rate_ra"], b["rate_dec"]) for b in bodies])
    slow_names = {k["name"] for k in known}
    in_slow = np.array([b["name"] in slow_names for b in bodies])
    by_name = {b["name"]: i for i, b in enumerate(bodies)}
    report(
        f"ccd {ccd}: {len(bodies)} unique bodies; {int((rate < 12.0).sum())} below 12 arcsec/h, "
        f"{len(known)} rows of known-bodies.tsv, {int(in_slow.sum())} of them found by name"
    )
    err = []
    for k in known:
        i = by_name.get(k["name"])
        if i is not None:
            err.append(math.hypot(column[i] - float(k["column"]), row[i] - float(k["row"])))
    agree = sum(
        bool(on_science[by_name[k["name"]]]) == (k["on_science_pixels"] == "true")
        for k in known
        if k["name"] in by_name
    )
    report(
        f"ccd {ccd}: sb_ident position moved to t0 and mapped lies {np.median(err):.1f} px (median), {max(err):.1f} px "
        f"(largest) from the Horizons pixel of the {len(err)} known-bodies rows; the map's own fit error is "
        f"{pixel_map.fit_error:.2f} px, its leave-one-out error {pixel_map.leave_one_out:.2f} px; the science-pixel "
        f"flag agrees with the table's for {agree} of {len(err)} rows (the table's pixel and flag stand for those rows)"
    )
    for k in known:
        i = by_name.get(k["name"])
        if i is not None:
            column[i], row[i] = float(k["column"]), float(k["row"])
            on_science[i] = k["on_science_pixels"] == "true"
    # Geometry at t0 from the elements.
    earth0 = earth_heliocentric([T0_JD])[0]
    r0, v0 = kepler_state(elements, np.array([T0_JD]))
    r_body, v_body = r0[:, 0, :], v0[:, 0, :]
    sight = r_body - earth0
    delta = np.linalg.norm(sight, axis=1)
    frame = tangent_frame(sight)
    v_radial = np.einsum("nk,nk->n", v_body, frame[0])
    v_tan = np.linalg.norm(v_body - v_radial[:, None] * frame[0], axis=1)
    r_helio = np.linalg.norm(r_body, axis=1)
    v_escape_grid = np.sqrt(2.0 * GM / (delta + 1.0))
    ratio = v_tan / v_escape_grid
    rel = []
    for k in known:
        i = by_name.get(k["name"])
        if i is not None and math.isfinite(delta[i]):
            rel.append(abs(delta[i] / float(k["delta_au"]) - 1.0))
    report(
        f"ccd {ccd}: two-body delta from the elements against the Horizons delta of {len(rel)} known-bodies rows: "
        f"median {np.median(rel):.4f}, largest {max(rel):.4f} (relative)"
    )
    # Track match against every node, for the bodies the table or the CCD holds.
    pick = np.flatnonzero(np.isfinite(delta))
    tau = np.linspace(-SPAN_DAYS / 2.0, SPAN_DAYS / 2.0, BINS)
    earth = earth_heliocentric(T0_JD + tau)
    shift = earth - earth0
    r_t, _ = kepler_state(elements[pick], T0_JD + tau)
    n0, east, north = (a[pick] for a in frame)
    true_px = offsets_px(r_t - earth[None, :, :], n0, east, north)
    speed_own, miss_own = node_matches(true_px, (n0, east, north), tau, shift, delta[pick])
    miss_own = np.nan_to_num(miss_own, nan=np.inf)
    miss = np.empty((len(pick), len(NODES)))
    speed_ok = np.empty((len(pick), len(NODES)), dtype=bool)
    jobs = [(true_px, (n0, east, north), tau, shift, float(node)) for node in NODES]
    for k, (node, (speed, node_miss)) in enumerate(
        zip(NODES, parallel.ordered_map(node_fit, jobs, min_items=1), strict=True)
    ):
        miss[:, k] = node_miss
        speed_ok[:, k] = speed <= math.sqrt(2.0 * GM / (float(node) + 1.0))
    any_best = miss.argmin(axis=1)
    in_disk = np.where(speed_ok, miss, np.inf)
    disk_best = in_disk.argmin(axis=1)
    recovered = {name: {r["name"]: r for r in read_tsv(path)} for name, path in RECOVERED[ccd].items()}
    rows = []
    for j, i in enumerate(pick):
        b = bodies[i]
        miss_any, miss_disk = float(miss[j, any_best[j]]), float(in_disk[j, disk_best[j]])
        inside = miss_disk <= MATCH_PX
        if inside:
            limit = "none"
        elif miss_any <= MATCH_PX:
            limit = "bound_cut"
        elif miss_own[j] > MATCH_PX:
            limit = "track_model"
        elif delta[i] < float(NODES[0]):
            limit = "below_floor"
        elif delta[i] > float(NODES[-1]):
            limit = "above_ceiling"
        else:
            limit = "node_spacing"
        found = {name: tbl[b["name"]] for name, tbl in recovered.items() if b["name"] in tbl}
        scored = bool(found)
        above = [name for name, r in found.items() if r["above_R"] == "True"]
        known_row = next((k for k in known if k["name"] == b["name"]), None)
        predicted = (
            float(known_row["predicted_score"]) if known_row and known_row["predicted_score"] != "-" else math.nan
        )
        if not inside:
            outcome = "outside_grid"
        elif not on_science[i]:
            outcome = "inside_off_science"
        elif not scored:
            outcome = "inside_unscored"
        elif above:
            outcome = "recovered"
        elif predicted < FLUX_FLOOR_SCORE:
            outcome = "inside_unrecovered_predicted_below_R"
        else:
            outcome = "inside_unrecovered_predicted_above_R"
        pa = math.degrees(math.atan2(b["rate_ra"], b["rate_dec"])) % 360.0
        rows.append(
            {
                "ccd": ccd,
                "name": b["name"],
                "class": b["class"],
                "a_au": b["a"],
                "e": b["e"],
                "q_au": b["q"],
                "incl_deg": b["incl"],
                "V": b["V"],
                "rate_arcsec_h": float(rate[i]),
                "pa_deg": pa,
                "column": float(column[i]),
                "row": float(row[i]),
                "on_science": bool(on_science[i]),
                "slow_table": bool(in_slow[i]),
                "delta_au": float(delta[i]),
                "r_au": float(r_helio[i]),
                "v_tan_over_vesc": float(ratio[i]),
                "node_au": float(NODES[disk_best[j] if inside else any_best[j]]),
                "mismatch_px": miss_any,
                "mismatch_in_disk_px": miss_disk,
                "mismatch_own_delta_px": float(miss_own[j]),
                "inside_grid": inside,
                "limit": limit,
                "scored": scored,
                "recovered_in": "+".join(above) if above else "-",
                "outcome": outcome,
            }
        )
    counts = {}
    for k, b in enumerate(bodies):
        cell = counts.setdefault(b["class"], dict.fromkeys(COUNT_COLUMNS[2:], 0))
        cell["in_boxes"] += 1
        cell["on_science"] += int(on_science[k])
        cell["on_science_v_le_22"] += int(on_science[k] and b["V"] <= FLUX_V)
        cell["slow_table"] += int(in_slow[k])
        cell["no_elements"] += int(on_science[k] and not np.isfinite(delta[k]))
    for r in rows:
        cell = counts[r["class"]]
        if r["on_science"]:
            cell["inside_grid"] += int(r["inside_grid"])
            cell["outside_below_floor"] += int(r["limit"] == "below_floor")
            cell["outside_above_ceiling"] += int(r["limit"] == "above_ceiling")
            cell["outside_bound_cut"] += int(r["limit"] == "bound_cut")
            cell["outside_track_model"] += int(r["limit"] == "track_model")
            cell["outside_node_spacing"] += int(r["limit"] == "node_spacing")
            cell["scored"] += int(r["scored"])
            cell["recovered"] += int(r["outcome"] == "recovered")
    return rows, counts, {"slow": known, "pixel_map": pixel_map}


def lattice_points(delta, disk_factor=1.0):
    """Number of velocity_grid points of the trial distance delta, the disk radius scaled by disk_factor."""
    step = PIXEL_ARCSEC / ARCSEC_PER_RAD * delta / SPAN_DAYS
    reach = disk_factor * math.sqrt(2.0 * GM / (delta + 1.0)) / step
    k = np.arange(-int(reach), int(reach) + 1)
    return int(np.sum(2.0 * np.floor(np.sqrt(reach * reach - k * k)) + 1.0))


def core_corner_departures(deltas):
    """Largest departure in pixels of a stationary body's true track at a core corner from the core's rigid shift.

    The search builds one track per trial from the core's central line of sight n0 and shifts every pixel of the core
    by it; a body at a corner sees the Earth's displacement along its own line of sight. The field direction is the
    first retained CCD 4 box center.
    """
    tau = np.linspace(-SPAN_DAYS / 2.0, SPAN_DAYS / 2.0, BINS)
    shift = earth_heliocentric(T0_JD + tau) - earth_heliocentric([T0_JD])[0]
    ra, dec = math.radians(FIELD_RA_DEG), math.radians(FIELD_DEC_DEG)
    n0, east, north = tangent_frame(
        np.array([[math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)]])
    )
    half = 0.5 * CORE_SIDE * PIXEL_ARCSEC / ARCSEC_PER_RAD
    mid = BINS // 2
    out = []
    for delta in deltas:
        central = offsets_px((delta * n0 - shift)[None], n0, east, north)[0]
        worst = 0.0
        for sx in (-half, half):
            for sy in (-half, half):
                corner = n0[0] + sx * east[0] + sy * north[0]
                corner /= np.linalg.norm(corner)
                true = offsets_px((delta * corner - shift)[None], n0, east, north)[0]
                worst = max(worst, float(np.abs((true - true[mid]) - (central - central[mid])).max()))
        out.append(worst)
    return out


def rates_table():
    """Apparent rates at opposition against distance: the Earth's reflex, the escape-speed intrinsic rate, and the
    share of the background window a body that moves this slowly occupies within CORE_PX pixels of a pixel."""
    out = []
    deltas = (1, 2, 3, 5, 9, 15, 20, 30, 33, 40, 50, 60, 80, 100, 150, 200, 300, 500, 800, 1500)
    departure = core_corner_departures(deltas)
    for delta, corner in zip(deltas, departure, strict=True):
        reflex = K_GAUSS / delta * ARCSEC_PER_RAD / 24.0
        escape = math.sqrt(2.0 * GM / (delta + 1.0)) / delta * ARCSEC_PER_RAD / 24.0
        per_day = reflex * 24.0 / PIXEL_ARCSEC
        lag_core = PSF_CORE_PX / per_day
        out.append(
            {
                "delta_au": delta,
                "nearest_node_au": float(NODES[np.abs(np.log(NODES / delta)).argmin()]),
                "reflex_arcsec_h": reflex,
                "px_per_bin": reflex * BIN_HOURS / PIXEL_ARCSEC,
                "hours_per_pixel": PIXEL_ARCSEC / reflex,
                "px_at_lag_1.5d": per_day * 1.5,
                "px_at_lag_3d": per_day * 3.0,
                "px_at_lag_5d": per_day * 5.0,
                "escape_intrinsic_arcsec_h": escape,
                "grid_rate_min_arcsec_h": abs(reflex - escape),
                "grid_rate_max_arcsec_h": reflex + escape,
                "window_5d_occupied": min(1.0, max(0.0, (lag_core - 1.5) / 3.5)),
                "window_3d_occupied": min(1.0, max(0.0, (lag_core - 1.5) / 1.5)),
                "reversal_guard_ok_at_floor": 2.0 * math.sqrt(2.0 * GM / (delta + 1.0)) <= K_GAUSS,
                "lattice_points": lattice_points(delta),
                "core_corner_departure_px": corner,
            }
        )
    return out


def own_distance_fit(rows):
    """Bodies on the science pixels by distance, and how many fit a straight track at their own distance."""
    out = []
    for low, high in zip(OWN_EDGES, OWN_EDGES[1:], strict=False):
        sel = [r for r in rows if r["on_science"] and low <= r["delta_au"] < high]
        out.append(
            {
                "delta_low_au": low,
                "delta_high_au": high,
                "bodies": len(sel),
                "fit_within_match": sum(r["mismatch_own_delta_px"] <= MATCH_PX for r in sel),
                "median_rate_arcsec_h": float(np.median([r["rate_arcsec_h"] for r in sel])) if sel else math.nan,
            }
        )
    return out


def grid_cost():
    """Velocity-lattice points per core of grids with another floor, ceiling or escape-disk radius than stage 3's."""
    cases = [(30.0, 100.0, 1.0)]
    cases += [(low, 100.0, 1.0) for low in (20.0, 15.0, 9.0, 7.0, 5.0, 2.0)]
    cases += [(30.0, 300.0, 1.0)]
    cases += [(30.0, 100.0, factor) for factor in (2.0, 3.44, 4.23)]
    rows = []
    for low, high, factor in cases:
        nodes = distance_grid(low, high, STEP)
        points = sum(lattice_points(float(d), factor) for d in nodes)
        rows.append(
            {
                "floor_au": low,
                "ceiling_au": float(nodes[-1]),
                "disk_factor": factor,
                "nodes": len(nodes),
                "lattice_points": points,
                "ratio_to_stage_grid": 0.0,
                "reversal_guard_ok": 2.0 * factor * math.sqrt(2.0 * GM / (low + 1.0)) <= K_GAUSS,
            }
        )
    for row in rows:
        row["ratio_to_stage_grid"] = row["lattice_points"] / rows[0]["lattice_points"]
    return rows


def fmt(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        if math.isnan(value):
            return "nan"
        if math.isinf(value):
            return "inf" if value > 0 else "-inf"
        return f"{value:.6g}"
    return str(value)


def write_tsv(path, columns, rows):
    lines = ["\t".join(columns)] + ["\t".join(fmt(r[c]) for c in columns) for r in rows]
    path.write_text("\n".join(lines) + "\n")


def census():
    all_rows, count_rows = [], []
    for ccd in (3, 4):
        rows, counts, _ = census_ccd(ccd, print)
        all_rows += sorted(rows, key=lambda r: (not r["on_science"], r["class"], r["name"]))
        for cls in sorted(counts, key=lambda c: (c not in ("IEO", "ATE", "APO", "AMO"), c)):
            count_rows.append({"ccd": ccd, "class": cls, **counts[cls]})
        total = dict.fromkeys(COUNT_COLUMNS[2:], 0)
        for cell in counts.values():
            for key in total:
                total[key] += cell[key]
        count_rows.append({"ccd": ccd, "class": "all", **total})
    write_tsv(OUT_BODIES, BODY_COLUMNS, all_rows)
    write_tsv(OUT_COUNTS, COUNT_COLUMNS, count_rows)
    write_tsv(OUT_RATES, RATE_COLUMNS, rates_table())
    write_tsv(OUT_COST, COST_COLUMNS, grid_cost())
    write_tsv(OUT_OWN, OWN_COLUMNS, own_distance_fit(all_rows))
    print(
        f"wrote {OUT_BODIES.name} ({len(all_rows)} rows), {OUT_COUNTS.name}, {OUT_RATES.name}, {OUT_COST.name}, "
        f"{OUT_OWN.name}"
    )


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "fetch-comets":
        fetch_comets(Path(args[1]))
    elif len(args) >= 3 and args[0] == "fetch" and args[1] in ("3", "4"):
        ceiling = int(args[args.index("--max-requests") + 1]) if "--max-requests" in args else 4
        fetch(int(args[1]), Path(args[2]), ceiling)
    elif args == ["census"]:
        census()
    else:
        raise SystemExit(__doc__)
