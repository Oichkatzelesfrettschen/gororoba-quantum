"""How far the four giant planets move the body from its two-body barycentric path, 2005 to 2027, after a refit to 2018-2021."""  # noqa: E501

import sys

sys.path.insert(0, sys.argv[1])
import gzip
import io

import astropy.units as u
import blind_s19_ccd4_seasons as z
import numpy as np
from astropy.coordinates import get_body_barycentric
from astropy.time import Time

s0 = np.median(np.loadtxt(io.StringIO(gzip.decompress(open(sys.argv[2], "rb").read()).decode()), skiprows=1), 0)
M = {"jupiter": 1 / 1047.35, "saturn": 1 / 3497.9, "uranus": 1 / 22902.0, "neptune": 1 / 19412.0}
K = z.stack.GM
grid = np.arange(-5400, 2700, 10.0)
T = Time(z.T0 + grid + 2457000, format="jd")
P = {b: get_body_barycentric(b, T).xyz.to_value(u.au).T for b in [*M, "sun"]}
at = lambda b, t: np.array([np.interp(t, grid, P[b][:, k]) for k in range(3)])  # noqa: E731


def acc(r, t):
    a = np.zeros(3)
    for b, m in [*M.items(), ("sun", 1 + 6.0e-6)]:
        d = at(b, t) - r
        a += K * m * d / np.linalg.norm(d) ** 3
    return a


def run(s):
    out = {0.0: s[:3].copy()}
    for sg in (-1, 1):
        r, v = s[:3].copy(), s[3:].copy()
        t = 0.0
        h = 10.0 * sg
        a = acc(r, t)
        while abs(t) < (5300 if sg < 0 else 2600):
            v += h / 2 * a
            r = r + h * v
            t += h
            a = acc(r, t)
            v += h / 2 * a
            out[t] = r.copy()
    return out


def diff(s, days):
    n = run(s)
    k = z.kepler(s0[:3], s0[3:], np.array(days))
    return np.array([n[d] for d in days]) - k


fit = [float(d) for d in range(-520, 530, 10) if abs(d) > 220 or abs(d) < 60]
s = s0.copy()
for _ in range(3):
    D = diff(s, fit).ravel()
    J = []
    for j in range(6):
        e = np.zeros(6)
        e[j] = 1e-4 if j < 3 else 1e-7
        J.append(
            (z.kepler(s0[:3] + e[:3], s0[3:] + e[3:], np.array(fit)) - z.kepler(s0[:3], s0[3:], np.array(fit))).ravel()
            / e[j]
        )
    s = s - np.linalg.lstsq(np.stack(J, 1), D, rcond=None)[0]
print("fit residual arcsec", np.abs(diff(s, fit)).max() / 35 * 206265)
for d in (-5120.0, -3630.0, -3000.0, -2400.0, -1800.0, 1100.0, 1800.0, 2560.0):
    print(
        Time(z.T0 + d + 2457000, format="jd").iso[:10],
        "shift arcsec",
        round(np.linalg.norm(diff(s, [d])[0]) / 35 * 206265, 2),
    )
