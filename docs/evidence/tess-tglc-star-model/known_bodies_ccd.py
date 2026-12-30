"""Known slow bodies of one sector 19 camera 1 CCD: JPL sb_ident over a grid of boxes, JPL Horizons positions seen
from TESS at t0, and their detector pixels.

  known_bodies_ccd.py CCD OUTDIR [--sb-ident FILE] [--horizons-cache DIR] [--ffi DIR] [--max-requests N]
                                 [--wcs FILE --t0 BTJD --date "YYYY-MM-DD HH:MM:SS"]

--wcs, --t0 and --date go together and take another field: the frame header of its search, its middle time and the UT of
that time.

OUTDIR receives known-bodies.tsv (the columns of blind-s19-ccd/known-bodies.tsv) and sb-ident.json.gz (the sb_ident
answers). The sky of the CCD is its science-pixel outline through the WCS of the reference frame of its binned field
(the quality 0 frame nearest the median quality 0 time, as tess.ffi_field.bin_frames picks it). Boxes of 9 by 7 degrees
(half-widths 4.5 and 3.5, the retained CCD 4 queries) tile the outline's bounding box with 0.1 degree of margin.
sb_ident is geocentric at 2019-12-11 12:00 UT, V to 24, and the bodies slower than 12 arcsec per hour of total rate
(the RA rate already carries cos dec) are kept. Horizons (TLIST in TT, which equals TDB to 2 ms; centre 500@-95; extra
precision) gives the astrometric position at t0 = BTJD 1828.6360, V, the heliocentric distance r and the distance delta
from TESS. The pixel is the one-based detector (column, row), 45 to 2092 by 1 to 2048 on science pixels.
predicted_score is the stage 2 formula of PREDICTIONS-blind-s19-ccd.md, 13.72 x 10^(-0.4 (V - 21.271)), the score of
2010 WD81 scaled by flux. --sb-ident reads
sb_ident answers from a file in place of the network; --horizons-cache shares Horizons answers between runs."""

import gzip
import json
import math
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning

SB_IDENT = "https://ssd-api.jpl.nasa.gov/sb_ident.api"
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
OBS_TIME = "2019-12-11 12:00:00"
RA_HALF, DEC_HALF, MARGIN = 4.5, 3.5, 0.1
SLOW_ARCSEC_H = 12.0
T0_JD_TDB = 2457000.0 + 1828.6360
COLUMNS = (45, 2092)
ROWS = (1, 2048)
WD81_SCORE, WD81_V = 13.72, 21.271
HEADER = "name\thorizons_command\tra_deg\tdec_deg\tV\tr_au\tdelta_au\tcolumn\trow\ton_science_pixels\tpredicted_score\n"
SCRATCH = Path.home() / "Projects" / "gororoba-workspace" / "scratch"
PACE_S = 1.0


class Requests:
    """Counts and paces the network requests, one per second at most, and refuses the one past the ceiling."""

    def __init__(self, ceiling):
        self.ceiling, self.count, self.last = ceiling, 0, 0.0

    def get(self, url):
        if self.count >= self.ceiling:
            raise SystemExit(f"request ceiling {self.ceiling} reached")
        wait = self.last + PACE_S - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self.count += 1
        self.last = time.monotonic()
        req = urllib.request.Request(url, headers={"User-Agent": "tess-known-bodies/1"})
        with urllib.request.urlopen(req, timeout=600) as response:
            return response.read()


def reference_wcs(ffi):
    """WCS of the quality 0 frame nearest the median quality 0 time, as bin_frames picks it."""
    paths = sorted(Path(ffi).glob("*.fits"))
    if not paths:
        raise SystemExit(f"{ffi}: no frames")
    times, quality = [], []
    for path in paths:
        with fits.open(path, memmap=True) as h:
            header = h[1].header
            times.append(0.5 * (float(header["TSTART"]) + float(header["TSTOP"])))
            quality.append(int(header["DQUALITY"]))
    t, q = np.array(times), np.array(quality)
    ok = np.flatnonzero((q == 0) & np.isfinite(t))
    reference = paths[int(ok[np.argmin(np.abs(t[ok] - np.median(t[ok])))])]
    with fits.open(reference, memmap=True) as h, warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        return WCS(h[1].header), reference.name


def frame_wcs(header):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        return WCS(header)


