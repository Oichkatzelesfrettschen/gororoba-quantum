"""One orbit of the CCD 4 body fitted to every ZTF, Pan-STARRS1 and SDSS image at once.

    blind_s19_ccd4_joint_orbit.py stamps FRAMES_WORK ZTF_WORK CUTOUTS_WORK SDSS_WORK STAMPS
    blind_s19_ccd4_joint_orbit.py fit STAMPS OUT

stamps cuts each image's matched-filter numerator and weight about the reference orbit and keeps how the place moves
with the six numbers of the orbit. fit maximizes S^2 / 2, the log-likelihood with the flux free, and walks a Markov
chain about its maximum. Record: PREDICTIONS-blind-s19-ccd4-joint-orbit.md.
"""

import math
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time
from scipy.ndimage import map_coordinates, spline_filter
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_s19_ccd4_sdss as d  # noqa: E402  # isort: skip

z, fit = d.z, d.fit
SCALE = np.array([1, 1, 1, 1e-3, 1e-3, 1e-3])
HALF, FINE = 5.0, 0.5
TICKS = np.arange(-HALF, HALF + FINE / 2, FINE)
# Index 15 of draw-2026-12-26T190001Z.json.
SEED, STEPS = 1414, 60000
# Cost of an orbit that puts an image outside its stamp: far above any other, and finite for the line searches.
REFUSED = 1e9


def reference(cutouts):
    """The orbit of the eight seasons and three Pan-STARRS1 groups, and six directions of one sigma each."""
    ztf, days, site = d.h.places(d.FIT_OUTPUT)
    pan = d.pan_places(cutouts)
    when = Time(pan[:, 0] + 2457000.0, format="jd", scale="utc")
    days = np.r_[days, (when.tdb - fit.START).to_value("day")]
    found, best, _ = d.orbit(np.vstack([ztf, pan]), days, np.vstack([site, d.site_of(when, "haleakala")]))
    _, size, axes = np.linalg.svd(found.jac, full_matrices=False)
    return best, axes / size[:, None] * SCALE


def moves(best, ways, time, site, project):
    """Reference place of each image on its own plane, arcsec, and its change with each direction."""
    days = (time.tdb - fit.START).to_value("day")
    base = project(fit.places(best, days, site))
    return base, np.stack(
        [(project(fit.places(best + w, days, site)) - project(fit.places(best - w, days, site))) / 2 for w in ways], -1
    )


def cut(held, middle, step):
    half = held[0].shape[0] // 2
    dy, dx = np.meshgrid(TICKS, TICKS, indexing="ij")
    at = [(middle[1] + dy) / step + half, (middle[0] + dx) / step + half]
    return map_coordinates(held[0], at, order=3), map_coordinates(held[1], at, order=1)


def ztf_stamps(frames, old, best, ways):
    state = np.median(z.draws(), 0)
    cells = z.null_cells().astype(int) + z.season_code.HALF
    for year in ("2018", "2019", "2020", *z.season_code.YEARS):
        store, rows = z.ztf_rows(frames, old, year)
        times = np.array([float(r["btjd"]) for r in rows])
        corner, path = z.path_of(state, times, z.seasons.observer(times))
        n0, east, north = corner

        def project(v, n0=n0, east=east, north=north):
            return np.stack([v @ east / (v @ n0), v @ north / (v @ n0)], -1) * z.stack.AS

        when = Time(times + 2457000.0, format="jd", scale="utc")
        base, change = moves(best, ways, when, d.site_of(when, "palomar"), project)
        tasks = [(store / "frames", r, path[i], z.season_code.HALF, corner, []) for i, r in enumerate(rows)]
        maps = z.parallel.ordered_map(z.stack.frame_maps, tasks, min_items=2)
        for group in z.stack.nights_of(rows):
            have = [i for i in group if maps[i] is not None and maps[i][1][z.season_code.HALF, z.season_code.HALF] > 0]
            if not have:
                continue
            a, q = (sum(maps[i][k][cells[:, 1], cells[:, 0]].astype(float) for i in have) for k in (0, 1))
            spread = max(float(np.std(a[q > 0] / np.sqrt(q[q > 0]))), 1.0) ** 2
            for i in have:
                top, weight = cut(maps[i], base[i] - path[i], 1.0)
                yield f"ztf-{year}-{rows[i]['filtercode'][1]}", times[i], top / spread, weight / spread, change[i]


