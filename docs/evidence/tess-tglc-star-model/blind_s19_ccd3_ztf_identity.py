"""Night-by-night profile and catalog identity of the source the ZTF stack finds on the CCD 3 core 5,7 track.

Usage: blind_s19_ccd3_ztf_identity.py STAGE WORK BINNED OUT, with WORK and BINNED as for
blind_s19_ccd3_ztf_stack.py. Stages:

profile  flux of each night on the best orbit, by filter and by half, and S without the strongest nights: OUT/nights.tsv
known    JPL sb_ident (Palomar, V to 24, half-width 0.1 degree) at the first, middle and last image: OUT/sb-ident.json
compare  the TESS peak's track and the stack's track against JPL Horizons for 2018 PO175: OUT/compare.tsv

These checks follow the opened target cell, so no prediction precedes them.
"""

import json
import math
import sys
import urllib.parse
from pathlib import Path

import blind_s19_ccd3_ztf_stack as stack
import numpy as np
from astropy.time import Time

NAME = "2018 PO175"
SB_IDENT = "https://ssd-api.jpl.nasa.gov/sb_ident.api"


def best_path(geo, times):
    _, (x, y, distance, radial, east, north) = stack.read_cells(geo.work / "target-cells.tsv")[(0.0, 0.0)]
    state, _ = geo.refit(distance, radial)
    return geo.ground(state, times) + [x, y] + np.outer(times - stack.T0, [east, north])


def stacked(top, weight):
    return float(top.sum() / math.sqrt(weight.sum())), float(top.sum() / weight.sum()), float(weight.sum() ** -0.5)


def profile(geo, out):
    rows = stack.load_rows(geo, "forward")
    times = np.array([float(r["btjd"]) for r in rows])
    path, corner = best_path(geo, times), (geo.n0, geo.east, geo.north)
    tasks = [(geo.work / "frames", r, path[i], 60, corner, []) for i, r in enumerate(rows)]
    maps = stack.parallel.ordered_map(stack.frame_maps, tasks, min_items=2)
    tops, weights = (np.array([m[k] for m in maps]) for k in (0, 1))
    top, weight = tops[:, 60, 60].astype(float), weights[:, 60, 60].astype(float)
    held = weight > 0
    s, flux, error = stacked(top[held], weight[held])
    each = top[held] / weight[held]
    chi2 = float(((each - flux) ** 2 * weight[held]).sum())
    print(f"images on the path {held.sum()}; S {s:.2f}; flux {flux:.3f} +- {error:.3f} in units of r = 22.5")
    print(f"chi-square of a constant flux {chi2:.1f} for {held.sum() - 1} degrees of freedom")
    red = np.array([r["filtercode"] == "zr" for r in rows])
    for name, part in (("r", red), ("g", ~red), ("before T0", times < stack.T0), ("after T0", times >= stack.T0)):
        s, flux, error = stacked(top[part & held], weight[part & held])
        print(f"{name}: images {(part & held).sum()} S {s:.2f} flux {flux:.2f} +- {error:.2f}")
    nights = []
    for group in stack.nights_of(rows):
        group = [i for i in group if held[i]]
        if group:
            nights.append((float(times[group].mean()), len(group), *stacked(top[group], weight[group])))
    lines = ["btjd\timages\tS\tflux\tflux_error"] + [
        "\t".join(f"{v:.4f}" if j != 1 else str(v) for j, v in enumerate(n)) for n in nights
    ]
    (out / "nights.tsv").write_text("\n".join(lines) + "\n")
    print(f"nights {len(nights)}, positive {sum(n[2] > 0 for n in nights)}")
    order = sorted(nights, key=lambda n: -n[2])
    for drop in (1, 3, 5, 8):
        rest = np.array([(n[3] / n[4] ** 2, 1 / n[4] ** 2) for n in order[drop:]])
        print(f"without the {drop} strongest nights: S {stacked(rest[:, 0], rest[:, 1])[0]:.2f}")
    image = tops.sum(0) / np.sqrt(np.maximum(weights.sum(0), 1e-30))
    far = np.hypot(*np.mgrid[-60:61, -60:61]) > 8
    print(f"stack within 60 arcsec: largest S beyond 8 arcsec {image[far].max():.2f}, least {image[far].min():.2f}")