def outline(wcs, per_edge=65):
    """(ra, dec) in degrees of points along the science-pixel outline, one-based pixels, zero-based WCS calls."""
    c = np.linspace(COLUMNS[0], COLUMNS[1], per_edge)
    r = np.linspace(ROWS[0], ROWS[1], per_edge)
    pts = np.concatenate(
        [
            np.stack([c, np.full_like(c, ROWS[0])], 1),
            np.stack([c, np.full_like(c, ROWS[1])], 1),
            np.stack([np.full_like(r, COLUMNS[0]), r], 1),
            np.stack([np.full_like(r, COLUMNS[1]), r], 1),
        ]
    )
    world = wcs.all_pix2world(pts - 1.0, 0)
    return world[:, 0], world[:, 1]


def centres(lo, hi, half):
    """Centres of equal boxes of half-width HALF that cover LO to HI with MARGIN on each side."""
    lo, hi = lo - MARGIN, hi + MARGIN
    n = max(1, math.ceil((hi - lo) / (2 * half)))
    if n == 1:
        return [0.5 * (lo + hi)]
    return [lo + half + i * (hi - lo - 2 * half) / (n - 1) for i in range(n)]


def sexagesimal(value, sign):
    tenths = round(abs(value) * 36000)
    d, rest = divmod(tenths, 36000)
    m, s = divmod(rest, 600)
    text = f"{d:02d}-{m:02d}-{s / 10:04.1f}"
    return ("-" if value < 0 else "+") + text if sign else text


def box_query(ra_deg, dec_deg):
    return (
        SB_IDENT
        + "?"
        + urllib.parse.urlencode(
            {
                "sb-kind": "a",
                "mpc-code": "500",
                "obs-time": OBS_TIME,
                "fov-ra-center": sexagesimal(ra_deg / 15.0, False),
                "fov-dec-center": sexagesimal(dec_deg, True),
                "fov-ra-hwidth": str(RA_HALF),
                "fov-dec-hwidth": str(DEC_HALF),
                "vmag-lim": "24",
                "two-pass": "true",
                "suppress-first-pass": "true",
                "req-elem": "false",
            }
        )
    )


def slow_names(answers):
    """First-appearance ordered names of the bodies slower than SLOW_ARCSEC_H in any answer."""
    names = []
    for answer in answers:
        fields = answer["fields_second"]
        ra_rate, dec_rate = (fields.index(k) for k in ('RA rate ("/h)', 'Dec rate ("/h)'))
        for row in answer["data_second_pass"]:
            if math.hypot(float(row[ra_rate]), float(row[dec_rate])) < SLOW_ARCSEC_H and row[0] not in names:
                names.append(row[0])
    return names


def command(name):
    """The Horizons COMMAND of an sb_ident name: the number of a numbered body, else DES= its designation."""
    number = re.match(r"(\d+) ", name)
    if number:
        return f"{number.group(1)};"
    designation = re.search(r"\(([^()]+)\)\s*$", name)
    if not designation:
        raise ValueError(f"no designation in {name}")
    return f"DES={designation.group(1)};"


