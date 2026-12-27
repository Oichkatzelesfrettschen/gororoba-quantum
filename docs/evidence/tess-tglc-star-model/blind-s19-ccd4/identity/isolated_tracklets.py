"""Search the MPC's isolated tracklets and its orbit catalog for the CCD 4 body. All work is local."""

import collections
import gzip
import io
import math
import sys

sys.path.insert(0, sys.argv[1])
import blind_s19_ccd4_seasons as z
import numpy as np
from astropy.time import Time

states = np.loadtxt(io.StringIO(gzip.decompress(open(sys.argv[2], "rb").read()).decode()), skiprows=1)
states = states[:: max(1, len(states) // 200)]
# ephemeris table each 5 days, geocenter replaced by Palomar (parallax of 0.2 arcsec at 35 au)
grid = np.arange(Time("1995-01-01").jd, Time("2027-01-01").jd, 5.0) - 2457000.0
site = z.observer(grid)
lines = np.array([z.sky(s, grid, site) for s in states])
mid = lines.mean(0)
mid /= np.linalg.norm(mid, axis=1)[:, None]
spread = np.degrees(np.sqrt(((lines - mid) ** 2).sum(-1).mean(0)))


def place(jd):
    t = jd - 2457000.0
    k = np.clip(((t - grid[0]) / 5.0).astype(int), 0, len(grid) - 2)
    f = (t - grid[k]) / 5.0
    n = mid[k] * (1 - f)[:, None] + mid[k + 1] * f[:, None]
    return n / np.linalg.norm(n, axis=1)[:, None], np.interp(t, grid, spread)


total = near = bad = 0
years = collections.Counter()
hits = []
reach = float(sys.argv[4])
cum = {y: Time(f"{y}-01-01").jd for y in range(1890, 2030)}
days = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]


def flush(rows):
    global near
    jd = np.array([r[0] for r in rows])
    ra = np.radians([r[1] for r in rows])
    de = np.radians([r[2] for r in rows])
    n, s = place(jd)
    v = np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], 1)
    sep = np.degrees(np.arccos(np.clip((n * v).sum(1), -1, 1)))
    for k in np.flatnonzero(sep < reach + 5 * s):
        hits.append((rows[k][0], sep[k] * 3600, s[k] * 3600, rows[k][3]))


buf = []
with gzip.open(sys.argv[3], "rt", errors="replace") as f:
    for l in f:  # noqa: E741
        total += 1
        try:
            y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32])
            h = int(l[32:34])
            de = int(l[45:47])
            if y < 1996 or l[14] in "sv":
                continue
            if not 2 <= h <= 7 or l[44] != "+" or not 30 <= de <= 45:
                continue
            ra = 15 * (h + int(l[35:37]) / 60 + float(l[38:44]) / 3600)
            de = de + int(l[48:50]) / 60 + float(l[51:56]) / 3600
            jd = cum[y] + days[m - 1] + (1 if m > 2 and y % 4 == 0 else 0) + d - 1
        except ValueError, IndexError:
            bad += 1
            continue
        years[y] += 1
        buf.append((jd, ra, de, l.rstrip()))
        if len(buf) > 200000:
            flush(buf)
            buf = []
if buf:
    flush(buf)
print("lines", total, "unread", bad, "in the box RA 30-120, Dec 30-45:", sum(years.values()))
print("by year", dict(sorted(years.items())))
hits.sort()
track = collections.defaultdict(list)
for h in hits:
    track[h[3][5:12]].append(h)
