"""Night-by-night profile and catalog identity of the source the ZTF stack finds on the CCD 3 core 5,7 track.

Usage: blind_s19_ccd3_ztf_identity.py STAGE WORK BINNED OUT [FIELD], with WORK and BINNED as for
blind_s19_ccd3_ztf_stack.py. FIELD is target (the default) or ccd4, for which profile, known and calibrate hold. Stages:

profile  flux of each night on the best orbit, by filter and by half, and S without the strongest nights: OUT/nights.tsv
known    JPL sb_ident (Palomar, V to 24, half-width 0.1 degree) at the first, middle and last image: OUT/sb-ident.json
compare  the TESS peak's track and the stack's track against JPL Horizons for 2018 PO175: OUT/compare.tsv

control   2007 XV50 against JPL, the null cell that crosses it, and the scatter of S on its images
calibrate S and flux of the injected bodies on their own orbits
catalogs  the body's observations at the Minor Planet Center, the circular of its orbit, and IMCCE SkyBoT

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
    _, (x, y, distance, radial, east, north) = stack.read_cells(geo.work / f"{geo.field}-cells.tsv")[(0.0, 0.0)]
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
    none = np.zeros((121, 121), np.float32)
    maps = [(none, none) if m is None else m for m in maps]
    tops, weights = (np.array([m[k] for m in maps]) for k in (0, 1))
    top, weight = tops[:, 60, 60].astype(float), weights[:, 60, 60].astype(float)
    held = weight > 0
    s, flux, error = stacked(top[held], weight[held])
    each = top[held] / weight[held]
    chi2 = float(((each - flux) ** 2 * weight[held]).sum())
    unit = f"r = 22.5 and g = {22.5 + stack.G_MINUS_R}"
    print(f"images on the path {held.sum()}; S {s:.2f}; flux {flux:.3f} +- {error:.3f} in units of {unit}")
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


def epochs(geo):
    """The first image, the one nearest T0 and the last, with the stack's right ascension and declination at each."""
    times = np.array([float(r["btjd"]) for r in stack.load_rows(geo, "forward")])
    chosen = np.array([times[0], times[np.argmin(abs(times - stack.T0))], times[-1]])
    return list(zip(chosen, *geo.radec(best_path(geo, chosen)), strict=True))


def known(geo, out):
    answers = []
    for t, ra, dec in epochs(geo):
        moment = Time(t + 2457000.0, format="jd").strftime("%Y-%m-%d_%H:%M:%S")
        query = {"mpc-code": "I41", "obs-time": moment, "fov-ra-center": sexagesimal(ra / 15.0)}
        query |= {"fov-dec-center": sexagesimal(dec), "fov-ra-hwidth": "0.1", "fov-dec-hwidth": "0.1", "vmag-lim": "24"}
        query |= {"two-pass": "true", "suppress-first-pass": "true", "sb-kind": "a"}  # comets: a query of their own
        answer = json.loads(stack.get(f"{SB_IDENT}?{urllib.parse.urlencode(query)}"))
        answers.append(answer)
        for body in answer.get("data_second_pass") or []:
            print(moment, body[0], "separation", body[5], "arcsec, V", body[6], "rates", body[7], body[8], "arcsec/h")
    (out / "sb-ident.json").write_text(json.dumps(answers, indent=1) + "\n")


def horizons(work, center, start, stop, command=f"DES={NAME};", title=f"({NAME})"):
    path = work / f"{title.strip('()').replace(' ', '-').replace('(', '')}-{center.replace('@', '')}-{start}.json"
    if not path.exists():
        query = {"format": "json", "COMMAND": f"'{command}'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES"}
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
    if f"Target body name: {title}" not in result:
        raise ValueError("Horizons answered for another body")
    print(next(line.strip() for line in result.splitlines() if "Target body name" in line))
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    return np.array([[float(r[0]) - 2457000.0, *(float(r[k]) for k in (3, 4, 5, 7, 9))] for r in rows])


