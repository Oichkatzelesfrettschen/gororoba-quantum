import collections
import csv
import io
import urllib.parse
import urllib.request
from pathlib import Path

U = "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl?"


def ask(q, out):
    b = (
        urllib.request.urlopen(
            urllib.request.Request(U + urllib.parse.urlencode(q), headers={"User-Agent": "python"}), timeout=400
        )
        .read()
        .decode(errors="replace")
    )
    Path(out).write_text(b)
    r = list(csv.DictReader(io.StringIO(b), delimiter="\t"))
    print(out, len(b), len(r))
    if not r or len(r[0]) < 4:
        print(b[:700])
        return
    print(list(r[0]))
    t = [x for x in r[0] if x and "elescope" in x][0]
    d = [x for x in r[0] if x and "MJD" in x.upper()][0]
    c = collections.defaultdict(list)
    for x in r:
        c[x[t]].append(x[d])
    for a, v in sorted(c.items(), key=lambda z: -len(z[1])):
        print("  ", a, len(v), min(v), max(v))


base = dict(
    lang="en",
    format="tsv",
    epoch1="1990 01 01",
    epoch2="2026 12 27",
    eellipse="",
    eunits="arcseconds",
    extres="no",
    xyres="no",
)
ask({**base, "search": "bynameCADC", "object": "2018 PO175"}, "ss-control.tsv")
ask(
    {
        **base,
        "search": "orbel",
        "epoch": "2019 12 11",
        "a": "39.189778",
        "e": "0.1033914",
        "i": "16.802172",
        "longi": "335.624397",
        "peri": "123.095464",
        "anom": "343.722465",
    },
    "ss-body.tsv",
)
