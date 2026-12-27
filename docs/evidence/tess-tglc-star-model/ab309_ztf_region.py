"""Search of the whole 3 sigma orbit region of the trans-Neptunian object (2015 AB309) in ZTF science-image cutouts.

Usage: ab309_ztf_region.py COMMAND DATA OUT [options]

family      the lattice family over |z| <= 3 from the orbit covariance, its check and its places on the grid
plan        the cutout rectangles that cover the region strip and its control margin; OUT/work/plan.json
fetch       the planned cutouts, Gaia DR3 cones and Horizons planet vectors from IRSA and JPL, under a byte cap and a
            host allow-list
controls    the masked pass: registration, profiles, known asteroids, coverage, control translates, night nulls
inject      injected sources on control translates and two tracks read earlier
rehearse    the reference count at two asteroids and the iterative analysis on two injected translates
read        --arm-region reads the region; --rehearse runs the same code with the mask on and a control translate
replay      --arm-region runs family, masked controls and region read from the fetched cutouts; --check compares with
            the retained read

On a DATA directory with empty work/ and fetch/ the commands run in the order listed, family to read: plan reads the
geometry family writes, and fetch reads that geometry and the plan. family takes the planet vectors from ztf/fetch.

DATA is the task directory that holds fetch/ and work/. Its siblings ztf/ (the earlier conditioned read: manifest.json,
fetch/, work/), s44/clones.npz and lost/cache/sbdb.json are read too. Outputs go to OUT alone; a derived file (plan,
geometry, profiles, clean.json, inject.json) is read from OUT when present and from DATA otherwise. The retained
outputs, the lattice basis and the digests are in ab309-ztf-region/, the prediction record in
PREDICTIONS-ab309-ztf-region.md and the results in ab309-ztf-region-results.md.

Limits: |z| <= 3 alone, motions on the orbit domain, geocentric tracks, a level of 1 in 15 for the first bar and no
calibrated level for the second. A pass holds 7.5 to 9.5 GB resident and takes two threads. numba compiles the
scoring kernels; without it they run as Python, which serves small inputs alone.
"""

from __future__ import annotations

import os

if __name__ == "__main__":  # the thread caps precede the first numpy import
    for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[_name] = "2"

import argparse  # noqa: E402
import collections  # noqa: E402
import csv  # noqa: E402
import datetime  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import resource  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
import urllib.error  # noqa: E402
import urllib.parse  # noqa: E402
import urllib.request  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from matplotlib.path import Path as Polygon  # noqa: E402
from scipy.ndimage import map_coordinates  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

HERE = Path(__file__).resolve().parent
RETAINED = HERE / "ab309-ztf-region"
sys.path.insert(0, str(HERE))

import ab309_ztf_family as family  # noqa: E402
import ab309_ztf_route as route_mod  # noqa: E402
from ab309_ztf_family import radec_of, require, tangent, unit  # noqa: E402
from ab309_ztf_route import KS, ODD, SCALE, STEP, scores  # noqa: E402

from parallel import workers  # noqa: E402

CAP, FLOOR, AGENT = 2_200_000_000, 20_000_000_000, "python-urllib"
HOSTS = ("https://irsa.ipac.caltech.edu/", "https://ssd.jpl.nasa.gov/", "https://ssd-api.jpl.nasa.gov/")
CUTOUT_LIMIT = 8_000_000
# The archive fields that enter a cutout's file name and URL, each with the only form it may take.
PLAN_FIELDS = {
    "filefracday": r"[0-9]{14}",
    "field": r"[0-9]{1,6}",
    "ccdid": r"[0-9]{1,2}",
    "qid": r"[0-9]",
    "filtercode": r"[a-z]{1,3}",
    "part": r"[0-9]{1,3}",
}
LEVELS = (21.62, 22.30, 23.12, 23.62)
# Cross-strip half width, along-strip extra, raster and rectangle padding, arcsec; bytes per arcsec^2 and per file.
MARGIN, END, RES, PADR = 480.0, 40.0, 6.0, 8.0
BYTES_AREA, BYTES_FILE = 4 / 1.0125**2, 26000
TOLERANCE = 1e-3
# Family places of two runs agree within this many px. Two builds of numpy (2.5.5 on the reference BLAS and LAPACK
# 3.12.0, 2.5.4 on OpenBLAS 0.3.34) differ by up to 6.1e-5 px in the places (1.2e-6 in the surrogate's terms); the
# surrogate's own held-out error is 2.5e-3 arcsec, at 1.01 arcsec a px.
FAMILY_TOLERANCE = 1e-3
# A check ignores what depends on the host and not on the read.
HOST_KEYS = ("peak_memory_GB",)


def null_seed():
    """The registered CCD 3 null-track seed, which orders the night permutations."""
    from blind_search_ccd import CCD3_NULL_TRACK_SEED

    return CCD3_NULL_TRACK_SEED


def stamp():
    return datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def note(*args):
    print(int(time.time() - STARTED), "s", *args, flush=True)


STARTED = time.time()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1))


class Task:
    """The input directory DATA, its siblings, and the output directory OUT."""

    def __init__(self, data, out):
        self.data, self.out = Path(data).resolve(), Path(out).resolve()
        require(self.out != self.data, "OUT is DATA")
        self.old = self.data.parent / "ztf"
        self.clones = self.data.parent / "s44" / "clones.npz"
        self.sbdb = self.data.parent / "lost" / "cache" / "sbdb.json"

    def path(self, rel):
        own = self.out / rel
        return own if own.exists() else self.data / rel

    def answer(self, name):
        """A retained service answer of this run or of the earlier one."""
        for root in (self.out, self.data, self.old):
            p = root / "fetch" / name / "data"
            if p.exists():
                return p
        raise FileNotFoundError(f"no retained answer {name}; run fetch")

    def manifest(self):
        return json.loads((self.old / "manifest.json").read_text())

    def load_json(self, rel):
        return json.loads(self.path(rel).read_text())

    def planets(self):
        return family.Planets(self.answer)

    def clone_z(self):
        return np.load(self.clones)["z"]