def sexagesimal(value):
    sign, value = "" if value >= 0 else "M", abs(value)
    whole = int(value)
    minutes = int((value - whole) * 60)
    return f"{sign}{whole:02d}-{minutes:02d}-{((value - whole) * 60 - minutes) * 60:05.2f}"


def known(geo, out):
    times = np.array([float(r["btjd"]) for r in stack.load_rows(geo, "forward")])
    chosen = np.array([times[0], times[np.argmin(abs(times - stack.T0))], times[-1]])
    answers = []
    for t, ra, dec in zip(chosen, *geo.radec(best_path(geo, chosen)), strict=True):
        moment = Time(t + 2457000.0, format="jd").strftime("%Y-%m-%d_%H:%M:%S")
        query = {"mpc-code": "I41", "obs-time": moment, "fov-ra-center": sexagesimal(ra / 15.0)}
        query |= {"fov-dec-center": sexagesimal(dec), "fov-ra-hwidth": "0.1", "fov-dec-hwidth": "0.1", "vmag-lim": "24"}
        query |= {"two-pass": "true", "suppress-first-pass": "true", "sb-kind": "a"}
        answer = json.loads(stack.get(f"{SB_IDENT}?{urllib.parse.urlencode(query)}"))
        answers.append(answer)
        for body in answer.get("data_second_pass") or []:
            print(moment, body[0], "separation", body[5], "arcsec, V", body[6], "rates", body[7], body[8], "arcsec/h")
    (out / "sb-ident.json").write_text(json.dumps(answers, indent=1) + "\n")


def horizons(work, center, start, stop):
    path = work / f"{NAME.replace(' ', '-')}-{center.strip('@').replace('@', '')}.json"
    if not path.exists():
        query = {"format": "json", "COMMAND": f"'DES={NAME};'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES"}
        query |= {
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": f"'{center}'",
            "START_TIME": f"'{start}'",
            "STOP_TIME": f"'{stop}'",
        }
        query |= {"STEP_SIZE": "'6 h'", "QUANTITIES": "'1,9,19,20'", "ANG_FORMAT": "DEG", "CSV_FORMAT": "YES"}
        query["CAL_FORMAT"] = "JD"
        path.write_bytes(stack.get(f"{stack.HORIZONS}?{urllib.parse.urlencode(query)}"))
    result = json.loads(path.read_text())["result"]
    if f"Target body name: ({NAME})" not in result:
        raise ValueError("Horizons answered for another body")
    print(next(line.strip() for line in result.splitlines() if "Target body name" in line))
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    return np.array([[float(r[0]) - 2457000.0, *(float(r[k]) for k in (3, 4, 5, 7, 9))] for r in rows])


def compare(geo, out):
    lines = ["view\tbtjd\teast_arcsec\tnorth_arcsec"]
    for view, center, start, stop in (
        ("TESS", "500@-95", "2019-11-26", "2019-12-26"),
        ("Palomar", "I41", "2019-10-24", "2020-02-04"),
    ):
        table = horizons(geo.work, center, start, stop)
        low, high = (geo.times[0], geo.times[-1]) if view == "TESS" else (stack.T0 - 49.5, stack.T0 + 49.5)
        table = table[(table[:, 0] >= low) & (table[:, 0] <= high)]
        catalog = geo.plane(stack.unit(table[:, 1], table[:, 2]))
        if view == "TESS":
            found = np.stack([np.interp(table[:, 0], geo.times, geo.seen[:, k]) for k in (0, 1)], 1)
        else:
            found = best_path(geo, table[:, 0])
        gap = found - catalog
        size, middle = np.hypot(*gap.T), int(np.argmin(abs(table[:, 0] - stack.T0)))
        _, _, _, magnitude, sun, distance = table[middle]
        print(f"{view}: at T0 {size[middle]:.2f}, median {np.median(size):.2f}, largest {size.max():.2f} arcsec")
        print(f"  JPL at T0: V {magnitude:.2f}, {sun:.2f} au from the Sun, {distance:.2f} au from the observer")
        lines += [f"{view}\t{t:.4f}\t{e:.3f}\t{n:.3f}" for t, (e, n) in zip(table[:, 0], gap, strict=True)]
    (out / "compare.tsv").write_text("\n".join(lines) + "\n")


def main(argv=None):
    stage, work, binned, out = argv or sys.argv[1:]
    geo = stack.Geometry("target", Path(work), Path(binned))
    {"profile": profile, "known": known, "compare": compare}[stage](geo, Path(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