def compare(geo, out):
    lines = ["view\tbtjd\teast_arcsec\tnorth_arcsec"]
    for view, center, start, stop in (
        ("TESS", "500@-95", "2019-11-26", "2019-12-26"),
        ("Palomar", "I41", "2019-10-21", "2020-02-04"),
    ):
        table = horizons(geo.work, center, start, stop)
        low, high = (geo.times[0], geo.times[-1]) if view == "TESS" else (stack.T0 - 50.0, stack.T0 + 50.0)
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


def control(geo, out):
    """2007 XV50 in its own field: the stack against JPL at Palomar, the crossing null cell, and the scatter of S."""
    field = stack.Geometry("xv50", geo.work, geo.binned)
    table = horizons(geo.work, "I41", "2019-10-21", "2020-02-04", "470443;", "470443 (2007 XV50)")
    table = table[abs(table[:, 0] - stack.T0) <= stack.WINDOW]
    catalog = field.plane(stack.unit(table[:, 1], table[:, 2]))
    cells = stack.read_cells(geo.work / "xv50-cells.tsv")
    with np.load(geo.work / "xv50-maps.npz") as archive:
        store = {k: archive[k] for k in archive.files}

    def track(trial, times):
        x, y, distance, radial, east, north = trial
        return (
            field.ground(field.refit(distance, radial)[0], times) + [x, y] + np.outer(times - stack.T0, [east, north])
        )

    home = cells.pop((0.0, 0.0))
    size = np.hypot(*(track(home[1], table[:, 0]) - catalog).T)
    middle = int(np.argmin(abs(table[:, 0] - stack.T0)))
    print(f"S {home[0]:.2f}; from JPL at T0 {size[middle]:.2f}, largest {size.max():.2f} arcsec over the window")
    print(f"distance found {home[1][2]:.2f} au, JPL {table[middle, 5]:.2f} au")
    seen = horizons(geo.work, "500@-95", "2019-11-26", "2019-12-26", "470443;", "470443 (2007 XV50)")
    seen = seen[(seen[:, 0] >= field.times[0]) & (seen[:, 0] <= field.times[-1])]
    peak = np.stack([np.interp(seen[:, 0], field.times, field.seen[:, k]) for k in (0, 1)], 1)
    size = np.hypot(*(peak - field.plane(stack.unit(seen[:, 1], seen[:, 2]))).T)
    print(f"TESS peak from JPL, seen from TESS: median {np.median(size):.2f}, largest {size.max():.2f} arcsec")
    cell, (value, trial) = max(cells.items(), key=lambda c: c[1][0])
    truth = np.stack([np.interp(store["times"], table[:, 0], catalog[:, k]) for k in (0, 1)], 1)
    close = np.hypot(*(track(trial, store["times"]) - truth).T) < 3.0
    print(f"largest null cell {cell} at S {value:.2f} runs within 3 arcsec of the body on {close.sum()} nights")
    c = store["top"].shape[1] // 2
    window = np.s_[:, c - stack.HALF : c + stack.HALF, c - stack.HALF : c + stack.HALF]
    top, weight = store["top"][window], store["weight"][window]
    spread, share = [], []
    for t, w in zip(top, weight, strict=True):
        good = w > 0.2 * np.median(w[w > 0])
        spread.append(float((t[good] / np.sqrt(w[good])).std()))
        share.append(float(np.median(w)))
    print(f"scatter of S, weighted over nights {math.sqrt(np.average(np.square(spread), weights=share)):.2f}")


def injected_path(task):
    geo, times, reference, cell, offset, rate, state = task
    return geo.ground(state, times) - reference + np.array(cell) + offset + np.outer(times - stack.T0, rate)