class SameHosts(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith(HOSTS):
            raise RuntimeError("redirect off the named services")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(SameHosts)


class Fetcher:
    """Each answer into its own new directory under root/fetch, logged with its digest, under one byte cap."""

    def __init__(self, root, opener=OPENER, cap=CAP, floor=FLOOR):
        self.root, self.opener, self.cap, self.floor = Path(root), opener, cap, floor
        self.log = self.root / "fetch-log.jsonl"
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        self.used = sum(json.loads(line)["bytes"] for line in lines)
        self.lock = threading.Lock()
        self.reserved = 0

    def get(self, name, url, limit=50_000_000, timeout=300, check=None):
        d = self.root / "fetch" / name
        p = d / "data"
        home, target = (self.root / "fetch").resolve(), p.resolve()
        require(target.is_relative_to(home) and target.parent != home, "name leaves fetch: " + name)
        if p.exists():
            return p
        require(url.startswith(HOSTS), "URL off the named services")
        self.root.mkdir(parents=True, exist_ok=True)
        require(shutil.disk_usage(self.root).free > self.floor, "disk floor")
        request = urllib.request.Request(url, headers={"User-Agent": AGENT})
        # Bytes are reserved before the read, so concurrent reads together stay under the cap.
        with self.lock:
            room = self.cap - self.used - self.reserved
            require(room > 0, "byte cap")
            take = min(limit + 1, room)
            self.reserved += take
        body = None
        try:
            with self.opener.open(request, timeout=timeout) as r:
                body = r.read(take)
        finally:
            with self.lock:
                self.reserved -= take
                if body is not None:
                    self.used += len(body)
                    record = {"utc": stamp(), "name": name, "url": url, "bytes": len(body)}
                    record["sha256"] = hashlib.sha256(body).hexdigest()
                    self.log.parent.mkdir(parents=True, exist_ok=True)
                    with open(self.log, "a") as h:
                        h.write(json.dumps(record) + "\n")
        require(len(body) <= limit and len(body) < room, "response over its limit: " + name)
        require(check is None or check(body), "response fails its content check: " + name)
        d.mkdir(parents=True, exist_ok=True)
        part = d / "data.part"
        part.write_bytes(body)
        os.replace(part, p)
        return p


def check_fields(p):
    for key, pattern in PLAN_FIELDS.items():
        require(re.fullmatch(pattern, str(p[key])) is not None, f"archive field {key} refused: {p[key]!r}")


def cutout_name(p):
    check_fields(p)
    return f"cut-{p['filefracday']}-{p['ccdid']}-{p['qid']}-p{p['part']}"


def cutout_url(p):
    check_fields(p)
    f = p["filefracday"]
    path = (
        f"{f[:4]}/{f[4:8]}/{f[8:]}/ztf_{f}_{int(p['field']):06d}_{p['filtercode']}"
        f"_c{int(p['ccdid']):02d}_o_q{p['qid']}_sciimg.fits"
    )
    (east, north), (width, height) = p["center"], p["size"]
    query = f"?center={east:.6f},{north:.6f}&size={width:.1f},{height:.1f}arcsec&gzip=false"
    return "https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/" + path + query


def gaia_cones(nom):
    """Cone centers that cover the nominal places, and the cone radius (the strip corner lies within 0.31 deg)."""
    v = unit(nom)
    free = np.ones(len(nom), bool)
    cones = []
    while free.any():
        i = int(np.argmax(free))
        cones.append(nom[i])
        free &= np.degrees(np.arccos(np.clip(v @ v[i], -1, 1))) > 0.15
    return cones, 0.33 + 0.15


def gaia_url(center, radius):
    query = (
        "SELECT ra,dec,phot_g_mean_mag FROM gaia_dr3_source WHERE CONTAINS(POINT('ICRS',ra,dec),"
        f"CIRCLE('ICRS',{center[0]:.4f},{center[1]:.4f},{radius:.4f}))=1 AND phot_g_mean_mag<19.5"
    )
    return "https://irsa.ipac.caltech.edu/TAP/sync?" + urllib.parse.urlencode({"QUERY": query, "FORMAT": "CSV"})


def star_table(body):
    lines = body.split(b"\n", 2)
    return b"phot_g_mean_mag" in lines[0] and len(lines) > 1 and lines[1] != b""


def run_fetch(task, fetcher=None, pause=time.sleep):
    """Planet vectors, Gaia cones and planned cutouts; files of DATA or the earlier run are not requested again."""
    fetcher = fetcher or Fetcher(task.out)
    for k in [*family.GM, "399"]:
        try:
            task.answer(f"vec-{k}")
        except FileNotFoundError:
            pause(1.5)
            url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(family.vector_query(k))
            fetcher.get(f"vec-{k}", url, check=lambda body: b"$$SOE" in body)
    nom = np.load(task.path("work/geom.npz"))["nom"]
    cones, radius = gaia_cones(nom)
    rows = []
    for k, center in enumerate(cones):
        name = f"gaia-wide-{k:02d}"
        try:
            p = task.answer(name)
        except FileNotFoundError:
            p = fetcher.get(name, gaia_url(center, radius), limit=40_000_000, timeout=900, check=star_table)
            pause(0.7)
        got = list(csv.DictReader(io.StringIO(p.read_text())))
        require(got and "phot_g_mean_mag" in got[0], name + " holds no star table")
        rows += [(float(r["ra"]), float(r["dec"]), float(r["phot_g_mean_mag"])) for r in got]
    (task.out / "work").mkdir(parents=True, exist_ok=True)
    np.save(task.out / "work" / "gaia-wide.npy", np.unique(np.round(np.array(rows), 6), axis=0))

    def one(p):
        name = cutout_name(p)
        if task.path(f"fetch/{name}/data").exists():
            return
        for attempt in (1, 2):
            try:
                fetcher.get(name, cutout_url(p), limit=CUTOUT_LIMIT, check=lambda body: body.startswith(b"SIMPLE"))
                break
            except urllib.error.HTTPError as error:
                if attempt == 2 or error.code in (401, 403, 404, 429):
                    raise
                pause(30)
        pause(0.3)

    plan = task.load_json("work/plan.json")
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, plan))
    note("requests done, bytes", fetcher.used)


def rects(mask, x0, y0, slab):
    """Bounding rectangles (east0, east1, north0, north1) of a raster mask, in north slabs; near runs merge."""
    out = []
    ys = np.nonzero(mask.any(1))[0]
    if not len(ys):
        return out
    n = int(np.ceil((ys[-1] - ys[0] + 1) * RES / slab))
    for part in np.array_split(np.arange(ys[0], ys[-1] + 1), n):
        cols = np.nonzero(mask[part].any(0))[0]
        if not len(cols):
            continue
        for run in np.split(cols, np.nonzero(np.diff(cols) > 90 / RES)[0] + 1):
            sub = mask[np.ix_(part, run)]
            yy = np.nonzero(sub.any(1))[0]
            out.append(
                (
                    x0 + run[0] * RES - PADR,
                    x0 + (run[-1] + 1) * RES + PADR,
                    y0 + part[yy[0]] * RES - PADR,
                    y0 + (part[yy[-1]] + 1) * RES + PADR,
                )
            )
    return out


