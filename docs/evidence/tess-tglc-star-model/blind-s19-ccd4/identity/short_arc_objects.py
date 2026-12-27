"""Every distant catalog object with a short arc, compared with the CCD 4 body on the night the object was last seen."""

import gzip
import io
import math
import sys

sys.path.insert(0, sys.argv[1])
import blind_s19_ccd4_seasons as z
import numpy as np
from astropy.time import Time

S = np.loadtxt(io.StringIO(gzip.decompress(open(sys.argv[2], "rb").read()).decode()), skiprows=1)[::40]
eps = math.radians(23.4392911)
R = np.array([[1, 0, 0], [0, math.cos(eps), -math.sin(eps)], [0, math.sin(eps), math.cos(eps)]])
k = z.stack.GM


def unpack(letter):
    """Month or day of a packed epoch."""
    return int(letter) if letter.isdigit() else ord(letter) - 55


out = []
n = 0
multi = 0
for line in gzip.open(sys.argv[3], "rt", errors="replace"):
    try:
        a = float(line[92:103])
    except ValueError:
        continue
    if a < 20:
        continue
    arc = line[127:136].strip()
    last = line[194:202].strip()
    short = "days" in arc or int(line[123:126] or 1) == 1
    if not short:
        multi += 1
        continue
    e, i, node, w, M, ep = (
        float(line[70:79]),
        float(line[59:68]),
        float(line[48:57]),
        float(line[37:46]),
        float(line[26:35]),
        line[20:25],
    )
    if e >= 1:
        continue
    n += 1
    jd = Time(f"{(ord(ep[0]) - 55) * 100 + int(ep[1:3])}-{unpack(ep[3]):02d}-{unpack(ep[4]):02d}").jd
    try:
        seen = Time(f"{last[:4]}-{last[4:6]}-{last[6:8]}").jd
    except Exception:
        print("no date", line[166:194].strip(), repr(last))
        continue
    m = (math.radians(M) + math.sqrt(k / a**3) * (seen - jd)) % (2 * math.pi)
    E = m
    for _ in range(60):
        E -= (E - e * math.sin(E) - m) / (1 - e * math.cos(E))
    x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E)
    O_, w_, i_ = map(math.radians, (node, w, i))
    p = np.array([math.cos(w_) * x - math.sin(w_) * y, math.sin(w_) * x + math.cos(w_) * y])
    t = np.array([seen - 2457000.0])
    obs = z.stack.palomar(t)[0]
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
    g = np.array([z.sky(s, t, z.observer(t))[0] for s in S])
    mid = g.mean(0)
    mid /= np.linalg.norm(mid)
    sig = math.degrees(math.sqrt(((g - mid) ** 2).sum(1).mean()))
    out.append(
        (
            math.degrees(math.acos(max(-1, min(1, float(v @ mid) / np.linalg.norm(v))))),
            line[166:194].strip(),
            a,
            i,
            round(float(np.linalg.norm(v)), 1),
            arc,
            last,
            round(sig * 3600, 1),
        )
    )
print("short-arc or one-opposition objects with a > 20 au:", n, "; several oppositions:", multi)
for q in sorted(out)[:12]:
    print(f"sep {q[0]:.3f} deg", *q[1:])
