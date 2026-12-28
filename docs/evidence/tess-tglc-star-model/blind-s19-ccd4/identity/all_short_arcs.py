"""Every object of one opposition or a short arc against the body on the night the object was last seen.

all_short_arcs.py EVIDENCE_DIR ORBITS MPCORB.DAT.gz
"""

import collections
import gzip
import io
import math
import sys

sys.path.insert(0, sys.argv[1])
from datetime import date

import blind_s19_ccd4_seasons as z
import numpy as np

S = np.median(np.loadtxt(io.StringIO(gzip.decompress(open(sys.argv[2], "rb").read()).decode()), skiprows=1), 0)


def up(c):
    return int(c) if c.isdigit() else ord(c) - 55


def jd(y, m, d):
    return date(y, m, d).toordinal() + 1721424.5


rows = []
nm = []
bad: collections.Counter[str] = collections.Counter()
for line in gzip.open(sys.argv[3], "rt", errors="replace"):
    try:
        a = float(line[92:103])
    except ValueError:
        bad["no a"] += 1
        continue
    arc = line[127:136]
    try:
        one = int(line[123:126]) == 1
    except ValueError:
        one = True
    if not (one or "days" in arc):
        continue
    try:
        e, i, n, w, M = (float(line[s:t]) for s, t in ((70, 79), (59, 68), (48, 57), (37, 46), (26, 35)))
        ep = line[20:25]
        q = line[194:202]
        rows.append(
            (
                a,
                e,
                i,
                n,
                w,
                M,
                jd((ord(ep[0]) - 55) * 100 + int(ep[1:3]), up(ep[3]), up(ep[4])),
                jd(int(q[:4]), int(q[4:6]), int(q[6:8])),
                float(line[8:13]) if line[8:13].strip() else 99,
            )
        )
        nm.append(line[166:194].strip() + " arc " + arc.strip())
    except ValueError:
        bad["parse"] += 1
R = np.array(rows)
print(
    "one-opposition or short-arc entries",
    len(R),
    "left out",
    dict(bad),
    "a<20:",
    (R[:, 0] < 20).sum(),
    "e>=1:",
    (R[:, 1] >= 1).sum(),
)
ok = R[:, 1] < 1
R = R[ok]
nm = [x for x, k in zip(nm, ok, strict=True) if k]
k = z.stack.GM
eps = math.radians(23.4392911)


def vec(add):
    t = R[:, 7] + add
    a, e = R[:, 0], R[:, 1]
    inc, n, w, M = np.radians(R[:, 2:6]).T
    m = (M + np.sqrt(k / a**3) * (t - R[:, 6])) % (2 * np.pi)
    E = m + e * np.sin(m)
    for _ in range(80):
        E = E - (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)
    X = np.cos(w) * x - np.sin(w) * y
    Y = np.sin(w) * x + np.cos(w) * y
    p = np.stack(
        [np.cos(n) * X - np.sin(n) * np.cos(inc) * Y, np.sin(n) * X + np.cos(n) * np.cos(inc) * Y, np.sin(inc) * Y], 1
    )
    q = np.stack(
        [p[:, 0], math.cos(eps) * p[:, 1] - math.sin(eps) * p[:, 2], math.sin(eps) * p[:, 1] + math.cos(eps) * p[:, 2]],
        1,
    )
    u, inv = np.unique(t - 2457000.0, return_inverse=True)
    v = q - z.stack.palomar(u)[inv]
    v /= np.linalg.norm(v, axis=1)[:, None]
    me = z.sky(S, u, z.observer(u))[inv]
    return v, me, t


v, me, t = vec(0.0)
v2, me2, _ = vec(1 / 24)
sep = np.degrees(np.arccos(np.clip((v * me).sum(1), -1, 1)))
rate = np.linalg.norm((v2 - v) - (me2 - me), axis=1) * 206265
o = np.argsort(sep)
print("within 1 deg", (sep < 1).sum(), "within 0.2", (sep < 0.2).sum())
print("near with a like motion (under 1.5 arcsec an hour), any place within 3 deg:")
for j in o[:4000]:
    if sep[j] < 3 and rate[j] < 1.5:
        print(f"  {sep[j]:.3f} deg rate {rate[j]:.2f}", nm[j], "a", R[j, 0], "seen", R[j, 7])
for j in o[:8]:
    print(f"{sep[j]:.3f} deg, motion apart {rate[j]:.1f} arcsec/h", nm[j], "a", R[j, 0], "H", R[j, 8])