def run_plan(task):
    geom = np.load(task.path("work/geom.npz"))
    nom = geom["nom"]
    ell = np.load(task.path("work/ellipse.npy"))
    man = task.manifest()
    rows = {}
    for f in sorted((task.old / "fetch").glob("meta-*/data")):
        for r in csv.DictReader(io.StringIO(f.read_text())):
            rows.setdefault(r["filefracday"], {})[(r["ccdid"], r["qid"], r["field"])] = r
    plan, stats = [], collections.Counter()
    for j, m in enumerate(man):
        c = nom[j]
        a = np.radians(ell[j, 2])
        half = ell[j, 0] + END
        xs = np.arange(-1400, 1400, RES)
        gx, gy = np.meshgrid(xs + RES / 2, xs + RES / 2)
        u = gx * np.cos(a) + gy * np.sin(a)
        v = -gx * np.sin(a) + gy * np.cos(a)
        need = (np.abs(u) <= half) & (np.abs(v) <= MARGIN)
        pts = np.stack([gx.ravel(), gy.ravel()], 1)
        polys = {}
        for k, r in rows[m["filefracday"]].items():
            corner = np.array([[float(r[f"ra{i}"]), float(r[f"dec{i}"])] for i in (1, 2, 3, 4)])
            q = tangent(corner, c)
            o = np.argsort(np.arctan2(*(q - q.mean(0)).T[::-1]))
            polys[k] = Polygon(q[o]).contains_points(pts).reshape(gx.shape)
        old = (m["ccdid"], m["qid"], str(m["field"]))
        ce = tangent(np.array(m["center"]), c)
        have = polys[old] & (np.abs(gx - ce[0]) <= 418) & (np.abs(gy - ce[1]) <= 418)
        stats["need_px"] += int(need.sum())
        stats["have_px"] += int((need & have).sum())
        covered = have.copy()
        for k in [old] + [k for k in polys if k != old]:
            want = need & polys[k] & ~covered
            covered |= want
            if want.sum() * RES * RES < 3000:
                continue
            candidates = (rects(want, -1400, -1400, s) for s in (120, 180, 260, 400, 3000))
            best = min(
                candidates,
                key=lambda rr: sum((x1 - x0) * (y1 - y0) * BYTES_AREA + BYTES_FILE for x0, x1, y0, y1 in rr),
            )
            r = rows[m["filefracday"]][k]
            for n, (x0, x1, y0, y1) in enumerate(best):
                e = np.cross([0, 0, 1.0], unit(c))
                e /= np.linalg.norm(e)
                north = np.cross(unit(c), e)
                vec = unit(c) + ((x0 + x1) / 2 * e + (y0 + y1) / 2 * north) / family.ARCSEC_PER_RADIAN
                cen = radec_of(vec / np.linalg.norm(vec))
                plan.append(
                    {
                        "frame": j,
                        "filefracday": m["filefracday"],
                        "field": k[2],
                        "ccdid": k[0],
                        "qid": k[1],
                        "filtercode": r["filtercode"],
                        "center": [float(cen[0]), float(cen[1])],
                        "size": [round(float(x1 - x0), 1), round(float(y1 - y0), 1)],
                        "other_quadrant": k != old,
                        "part": n,
                    }
                )
        stats["uncovered_px"] += int((need & ~covered).sum())
    for p in plan:
        check_fields(p)
    estimate = sum(p["size"][0] * p["size"][1] * BYTES_AREA + BYTES_FILE for p in plan)
    summary = {
        "margin_arcsec": MARGIN,
        "requests": len(plan),
        "estimated_bytes_upper": int(estimate),
        "requests_other_quadrants": sum(p["other_quadrant"] for p in plan),
        "need_share_on_disk": stats["have_px"] / stats["need_px"],
        "need_share_off_any_quadrant": stats["uncovered_px"] / stats["need_px"],
        "old_cutouts_reused": len(man),
        "old_cutout_bytes": sum(m["bytes"] for m in man),
    }
    write_json(task.out / "work" / "plan.json", plan)
    write_json(task.out / "plan-summary.json", summary)
    note(json.dumps(summary))


def lattice_basis(path=RETAINED / "lattice-basis.json"):
    record = json.loads(Path(path).read_text())
    return np.array(record["basis"]), float(record["lattice_radius_arcsec"])


def earlier_box(task):
    """(lo, hi), each (frame, 2) arcsec: the box of the conditioned clones of the earlier read."""
    old = np.load(task.old / "work" / "family-offsets.npy", mmap_mode="r")
    frames = old.shape[1]
    lo, hi = np.full((frames, 2), np.inf), np.full((frames, 2), -np.inf)
    for a in range(0, len(old), 8192):
        q = np.asarray(old[a : a + 8192])
        lo = np.minimum(lo, q.min(0))
        hi = np.maximum(hi, q.max(0))
    return lo, hi


def load_grid(task, images=True):
    man = task.manifest()
    plan = task.load_json("work/plan.json") if images else []
    nom = np.load(task.path("work/geom.npz"))["nom"]
    ell = np.load(task.path("work/ellipse.npy"))
    tiles, gaia = None, None
    if images:
        gaia = np.load(task.path("work/gaia-wide.npy"))
        tiles = []
        for j, m in enumerate(man):
            paths = [task.old / m["path"]]
            for p in plan:
                if p["frame"] == j:
                    d = task.path(f"fetch/{cutout_name(p)}/data")
                    require(d.exists(), "planned cutout missing: " + cutout_name(p))
                    paths.append(d)
            tiles.append(paths)
    return route_mod.Grid(man, nom, ell, old_box=earlier_box(task), tiles=tiles, gaia=gaia)


def run_family(task):
    """Geometry, surrogate, lattice, family check and grid places, all into OUT/work."""
    work = task.out / "work"
    work.mkdir(parents=True, exist_ok=True)
    planets = task.planets()
    mean, cov, _ = family.orbit(task.sbdb)
    man = task.manifest()
    t = np.array([x["t"] for x in man]) + 2457000.0
    geom = family.geometry(planets, mean, family.linear_root(cov), t)
    np.savez(work / "geom.npz", **{k: geom[k] for k in ("D", "nom", "state0", "J", "t")})
    np.save(work / "ellipse.npy", geom["ell"])
    centers = np.array([m["center"] for m in man])
    integrated = family.Integrator(planets, geom["state0"], geom["J"], geom["t"], centers)
    coef, error = family.surrogate(integrated, note)
    np.save(work / "surrogate.npy", coef)
    write_json(task.out / "surrogate.json", {"held_out_max_error_arcsec": error, "fit_orbits": 700, "test_orbits": 300})
    modes = family.Modes(geom["D"])
    basis, radius = lattice_basis()
    y, z, b = modes.members(basis, radius, note)
    np.savez(work / "family-y.npz", y=y, z=z, radius=radius, B=b)
    out = np.lib.format.open_memmap(
        work / "family-offsets.npy", mode="w+", dtype=np.float32, shape=(len(z), len(man), 2)
    )
    family.offsets(coef, z, len(man), out)
    out.flush()
    note("family tracks", len(y))
    named = {
        "clone_15909": family.offsets(coef, task.clone_z()[15909:15910], len(man))[0],
        "lr_track_1305": np.asarray(np.load(task.old / "work" / "lr-offsets.npy", mmap_mode="r")[1305]),
    }
    check = family.family_check(modes, y, out, coef, radius, named)
    check["z_norm_clone_15909"] = float(np.linalg.norm(task.clone_z()[15909]))
    write_json(task.out / "family-check.json", check)
    note("family check", json.dumps(check))
    places(task, out, y)