def pan_stamps(cutouts, best, ways):
    night = object.__new__(z.Night)
    night.survey, night.store, night.step = "ps1", cutouts, z.FINE
    night.state = np.median(z.draws(), 0)
    night.rows = [{**r, "placed": "1"} for r in z.ps1.load_rows(cutouts, "ccd4")]
    night.times = np.array([float(r["mjd"]) for r in night.rows]) + 2400000.5 - 2457000.0
    night.site = z.pan.haleakala(night.times)
    night.track = night.pan_track(night.state)
    maps = night.maps()
    bases = [
        z.stack.basis(z.stack.unit(np.array([float(r["ra"])]), np.array([float(r["dec"])]))[0]) for r in night.rows
    ]
    middles = [z.stack.unit(np.array([float(r["ra"])]), np.array([float(r["dec"])]))[0] for r in night.rows]
    east, north, n0 = np.array([b[0] for b in bases]), np.array([b[1] for b in bases]), np.array(middles)

    def project(v):
        depth = (v * n0).sum(1)
        return np.stack([(v * east).sum(1) / depth, (v * north).sum(1) / depth], -1) * z.stack.AS

    when = Time(night.times + 2457000.0, format="jd", scale="utc")
    base, change = moves(best, ways, when, d.site_of(when, "haleakala"), project)
    for i, m in enumerate(maps):
        if m is not None:
            top, weight = cut(m, base[i], z.FINE)
            yield f"ps1-{night.rows[i]['filter']}", night.times[i], top / 1.28**2, weight / 1.28**2, change[i]


def sdss_stamps(work, best, ways):
    dy, dx = np.meshgrid(TICKS, TICKS, indexing="ij")
    for band, stamp in d.STAMPS.items():
        time = Time([stamp], format="mjd", scale="tai")
        site = d.site_of(time, "apache")
        n0 = fit.places(best, (time.tdb - fit.START).to_value("day"), site)[0]
        east, north = z.stack.basis(n0)

        def project(v, n0=n0, east=east, north=north):
            return np.stack([v @ east / (v @ n0), v @ north / (v @ n0)], -1) * z.stack.AS

        _, change = moves(best, ways, time, site, project)
        held = d.maps_of(work, band)
        ra, dec = d.angles(n0)
        px, py = held[5].all_world2pix(ra + dx / 3600 / math.cos(math.radians(dec)), dec + dy / 3600, 0)
        # One unit of flux is r = 22.5 here, the body's own in blind_s19_ccd4_sdss.py.
        unit = 10 ** (-0.4 * (22.08 - 22.5))
        top, weight = d.layers(held)
        yield (
            f"sdss-{band}",
            time.utc.jd[0] - 2457000.0,
            map_coordinates(top, [py, px], order=3) / unit,
            map_coordinates(weight, [py, px], order=1) / unit**2,
            change[0],
        )


def stamps(frames, old, cutouts, work, out):
    best, ways = reference(cutouts)
    held = [*ztf_stamps(frames, old, best, ways), *pan_stamps(cutouts, best, ways), *sdss_stamps(work, best, ways)]
    name, time, top, weight, change = (np.array(v) for v in zip(*held, strict=True))
    np.savez_compressed(out, name=name, time=time, top=top, weight=weight, change=change, best=best, ways=ways)
    print(
        "images",
        len(name),
        "largest move of an image for one sigma, arcsec",
        np.abs(change).max((0, 1)).round(2).tolist(),
    )


class Images:
    def __init__(self, held, use):
        self.change = held["change"][use]
        self.maps = [np.array([spline_filter(m, order=3) for m in held[k][use]]) for k in ("top", "weight")]
        self.index = np.arange(use.sum())[:, None, None]

    def sums(self, q):
        """Each image's numerator and weight at the orbit's place, by cubic B-splines; None if one leaves its stamp."""
        at = (self.change @ q)[:, ::-1] / FINE + HALF / FINE
        low = np.floor(at).astype(int)
        inside = ((low >= 1) & (low < len(TICKS) - 2)).all(1)
        if not inside.all():
            return None
        t = at - low
        w = np.stack([(1 - t) ** 3, 3 * t**3 - 6 * t**2 + 4, -3 * t**3 + 3 * t**2 + 3 * t + 1, t**3], -1) / 6
        rows, cols = (low[:, k, None] + np.arange(-1, 3) for k in (0, 1))
        both = w[:, 0, :, None] * w[:, 1, None, :]
        return [(m[self.index, rows[:, :, None], cols[:, None, :]] * both).sum((1, 2)) for m in self.maps]

    def cost(self, q):
        read = self.sums(q)
        if read is None:
            return REFUSED
        top, weight = (v.sum() for v in read)
        return -(max(top, 0.0) ** 2) / max(weight, 1e-9) / 2


