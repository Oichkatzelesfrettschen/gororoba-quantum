"""Other archives on the track: PTF/iPTF, ZTF of later years, and collections known to the CADC TAP service (positions only)."""  # noqa: E501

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
        "SIZE": "0.3",
        "ct": "csv",
        "COLUMNS": cols,
        "WHERE": f"{when}>={2457000 + t} AND {when}<{2457000 + t + step}",
    }
    for k in range(3):  # noqa: B007
        try:
            b = (
                urllib.request.urlopen(
                    "https://irsa.ipac.caltech.edu/ibe/search/" + table + "?" + urllib.parse.urlencode(q), timeout=200
                )
                .read()
                .decode()
            )
            break
        except Exception as e:
            b = ""
            err = repr(e)[:80]  # noqa: F841
    else:
        return name, t, None
    return name, t, [r for r in csv.DictReader(io.StringIO(b))]


jobs = [
    ("PTF", "ptf/images/level1", "obsjd,filter,moonillf,seeing", "obsjd", float(t), 30.0)
    for t in range(int(Time("2009-03-01").jd) - 2457000, int(Time("2017-03-05").jd) - 2457000, 30)
]
c = collections.defaultdict(list)
fail = 0
with ThreadPoolExecutor(4) as p:
    for name, t, r in p.map(ask, jobs):  # noqa: B007
        if r is None:
            fail += 1
            continue
        for x in r:
            c[name, x.get("filter")].append(float(x["obsjd"]))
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