print("tracklets within", reach * 3600, "arcsec plus 5 sigma:", len(track))
n = 0
for name, obs in track.items():
    if len(obs) < 2:
        rate = None
    else:
        a, b = obs[0], obs[-1]
        dt = (b[0] - a[0]) * 24
        pos = (  # noqa: E731
            lambda o: (  # noqa: E731
                15 * (int(o[3][32:34]) + int(o[3][35:37]) / 60 + float(o[3][38:44]) / 3600),
                int(o[3][45:47]) + int(o[3][48:50]) / 60 + float(o[3][51:56]) / 3600,
            )
        )
        (r1, d1), (r2, d2) = pos(a), pos(b)
        if dt <= 0:
            continue
        rate = ((r2 - r1) * math.cos(math.radians(d1)) * 3600 / dt, (d2 - d1) * 3600 / dt)
        e = place(np.array([a[0], b[0]]))[0]
        w = z.degrees(e)
        mine = ((w[0][1] - w[0][0]) * math.cos(math.radians(d1)) * 3600 / dt, (w[1][1] - w[1][0]) * 3600 / dt)
        if math.hypot(rate[0] - mine[0], rate[1] - mine[1]) > 1.0 + 1.5 / dt:
            continue
    n += 1
    if n <= 40:
        print(
            name,
            Time(obs[0][0], format="jd").iso[:16],
            "sep %.0f sigma %.0f" % (obs[0][1], obs[0][2]),  # noqa: UP031
            "n",
            len(obs),
            "rate",
            rate and tuple(round(x, 2) for x in rate),
            "mag",
            obs[0][3][65:71],
            "code",
            obs[0][3][77:80],
        )
print("tracklets with a matching motion:", n)
# orbit catalog
T = np.array([z.T0])
me = z.sky(states[len(states) // 2], T, z.observer(T))[0]
el = z.elements(states[len(states) // 2])
print("body a e i q", np.round(el, 3))
eps = math.radians(23.4392911)
R = np.array([[1, 0, 0], [0, math.cos(eps), -math.sin(eps)], [0, math.sin(eps), math.cos(eps)]])
s = np.median(states, 0)
h = R.T @ np.cross(s[:3] - z.sun(T)[0], s[3:])
node = math.degrees(math.atan2(h[0], -h[1])) % 360
print("node", round(node, 2))
obs = z.stack.palomar(T)[0]
k = z.stack.GM
far = []
count = 0
with gzip.open(sys.argv[5], "rt", errors="replace") as f:
    for l in f:  # noqa: E741
        try:
            a = float(l[92:103])
        except ValueError:
            continue
        if a < 20:
            continue
        count += 1
        e, i, O, w, M, ep = (  # noqa: E741
            float(l[70:79]),
            float(l[59:68]),
            float(l[48:57]),
            float(l[37:46]),
            float(l[26:35]),
            l[20:25],
        )
        if e >= 1:
            continue
        c = lambda x: int(x) if x.isdigit() else ord(x) - 55  # noqa: E731
        jd = Time(f"{(ord(ep[0]) - 55) * 100 + int(ep[1:3])}-{c(ep[3]):02d}-{c(ep[4]):02d}").jd
        m = (math.radians(M) + math.sqrt(k / a**3) * (z.T0 + 2457000 - jd)) % (2 * math.pi)
        E = m
        for _ in range(50):
            E -= (E - e * math.sin(E) - m) / (1 - e * math.cos(E))
        x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E)
        O_, w_, i_ = map(math.radians, (O, w, i))
        p = np.array([math.cos(w_) * x - math.sin(w_) * y, math.sin(w_) * x + math.cos(w_) * y])
        v = (
            R
            @ np.array(
                [
                    math.cos(O_) * p[0] - math.sin(O_) * math.cos(i_) * p[1],
                    math.sin(O_) * p[0] + math.cos(O_) * math.cos(i_) * p[1],
                    math.sin(i_) * p[1],
                ]
            )
            - obs
        )
        r = np.linalg.norm(v)
        sep = math.degrees(math.acos(min(1, float(v @ me) / r)))
        dn = (O - node + 180) % 360 - 180
        same = abs(i - el[2]) < 1.0 and abs(dn) * math.sin(math.radians(el[2])) < 1.0
        if sep < 6 or (same and sep < 60):
            far.append(
                (
                    sep,
                    l[166:194].strip(),
                    round(a, 2),
                    round(e, 3),
                    round(i, 2),
                    round(O, 2),
                    round(r, 1),
                    "H",
                    l[8:13],
                    "arc",
                    l[127:136],
                    "same plane" if same else "",
                )
            )
print("catalog orbits with a > 20 au:", count)
for q in sorted(far)[:25]:
    print(round(q[0], 2), *q[1:])