def explore(images, draws):
    found = minimize(
        images.cost, np.zeros(6), method="Nelder-Mead", options={"maxiter": 6000, "xatol": 1e-3, "fatol": 1e-4}
    )
    found = minimize(images.cost, found.x, method="Powell")
    here, value, kept = found.x.copy(), found.fun, []
    cov = np.eye(6) * 0.05
    for step, (kick, luck) in enumerate(draws):
        if step in (2000, 5000, 10000, 15000):
            cov = np.cov(np.array(kept[len(kept) // 2 :]).T) * 2.38**2 / 6 + np.eye(6) * 1e-8
        if step % 500 == 0:
            root = np.linalg.cholesky(cov)
        new = here + root @ kick
        cost = images.cost(new)
        if math.log(luck) < value - cost:
            here, value = new, cost
        kept.append(here.copy())
    return found, np.array(kept[20000:])


def numbers(q, held):
    state = held["best"] + q @ held["ways"]
    # Barycentric elements with the planets' mass inside the orbit.
    return state, [float(v) for v in z.seasons.elements(state)[:2]]


def fitted(task):
    path, use, draws = task
    images = Images(dict(np.load(path)), use)
    found, chain = explore(images, draws)
    return found, chain, images.cost(np.zeros(6)), images.sums(found.x)


def report(path, out):
    held = dict(np.load(path))
    names = held["name"]
    rng = np.random.default_rng(SEED)
    group = np.array([n.split("-")[0] for n in names])
    halves = np.arange(len(names)) % 2 == 0
    cases = {"all images": np.ones(len(names), bool), "without SDSS": group != "sdss", "ZTF alone": group == "ztf"}
    cases |= {"every other image, first": halves, "every other image, second": ~halves}
    # Drawn in the order of the cases before any starts, so that the workers' schedule cannot change a number.
    tasks = [(path, use, [(rng.standard_normal(6), rng.random()) for _ in range(STEPS)]) for use in cases.values()]
    fits = z.parallel.ordered_map(fitted, tasks, min_items=2)
    for (name, use), (found, chain, start, (top, weight)) in zip(cases.items(), fits, strict=True):
        table = np.array([numbers(q, held)[1] for q in chain[::40]])
        a, e = numbers(found.x, held)[1]
        halfway = len(table) // 2
        drift = abs(table[:halfway, 0].mean() - table[halfway:, 0].mean()) / table[:, 0].std()
        print(
            f"{name}: {use.sum()} images, S {math.sqrt(-2 * start):.2f} on the season orbit,",
            end=" ",
        )
        print(f"{math.sqrt(-2 * found.fun):.2f} at best")
        print(
            f"  a {a:.4f}, chain {table[:, 0].mean():.4f} +- {table[:, 0].std():.4f} au",
            f"(halves differ by {drift:.2f} sigma);",
            end=" ",
        )
        print(f"e {e:.5f} +- {table[:, 1].std():.5f}")
        if name == "all images":
            states = np.array([numbers(q, held)[0] for q in chain[::100]])
            np.savetxt(
                out / "joint-orbits.tsv", states, fmt="%.12g", delimiter="\t", header="x\ty\tz\tvx\tvy\tvz", comments=""
            )
            for survey in ("ztf", "ps1", "sdss"):
                on = group == survey
                flux, error = top[on].sum() / weight[on].sum(), weight[on].sum() ** -0.5
                print(f"  {survey}: S {flux / error:.2f}, flux {flux:.3f} +- {error:.3f}")


if __name__ == "__main__":
    if sys.argv[1] == "stamps":
        stamps(*(Path(v) for v in sys.argv[2:7]))
    else:
        report(sys.argv[2], Path(sys.argv[3]))
