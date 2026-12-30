"""Where a peak of sector 45 can lie in sector 19: the allowed orbits with its motion, and the peaks that meet them.

Usage: one_sector_set.py bodies            four known bodies, the misses of 2003 UP292 by component, and planted errors
       one_sector_set.py lead              the lead (323, 169) on the CCDs of sector 19, and its links to their tables
       one_sector_set.py nulls             the same links of the highest reversed peaks of sector 45
       one_sector_set.py report [--check]  the reading of the tables; writes one-sector-set/reading.txt

An orbit through a peak has two free numbers, the distance and the radial speed, and two errors of the measured motion.
At a fixed distance and speed the place in sector 19 is close to linear in the errors, so each place there gives its own
errors back by a solve of two equations, and with them the chi-square of the linker. That makes one peak against a table
of 25,600 a matter of seconds. A pair under NEARLY is then given to sector_link.link, whose word is final.

The record is PREDICTIONS-one-sector-set.md.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import sector_link_control as control  # noqa: E402
import sector_link_lists as lists  # noqa: E402

import parallel  # noqa: E402
from tess import sector_link  # noqa: E402

OUT = HERE / "one-sector-set"
LEAD = ("323", "169")
BODIES = ("84922 (2003 VS2)", "19521 Chaos (1998 WH24)", "470443 (2007 XV50)", "757460 (2003 UP292)")
FAINT = BODIES[3]
KNOWN = {"ccd3": "blind-s19-ccd3", "ccd4": "blind-s19-ccd", "45": "sector-45"}
TABLES = {"ccd3": "blind-s19-ccd3", "ccd4": "blind-s19-ccd4", "45": "sector-45"}
CLOSE = 2.0  # pixels from a body to its peak
INVERSE = np.linspace(1 / sector_link.FAR, 1 / sector_link.NEAR, 1001)
SHARES = np.linspace(-0.98, 0.98, 29)  # radial speed over the escape speed
NEARLY = 9.0  # chi-square of the fast form under which the linker is asked
STEP = 16  # pixels between the places of a CCD that are tried for its cover
SIDE = 2048
NULLS = 200
EVERY = 12  # one planted error in so many
PLANTED = 836  # 38 test bodies with 22 errors each

Row = dict[str, str]


class Nodes(NamedTuple):
    """Orbits through a peak that repeat its motion: 1 / distance and radial speed, the place in sector 19 on a plane in
    arcsec, the motion there, and how both change with an error of the motion in sector 45."""

    x: np.ndarray
    place: np.ndarray
    rate: np.ndarray
    place_by: np.ndarray
    rate_by: np.ndarray
    base: np.ndarray  # the direction of the plane's origin
    r: np.ndarray  # place and velocity in sector 45, and how the velocity changes with an error of the motion there
    v: np.ndarray
    by: np.ndarray

    def allowed(self, e: np.ndarray) -> np.ndarray:
        """Whether each orbit stays within the limits of the linker with each error e, [node, place, axis]."""
        speed = self.v[:, None] + np.einsum("nij,npj->npi", self.by, e)
        return np.asarray(sector_link.allowed(np.broadcast_to(self.r[:, None], speed.shape), speed))


def aimed(line: np.ndarray, rate: np.ndarray, x: np.ndarray, sector: sector_link.Sector) -> tuple[Any, Any, Any]:
    """Place and velocity in sector 45 with the mean motion `rate`, at the distances and radial speeds of x, and the
    change of the velocity with the motion, [orbit, axis, component]."""
    frame = np.stack(sector_link.frame(line), -1)
    near = 1 / x[:, 0]
    r = sector.observer[sector.middle] + near[:, None] * line

    def moves(v: np.ndarray) -> np.ndarray:
        return sector_link.motion(sector_link.seen(r, v, sector, near), sector)

    v, step = x[:, 1:] * line, 1e-4
    here = moves(v)
    slope = np.stack([(moves(v + step * frame[:, k]) - here) / step for k in (0, 1)], -1)
    by = frame @ np.linalg.inv(slope)
    # the motion is linear in the velocity to a few parts in a thousand, so two more steps with one slope end it
    for _ in range(2):
        v = v + (by @ (rate - here)[..., None])[..., 0]
        here = moves(v)
    return r, v + (by @ (rate - here)[..., None])[..., 0], by


def then(r: np.ndarray, v: np.ndarray, near: np.ndarray, held: tuple[Any, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Direction and mean motion in sector 19 of bodies that sector 45 sees at r with velocity v."""
    first, second = held
    dt = first.times[first.middle] - second.times[second.middle]
    away = near
    for _ in range(3):
        back, speed = sector_link.propagate(r, v, dt - (away - near) / sector_link.LIGHT)
        line = back - first.observer[first.middle]
        away = np.linalg.norm(line, axis=-1)
    return line / away[:, None], sector_link.motion(sector_link.seen(back, speed, first, away), first)


