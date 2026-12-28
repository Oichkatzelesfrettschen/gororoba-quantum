"""Reconstruct blind trajectories and pair moving injections with the same zero-rate sites."""

import argparse
import csv
from collections import defaultdict
from functools import lru_cache, partial
from pathlib import Path

import background_box_size as boxes
import blind_search_ccd as b
import numpy as np
from astropy.io import fits
from velocity_search import RATES, field_settings, schedule

import parallel
from tess.blind_search import ARCSEC_PER_RAD, escape_speed_au_day

REFERENCE = Path(__file__).resolve().parent / "whole-ccd"
COLUMNS = (
    "ccd x y factor distance rate score hit blank true_shell n worst within2 "
    "strict selected_distance zero_hit zero_strict observer_east_au_day"
).split()


def peaks(folder, mode):
    """Require the full ranked SNR list in every core."""
    _, rows = b._peaks(folder, mode, prefix="search3-V4b5")
    groups = defaultdict(list)
    for r in rows:
        if r["statistic"] == "snr":
            groups[r["core"]].append(r)
    for j in range(8):
        for i in range(8):
            group = groups[f"{i},{j}"]
            if [int(r["rank"]) for r in group] != list(range(1, 201)):
                raise ValueError("incomplete SNR ranks")
            scores = [float(r["value"]) for r in group]
            if scores != sorted(scores, reverse=True):
                raise ValueError("unordered scores")
            if any((int(r["column"]) - 45) // 256 != i or (int(r["row"]) - 1) // 256 != j for r in group):
                raise ValueError("peak outside core")
    return groups


def nearest(group, x, y):
    return next((r for r in group if (int(r["column"]) - x) ** 2 + (int(r["row"]) - y) ** 2 <= 4), None)


def cut(field):
    rows = boxes.read(REFERENCE / f"c{field}-thresholds-b5.tsv")
    if [r["shell"] for r in rows] != ["1", "2", "3", "4", "all"]:
        raise ValueError("incomplete thresholds")
    values = np.array([float(r["R_s"]) for r in rows])
    if not np.isfinite(values).all() or max(values[:-1]) != values[-1]:
        raise ValueError("invalid common threshold")
    return boxes.threshold(rows)


def detection(score, limit, n, within):
    if not 0 <= within <= n or np.isinf(score) or not np.isfinite(limit):
        raise ValueError("invalid recovery inputs")
    hit = int(score > limit)
    return hit, int(hit and n > 0 and within == n)


def trajectory(row, w, center, offset, bounds, site, rate, times, live, project):
    """Match the stored bank entry and test its integer shifts against the continuous plant."""
    if row is None:
        return 0, 0, np.nan, 0, np.nan
    x, y, _, d = site
    direction = b._unit(*w.all_pix2world(center[None], 0)[0])
    east, north = b.s19._tangent(direction)
    (dist,) = [a for a in b.distance_grid() if f"{a:.3f}" == row["delta_au"]]
    (v,) = [
        a
        for a in b.velocity_grid(direction, dist, times[-1] - times[0])
        if f"{a @ east:.6e}" == row["v_east_au_day"] and f"{a @ north:.6e}" == row["v_north_au_day"]
    ]
    shift = np.rint(project(w, direction, dist, v) - center)
    pick = shift + [int(row["column"]), int(row["row"])] - offset
    obj = b._unit(*w.all_pix2world((np.array([x, y]) - offset)[None], 0)[0])
    true = project(w, obj, d, b.east_velocity(obj, d, rate))
    if not np.isfinite(true).all() or not np.isfinite(pick).all():
        raise ValueError("invalid projected path")
    keep = live & (np.rint(true) >= 5).all(1) & (np.rint(true) < bounds - 5).all(1)
    sep = np.linalg.norm(true[keep] - pick[keep], axis=1)
    return (
        int(b.shell_of_distance(dist) == b.shell_of_distance(d)),
        len(sep),
        max(sep, default=np.nan),
        int((sep <= 2).sum()),
        dist,
    )


def extract(field, root, out):
    with field_settings(field):
        return _extract(field, root, out)


def _extract(field, root, out):
    b.check_field(root / "binned")
    src = root / "stage2"
    t = np.load(root / "binned/time.npy")
    centered = t - t.mean()
    observer = b.s19.tess_positions(src, 19, t)
    slope = centered @ (observer - observer.mean(axis=0)) / (centered @ centered)
    t0 = (t[0] + t[-1]) / 2
    p = observer
    p0 = b.s19.tess_positions(src, 19, np.array([t0]))[0]
    header = (root / "binned/wcs.txt").read_text()
    lag = t[None, :] - t[:, None]
    side = (lag >= 1.5) & (lag <= 3)
    live = (side.sum(1) >= b.MIN_SIDE_SAMPLES) & (side.sum(0) >= b.MIN_SIDE_SAMPLES)

    limit = cut(field)
    reverse = peaks(src, "reverse")
    if max(float(group[0]["value"]) for group in reverse.values()) != limit:
        raise ValueError("changed reversal maximum")
    forward = peaks(src, "forward")
    zero = peaks(src, "grid7")
    moving = peaks(out, "grid7")
    rates = schedule()
    old = boxes.read(REFERENCE / f"c{field}-selected-tracks-b5.tsv")
    pairs = []
    for site, ref in zip(b.grid7_injections(45, 1), old, strict=True):
        x, y, _, _ = site
        key = f"{(x - 45) // 256},{(y - 1) // 256}"
        pairs.append((site, ref, rates[x, y], forward[key], zero[key], moving[key]))
    worker = partial(reconstruct_site, field, header, t, p, t0, p0, slope, live, limit)
    return parallel.ordered_map(worker, pairs, min_items=2)


@lru_cache(maxsize=1)
def _frame(header):
    """Build the WCS from the original header once per worker and detector."""
    return b.frame_wcs(fits.Header.fromstring(header))


def reconstruct_site(field, header, t, p, t0, p0, slope, live, limit, pair):
    """Keep both trajectories and their blank together across spawn boundaries."""
    site, ref, motion, forward, zero, moving = pair

    def project(w, n, d, v):
        return b.s19.track_pixels(w, b.apparent_radec(t, p, t0, p0, n, d, v))

    with field_settings(field):
        frame = _frame(header)
        x, y, f, d = site
        if ref["ccd"] != field or tuple(float(ref[k]) for k in ("x", "y", "factor", "distance")) != site:
            raise ValueError("changed zero site")
        i, j = (x - 45) // 256, (y - 1) // 256
        x0, y0, x1, x2, y1, y2 = b.core_geometry(i, j, 2048, 2048)
        w = frame.slice((slice(y1, y2), slice(x1 + 44, x2 + 44)))
        center = np.array([x0 - x1 + 127.5, y0 - y1 + 127.5])
        offset = np.array([45 + x1, 1 + y1])
        bounds = np.array([x2 - x1, y2 - y1])
        blank = nearest(forward, x, y)
        control = int(blank is not None and float(blank["value"]) > limit)
        for group, rate in ((zero, 0), (moving, motion)):
            row = nearest(group, x, y)
            score = float(row["value"]) if row else np.nan
            same, n, worst, within, dist = trajectory(row, w, center, offset, bounds, site, rate, t, live, project)
            hit, strict = detection(score, limit, n, within)
            if rate == 0:
                keys = "score hit blank true_shell n worst within2 selected_distance".split()
                if not np.allclose(
                    [score, hit, control, same, n, worst, within, dist],
                    [float(ref[k]) for k in keys],
                    rtol=0,
                    atol=1e-9,
                    equal_nan=True,
                ):
                    raise ValueError(f"zero replay disagrees at {x},{y}")
                baseline = hit, strict
            else:
                obj = b._unit(*w.all_pix2world((np.array([x, y]) - offset)[None], 0)[0])
                east, _ = b.s19._tangent(obj)
                return [
                    field,
                    *site,
                    rate,
                    score,
                    hit,
                    control,
                    same,
                    n,
                    worst,
                    within,
                    strict,
                    dist,
                    *baseline,
                    slope @ east,
                ]


def validate(rows):
    """Tie each outcome to the schedule, the frozen cut and the zero-motion comparison."""
    if len(rows) != 512 or any(list(r) != COLUMNS or None in r.values() for r in rows):
        raise ValueError("incomplete site table")
    for field in ("14", "32"):
        with field_settings(field):
            rates = schedule()
            sites = b.grid7_injections(45, 1)
        refs = boxes.read(REFERENCE / f"c{field}-selected-tracks-b5.tsv")
        limit = cut(field)
        block = [r for r in rows if r["ccd"] == field]
        for row, ref, site in zip(block, refs, sites, strict=True):
            x, y, _, d = site
            for r in (row, ref):
                if tuple(float(r[k]) for k in ("x", "y", "factor", "distance")) != site or r["ccd"] != field:
                    raise ValueError("unexpected site")
            if int(row["rate"]) != rates[x, y] or row["blank"] != ref["blank"]:
                raise ValueError("changed velocity or blank")
            for r, prefix in ((row, ""), (ref, "zero_")):
                hit, strict = detection(float(r["score"]), limit, int(r["n"]), int(r["within2"]))
                if row[prefix + "hit"] != str(hit) or row[prefix + "strict"] != str(strict):
                    raise ValueError("changed recovery")
            if not np.isfinite(float(row["observer_east_au_day"])):
                raise ValueError("invalid projected observer velocity")
            selected = float(row["selected_distance"])
            worst = float(row["worst"])
            n, within = int(row["n"]), int(row["within2"])
            missing = np.isnan(float(row["score"]))
            if missing:
                if n or not np.isnan(selected):
                    raise ValueError("path without peak")
            elif selected not in b.distance_grid():
                raise ValueError("unknown distance")
            same = not missing and b.shell_of_distance(d) == b.shell_of_distance(selected)
            if row["true_shell"] != str(int(same)):
                raise ValueError("changed shell")
            if (not n and not np.isnan(worst)) or (
                n and (not np.isfinite(worst) or worst < 0 or (worst <= 2) != (within == n))
            ):
                raise ValueError("inconsistent path support")


def outside_disk(row):
    d = float(row["distance"])
    return abs(float(row["rate"])) * d / ARCSEC_PER_RAD > escape_speed_au_day(d + 1)


def compensates(row):
    """Test the sign of the linear parallax correction, conditional on a path hit."""
    change = 1 / float(row["selected_distance"]) - 1 / float(row["distance"])
    return float(row["rate"]) * float(row["observer_east_au_day"]) * change < 0


def geometry_counts(rows, geometry):
    """Check support against the independent projection for every matched site."""
    validate(rows)
    for r, g in zip(rows, geometry, strict=True):
        if any(r[k] != g[k] for k in ("ccd", "x", "y", "rate")):
            raise ValueError("unpaired geometry")
        if not np.isnan(float(r["score"])) and r["n"] != g["n"]:
            raise ValueError("different eligible epochs")
        ends, shell, any_path = (int(g[k]) for k in ("shell_ends", "shell_path", "any_path"))
        if not 0 <= shell <= ends <= 1 or not shell <= any_path <= 1 or int(g["n"]) < 1:
            raise ValueError("invalid support flags")
        if int(r["strict"]) and (not any_path or (int(r["true_shell"]) and not shell)):
            raise ValueError("recovery contradicts geometry")
    for field in ("14", "32"):
        pairs = [(r, g) for r, g in zip(rows, geometry, strict=True) if r["ccd"] == field]
        strict = [(r, g) for r, g in pairs if int(r["strict"])]
        wrong = [g for r, g in strict if not int(r["true_shell"])]
        yield (
            field,
            sum(int(g["any_path"]) for _, g in pairs),
            sum(int(g["shell_path"]) for _, g in pairs),
            sum(int(g["shell_ends"]) for _, g in pairs),
            len(strict),
            len(wrong),
            sum(1 - int(g["shell_path"]) for g in wrong),
            sum(1 - int(g["shell_ends"]) for g in wrong),
        )


def summarize(rows):
    """Group the paired binary outcomes. Keep the absent peaks in every denominator."""
    validate(rows)
    print(
        "ccd rate n hit strict wrong_strict wrong_midpoint blank "
        "zero_strict gained lost outside outside_strict compensating"
    )
    for field in ("14", "32"):
        block = [r for r in rows if r["ccd"] == field]
        for rate in RATES:
            group = [r for r in block if int(r["rate"]) == rate]
            if len(group) != 64:
                raise ValueError("incomplete velocity group")

            def total(k, group=group):
                return sum(int(r[k]) for r in group)

            wrong_strict = sum(int(r["strict"]) * (1 - int(r["true_shell"])) for r in group)
            wrong_midpoint = sum(int(r["hit"]) * (1 - int(r["true_shell"])) for r in group)
            gained = sum(r["strict"] > r["zero_strict"] for r in group)
            lost = sum(r["strict"] < r["zero_strict"] for r in group)
            outside = [r for r in group if outside_disk(r)]
            recovered = [r for r in outside if int(r["strict"])]
            print(
                field,
                rate,
                len(group),
                total("hit"),
                total("strict"),
                wrong_strict,
                wrong_midpoint,
                total("blank"),
                total("zero_strict"),
                gained,
                lost,
                len(outside),
                len(recovered),
                sum(compensates(r) for r in recovered),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--extract", nargs=2, metavar=("ORIGINAL", "MOVING"), type=Path)
    parser.add_argument("--geometry", type=Path)
    args = parser.parse_args()
    if args.extract:
        original, moving = args.extract
        rows = [r for f in ("14", "32") for r in extract(f, original / f"c{f}", moving / f"c{f}")]
        with args.table.open("x") as output:
            writer = csv.writer(output, delimiter="\t", lineterminator="\n")
            writer.writerow(COLUMNS)
            writer.writerows(rows)
    saved = boxes.read(args.table)
    summarize(saved)
    if args.geometry:
        print("ccd any shell endpoints strict wrong forced forced_by_ends")
        for counts in geometry_counts(saved, boxes.read(args.geometry)):
            print(*counts)
