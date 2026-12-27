"""Orbit side of the (2015 AB309) ZTF region search: propagation, ellipse, and the lattice family over |z| <= 3.

A library of ab309_ztf_region.py. z is a six-vector of standard normal deviates of the JPL orbit covariance (linear root
of the covariance in e, q, tp, node, argument of perihelion, inclination). Places are geocentric and astrometric, from a
fourth-order Runge-Kutta integration against JPL Horizons planet vectors, in arcsec about each frame's center.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial import cKDTree
from scipy.stats import norm, qmc

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "search-limits"))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
from known_bodies_by_limit import kepler_state  # noqa: E402

C_AU = 173.14463267424
AU_KM = 149597870.7
# GM in km^3/s^2, DE440: Sun, Mercury, Venus, Earth and Moon, Mars, Jupiter, Saturn, Uranus, Neptune systems.
GM_KM = {
    "10": 132712440041.279419,
    "1": 22031.868551,
    "2": 324858.592,
    "3": 403503.235625,
    "4": 42828.375816,
    "5": 126712764.1,
    "6": 37940584.8418,
    "7": 5794556.4,
    "8": 6836527.10058,
}
GM = {k: v * 86400.0**2 / AU_KM**3 for k, v in GM_KM.items()}
EPOCH = 2457223.5
VECTOR_SPAN = {"START_TIME": "'2014-11-01'", "STOP_TIME": "'2020-03-01'", "STEP_SIZE": "'1d'"}
ARCSEC_PER_RADIAN = 206264.80624709636
# R3 bounds the domain |z| <= R3; K leading singular directions of the track set span the lattice.
R3, K = 3.0, 4


def require(holds, message="check failed"):
    if not holds:
        raise RuntimeError(message)


def unit(radec):
    a, d = np.radians(radec[..., 0]), np.radians(radec[..., 1])
    return np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], -1)


def radec_of(v):
    return np.stack(
        [
            np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360,
            np.degrees(np.arcsin(v[..., 2] / np.linalg.norm(v, axis=-1))),
        ],
        -1,
    )


def tangent(radec, center):
    """Arcsec east and north of the point center (degrees), gnomonic."""
    c0 = unit(np.asarray(center, float))
    e = np.cross([0, 0, 1.0], c0)
    e /= np.linalg.norm(e)
    n = np.cross(c0, e)
    v = unit(radec)
    q = v @ c0
    return np.stack([(v @ e) / q, (v @ n) / q], -1) * ARCSEC_PER_RADIAN


def table(text):
    """Header and rows of a Horizons CSV table."""
    head = [x.strip() for x in text.split("$$SOE")[0].strip().splitlines()[-2].split(",")]
    body = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    return head, [[x.strip() for x in line.split(",")] for line in body]


def vector_query(command):
    return {
        "format": "json",
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "CSV_FORMAT": "YES",
        "COMMAND": f"'{command}'",
        "EPHEM_TYPE": "VECTORS",
        "CENTER": "'500@0'",
        "REF_PLANE": "FRAME",
        "OUT_UNITS": "AU-D",
        "VEC_TABLE": "2",
        **VECTOR_SPAN,
    }


def orbit(path):
    """Mean elements, covariance and epoch of an SBDB orbit record."""
    record = json.loads(Path(path).read_text())["orbit"]
    cov = record["covariance"]
    renamed = {"node": "om", "peri": "w"}
    elements = {e["name"]: float(e["value"]) for e in cov["elements"]}
    keys = ("e", "q", "tp", "node", "peri", "i")
    mean = np.array([elements[renamed.get(k, k)] for k in keys])
    require(cov["labels"] == list(keys), f"covariance labels {cov['labels']}")
    return mean, np.array(cov["data"], float), float(cov["epoch"])


def linear_root(cov):
    sd = np.sqrt(np.diag(cov))
    w, v = np.linalg.eigh(cov / np.outer(sd, sd))
    return sd[:, None] * v * np.sqrt(np.clip(w, 0, None))


class Planets:
    """Barycentric planet splines from retained Horizons vector answers; path(name) locates the answer 'vec-<id>'."""

    def __init__(self, path):
        self.spline = {}
        for k in [*GM, "399"]:
            _, rows = table(json.loads(path(f"vec-{k}").read_text())["result"])
            a = np.array([[float(r[0])] + [float(x) for x in r[2:8]] for r in rows])
            self.spline[k] = CubicHermiteSpline(a[:, 0], a[:, 1:4], a[:, 4:7])

    def accel(self, r, pos):
        a = 0.0
        for gm, p in pos:
            d = p - r
            a = a + gm * d / np.sum(d * d, -1, keepdims=True) ** 1.5
        return a

    def integrate(self, state, jd0, times):
        """state (n, 6) barycentric ICRF at jd0; yields (index into times, r, v) for every time, TDB JD."""

        def at(t):
            return [(GM[k], self.spline[k](t)) for k in GM]

        for direction in (1, -1):
            idx = [
                i
                for i in np.argsort(times)[::direction]
                if (times[i] - jd0) * direction >= 0 and (direction == 1 or times[i] < jd0)
            ]
            r, v, t = state[:, :3].copy(), state[:, 3:].copy(), jd0
            for i in idx:
                gap = times[i] - t
                n = max(int(np.ceil(abs(gap) / 4.0)), 0 if gap == 0 else 1)
                for _ in range(n):
                    h = gap / n
                    a0, am, a1 = at(t), at(t + h / 2), at(t + h)
                    k1v = self.accel(r, a0)
                    k1r = v
                    k2v = self.accel(r + h / 2 * k1r, am)
                    k2r = v + h / 2 * k1v
                    k3v = self.accel(r + h / 2 * k2r, am)
                    k3r = v + h / 2 * k2v
                    k4v = self.accel(r + h * k3r, a1)
                    k4r = v + h * k3v
                    r = r + h / 6 * (k1r + 2 * k2r + 2 * k3r + k4r)
                    v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
                    t += h
                yield i, r, v

    def helio_state(self, elements):
        """(n, 6) barycentric state at EPOCH from heliocentric element rows e q tp node peri incl."""
        r, v = kepler_state(np.asarray(elements, float), np.array([EPOCH]))
        sun = self.spline["10"]
        return np.concatenate([r[:, 0] + sun(EPOCH), v[:, 0] + sun(EPOCH, 1)], 1)

    def astrometric(self, r, v, t):
        """Geocentric astrometric unit vectors (n, 3) at time t from barycentric states at t."""
        e = self.spline["399"](t)
        tau = np.linalg.norm(r - e, axis=-1, keepdims=True) / C_AU
        tau = np.linalg.norm(r - v * tau - e, axis=-1, keepdims=True) / C_AU
        d = r - v * tau - e
        return d / np.linalg.norm(d, axis=-1, keepdims=True)

    def places_of(self, state, jd0, times):
        """(n, len(times), 3) float64 unit vectors."""
        out = np.empty((len(state), len(times), 3))
        for i, r, v in self.integrate(state, jd0, np.asarray(times, float)):
            out[:, i] = self.astrometric(r, v, times[i])
        return out


def geometry(planets, mean, root, t):
    """Track derivative D (6, frame, 2) arcsec per unit z, nominal places, state, Jacobian and the 3 sigma ellipses."""
    h = 0.01
    basis = np.concatenate([mean[None], mean + h * root.T, mean - h * root.T])
    states = planets.helio_state(basis)
    jac = (states[1:7] - states[7:13]) / (2 * h)
    cart = np.concatenate([states[:1], states[0] + h * 100 * jac, states[0] - h * 100 * jac])
    places = planets.places_of(cart, EPOCH, t)
    nom = radec_of(places[0])
    offsets = np.stack([tangent(radec_of(places[:, j]), nom[j]) for j in range(len(t))], 1)
    deriv = (offsets[1:7] - offsets[7:13]) / 2
    ell = []
    for j in range(len(t)):
        cov = deriv[:, j].T @ deriv[:, j]
        w, v = np.linalg.eigh(cov)
        a = v[:, 1]
        ell.append(
            (
                float(3 * np.sqrt(w[1])),
                float(3 * np.sqrt(max(w[0], 0))),
                float(np.degrees(np.arctan2(a[1], a[0])) % 180),
                float(3 * np.sqrt(cov[0, 0])),
                float(3 * np.sqrt(cov[1, 1])),
            )
        )
    return {"D": deriv, "nom": nom, "state0": states[0], "J": jac, "t": t, "ell": np.array(ell)}


class Modes:
    """The K leading track modes: y_k = a_k p_k arcsec, a = U^T z; V (K, frame, 2) has unit max-norm."""

    def __init__(self, deriv):
        frames = deriv.shape[1]
        u, s, vt = np.linalg.svd(deriv.reshape(len(deriv), -1), full_matrices=False)
        modes = (s[:K, None] * vt[:K]).reshape(K, frames, 2)
        self.p = np.linalg.norm(modes, axis=-1).max(1)
        self.V = modes / self.p[:, None, None]
        self.U = u
        self.gm = np.einsum("kmx,lmx->kl", self.V, self.V) / frames

    def maxnorm(self, y):
        """Largest displacement over the frames of each mode vector y, arcsec."""
        out = np.zeros(len(y))
        for a in range(0, len(y), 20000):
            q = np.tensordot(y[a : a + 20000], self.V, 1)
            out[a : a + 20000] = np.sqrt((q * q).sum(-1)).max(1)
        return out

    def project(self, y):
        """Nearest point (mean-square metric) of the ellipsoid sum (y/p)^2 <= 9, for points outside it."""
        e = np.diag(1 / self.p**2)
        chol = np.linalg.cholesky(self.gm)
        inv = np.linalg.inv(chol)
        w, v = np.linalg.eigh(inv @ e @ inv.T)
        c = (y @ chol) @ v
        lo = np.zeros(len(y))
        hi = np.full(len(y), 1e7)
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            q = c / (1 + mid[:, None] * w)
            f = (w * q * q).sum(1) > R3**2
            lo = np.where(f, mid, lo)
            hi = np.where(f, hi, mid)
        q = c / (1 + hi[:, None] * w)
        return (q @ v.T) @ inv

    def lattice(self, basis, radius, log=None):
        """Members y and the scaled basis of the lattice of the given covering radius (max norm over the frames).

        basis has unit covering radius. A lattice point is kept if it lies in the ellipsoid or its mean-square nearest
        ellipsoid point is within radius; the domain is convex, so a flood fill from the origin reaches every one.
        """
        b = np.asarray(basis, float) * radius
        steps = np.array([q for q in itertools.product((-1, 0, 1), repeat=K) if sum(map(abs, q)) in (1, 2)], np.int64)

        def key(n):
            return ((n[:, 0] + 30000) << 48) + ((n[:, 1] + 30000) << 32) + ((n[:, 2] + 30000) << 16) + (n[:, 3] + 30000)

        front = np.zeros((1, K), np.int64)
        seen = key(front)
        kept = [front]
        waves = 0
        while len(front):
            nb = (front[:, None] + steps[None]).reshape(-1, K)
            k = key(nb)
            k, first = np.unique(k, return_index=True)
            nb = nb[first]
            new = ~np.isin(k, seen, assume_unique=True)
            nb, k = nb[new], k[new]
            seen = np.concatenate([seen, k])
            y = nb @ b
            d2 = ((y / self.p) ** 2).sum(1)
            inside = d2 <= R3**2
            out = np.nonzero(~inside & (d2 <= (R3 + 2.5 * radius / self.p.min()) ** 2))[0]
            if len(out):
                ok = self.maxnorm(y[out] - self.project(y[out])) <= radius
                inside[out[ok]] = True
            front = nb[inside]
            kept.append(front)
            waves += 1
            if log and waves % 100 == 0:
                log("wave", waves, "front", len(front), "kept", sum(map(len, kept)))
        return np.concatenate(kept) @ b, b

    def members(self, basis, radius, log=None):
        """The lattice in lexicographic order of y (last coordinate first) and its z vectors."""
        y, b = self.lattice(basis, radius, log)
        y = y[np.lexsort(y.T[::-1])]
        return y, (y / self.p) @ self.U[:, :K].T, b


def terms(z):
    """Monomials of z up to third order (84)."""
    cols = [np.ones(len(z))]
    for deg in (1, 2, 3):
        for c in itertools.combinations_with_replacement(range(6), deg):
            cols.append(np.prod(z[:, c], axis=1))
    return np.stack(cols, 1)


def ball(n, surface):
    """n points of the 6-ball of radius R3 (or of its surface) from the unscrambled Sobol sequence."""
    q = qmc.Sobol(7, scramble=False)
    q.fast_forward(1)
    u = q.random(n)
    g = norm.ppf(np.clip(u[:, :6], 1e-12, 1 - 1e-12))
    g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
    rad = R3 * (1.0 if surface else u[:, 6:7] ** (1 / 6))
    return g * rad


class Integrator:
    """Integrated places of z vectors, in arcsec about the frame centers."""

    def __init__(self, planets, state0, jac, t, centers):
        self.planets, self.state0, self.jac, self.t, self.centers = planets, state0, jac, t, centers

    def __call__(self, z):
        out = np.empty((len(z), len(self.t), 2))
        for a in range(0, len(z), 1024):
            u = self.planets.places_of(self.state0 + z[a : a + 1024] @ self.jac, EPOCH, self.t)
            for j in range(len(self.t)):
                out[a : a + 1024, j] = tangent(radec_of(u[:, j]), self.centers[j])
        return out


def surrogate(integrated, note=print):
    """Cubic polynomial in z of the integrated places: 700 orbits of a ball of radius 3.3 fit it, 300 test it."""
    z = ball(1000, False) * 1.1
    z[700:] /= 1.1
    places = integrated(z).reshape(len(z), -1)
    coef = np.linalg.lstsq(terms(z[:700]), places[:700], rcond=None)[0]
    err = np.abs(terms(z[700:]) @ coef - places[700:]).max()
    note("surrogate against integration on 300 held-out orbits, largest error arcsec", float(err))
    require(err < 0.02, "surrogate error")
    return coef, float(err)


def offsets(coef, z, frames, out=None):
    if out is None:
        out = np.empty((len(z), frames, 2), np.float32)
    for a in range(0, len(z), 8192):
        out[a : a + 8192] = (terms(z[a : a + 8192]) @ coef).reshape(-1, frames, 2)
    return out


def family_check(modes, y, members, coef, radius, named):
    """Miss of interior and surface domain orbits, and of the named tracks (frame, 2), to the nearest member."""
    frames = members.shape[1]
    chol = np.linalg.cholesky(modes.gm)
    tree = cKDTree(y @ chol)
    res = {"tracks": len(y), "lattice_radius_arcsec": float(radius)}
    for tag, surf in (("interior", False), ("surface", True)):
        z = ball(8192, surf)
        places = offsets(coef, z, frames)
        yz = (z @ modes.U[:, :K]) * modes.p
        _, idx = tree.query(yz @ chol, k=64, workers=2)
        best = np.full(len(z), np.inf)
        for k in range(idx.shape[1]):
            for a in range(0, len(z), 2048):
                diff = places[a : a + 2048] - members[idx[a : a + 2048, k]]
                best[a : a + 2048] = np.minimum(best[a : a + 2048], np.sqrt((diff**2).sum(-1)).max(1))
        res[tag] = {
            "n": len(z),
            "median": float(np.median(best)),
            "q999": float(np.quantile(best, 0.999)),
            "max": float(best.max()),
            "share_within_0.7": float((best <= 0.7).mean()),
        }
    for tag, track in named.items():
        dist = np.concatenate(
            [np.sqrt(((members[a : a + 20000] - track) ** 2).sum(-1)).max(1) for a in range(0, len(members), 20000)]
        )
        res[tag] = {
            "nearest_member": int(dist.argmin()),
            "arcsec": float(dist.min()),
            "members_within_1arcsec": int((dist <= 1).sum()),
        }
    return res