def plane(lines: np.ndarray, base: np.ndarray) -> np.ndarray:
    east, north = sector_link.frame(base)
    depth = lines @ base
    out = np.stack([lines @ east / depth, lines @ north / depth], -1) * sector_link.AS
    return np.where(depth[..., None] > 0.5, out, np.inf)


def nodes(line: np.ndarray, rate: np.ndarray, held: tuple[Any, Any]) -> Nodes:
    inverse, share = (v.ravel() for v in np.meshgrid(INVERSE, SHARES, indexing="ij"))
    x = np.stack([inverse, share * np.sqrt(2 * sector_link.GM * inverse)], -1)
    with np.errstate(all="ignore"):
        r, v, by = aimed(line, rate, x, held[1])
        # an orbit beyond the limits by its velocity alone may come under them with an error of the motion
        good = sector_link.allowed(r, v)
        for k in range(24):
            turn = (1 + k // 8) * control.HAN * np.array([np.cos(k * np.pi / 4), np.sin(k * np.pi / 4)])
            good |= sector_link.allowed(r, v + by @ turn)
        if not good.any():
            raise SystemExit("no allowed orbit has this motion")
        x, r, v, by = x[good], r[good], v[good], by[good]
        found = [then(r, v + by @ e, 1 / x[:, 0], held) for e in np.vstack([[0.0, 0.0], np.eye(2)])]
    base = found[0][0].mean(0)
    base = base / np.linalg.norm(base)
    spots, rates = [plane(f[0], base) for f in found], [f[1] for f in found]
    slopes = [np.stack([w[k] - w[0] for k in (1, 2)], -1) for w in (spots, rates)]
    return Nodes(x, spots[0], rates[0], slopes[0], slopes[1], base, r, v, by)


def errors(n: Nodes, spots: np.ndarray) -> np.ndarray:
    """The error of the motion that takes each node to each place: [node, place, axis]."""
    back = np.linalg.inv(n.place_by)
    gap = spots[None] - n.place[:, None]
    return np.einsum("nij,npj->npi", back, gap)


def least(n: Nodes, lines: np.ndarray, rates: np.ndarray | None = None) -> np.ndarray:
    """Least chi-square of each place over the nodes: that of the motion in sector 45, and with `rates` that of both."""
    spots = plane(lines, n.base)
    out = np.full(len(lines), np.inf)
    for i in range(0, len(lines), 512):
        e = errors(n, spots[i : i + 512])
        with np.errstate(all="ignore"):
            chi = np.where(n.allowed(e), (e * e).sum(-1), np.inf)
        if rates is not None:
            miss = n.rate[:, None] + np.einsum("nij,npj->npi", n.rate_by, e) - rates[None, i : i + 512]
            chi = chi + (miss * miss).sum(-1)
        out[i : i + 512] = np.where(np.isnan(chi), np.inf, chi).min(0) / control.HAN**2
    return out


def sectors() -> tuple[Any, Any]:
    held = lists.observer()
    return held["19"], held["45"]


def peaks(where: str, name: str) -> list[Row]:
    rows = [r for r in control.table(HERE / TABLES[where] / "V4" / f"peaks-{name}.tsv.gz") if r["statistic"] == "snr"]
    return sorted(rows, key=lambda r: -float(r["value"]))


def sky19(ccd: str, columns: np.ndarray, rows: np.ndarray) -> np.ndarray:
    """Directions of pixels of a CCD of sector 19, by a polynomial of degree 5 through the places of its lists."""
    listed = [r for r in control.table(lists.FIRST) if r["field"] == ccd]
    at = np.array([[float(r["column"]), float(r["row"])] for r in listed])
    line = control.unit(*(np.array([float(r[k]) for r in listed]) for k in ("ra", "dec")))

    def terms(c: np.ndarray, d: np.ndarray) -> np.ndarray:
        x, y = c / 1024 - 1, d / 1024 - 1
        return np.stack([x**i * y**j for i in range(6) for j in range(6 - i)], -1)

    fit, *_ = np.linalg.lstsq(terms(*at.T), line, rcond=None)
    out = terms(np.asarray(columns, float), np.asarray(rows, float)) @ fit
    return np.asarray(out / np.linalg.norm(out, axis=-1, keepdims=True))


def of_peaks(rows: list[Row], where: str) -> tuple[np.ndarray, np.ndarray]:
    """Directions and motions of peaks of a table."""
    held = sectors()
    column, row = (np.array([float(r[k]) for r in rows]) for k in ("column", "row"))
    if where == "45":
        world = lists.header(lists.OUT / "wcs.txt").all_pix2world(np.stack([column, row], 1), 1)
        line = control.unit(world[:, 0], world[:, 1])
    else:
        line = sky19(where, column, row)
    speed = np.array([[float(r[k]) for k in ("v_east_au_day", "v_north_au_day")] for r in rows])
    sector = held[1] if where == "45" else held[0]
    return line, control.trial_motion(line, np.array([float(r["delta_au"]) for r in rows]), speed, sector)


def on_ccd(n: Nodes, ccd: str) -> float:
    """The share of the orbits allowed with the measured motion itself whose place lies between the corners of a CCD."""
    corners = plane(sky19(ccd, np.array([45, 45, 2092, 2092]), np.array([1, 2048, 2048, 1])), n.base)
    side = np.roll(corners, -1, 0) - corners
    gap = n.place[:, None] - corners
    turn = side[:, 0] * gap[..., 1] - side[:, 1] * gap[..., 0]
    held = n.allowed(np.zeros((len(n.x), 1, 2)))[:, 0]
    return float(((turn > 0).all(1) | (turn < 0).all(1))[held].mean()) if held.any() else 0.0


def nameless(ccd: str, rows: list[Row]) -> list[Row]:
    """The peaks that lie on no catalogued body, whose own links would stand for no chance."""
    bodies = np.array(
        [[float(r[k]) for k in ("column", "row")] for r in control.table(HERE / KNOWN[ccd] / "known-bodies.tsv")]
    )
    at = np.array([[float(r[k]) for k in ("column", "row")] for r in rows])
    free = np.linalg.norm(at[:, None] - bodies, axis=-1).min(1) > CLOSE
    return [r for r, f in zip(rows, free, strict=True) if f]


def body_row(name: str, where: str) -> Row:
    return next(r for r in control.table(HERE / KNOWN[where] / "known-bodies.tsv") if r["name"] == name)


def true_line(r: Row) -> np.ndarray:
    return control.unit(np.array([float(r["ra_deg"])]), np.array([float(r["dec_deg"])]))[0]


def peak_of(name: str, where: str) -> tuple[Row, int]:
    body = body_row(name, where)
    at = np.array([float(body["column"]), float(body["row"])])
    for k, r in enumerate(peaks(where, "forward")):
        if np.hypot(*(np.array([float(r["column"]), float(r["row"])]) - at)) <= CLOSE:
            return r, k + 1
    raise SystemExit(f"no peak of {name} in {where}")


def true_motions(name: str, ccd: str) -> np.ndarray:
    """The motions of a body in both sectors, from the orbit through its places at JPL."""
    held = sectors()
    a, b = body_row(name, ccd), body_row(name, "45")
    u = np.stack([true_line(a), true_line(b)])[None]
    near, far = float(a["delta_au"]), float(b["delta_au"])
    dt = held[1].times[2] - held[0].times[2]
    moved = held[1].observer[2] - held[0].observer[2]
    x = np.array([[1 / near, (far - near + (u[0].sum(0) @ moved) / 2) / dt]])
    return np.asarray(sector_link.motions(x, u, held)[0])


def planted(task: tuple[np.ndarray, np.ndarray, np.ndarray]) -> float:
    """Chi-square of the true place in sector 19 for one body with one planted error in sector 45."""
    line, rate, truth = task
    return float(least(nodes(line, rate, sectors()), truth[None])[0])


def synthetic() -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Each test body of sector-linking/, carried to sector 45 on its orbit, with planted errors of place and motion."""
    names, lines, _ = control.known()
    first, second = sectors()
    x = control.true_orbit("20")
    near = 1 / x[:, 0]
    both = control.sectors()["19"], control.sectors()["20"]
    r, v, *_ = sector_link.orbit(x, lines[:, :2], both)
    gone = second.times[2] - first.times[2]
    away = near
    for _ in range(3):
        place, speed = sector_link.propagate(r, v, gone - (away - near) / sector_link.LIGHT)
        line = place - second.observer[2]
        away = np.linalg.norm(line, axis=-1)
    line = line / away[:, None]
    rate = sector_link.motion(sector_link.seen(place, speed, second, away), second)
    slips = control.planted()[::EVERY]
    within = np.mod(np.arange(len(slips))[:, None] * control.EVEN, 1.0)[:, :2] - 0.5
    out = []
    for k in range(len(names)):
        moved = control.moved(np.broadcast_to(line[k], (len(slips), 3)), (slips[:, :2] + within) * control.PIXEL)
        out += [(moved[j], rate[k] + slips[j, 2:], lines[k, 0]) for j in range(len(slips))]
    return out


def bodies_stage() -> None:
    held, rows = sectors(), []
    for name in BODIES:
        ccd = "ccd3" if name == BODIES[2] else "ccd4"
        found, rank = peak_of(name, "45")
        line, rate = of_peaks([found], "45")
        n = nodes(line[0], rate[0], held)
        first, _ = peak_of(name, ccd)
        line19, rate19 = of_peaks([first], ccd)
        true = true_motions(name, ccd)
        slip = np.concatenate([rate19[0], rate[0]]) - true
        entry = {"body": name, "rank45": rank, "score45": found["value"], "score19": first["value"]}
        entry |= {"chi_true_place": f"{least(n, true_line(body_row(name, ccd))[None])[0]:.3f}"}
        entry |= {k: f"{s:.3f}" for k, s in zip(("east19", "north19", "east45", "north45"), slip, strict=True)}
        fast = least(n, line19, rate19)[0]
        both = np.stack([line19[0], line[0]])[None], np.concatenate([rate19[0], rate[0]])[None]
        with np.errstate(all="ignore"):
            exact = sector_link.link(*both, control.HAN, held, 100.0)[0][0]
        rows.append(entry | {"chi_fast": f"{fast:.3f}", "chi_linker": f"{exact:.3f}"})
        print(rows[-1], flush=True)
    write("bodies.tsv", rows)
    chi = parallel.ordered_map(planted, synthetic(), min_items=2)
    write("planted.tsv", [{"chi_true_place": f"{c:.3f}"} for c in chi])
    print(f"{len(chi)} planted, {np.mean(np.array(chi) < control.LEVEL):.3f} under {control.LEVEL}")


def write(name: str, rows: list[dict[str, Any]]) -> None:
    OUT.mkdir(exist_ok=True)
    control.write(OUT / name, rows)


def joined(row: Row) -> dict[str, Any]:
    """The cover of a peak of sector 45 on the CCDs of sector 19, and its links to their tables of peaks."""
    held = sectors()
    line, rate = of_peaks([row], "45")
    n = nodes(line[0], rate[0], held)
    axis = np.arange(STEP / 2, SIDE, STEP)
    columns, rows = (v.ravel() for v in np.meshgrid(axis, axis, indexing="ij"))
    out: dict[str, Any] = {"column": row["column"], "row": row["row"], "value": row["value"]}
    out["delta_au"] = row["delta_au"]
    for ccd in lists.CCDS:
        chi = least(n, sky19(ccd, columns + 45.0, rows + 1.0))
        out[f"cover_{ccd}"], out[f"on_{ccd}"] = f"{np.mean(chi < control.LEVEL):.4f}", f"{on_ccd(n, ccd):.4f}"
        for name in ("forward", "reverse"):
            listed = nameless(ccd, peaks(ccd, name))
            lines, rates = of_peaks(listed, ccd)
            near = np.flatnonzero(least(n, lines, rates) < NEARLY)
            chi = np.full(len(near), np.inf)
            if len(near):
                u = np.stack([lines[near], np.broadcast_to(line, (len(near), 3))], 1)
                v = np.concatenate([rates[near], np.broadcast_to(rate, (len(near), 2))], 1)
                with np.errstate(all="ignore"):
                    chi = sector_link.link(u, v, control.HAN, held, control.LEVEL)[0]
            hits = near[chi < control.LEVEL]
            best = listed[hits[0]] if len(hits) else None
            out[f"links_{ccd}_{name}"] = len(hits)
            out[f"best_{ccd}_{name}"] = best["value"] if best else "-"
            out[f"at_{ccd}_{name}"] = f"{best['column']},{best['row']}" if best else "-"
    out["nodes"] = len(n.x)
    out["near_au"], out["far_au"] = (f"{1 / f(n.x[:, 0]):.1f}" for f in (np.max, np.min))
    return out


def lead_stage() -> None:
    (row,) = [r for r in peaks("45", "forward") if (r["column"], r["row"]) == LEAD]
    entry = joined(row)
    write("lead.tsv", [entry])
    print(entry)


def nulls_stage() -> None:
    rows = peaks("45", "reverse")[:NULLS]
    write("nulls.tsv", parallel.ordered_map(joined, rows, min_items=2))
    print(len(rows), "reversed peaks")


def best_of(r: Row, name: str) -> float:
    """The highest linked peak of a pass on either CCD; -inf without a link."""
    return max((float(v) for c in lists.CCDS if (v := r[f"best_{c}_{name}"]) != "-"), default=-np.inf)


def held_by(r: Row) -> float:
    return sum(float(r[f"on_{c}"]) for c in lists.CCDS)


def reading() -> str:
    bodies, chi = (
        control.table(OUT / "bodies.tsv"),
        [float(r["chi_true_place"]) for r in control.table(OUT / "planted.tsv")],
    )
    if len(bodies) != len(BODIES) or len(chi) != PLANTED or not np.isfinite(chi).all():
        raise SystemExit("the tables of the bodies are not whole")
    parts = ("east19", "north19", "east45", "north45")
    text = [
        "true place in sector 19 of a known body, chi-square of the motion in sector 45; "
        f"in the set under {control.LEVEL:g}"
    ]
    for r in bodies:
        slips = ", ".join(f"{k} {float(r[k]):+.2f}" for k in parts)
        text.append(
            f"  {r['body']}: {float(r['chi_true_place']):.2f}; errors of motion, arcsec a day: {slips}; "
            f"with its own peak {float(r['chi_fast']):.2f} here and {float(r['chi_linker']):.2f} by the linker"
        )
    inside = sum(c < control.LEVEL for c in chi)
    text.append(
        f"planted errors on test bodies: {inside} of {len(chi)} true places in the set, {inside / len(chi):.3f}"
    )
    (lead,), nulls = control.table(OUT / "lead.tsv"), control.table(OUT / "nulls.tsv")
    if len(nulls) != NULLS:
        raise SystemExit(f"{len(nulls)} of {NULLS} reversed peaks")
    text.append(
        f"the peak ({', '.join(LEAD)}), score {float(lead['value']):.2f}: "
        f"orbits from {lead['near_au']} to {lead['far_au']} au"
    )
    for c in lists.CCDS:
        text.append(
            f"  {c}: {float(lead[f'on_{c}']):.3f} of the orbits lie on it, the set covers "
            f"{float(lead[f'cover_{c}']):.3f} of it; links {lead[f'links_{c}_forward']} forward, "
            f"best {lead[f'best_{c}_forward']} at ({lead[f'at_{c}_forward']}), and "
            f"{lead[f'links_{c}_reverse']} reversed, best {lead[f'best_{c}_reverse']}"
        )
    like = [r for r in nulls if held_by(r) >= held_by(lead) / 2]
    text.append(
        f"  {len(like)} of {len(nulls)} reversed peaks of sector 45 have half as many of their orbits there or more"
    )
    if held_by(lead) > 0 and like:
        for name in ("forward", "reverse"):
            as_high = sum(best_of(r, name) >= best_of(lead, name) for r in like)
            share = (1 + as_high) / (1 + len(like))
            text.append(
                f"  best {name} link {best_of(lead, name):.2f}: as high for {share:.3f} of them, the lead counted"
            )
    return "\n".join(text) + "\n"


def report(check: bool) -> int:
    text, path = reading(), OUT / "reading.txt"
    if check:
        same = path.read_text() == text
        print("the retained text" if same else "NOT the retained text")
        return int(not same)
    path.write_text(text)
    print(text, end="")
    return 0


def main(argv: list[str]) -> int:
    if argv in (["report"], ["report", "--check"]):
        return report(len(argv) == 2)
    stages = {"bodies": bodies_stage, "lead": lead_stage, "nulls": nulls_stage}
    if len(argv) == 1 and argv[0] in stages:
        stages[argv[0]]()
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
