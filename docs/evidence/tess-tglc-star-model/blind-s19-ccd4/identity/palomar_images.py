"""Images of the Palomar Transient Factory on the track, by position."""

import collections
import csv
import gzip
import io
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, sys.argv[1])
from concurrent.futures import ThreadPoolExecutor

import blind_s19_ccd4_seasons as z
import numpy as np
from astropy.time import Time

s = np.median(np.loadtxt(io.StringIO(gzip.decompress(open(sys.argv[2], "rb").read()).decode()), skiprows=1), 0)


def pos(t):
    r = z.degrees(z.sky(s, np.array([t]), z.observer(np.array([t]))))
    return float(r[0][0]), float(r[1][0])


def ask(job):
    name, table, cols, when, t, step = job
    ra, de = pos(t + step / 2)
    q = {
        "POS": f"{ra:.5f},{de:.5f}",
        "SIZE": "0.6",
        "ct": "csv",
        "COLUMNS": cols,
        "WHERE": f"{when}>={56999.5 + t} AND {when}<{56999.5 + t + step}",
    }
    for _ in range(3):
        try:
            b = (
                urllib.request.urlopen(
                    "https://irsa.ipac.caltech.edu/ibe/search/" + table + "?" + urllib.parse.urlencode(q), timeout=200
                )
                .read()
                .decode()
            )
            break
        except OSError:
            b = ""
    else:
        return name, t, None
    return name, t, [r for r in csv.DictReader(io.StringIO(b))]


jobs = [
    ("PTF", "ptf/images/level1", "obsmjd,filter,seeing," + z.stack.CORNERS, "obsmjd", float(t), 10.0)
    for t in range(int(Time("2009-03-01").jd) - 2457000, int(Time("2017-03-05").jd) - 2457000, 10)
]
c = collections.defaultdict(list)
fail = 0
with ThreadPoolExecutor(4) as p:
    for name, _, r in p.map(ask, jobs):
        if r is None:
            fail += 1
            continue
        for x in r:
            when = float(x["obsmjd"]) + 2400000.5
            ra, dec = pos(when - 2457000)
            if z.stack.inside(ra, dec, x):
                c[name, x.get("filter")].append(when)
print("queries", len(jobs), "failed", fail)
for k, v in c.items():
    print(
        k,
        len(v),
        Time(min(v), format="jd").iso[:10],
        Time(max(v), format="jd").iso[:10],
        "nights",
        len({int(a) for a in v}),
    )