def horizons(cmd, cache, requests):
    """(ra, dec, V, r, delta) strings of Horizons at t0, from the cache or one request."""
    path = Path(cache) / (re.sub(r"[^0-9A-Za-z]+", "_", cmd).strip("_") + f"-{T0_JD_TDB:.4f}.json")
    if path.exists():
        body = path.read_bytes()
    else:
        query = urllib.parse.urlencode(
            {
                "format": "json",
                "COMMAND": f"'{cmd}'",
                "OBJ_DATA": "NO",
                "MAKE_EPHEM": "YES",
                "EPHEM_TYPE": "OBSERVER",
                "CENTER": "'500@-95'",
                "TLIST": f"'{T0_JD_TDB:.4f}'",
                "TIME_TYPE": "TT",
                "QUANTITIES": "'1,9,19,20'",
                "ANG_FORMAT": "DEG",
                "CSV_FORMAT": "YES",
                "EXTRA_PREC": "YES",
            }
        )
        body = requests.get(f"{HORIZONS}?{query}")
    result = json.loads(body).get("result", "")
    if "TESS (spacecraft) (-95)" not in result or "$SOE" not in result:
        raise ValueError(f"Horizons gave no ephemeris from TESS for {cmd}: {result[:200]!r}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    head = [h.strip() for h in next(x for x in result.splitlines() if "Date__" in x).split(",")]
    row = [v.strip() for v in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()[0].split(",")]
    ra, dec = (row[next(i for i, h in enumerate(head) if h.startswith(k))] for k in ("R.A.", "DEC"))
    mag, r, delta = (row[head.index(k)] for k in ("APmag", "r", "delta"))
    return ra, dec, mag, r, delta


def main(argv):
    args = list(argv)
    options = {"--sb-ident": None, "--horizons-cache": None, "--ffi": None, "--max-requests": "60"}
    options |= {"--wcs": None, "--t0": None, "--date": None}
    for key in options:
        if key in args:
            i = args.index(key)
            options[key] = args[i + 1]
            del args[i : i + 2]
    if len(args) != 2 or int(args[0]) not in (1, 2, 3, 4):
        raise SystemExit(__doc__)
    ccd, out = int(args[0]), Path(args[1])
    ffi = Path(options["--ffi"]) if options["--ffi"] else SCRATCH / f"s19-ccd1{ccd}" / "ffi"
    out.mkdir(parents=True, exist_ok=True)
    cache = Path(options["--horizons-cache"]) if options["--horizons-cache"] else out / "horizons"
    requests = Requests(int(options["--max-requests"]))
    other = [options[k] for k in ("--wcs", "--t0", "--date")]
    if any(other):
        global OBS_TIME, T0_JD_TDB
        if not all(other):
            raise SystemExit("--wcs, --t0 and --date go together")
        OBS_TIME, T0_JD_TDB = options["--date"], 2457000.0 + float(options["--t0"])
        wcs, reference = frame_wcs(fits.Header.fromstring(Path(options["--wcs"]).read_text())), options["--date"]
    else:
        wcs, reference = reference_wcs(ffi)
    ra, dec = outline(wcs)
    ra_centres = centres(float(ra.min()), float(ra.max()), RA_HALF)
    dec_centres = centres(float(dec.min()), float(dec.max()), DEC_HALF)
    print(f"reference frame {reference}; RA {ra.min():.3f} to {ra.max():.3f}, Dec {dec.min():.3f} to {dec.max():.3f}")
    if options["--sb-ident"]:
        with gzip.open(options["--sb-ident"], "rt") as f:
            answers = json.load(f)
        print(f"sb_ident answers read from file: {len(answers)} boxes")
    else:
        answers = []
        for dec_c in dec_centres:
            for ra_c in ra_centres:
                box = out / "sb-boxes" / f"{ra_c:.3f}_{dec_c:.3f}.json"
                if not box.exists():
                    body = requests.get(box_query(ra_c, dec_c))
                    json.loads(body)
                    box.parent.mkdir(parents=True, exist_ok=True)
                    box.write_bytes(body)
                answers.append(json.loads(box.read_bytes()))
                print(f"box RA {ra_c:.3f} Dec {dec_c:.3f}: {answers[-1].get('n_second_pass')} bodies")
    with gzip.open(out / "sb-ident.json.gz", "wt") as f:
        json.dump(answers, f, separators=(",", ":"))
    total = sum(len(a["data_second_pass"]) for a in answers)
    names = slow_names(answers)
    print(f"sb_ident rows {total}; slow bodies {len(names)}")
    lines = []
    for name in names:
        cmd = command(name)
        h_ra, h_dec, mag, r, delta = horizons(cmd, cache, requests)
        x, y = (float(v) + 1.0 for v in wcs.all_world2pix([[float(h_ra), float(h_dec)]], 0)[0])
        on = COLUMNS[0] <= x <= COLUMNS[1] and ROWS[0] <= y <= ROWS[1]
        try:
            score = f"{WD81_SCORE * 10 ** (-0.4 * (float(mag) - WD81_V)):.1f}"
        except ValueError:
            score = "-"
        lines.append(
            f"{name}\t{cmd}\t{h_ra}\t{h_dec}\t{mag}\t{r}\t{delta}\t{x:.2f}\t{y:.2f}\t{str(on).lower()}\t{score}\n"
        )
    (out / "known-bodies.tsv").write_text(HEADER + "".join(lines))
    print(
        f"slow {len(names)}, on science pixels {sum('\ttrue\t' in line for line in lines)}; requests {requests.count}"
    )


if __name__ == "__main__":
    main(sys.argv[1:])
