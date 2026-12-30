"""What the retained tables say of the two leads of the sector 45 search, of its false peaks and of its faintest pair.

Usage: second_sector_leads.py report [--check]

Every number is exploratory: no record fixed it before the lists were read. report writes sector-45/leads.txt, or with
--check compares it. It holds, for the peak at (323, 169), the count expected by chance above it by the length of the
fitted tail, the nearest bright star on its path beside the same for other peaks, and the place its orbit gives in
sector 19; the peaks above the threshold of their own distance shell; the ZTF stack along the other lead; the distance
of longer lists of peaks from bright stars; and the link of 2003 UP292, a fainter body that both sectors show.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.stats import mannwhitneyu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import second_sector_search_read as read  # noqa: E402
import sector_link_control as control  # noqa: E402
import sector_link_lists as lists  # noqa: E402

from tess import sector_link  # noqa: E402

TEXT = lists.OUT / "leads.txt"
ZTF = HERE / "ztf-second-stage"
LEAD, PLACE = ("323", "169"), "ccd4-029"
TAILS = (50, 100, 200, 400)
APART, NAMED = 20.0, (20, 64, 150)
EVERY = 64  # one forward peak in so many gives the usual distance of a path from a star
FACTORS, SPEEDS = (0.8, 1.0, 1.25), (-0.7, 0.0, 0.7)  # of the trial distance, and of the escape speed along the line


def peaks(path: Path) -> list[dict[str, str]]:
    return sorted((r for r in control.table(path) if r["statistic"] == "snr"), key=lambda r: -float(r["value"]))


def place(r: dict[str, str]) -> tuple[float, float]:
    return float(r["column"]), float(r["row"])


def expected(values: list[float], score: float, count: int) -> float:
    """Peaks expected above score from an exponential tail fitted to the count highest values."""
    floor = values[count]
    return count * math.exp(-(score - floor) / statistics.fmean(v - floor for v in values[:count]))


def apart(rows: list[dict[str, str]], count: int) -> np.ndarray:
    """The highest places, none within APART px of a higher one, so that one residual counts once."""
    out: list[tuple[float, float]] = []
    for r in rows:
        p = place(r)
        if all(math.dist(p, q) >= APART for q in out):
            out.append(p)
        if len(out) == count:
            break
    return np.array(out)


class Orbit:
    """A peak as a body on a straight line at its trial distance, seen from TESS."""

    def __init__(self, r: dict[str, str]) -> None:
        held = json.loads((lists.OUT / "field.json").read_text())
        self.times, self.tess = np.array(held["times"]), CubicSpline(held["times"], np.array(held["tess"]))
        self.wcs, self.delta = lists.header(lists.OUT / "wcs.txt"), float(r["delta_au"])
        ra, dec = self.wcs.all_pix2world([place(r)], 1)[0]
        self.line = control.unit(np.array([ra]), np.array([dec]))[0]
        east, north = sector_link.frame(self.line)
        self.speed = float(r["v_east_au_day"]) * east + float(r["v_north_au_day"]) * north

    def path(self) -> np.ndarray:
        """Its places on the CCD, four a day."""
        t = np.linspace(self.times[0], self.times[-1], 101)
        away = (
            self.tess(self.times[2]) + self.delta * self.line + np.outer(t - self.times[2], self.speed) - self.tess(t)
        )
        return np.asarray(self.wcs.all_world2pix(np.stack(sky(away), 1), 1))

    def before(self, factor: float, along: float) -> np.ndarray:
        """Its direction from TESS at the middle of sector 19, for a share of the distance and of the escape speed."""
        r = self.tess(self.times[2]) + factor * self.delta * self.line
        v = self.speed + along * math.sqrt(2 * sector_link.GM / (factor * self.delta)) * self.line
        held = lists.observer()["19"]
        then, _ = sector_link.propagate(r[None], v[None], np.array([held.times[2] - self.times[2]]))
        return np.asarray(then[0] - held.observer[2])


def sky(away: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    unit = away / np.linalg.norm(away, axis=-1, keepdims=True)
    return np.degrees(np.arctan2(unit[..., 1], unit[..., 0])) % 360, np.degrees(np.arcsin(unit[..., 2]))


def sector19_pixels(rows: list[dict[str, str]], ra: np.ndarray, dec: np.ndarray) -> np.ndarray:
    """Pixels of a CCD of sector 19 from the sky, by a polynomial of degree 4 through the places of its own list."""
    known = np.array([(float(r["ra"]), float(r["dec"])) for r in rows])
    middle = known.mean(0)

    def terms(at: np.ndarray) -> np.ndarray:
        x, y = (at - middle).T
        return np.stack([x**i * y**j for i in range(5) for j in range(5 - i)], 1)

    fit = np.linalg.lstsq(terms(known), np.array([place(r) for r in rows]), rcond=None)[0]
    return np.asarray(terms(np.stack([ra, dec], 1)) @ fit)


def inside(p: tuple[float, float], corners: np.ndarray) -> bool:
    """Whether p lies in the smallest box of columns and rows about corners."""
    return all(corners[:, k].min() <= p[k] <= corners[:, k].max() for k in (0, 1))


def faint_pair(name: str, listed: list[dict[str, str]]) -> str:
    """The link of the peaks that a catalogued body gives in both sectors, wherever they rank."""
    wcs, found = lists.header(lists.OUT / "wcs.txt"), []
    for folder, known in (("blind-s19-ccd4", "blind-s19-ccd"), ("sector-45", "sector-45")):
        body = next(r for r in control.table(HERE / known / "known-bodies.tsv") if r["name"] == name)
        rows = peaks(HERE / folder / "V4" / "peaks-forward.tsv.gz")
        rank = next(k for k, r in enumerate(rows) if math.dist(place(r), place(body)) <= read.CLOSE)
        found.append((rank + 1, rows[rank]))
    (rank19, r19), (rank45, r45) = found
    first = next(r for r in listed if place(r) == place(r19) and r["pass"] == "forward")
    ra, dec = wcs.all_pix2world([place(r45)], 1)[0]
    held = lists.observer()
    a = lists.lines_and_rates([first], held["19"])
    b = lists.lines_and_rates([{**r45, "ra": str(ra), "dec": str(dec)}], held["45"])
    u, v = np.stack([a[0], b[0]], 1), np.concatenate([a[1], b[1]], 1)
    with np.errstate(all="ignore"):
        chi = sector_link.link(u, v, control.HAN, (held["19"], held["45"]), 100.0)[0][0]
    return (
        f"{name}: rank {rank19} of CCD 4 at {float(r19['value']):.2f}, rank {rank45} of sector 45 at "
        f"{float(r45['value']):.2f}; chi-square {chi:.1f} at the published scatter, linked under {control.LEVEL:g}"
    )


def report_text() -> str:
    forward, reverse = peaks(read.FORWARD), peaks(read.PEAKS)
    lead = next(r for r in forward if (r["column"], r["row"]) == LEAD)
    values = [float(r["value"]) for r in reverse]
    stars = np.array([place(r) for r in control.table(read.STARS)])
    lines = [f"the peak at ({', '.join(LEAD)}), score {float(lead['value']):.3f}"]
    tails = ", ".join(f"{expected(values, float(lead['value']), k):.2f} from {k}" for k in TAILS)
    lines.append(f"  reversed peaks expected as high, by the number of peaks fitted: {tails}")
    paths = {
        n: [read.nearest(stars, Orbit(r).path()).min() for r in rows]
        for n, rows in (("lead", [lead]), ("others", forward[::EVERY]))
    }
    share = statistics.fmean(d <= paths["lead"][0] for d in paths["others"])
    lines.append(
        f"  its path passes {paths['lead'][0]:.2f} px from a star of G under 10; "
        f"{share:.2f} of {len(paths['others'])} other forward peaks pass as near"
    )
    listed = [r for r in control.table(lists.FIRST) if r["field"] == "ccd4"]
    orbit = Orbit(lead)
    ra, dec = sky(np.array([orbit.before(f, s) for f in FACTORS for s in SPEEDS]))
    was = sector19_pixels(listed, ra, dec)
    span = [f"{was[:, k].min():.0f} to {was[:, k].max():.0f}" for k in (0, 1)]
    middle = sector19_pixels(listed, *sky(orbit.before(1.0, 0.0)[None]))[0]
    lines.append(
        f"  its orbit gives column {middle[0]:.0f}, row {middle[1]:.0f} on CCD 4 of sector 19; at 0.8 to 1.25 of the "
        f"distance and radial speeds to 0.7 of escape, columns {span[0]}, rows {span[1]}"
    )
    near = min((r for r in listed if r["pass"] == "forward"), key=lambda r: math.dist(place(r), middle))
    lines.append(
        f"  nearest forward peak of that list: ({near['column']}, {near['row']}), score {float(near['value']):.2f}, "
        f"{math.dist(place(near), middle):.0f} px off, not linked; the list ends at "
        f"{min(float(r['value']) for r in listed if r['pass'] == 'forward'):.2f}"
    )
    box = [r for r in peaks(HERE / "blind-s19-ccd4" / "V4" / "peaks-forward.tsv.gz") if inside(place(r), was)]
    best = ", ".join(f"({r['column']}, {r['row']}) {float(r['value']):.2f}" for r in box[:1])
    lines.append(
        f"  whole table of forward peaks inside those columns and rows: {len(box)}, the highest {best or 'none'}"
    )
    nulls = [
        r for r in control.table(ZTF / "places-nulls.tsv.gz") if r["place"] == PLACE and float(r["coverage"]) >= 0.5
    ]
    scores = [float(r["largest_S"]) for r in nulls]
    target = float(next(r for r in control.table(ZTF / "places-targets.tsv") if r["place"] == PLACE)["largest_S"])
    sd = (target - statistics.fmean(scores)) / statistics.stdev(scores)
    lines.append(f"the pair (827, 446) and (714, 978): its first peak is place {PLACE} of the ZTF stacks")
    lines.append(f"  S {target:.3f} on its track, {sd:+.2f} sd from the mean of its {len(scores)} null cells")
    bars = {r["shell"]: float(r["R_s"]) for r in control.table(read.TABLES / "thresholds.tsv")}
    shells = [r for r in peaks(read.TABLES / "peaks-shells-forward.tsv.gz") if float(r["value"]) > bars[r["shell"]]]
    whole = [place(r) for r in forward if float(r["value"]) > bars["all"]]
    extra = [r for r in shells if all(math.dist(place(r), p) >= APART for p in whole)]
    named = ", ".join(f"({r['column']}, {r['row']}) {float(r['value']):.2f} in shell {r['shell']}" for r in extra)
    lines.append(f"peaks over the threshold of their own shell and not over that of all: {named or 'none'}")
    axis = [np.arange(low + read.STEP / 2, high, read.STEP) for low, high in read.AREA]
    base = read.nearest(stars, np.stack(np.meshgrid(*axis, indexing="ij"), -1).reshape(-1, 2))
    lines.append(f"places at least {APART:g} px apart and stars of G under 10; grid median {np.median(base):.1f} px")
    for name, rows in (("reversed", reverse), ("forward", forward)):
        for count in NAMED:
            far = read.nearest(stars, apart(rows, count))
            p = mannwhitneyu(far, base, alternative="less").pvalue
            lines.append(f"  {name}, {count} highest: median {np.median(far):.1f} px, rank-sum p {p:.1g}")
    lines.append(faint_pair("757460 (2003 UP292)", listed))
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if argv == ["report"]:
        TEXT.write_text(report_text(), encoding="utf-8")
        print(TEXT.read_text(encoding="utf-8"), end="")
        return 0
    if argv == ["report", "--check"]:
        if TEXT.read_text(encoding="utf-8") != report_text():
            raise SystemExit(f"{TEXT.name} differs from what the tables give")
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