def calibrate(geo, out):
    """S and flux of each injected body on its own orbit, without nights when another body is within 8 arcsec of it."""
    with np.load(geo.work / f"{geo.field}-maps.npz") as plain:
        times, half = plain["times"], plain["top"].shape[1] // 2
    reference = geo.ground(geo.reference, times)
    real = best_path(geo, times) - reference
    bar = max(v[0] for c, v in stack.read_cells(geo.work / f"{geo.field}-cells.tsv").items() if c != (0.0, 0.0))
    for magnitude in stack.MAGNITUDES:
        with np.load(geo.work / f"{geo.field}-inject{magnitude}-maps.npz") as store:
            layers = ((store["top"], 3), (store["weight"], 1))
        found = []
        tasks = [(geo, times, reference, *body) for body in stack.bodies_for(geo, magnitude)]
        paths = np.array(stack.parallel.ordered_map(injected_path, tasks, min_items=2))
        for body, path in enumerate(paths):
            others = np.concatenate([np.delete(paths, body, 0), real[None]])
            alone = np.hypot(*np.moveaxis(others - path, 2, 0)).min(0) > 8.0
            read = []
            for k, (x, y) in enumerate(path):
                # a cutout keeps the cubic filter off the whole image
                iy, ix = round(y + half), round(x + half)
                cut = np.s_[k, iy - 8 : iy + 9, ix - 8 : ix + 9]
                at = np.array([[y + half - iy + 8], [x + half - ix + 8]])
                read.append([stack.map_coordinates(m[cut], at, order=o)[0] for m, o in layers])
            s, flux, _ = stacked(*np.array(read)[alone].T)
            found.append((s, flux / 10.0 ** (-0.4 * (magnitude - 22.5))))
        s, ratio = np.array(found).T
        quarters = np.quantile(ratio, [0.25, 0.75]).round(3)
        count = f"{(s > bar).sum()} of {len(s)} above {bar:.2f}"
        print(f"r {magnitude}: on the injected orbit {count}, median S {np.median(s):.2f}")
        print(f"  flux returned over flux injected: median {np.median(ratio):.3f}, quartiles {quarters}")


def catalogs(geo, out):
    """What the Minor Planet Center and IMCCE SkyBoT say of the body, with the answers kept."""
    import re
    import urllib.request

    request = urllib.request.Request(
        "https://data.minorplanetcenter.net/api/get-obs",
        data=json.dumps({"desigs": [NAME], "output_format": ["ADES_DF"]}).encode(),
        headers={"Content-Type": "application/json"},
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310
        answer = json.loads(response.read())
    keep = ("obstime", "stn", "mag", "band", "disc")
    rows = sorted(
        [o.get(k) or "" for k in keep] for o in (answer[0] if isinstance(answer, list) else answer)["ADES_DF"]
    )
    (out / "mpc-observations.tsv").write_text("\n".join("\t".join(map(str, r)) for r in [keep, *rows]) + "\n")
    print(
        f"MPC observations {len(rows)}, stations {sorted({r[1] for r in rows})}, first {rows[0][0]}, last {rows[-1][0]}"
    )
    page = stack.get("https://www.minorplanetcenter.net/mpec/K26/K26YA6.html").decode("utf8", "replace")
    print("circular E2026-YA6:", re.search(r"MPEC 2026-Y106 : [^<\n]+", page).group(0).strip())
    print("  its element line:", next(line for line in page.splitlines() if line.startswith("K18PH5O")).strip())
    lines = []
    for epoch, ra, dec in epochs(geo):
        query = {"-ep": f"{epoch + 2457000.0:.6f}", "-ra": f"{ra:.6f}", "-dec": f"{dec:.6f}", "-rs": "600"}
        query |= {"-mime": "text", "-observer": "I41", "-output": "object", "-refsys": "EQJ2000", "-from": "python"}
        url = f"https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?{urllib.parse.urlencode(query)}"
        body = stack.get(url).decode("utf8", "replace").strip().splitlines()
        listed = [r for r in body if "|" in r and not r.startswith("#")]
        failed = [r for r in body if "->" in r]
        holds = any(NAME in r for r in listed)
        print(f"SkyBoT at BTJD {epoch:.4f}: bodies {len(listed)}, holds the body {holds}, server error {bool(failed)}")
        lines += [f"# BTJD {epoch:.4f}", *listed, *(re.sub(r"[0-9.]+ port", "host port", r) for r in failed)]
    (out / "skybot.txt").write_text("\n".join(lines) + "\n")


def main(argv=None):
    stage, work, binned, out, *rest = argv or sys.argv[1:]
    field = rest[0] if rest else "target"
    if field != "target" and stage not in ("profile", "known", "calibrate"):
        raise ValueError(f"{stage} reads 2018 PO175 and holds for the target field alone")
    geo = stack.Geometry(field, Path(work), Path(binned))
    {f.__name__: f for f in (profile, known, compare, control, calibrate, catalogs)}[stage](geo, Path(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
