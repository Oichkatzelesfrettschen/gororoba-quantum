import gzip
import io
import sys

sys.path.insert(0, sys.argv[1])
import blind_s19_ccd4_seasons as z
import numpy as np
from astropy.time import Time

s = np.median(np.loadtxt(io.StringIO(gzip.decompress(open(sys.argv[2], "rb").read()).decode()), skiprows=1), 0)
out = []
PLANTED = [("1997-11-20 08:00", 30.0), ("2006-11-20 08:00", 20.0), ("2014-01-10 07:00", 8.0)]
PLANTED += [("2022-11-15 09:00", 2.0), ("2024-02-01 05:00", 2.0)]
for k, (d, off) in enumerate(PLANTED):
    for h in (0, 0.04, 0.09):
        t = Time(d).jd + h - 2457000
        ra, de = z.degrees(z.sky(s, np.array([t]), z.observer(np.array([t]))))
        ra, de = float(ra[0]) + off / 3600, float(de[0])
        D = Time(t + 2457000, format="jd").datetime
        f = (D.hour + D.minute / 60 + D.second / 3600) / 24
        H = ra / 15
        hh = int(H)
        mm = int(H % 1 * 60)
        ss = (H * 3600) % 60
        dd = int(de)
        dm = int(de % 1 * 60)
        ds = de * 3600 % 60
        out.append(
            f"     CTRL{k:03d}  C{D.year} {D.month:02d} {D.day + f:08.5f} {hh:02d} {mm:02d} {ss:06.3f}+{dd:02d} {dm:02d} {ds:05.2f}"  # noqa: E501
            + " " * 9
            + "22.2 r"
            + " " * 6
            + "I41"
        )
gzip.open(sys.argv[3], "wt").write("\n".join(out) + "\n")
print(out[0], len(out[0]))