def places(task, offsets, y):
    """Family places in grid px about the nominal place, and the tracks inside the box read earlier at every frame."""
    grid = load_grid(task, images=False)
    n = len(offsets)
    rel = np.lib.format.open_memmap(
        task.out / "work" / "family-rel.npy", mode="w+", dtype=np.float32, shape=(n, grid.NF, 2)
    )
    inside = np.ones(n, bool)
    for j in range(grid.NF):
        o = np.asarray(offsets[:, j], np.float64)
        rel[:, j] = grid.gxy(route_mod.sky_of_offsets(grid.CEN[j], o)) - grid.CG[j]
        inside &= (o >= grid.LO[j]).all(1) & (o <= grid.HI[j]).all(1)
    rel.flush()
    np.save(task.out / "work" / "inside-box.npy", np.nonzero(inside)[0])
    tree = cKDTree(y)
    idx = np.arange(0, n, max(n // 2000, 1))
    _, nb = tree.query(-y[idx], k=1)
    mirror = [float(np.linalg.norm(rel[b] + rel[a], axis=-1).max() * SCALE) for a, b in zip(idx, nb, strict=True)]
    note(
        "tracks inside the earlier box",
        int(inside.sum()),
        "point-mirrored member to nearest member, arcsec, median and max",
        float(np.median(mirror)),
        float(np.max(mirror)),
    )


def load_rel(task):
    return np.load(task.path("work/family-rel.npy"), mmap_mode="r")


def family_y(task):
    return np.load(task.path("work/family-y.npz"))["y"]


def psf_profiles(route):
    """Median stacked stars of the retained cutouts, unit flux within 6 arcsec; stars clear of mask and earlier box."""
    grid = route.grid
    g = grid.gaia
    xy = grid.gxy(g[:, :2])
    cand = np.nonzero((g[:, 2] > 16) & (g[:, 2] < 17.5))[0]
    tree = cKDTree(xy)
    cand = np.array([k for k in cand if len(tree.query_ball_point(xy[k], 12 / SCALE)) == 1])
    yy, xx = np.mgrid[-12:13, -12:13]
    rr = np.hypot(xx, yy)
    aperture = np.hypot(*np.mgrid[-10:11, -10:11]) <= 6 / SCALE

    def one(i):
        a, wcs, _ = route_mod.load_tile(grid.TILES[i][0])
        stamps = []
        q = xy[cand] - grid.ORG[i]
        near = cand[(q > 0).all(1) & (q < [grid.NX, grid.NY]).all(1)]
        px, py = wcs.all_world2pix(g[near, 0], g[near, 1], 0, quiet=True)
        box = grid.old_box_grid(i)
        lo, hi = box.min(0) - 14, box.max(0) + 14
        for k, x, y in zip(near, px, py, strict=True):
            gx, gy = (xy[k] - grid.ORG[i]).astype(int)
            blank = lo[0] <= gx <= hi[0] and lo[1] <= gy <= hi[1]
            if blank or route.mask[i][max(gy - 14, 0) : gy + 15, max(gx - 14, 0) : gx + 15].any():
                continue
            if not (np.isfinite(x) and 14 < x < a.shape[1] - 15 and 14 < y < a.shape[0] - 15):
                continue
            ix, iy = int(round(float(x))), int(round(float(y)))
            cut = a[iy - 12 : iy + 13, ix - 12 : ix + 13]
            if cut.shape != (25, 25) or not np.isfinite(cut).all():
                continue
            cut = cut - np.median(cut[(rr > 10) & (rr <= 12)])
            s = map_coordinates(
                cut.astype(np.float64), [yy[2:-2, 2:-2] + 12 + (y - iy), xx[2:-2, 2:-2] + 12 + (x - ix)], order=3
            )
            flux = s[aperture].sum()
            if flux > 0:
                stamps.append(s / flux)
        return stamps

    with ThreadPoolExecutor(workers()) as ex:
        every = list(ex.map(one, range(grid.NF)))
    pooled = np.median(np.concatenate([np.array(s) for s in every if s]), 0)
    disk = np.hypot(*np.mgrid[-10:11, -10:11]) <= 10
    out = []
    for s in every:
        p = np.median(np.array(s), 0) if len(s) >= 5 else pooled
        p = np.where(disk, p, 0.0)
        out.append(p / p[aperture].sum())
    note("profiles: stars per frame median", float(np.median([len(s) for s in every])))
    return np.array(out)


def registration(route):
    """Catalog stars against each tile's header WCS, off the mask and the earlier box; median offset per tile."""
    grid = route.grid
    g = grid.gaia
    g = g[(g[:, 2] > 14.5) & (g[:, 2] < 16.5)]
    xy = grid.gxy(g[:, :2])

    def one(i):
        res = []
        box = grid.old_box_grid(i)
        lo, hi = box.min(0) - 12, box.max(0) + 12
        q = xy - grid.ORG[i]
        near = np.nonzero((q > 12).all(1) & (q < [grid.NX - 13, grid.NY - 13]).all(1))[0]
        near = np.array(
            [
                k
                for k in near
                if not route.mask[i][int(q[k, 1]) - 12 : int(q[k, 1]) + 13, int(q[k, 0]) - 12 : int(q[k, 0]) + 13].any()
                and not (lo[0] <= q[k, 0] <= hi[0] and lo[1] <= q[k, 1] <= hi[1])
            ],
            int,
        )
        if not len(near):
            return res
        for path in grid.TILES[i]:
            a, wcs, _ = route_mod.load_tile(path)
            off = []
            px, py = wcs.all_world2pix(g[near, 0], g[near, 1], 0, quiet=True)
            for x, y in zip(px, py, strict=True):
                if not (np.isfinite(x) and 13 < x < a.shape[1] - 14 and 13 < y < a.shape[0] - 14):
                    continue
                ix, iy = int(round(float(x))), int(round(float(y)))
                s = a[iy - 5 : iy + 6, ix - 5 : ix + 6]
                bg = np.nanmedian(a[iy - 12 : iy + 13, ix - 12 : ix + 13])
                v = np.nan_to_num(s - bg)
                v = np.where(v > 0.05 * v.max(), v, 0)
                if s.shape != (11, 11) or not np.isfinite(s).all() or v.sum() <= 0:
                    continue
                yy, xx = np.mgrid[iy - 5 : iy + 6, ix - 5 : ix + 6]
                off.append(((v * xx).sum() / v.sum() - x, (v * yy).sum() / v.sum() - y))
            if len(off) >= 5:
                res.append(float(np.hypot(*(np.median(off, 0) * SCALE))))
        return res

    with ThreadPoolExecutor(workers()) as ex:
        r = np.array([v for res in ex.map(one, range(grid.NF)) for v in res])
    out = {
        "tiles_with_5_stars": len(r),
        "offset_arcsec_median": float(np.median(r)),
        "q95": float(np.quantile(r, 0.95)),
        "q99": float(np.quantile(r, 0.99)),
        "max": float(r.max()),
    }
    note("registration", out)
    return out


def ephemeris_rows(task, number):
    """Sky places of an asteroid at its frames, and its catalog magnitudes, from the earlier run's Horizons answer."""
    head, rows = family.table(json.loads(task.answer(f"hz-{number}").read_text())["result"])

    def col(s):
        return next(k for k, h in enumerate(head) if h.startswith(s))

    sky = np.array([[float(r[col("R.A.")]), float(r[col("DEC")])] for r in rows])
    magnitude = [float(r[col("APmag")]) for r in rows] if any(h.startswith("APmag") for h in head) else []
    return sky, magnitude


def asteroid_frames(task, night):
    man = task.manifest()
    jd = np.array([m["OBSJD"] + m["EXPTIME"] / 2 / 86400 for m in man])
    nights = np.array([m["filefracday"][:8] for m in man])
    return np.nonzero(np.abs(jd - jd[nights == night].mean()) < 1.5)[0]


def known_asteroids(task, grid, maps):
    fw, w, _, _ = maps
    nights = {
        "109135": "20181203",
        "488966": "20181203",
        "589064": "20181203",
        "344039": "20191125",
        "291101": "20190124",
        "252438": "20190829",
    }
    offs = [(dx, dy) for dx in range(-60, 61, 8) for dy in range(-60, 61, 8) if dx * dx + dy * dy >= 15**2]
    out = {}
    for n, night in nights.items():
        fr = asteroid_frames(task, night)
        sky, magnitude = ephemeris_rows(task, n)
        require(len(sky) == len(fr), "ephemeris rows against frames")
        base = grid.gxy(sky) - grid.ORG[fr]

        def look(off, base=base, fr=fr):
            # The offset is given in east and north; the grid axes are rotated.
            p = base + (np.array(off, float) @ grid.ROT.T) / SCALE
            a = b = 0.0
            used = 0
            for q, i in zip(p, fr, strict=True):
                if not ((q > 8).all() and q[0] < grid.NX - 9 and q[1] < grid.NY - 9):
                    continue
                ix, iy = q.astype(int)
                fx, fy = q - (ix, iy)

                def bil(g, ix=ix, iy=iy, fx=fx, fy=fy):
                    return (g[iy, ix] * (1 - fx) + g[iy, ix + 1] * fx) * (1 - fy) + (
                        g[iy + 1, ix] * (1 - fx) + g[iy + 1, ix + 1] * fx
                    ) * fy

                u, v = float(bil(fw[i])), float(bil(w[i]))
                if v > 0:
                    a += u
                    b += v
                    used += 1
            return (a / np.sqrt(b), a / b, used) if b > 0 else (-np.inf, np.nan, 0)

        s, flux, used = look((0, 0))
        null = np.array([look(o)[0] for o in offs])
        null = null[np.isfinite(null)]
        catalog = float(np.median(magnitude)) - 0.2
        out[n] = {
            "frames": used,
            "score": float(s),
            "largest_offset_score": float(null.max()),
            "above_all": bool(s > null.max()),
            "flux_over_catalogue": float(10 ** (-0.4 * (25 - 2.5 * np.log10(flux) - catalog)))
            if used and flux > 0
            else None,
        }
    note("known", json.dumps(out))
    return out


def along_coverage(grid, maps, rel, y):
    """Share of family tracks with 0.8 of the weight, from pixel finiteness alone, by along-strip tenth."""
    _, _, have, wbar = maps
    t = np.zeros(len(rel), np.float32)
    base = (grid.CG - grid.ORG).astype(np.float32)
    for i in range(grid.NF):
        p = np.rint(np.asarray(rel[:, i]) + base[i]).astype(np.int32)
        ok = (p[:, 0] >= 0) & (p[:, 0] < grid.NX) & (p[:, 1] >= 0) & (p[:, 1] < grid.NY)
        h = np.unpackbits(have[i], count=grid.NY * grid.NX).reshape(grid.NY, grid.NX)
        hit = h[np.clip(p[:, 1], 0, grid.NY - 1), np.clip(p[:, 0], 0, grid.NX - 1)]
        t += np.where(ok, hit, 0) * np.float32(wbar[i])
    good = t >= 0.8 * wbar.sum()
    edges = np.linspace(y[:, 0].min(), y[:, 0].max() + 1e-6, 11)
    return {
        "share": float(good.mean()),
        "by_tenth": [
            float(good[(y[:, 0] >= a) & (y[:, 0] < b)].mean()) for a, b in zip(edges[:-1], edges[1:], strict=True)
        ],
        "edges_arcsec": edges.round(0).tolist(),
    }


def distinct(grid, rel, v, threshold, limit=20):
    """Greedy peaks above threshold: the best track, then drop every track within 10 arcsec of it."""
    ids = np.nonzero(v > threshold)[0]
    ids = ids[np.argsort(-v[ids])]
    out = []
    ordered = np.sort(ids)
    rows = np.asarray(rel[ordered])
    pos = {i: n for n, i in enumerate(ordered)}
    alive = np.ones(len(ids), bool)
    for n, i in enumerate(ids):
        if not alive[n]:
            continue
        out.append((int(i), float(v[i])))
        d = np.sqrt(((rows[[pos[j] for j in ids]] - rows[pos[i]]) ** 2).sum(-1)).max(1) * SCALE
        alive &= d > 10
        if len(out) >= limit:
            break
    return out, int(len(ids))


def positive_control(task, grid, maps, rel):
    """The largest statistic of the tracks inside the box already read."""
    inside = np.load(task.path("work/inside-box.npy"))
    v = scores(grid, maps, rel, 0.0, tracks=inside)
    j = int(np.argmax(v))
    res = {"tracks": len(inside), "statistic": float(v[j]), "track": int(inside[j])}
    check = task.load_json("family-check.json")
    for tag, key in (("near_lr_1305", "lr_track_1305"), ("near_clone_15909", "clone_15909")):
        m = check[key]["nearest_member"]
        res[tag] = float(v[np.searchsorted(inside, m)]) if m in set(inside.tolist()) else None
    note("positive control", res)
    return res


def control_sweep(grid, maps, rel, y, keep=None):
    """Family maximum of every control translate; keep receives the statistics of each."""
    ctl = {}
    for k in KS:
        v = scores(grid, maps, rel, k)
        j = int(np.argmax(v))
        if keep is not None:
            keep[k] = v
        ctl[k] = {
            "max": float(v[j]),
            "track": j,
            "share_tracks_with_weight": float(np.isfinite(v).mean()),
            "along_arcsec": float(y[j, 0]),
        }
        note("control", k, ctl[k])
    return ctl


def threshold_of(ctl):
    """The largest family maximum of the odd translates that have 0.9 of their tracks, and the admitted translates.

    Raises ValueError when an odd translate is not admitted: the level of the read counts every odd translate.
    The "odd" half is ODD, alternate entries of the nonzero k: -13, -11, -9, -7, -5, -3, -1, 2, 4, 6, 8, 10, 12, 14.
    The "even" half is -14, -12, -10, -8, -6, -4, -2, 1, 3, 5, 7, 9, 11, 13.
    """
    admitted = [k for k in KS if ctl[k]["share_tracks_with_weight"] >= 0.9]
    odd = [ctl[k]["max"] for k in ODD if k in admitted]
    if len(odd) < len(ODD):
        raise ValueError(f"{len(odd)} of {len(ODD)} odd translates admitted")
    return max(odd), odd, admitted


def run_controls(task):
    grid = load_grid(task)
    rel = load_rel(task)
    y = family_y(task)
    route = route_mod.Route(grid, rel)
    note("masked px per frame median", float(np.median(route.mask.sum((1, 2)))))
    res = {"registration": registration(route)}
    (task.out / "work").mkdir(parents=True, exist_ok=True)
    np.save(task.out / "work" / "psf.npy", psf_profiles(route))
    maps = route.process(note=note)
    res["known_asteroids"] = known_asteroids(task, grid, maps)
    res["region_coverage"] = along_coverage(grid, maps, rel, y)
    note("coverage", res["region_coverage"])
    res["positive_control"] = positive_control(task, grid, maps, rel)
    kept = {}
    ctl = control_sweep(grid, maps, rel, y, kept)
    threshold, odd, admitted = threshold_of(ctl)
    res["controls"] = {str(k): ctl[k] for k in KS}
    res["admitted"] = admitted
    res["odd_admitted"] = len(odd)
    res["threshold"] = threshold
    even = [k for k in admitted if k not in ODD]
    res["even_above_threshold"] = [k for k in even if ctl[k]["max"] > threshold]
    res["even_peaks"] = {str(k): distinct(grid, rel, kept[k], threshold) for k in even}
    res["even_maxima"] = [ctl[k]["max"] for k in even]
    write_json(task.out / "clean.json", res)
    del kept
    nulls = {}
    perms = route_mod.night_perms(grid, null_seed())
    for k in (-7, 7):
        out = np.array([float(scores(grid, maps, rel, k, cols=pi).max()) for pi in perms])
        nulls[str(k)] = {
            "n": len(out),
            "max": float(out.max()),
            "q50": float(np.median(out)),
            "q99": float(np.quantile(out, 0.99)),
            "statistic": ctl[k]["max"],
            "at_or_above": int((out >= ctl[k]["max"]).sum()),
        }
        res["night_nulls"] = nulls
        write_json(task.out / "clean.json", res)
    note("nulls", nulls)


def injection_hosts(y):
    """96 hosts a level on the odd translates, evenly spaced along the strip, the rest by the golden ratio."""
    y1 = y[:, 0]
    half = np.abs(y1).max()
    n = 96 * len(LEVELS)
    out = []
    order = np.argsort(y1, kind="stable")
    sy = y1[order]
    for i in range(n):
        at = half * 0.95 * (2 * (i + 0.5) / n - 1)
        a, b = np.searchsorted(sy, at - 1.5), np.searchsorted(sy, at + 1.5)
        m = int(order[a + int(((i * 0.6180339887498949) % 1) * (b - a))])
        out.append(
            {
                "member": m,
                "k": ODD[i % len(ODD)],
                "mag": LEVELS[(i + i // len(ODD)) % len(LEVELS)],
                "along_arcsec": float(y1[m]),
            }
        )
    return out


def sources(grid, rel, members, translates, mags):
    """Per-frame (ra, dec, mag) rows of sources on family members moved to control translates, and their places."""
    p = np.asarray(rel[members], float)
    p[..., 1] += np.asarray(translates, float)[:, None] * STEP / SCALE
    adds = [np.column_stack([grid.sky_of_global(p[:, i] + grid.CG[i]), mags]) for i in range(grid.NF)]
    return adds, p


def exact_tracks(task, grid, maps):
    """Two tracks read earlier, sampled through this route, and the frames of two asteroids one by one."""
    lr = np.load(task.old / "work" / "lr-offsets.npy", mmap_mode="r")
    geom = np.load(task.path("work/geom.npz"))
    integrated = family.Integrator(task.planets(), geom["state0"], geom["J"], geom["t"], grid.CEN)
    off = np.stack([np.asarray(lr[1305], float), integrated(task.clone_z()[15909:15910])[0]])
    require(all(((o >= grid.LO - 0.05) & (o <= grid.HI + 0.05)).all() for o in off), "a track leaves the earlier box")
    rel = np.stack(
        [grid.gxy(route_mod.sky_of_offsets(grid.CEN[j], off[:, j])) - grid.CG[j] for j in range(grid.NF)], 1
    ).astype(np.float32)
    v = scores(grid, maps, rel, 0.0, tracks=np.arange(2))
    res = {"lr_1305": float(v[0]), "clone_15909": float(v[1]), "earlier": {"lr_1305": 16.398, "clone_15909": 17.11}}
    res["lr_1305_lines"] = route_mod.vet(grid, maps, rel[0] + grid.base())
    known = json.loads((task.old / "known2.json").read_text())
    for n, night in (("589064", "20181203"), ("344039", "20191125")):
        fr = asteroid_frames(task, night)
        sky, _ = ephemeris_rows(task, n)
        pos = np.full((grid.NF, 2), -1e4)
        pos[fr] = grid.gxy(sky) - grid.ORG[fr]
        a, b = route_mod.samples_of(grid, maps, pos)
        res[n] = {
            "frames": [
                {"frame": int(i), "sigma": float(a[i] / np.sqrt(b[i])), "filter": str(grid.FILT[i])}
                for i in fr
                if b[i] > 0
            ],
            "earlier_sigma_at_track": [f["sigma_at_track"] for f in known[n]["per_frame"]],
        }
    write_json(task.out / "exact.json", res)
    note(json.dumps(res))


def run_inject(task):
    res = task.load_json("clean.json")
    threshold = res["threshold"]
    grid = load_grid(task)
    rel = load_rel(task)
    y = family_y(task)
    route = route_mod.Route(grid, rel)
    psf = np.load(task.path("work/psf.npy"))
    hosts = injection_hosts(y)
    mags = np.array([h["mag"] for h in hosts])
    adds, p = sources(grid, rel, [h["member"] for h in hosts], [h["k"] for h in hosts], mags)
    closest = min(float(np.linalg.norm(p[a] - p[b], axis=-1).min()) for a in range(len(hosts)) for b in range(a))
    closest *= SCALE
    on_mask = 0
    for i in range(grid.NF):
        q = np.rint(p[:, i] + grid.CG[i] - grid.ORG[i]).astype(int)
        ok = (q >= 0).all(1) & (q[:, 0] < grid.NX) & (q[:, 1] < grid.NY)
        on_mask += int(route.mask[i][q[ok, 1], q[ok, 0]].sum())
    note("hosts", len(hosts), "closest pair arcsec", round(closest, 1), "host positions on the mask", on_mask)
    enough = all(sum(h["mag"] == m for h in hosts) >= 90 for m in LEVELS)
    require(closest > 20 and enough, "hosts overlap or a level is short")
    maps = route.process(adds=adds, psf=psf, note=note)
    tree = cKDTree(y)
    for h in hosts:
        near = np.array(sorted(tree.query_ball_point(y[h["member"]], 5.0)))
        d = np.sqrt(((rel[near] - rel[h["member"]]) ** 2).sum(-1)).max(1) * SCALE
        near = near[d <= 3.0]
        v = scores(grid, maps, rel, h["k"], tracks=near)
        h["value"] = float(v.max()) if np.isfinite(v.max()) else None
        h["neighbors"] = int(len(near))
    exact_tracks(task, grid, maps)
    nullmax = max(n["max"] for n in res["night_nulls"].values())
    out = {
        "threshold": threshold,
        "null_max": nullmax,
        "closest_pair_arcsec": closest,
        "host_positions_on_mask": on_mask,
        "levels": {},
    }
    for mag in LEVELS:
        g = [h for h in hosts if h["mag"] == mag]
        v = np.array([h["value"] if h["value"] is not None else -np.inf for h in g])
        along = np.array([h["along_arcsec"] for h in g])
        half = np.abs(y[:, 0]).max()
        edges = np.linspace(-half, half, 6)
        out["levels"][f"{mag:.2f}"] = {
            "n": len(g),
            "no_value": int(np.isinf(v).sum()),
            "recovery": float((v > threshold).mean()),
            "recovery_both_bars": float((v > max(threshold, nullmax)).mean()),
            "quantiles_10_50_90": np.quantile(v[np.isfinite(v)], [0.1, 0.5, 0.9]).round(2).tolist(),
            "recovery_by_fifth": [
                float((v[(along >= a) & (along < b)] > threshold).mean())
                for a, b in zip(edges[:-1], edges[1:], strict=True)
            ],
        }
    out["hosts"] = hosts
    write_json(task.out / "inject.json", out)
    note(json.dumps(out["levels"]))


def reference_counts(task, grid):
    """From headers and pixel finiteness: the reference frames holding two asteroids' places, earlier and all tiles."""
    heads = {}

    def holds(j, sky):
        if j not in heads:
            heads[j] = []
            for p in grid.TILES[j]:
                a, wcs, _ = route_mod.load_tile(p)
                heads[j].append((wcs, np.isfinite(a)))
        out = []
        for wcs, ok in heads[j]:
            x, y = wcs.all_world2pix(sky[0], sky[1], 0, quiet=True)
            h, w = ok.shape
            out.append(
                bool(
                    np.isfinite(x)
                    and 0 <= x < w - 1
                    and 0 <= y < h - 1
                    and ok[int(round(float(y))), int(round(float(x)))]
                )
            )
        return out[0], any(out)

    refs = {}
    for n, night in (("589064", "20181203"), ("344039", "20191125")):
        sky, _ = ephemeris_rows(task, n)
        out = []
        for place, i in zip(sky, asteroid_frames(task, night), strict=False):
            got = [holds(j, place) for j in grid.refs_of(i)]
            out.append(
                {
                    "frame": int(i),
                    "references_earlier_cutouts": sum(g[0] for g in got),
                    "references_all_tiles": sum(g[1] for g in got),
                }
            )
        refs[n] = out
    write_json(task.out / "refs.json", refs)
    note(json.dumps(refs))


def run_rehearse(task):
    res = task.load_json("clean.json")
    inj = task.load_json("inject.json")
    threshold, nullmax = res["threshold"], inj["null_max"]
    grid = load_grid(task)
    reference_counts(task, grid)
    rel = load_rel(task)
    route = route_mod.Route(grid, rel)
    psf = np.load(task.path("work/psf.npy"))
    hosts = inj["hosts"]
    mags = np.array([h["mag"] for h in hosts])
    adds, _ = sources(grid, rel, [h["member"] for h in hosts], [h["k"] for h in hosts], mags)
    maps = route.process(adds=adds, psf=psf, note=note)
    out = {}
    for k in (ODD[3], ODD[10]):
        a = route_mod.analyze(grid, maps, rel, k, scores(grid, maps, rel, k), threshold, nullmax, armed=False)
        on = [h for h in hosts if h["k"] == k]

        def near(t, on=on):
            return min(
                (float(np.linalg.norm(rel[t] - rel[h["member"]], axis=1).max() * SCALE), h["mag"], h["member"])
                for h in on
            )

        for p in a["places_after_veto"]:
            p["nearest_host_arcsec"], p["nearest_host_mag"], p["nearest_host"] = near(p["track"])
        named = near(a["set_aside_track"])[2]
        a["hosts"] = len(on)
        a["hosts_above_threshold"] = sum((h["value"] or -1e9) > threshold for h in on)
        listed = {p["nearest_host"] for p in a["places_after_veto"] if p["nearest_host_arcsec"] <= 3}
        a["hosts_listed"] = len(listed | {named})
        a["places_off_every_host"] = [
            [p["value"], p["nearest_host_arcsec"], p["vetting_passed"]]
            for p in a["places_after_veto"]
            if p["nearest_host_arcsec"] > 3
        ]
        out[str(k)] = a
        shown = ("maximum", "hosts", "hosts_above_threshold", "hosts_listed", "places_off_every_host", "largest_left")
        note("rehearsal", k, {x: a[x] for x in shown})
        write_json(task.out / "rehearsal.json", out)


def run_read(task, armed, named=None):
    """The read of rules.md. armed removes the region mask and reads translate 0; else translate 7 stands for it."""
    k = 0 if armed else 7
    require(armed or k not in ODD, "the rehearsal translate sets the threshold")
    out_path = task.out / ("read-region.json" if armed else "rehearsal-w3.json")
    grid = load_grid(task)
    rel = load_rel(task)
    y = family_y(task)
    route = route_mod.Route(grid, rel)
    adds = psf = None
    src = []
    if armed:
        route.mask[:] = False
        if named is None:
            named = task.load_json("clean.json")["positive_control"]["track"]
    else:
        src = [(int(np.argmin(np.abs(y[:, 0] - a))), m) for a, m in ((0.0, 22.30), (-500.0, 23.12), (500.0, 23.12))]
        psf = np.load(task.path("work/psf.npy"))
        mags = np.array([m for _, m in src])
        adds, _ = sources(grid, rel, [s for s, _ in src], [k] * len(src), mags)
        named = src[0][0]
    maps = route.process(adds=adds, psf=psf, note=note)

    def region(cols=None):
        return scores(grid, maps, rel, k, tracks=np.arange(len(rel)), cols=cols)

    ctl = control_sweep(grid, maps, rel, y)
    threshold, odd, _ = threshold_of(ctl)
    v = region()
    note("maximum", float(v.max()))
    res = {
        "armed": armed,
        "translate": k,
        "threshold": threshold,
        "odd_controls": len(odd),
        "controls": {c: (ctl[c]["max"], ctl[c]["share_tracks_with_weight"]) for c in KS},
        "covered_share": float(np.isfinite(v).mean()),
        "named_track": named,
        "named_value": float(v[named]),
        "argmax_miss_from_named_arcsec": float(
            np.linalg.norm(rel[int(np.argmax(v))] - rel[named], axis=1).max() * SCALE
        ),
    }
    write_json(out_path, res)
    seed = null_seed()
    perms = route_mod.night_perms(grid, seed)
    null = np.empty(len(perms))
    for n, pi in enumerate(perms):
        null[n] = route_mod.veto_scores(grid, maps, rel, k, [named], cols=pi, armed=armed).max()
        if n % 10 == 9:
            note("null", n + 1, float(null[: n + 1].max()))
    res["night_null"] = {
        "n": len(null),
        "seed": seed,
        "veto_on_named": True,
        "max": float(null.max()),
        "q50": float(np.median(null)),
        "q99": float(np.quantile(null, 0.99)),
    }
    write_json(out_path, res)
    res["analysis"] = route_mod.analyze(grid, maps, rel, k, v, threshold, float(null.max()), armed=armed, named=named)
    if not armed:
        res["source_values"] = [{"member": s, "mag": m, "value": float(v[s])} for s, m in src]
    res["peak_memory_GB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024 / 1e9
    write_json(out_path, res)
    return json.loads(out_path.read_text())


def differences(new, old, tolerance=TOLERANCE, at="read"):
    """Every place where new departs from the retained value: numbers by more than tolerance, else any change."""
    if isinstance(old, dict) and isinstance(new, dict):
        out = []
        for key in sorted(set(old) | set(new)):
            if key in HOST_KEYS:
                continue
            if key not in old or key not in new:
                out.append(f"{at}.{key}: present on one side")
            else:
                out += differences(new[key], old[key], tolerance, f"{at}.{key}")
        return out
    if isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            return [f"{at}: length {len(new)} against {len(old)}"]
        return [
            d for i, (n, o) in enumerate(zip(new, old, strict=True)) for d in differences(n, o, tolerance, f"{at}[{i}]")
        ]

    def number(v):
        return isinstance(v, int | float) and not isinstance(v, bool)

    if number(new) and number(old):
        same = abs(new - old) <= tolerance
    else:
        same = type(new) is type(old) and new == old
    return [] if same else [f"{at}: {new!r} against {old!r}"]


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 24):
            h.update(block)
    return h.hexdigest()


def compare_family(new, old, tolerance=FAMILY_TOLERANCE):
    """The first track at which two family place arrays differ by more than tolerance px, with its largest
    difference; None if they agree. The places come from a least-squares surrogate of a numerically differentiated
    orbit map, so their float64 values depend on the linear-algebra library in the last digits."""
    a, b = np.load(new, mmap_mode="r"), np.load(old, mmap_mode="r")
    if a.shape != b.shape:
        return f"shape {a.shape} against {b.shape}"
    for s in range(0, len(a), 8192):
        d = np.abs(np.asarray(a[s : s + 8192], float) - b[s : s + 8192]).max((1, 2))
        off = ~(d <= tolerance)
        if off.any():
            i = int(np.argmax(off))
            return f"track {s + i}: largest difference {d[i]:.3g} px"
    return None


def compute_replay(task):
    """(masked pass, region read) from the fetched cutouts."""
    run_family(task)
    mine = task.out / "work" / "family-rel.npy"
    note("family-rel.npy sha256", digest(mine))
    reference = task.data / "work" / "family-rel.npy"
    if reference.exists():
        difference = compare_family(mine, reference)
        require(difference is None, f"family differs from {reference.name}: {difference}")
    grid = load_grid(task)
    rel = load_rel(task)
    maps = route_mod.Route(grid, rel).process(note=note)
    ctl = control_sweep(grid, maps, rel, family_y(task))
    threshold, _, _ = threshold_of(ctl)
    positive = positive_control(task, grid, maps, rel)
    masked = {"threshold": threshold, "positive_control": positive}
    write_json(task.out / "masked.json", masked)
    del maps
    return masked, run_read(task, True, named=positive["track"])


def run_replay(task, check, retained=RETAINED, compute=compute_replay):
    masked, read = compute(task)
    analysis = read["analysis"]
    note(
        json.dumps(
            {
                "masked_threshold": masked["threshold"],
                "bar_1": read["threshold"],
                "maximum": analysis["maximum"],
                "track": analysis["track"],
                "bar_2": read["night_null"]["max"],
                "median_of_bar_2": read["night_null"]["q50"],
                "largest_left": analysis["largest_left"],
                "listed_places": len(analysis["places_after_veto"]),
            }
        )
    )
    if not check:
        return 0
    old = json.loads((Path(retained) / "read-region.json").read_text())
    clean = json.loads((Path(retained) / "clean.json").read_text())
    found = differences(read, old)
    kept = {k: clean[k] for k in ("threshold", "positive_control")}
    found += differences(masked, kept, at="masked")
    for line in found:
        print("differs:", line, flush=True)
    print("replay check:", "differs" if found else "reproduced", flush=True)
    return 1 if found else 0


def parser():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("plan", "fetch", "family", "controls", "inject", "rehearse", "read", "replay"):
        s = sub.add_parser(name)
        s.add_argument("data", type=Path)
        s.add_argument("out", type=Path)
        if name == "read":
            group = s.add_mutually_exclusive_group()
            group.add_argument("--arm-region", action="store_true", help="read the region: mask off, translate 0")
            group.add_argument("--rehearse", action="store_true", help="mask on, translate 7, injected sources")
        if name == "replay":
            s.add_argument("--arm-region", action="store_true", help="read the region: mask off, translate 0")
            s.add_argument("--check", action="store_true", help="compare with the retained read")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    unarmed_read = args.command == "read" and not (args.arm_region or args.rehearse)
    if unarmed_read or (args.command == "replay" and not args.arm_region):
        print("the region is not read without --arm-region (rules.md)", file=sys.stderr)
        return 2
    task = Task(args.data, args.out)
    task.out.mkdir(parents=True, exist_ok=True)
    if args.command == "replay":
        return run_replay(task, args.check)
    if args.command == "read":
        run_read(task, args.arm_region)
        return 0
    {
        "plan": run_plan,
        "fetch": run_fetch,
        "family": run_family,
        "controls": run_controls,
        "inject": run_inject,
        "rehearse": run_rehearse,
    }[args.command](task)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
