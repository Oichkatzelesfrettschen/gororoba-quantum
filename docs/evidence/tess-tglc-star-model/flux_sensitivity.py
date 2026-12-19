"""Expected partial-support score of a moving source from its V magnitude.

Usage:
    flux_sensitivity.py OUT CONTROLS

OUT is the TNO-2 forced-recovery directory and CONTROLS the directory of retained ED138 sectors. The star model
weights each Gaia star's ePSF by tess_flux_ratio, its TESS flux over that of the brightest in-frame star, and the
matched cleaner fits the median ePSF, so a track amplitude of 1 equals the brightest modeled star of the field. A
source of TESS magnitude T then has amplitude A = 10 ** (-0.4 * (T - T_min)), and since the paired contrast shifts
every target-minus-offset mean by A, its expected score is A / (1.4826 * MAD) of the partial-support forward offset
means. V comes from JPL Horizons with observer TESS (code -95) at the median science-pixel day of each sector, and
T = V - 0.6 (0.4 to 0.8 for solar to red colors).
"""

import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
FIELDS = [("2026 ED138", n) for n in (12, 39, 66, 93, 104)] + [("2010 WD81", n) for n in (19, 59, 73)]
COLOR = (0.6, 0.4, 0.8)


def visual_magnitude(designation, jd):
    query = {
        "format": "json",
        "COMMAND": f"'DES={designation};'",
        "EPHEM_TYPE": "OBSERVER",
        "CENTER": "'@-95'",
        "TLIST": f"'{jd}'",
        "QUANTITIES": "'9'",
        "CSV_FORMAT": "YES",
    }
    with urllib.request.urlopen(HORIZONS + "?" + urllib.parse.urlencode(query), timeout=60) as reply:
        result = json.load(reply)["result"]
    if f"({designation})" not in result or "$SOE" not in result:
        raise ValueError(f"Horizons returned no ephemeris for {designation}")
    row = result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()[0].split(",")
    return float(row[-3])


def offset_scale(rows):
    means = np.array([float(r) for r in rows])
    means = means[np.isfinite(means)]
    return 1.4826 * np.median(abs(means - np.median(means))), len(means)


def tno2_field(out, n):
    import tno2_forced_recovery as tf

    src = tf.source(out, n)
    if src is None:
        raise SystemExit(f"sector {n}: square leaves the science pixels")
    rows = [
        line.split("\t")
        for line in (out / str(n) / "offsets.tsv").read_text().splitlines()[1:]
        if line.split("\t")[1:3] == ["partial", "forward"]
    ]
    return float(np.min(src.gaia["tess_mag"])), src.time, [r[5] for r in rows]


def ed138_field(controls, n):
    from paired_fields import read_source

    here = Path.cwd()
    os.chdir(controls.parent if n == 39 else controls / str(n))
    try:
        if n == 39:
            from sector39 import load_source

            src = load_source()
        else:
            src, _, _ = read_source(n, 108 if n == 93 else 140)
    finally:
        os.chdir(here)
    rows = [
        line.split("\t")
        for line in (HERE / "refit-contrasts.tsv").read_text().splitlines()[1:]
        if line.split("\t")[:3] == [str(n), "partial", "forward"]
    ]
    return float(np.min(src.gaia["tess_mag"])), src.time, [r[6] for r in rows]


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: flux_sensitivity.py TNO2_OUT ED138_CONTROLS")
    out, controls = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    print("designation\tsector\tV\tT_min\toffsets\tMAD_scale\tamplitude\texpected_score\tscore_low\tscore_high")
    for designation, n in FIELDS:
        t_min, t, rows = tno2_field(out, n) if designation == "2010 WD81" else ed138_field(controls, n)
        scale, count = offset_scale(rows)
        if not (scale > 0):
            raise ValueError(f"{designation} sector {n}: degenerate offset scatter")
        v = visual_magnitude(designation, float(np.median(t)) + 2457000)
        score = [10 ** (-0.4 * (v - c - t_min)) / scale for c in COLOR]
        amplitude = score[0] * scale
        fields = [designation, n, v, round(t_min, 3), count, f"{scale:.4g}", f"{amplitude:.4g}"]
        print(*fields, *(round(s, 3) for s in score), sep="\t", flush=True)


if __name__ == "__main__":
    main()
