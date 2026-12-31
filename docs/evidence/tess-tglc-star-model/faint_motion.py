"""How wrong the search is about the motion of a faint body: bodies planted in the real images, by score.

Usage: faint_motion.py plant SECTOR BINNED STAGE2 WORK [CORES]
       faint_motion.py collect WORK
       faint_motion.py moving SECTOR BINNED STAGE2 WORK [CORES]
       faint_motion.py gather WORK
       faint_motion.py report [--check]

plant    16 bodies in each core of 256 px, searched as the forward pass of V4 was, one core after another; WORK keeps
         the peak tables. CORES is a list like 0,0;3,5; without it the 32 cores i, j with an even sum
collect  the peak nearest each body within CLOSE pixels and the error of its mean motion; faint-motion/SECTOR.tsv
moving   the same with bodies between the centers of pixels and at orbital speed, and the score surface of each found
         one of score 5 to 6.5; one file a core in WORK
gather   those files; faint-motion/moving-SECTOR.tsv and surfaces-SECTOR.json
report   the errors by score, and the losses of the pairs of peak-trace/ beside those of the planted bodies

Bodies lie 64 px apart at the distances and rows of factors of a Latin square; no random number is drawn. Those of
plant rest on the centers of pixels and have no motion but the view from TESS. The records are
PREDICTIONS-faint-motion.md, PREDICTIONS-score-surface.md and PREDICTIONS-moving-bodies.md.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_search_ccd as ccd  # noqa: E402
import one_sector_set as one  # noqa: E402
import peak_trace  # noqa: E402
import sector_link_control as control  # noqa: E402

import parallel  # noqa: E402

OUT = HERE / "faint-motion"
FACTORS = (0.55, 0.65, 0.75, 0.9)  # of 0.91 e/s
DISTANCES = (28.0, 45.0, 60.0, 80.0)  # the first inside the 30 au where the trials begin, as 2003 UP292 is
FIRST, STEP = 32, 64  # pixels of the first body in a core and between two
CLOSE = 2.0
NAMES = {"19": "ccd4", "45": "45"}
EVERY = [(i, j) for j in range(8) for i in range(8) if (i + j) % 2 == 0]
LEAST, MISS = 5.0, 2.8  # the least score of a peak; the error of 2003 UP292 in arcsec a day
BINS = ((5.0, 5.5), (5.5, 6.5), (6.5, 7.5), (7.5, 9.0), (9.0, 20.0))
FOUND = ("score", "found_au", "d_column", "d_row", "d_east", "d_north", "orbit1", "orbit2")

SCORES = {"19": (5.5, 6.5), "45": (5.0, 6.5)}  # of the bodies whose surfaces are kept, about those of 2003 UP292
FIRST_REACH = 6  # arcsec a day, how far the surfaces of the bodies at rest went

Site = tuple[float, float, float, float]


def sites_of(i: int, j: int, c0: int, r0: int) -> list[Site]:
    """Raw column and row at the middle time, factor and distance of the bodies of one core."""
    out: list[Site] = []
    for b in range(4):
        for a in range(4):
            factor, distance = FACTORS[(a + b + i) % 4], DISTANCES[(a + 2 * b + j) % 4]
            out.append((i * ccd.CORE + FIRST + STEP * a + c0, j * ccd.CORE + FIRST + STEP * b + r0, factor, distance))
    return out


def around(i: int, j: int, c0: int, r0: int) -> list[Site]:
    """The bodies of a core and of the cores beside it, whose light its margins hold."""
    near = [(p, q) for q in range(j - 1, j + 2) for p in range(i - 1, i + 2) if 0 <= p < 8 and 0 <= q < 8]
    return [s for p, q in near for s in sites_of(p, q, c0, r0)]


def spread(i: int, j: int) -> np.ndarray:
    """Three numbers in 0 to 1 for each body of a core, evenly spread over all bodies of a CCD."""
    return np.asarray(np.mod((np.arange(16) + 16 * (8 * j + i) + 1)[:, None] * control.EVEN[:3], 1.0))


def moving_sites(i: int, j: int, c0: int, r0: int) -> dict[Site, float]:
    """The bodies of a core off the centers of their pixels, each with its eastward motion in arcsec a day: 0.8 to 1.1
    of the speed of a circular orbit, along an ecliptic that runs close to east here."""
    out = {}
    for (column, row, factor, distance), (x, y, z) in zip(sites_of(i, j, c0, r0), spread(i, j), strict=True):
        rate = (0.8 + 0.3 * z) * np.sqrt(peak_trace.sector_link.GM / distance) / distance * peak_trace.sector_link.AS
        out[round(column + x - 0.5, 4), round(row + y - 0.5, 4), factor, distance] = float(rate)
    return out


def matched(site: Site, speed: float, listed: list[dict[str, str]], where: str, held: Any) -> dict[str, Any]:
    """A planted body with the highest peak within CLOSE pixels of it, and the errors of the place and the motion."""
    column, row, factor, distance = site
    entry: dict[str, Any] = {"column": column, "row": row, "factor": factor, "delta_au": distance}
    spots = np.array([[float(r["column"]), float(r["row"])] for r in listed]).reshape(-1, 2)
    near = np.flatnonzero(np.linalg.norm(spots - [column, row], axis=1) <= CLOSE)
    if not len(near):
        return entry | dict.fromkeys(FOUND, "-")
    best = max((listed[k] for k in near), key=lambda r: float(r["value"]))
    rate = one.of_peaks([best], where)[1][0]
    line = one.of_peaks([{**best, "column": str(column), "row": str(row)}], where)[0]
    slip = rate - control.trial_motion(line, np.array([distance]), np.array([[speed, 0.0]]), held)[0]
    values: tuple[Any, ...] = (best["value"], best["delta_au"])
    values += (round(int(best["column"]) - column, 4), round(int(best["row"]) - row, 4))
    values += (f"{slip[0]:.3f}", f"{slip[1]:.3f}", best["orbit1"], best["orbit2"])
    return entry | dict(zip(FOUND, values, strict=True))


def peaks_of(path: Path) -> list[dict[str, str]]:
    return [r for r in control.table(path) if r["statistic"] == "snr" and float(r["value"]) >= LEAST]


def moving(sector: str, binned: Path, stage2: Path, work: Path, cores: list[tuple[int, int]]) -> None:
    aim(sector)
    work.mkdir(parents=True, exist_ok=True)
    where, kappa, held = NAMES[sector], peak_trace.huber_kappa(), dict(zip(NAMES, one.sectors(), strict=True))
    for i, j in cores:
        path = work / f"moving-{sector}-{i}-{j}.json"
        if path.exists():
            continue
        began = time.time()
        sites: dict[Site, float] = {}
        for p in range(max(i - 1, 0), min(i + 2, 8)):
            for q in range(max(j - 1, 0), min(j + 2, 8)):
                sites |= moving_sites(p, q, 45, 1)
        rates = {(s[0], s[1]): rate for s, rate in sites.items()}
        with mock.patch.object(ccd, "grid7_injections", lambda c0, r0, sites=sites: list(sites)):
            prep = ccd.prepare_core(binned, stage2, "grid7", i, j, "stage3", "V4", batch_wcs=True, grid7_rates=rates)
        ccd.score_unit(prep, work, ["grid7"], i, j, "stage3", "V4")
        listed = peaks_of(ccd.search_folder(work, "grid7", "stage3", "V4") / f"core-{i}-{j}.tsv")
        null = peak_trace.nulls_of(prep, kappa)
        rows, surfaces = [], {}
        for site, rate in moving_sites(i, j, 45, 1).items():
            speed = float(site[3] * rate / peak_trace.sector_link.AS)
            row = matched(site, speed, listed, where, held[sector])
            rows.append(row | {"east_motion": f"{rate:.3f}"})
            if row["score"] == "-" or not SCORES[sector][0] <= float(row["score"]) < SCORES[sector][1]:
                continue
            at = round(site[0] + row["d_column"]), round(site[1] + row["d_row"])
            best, _ = peak_trace.scores_about(prep, (at[0] - prep.column0, at[1] - prep.row0), null, kappa)
            motion = peak_trace.rates_at(prep, {"column": str(at[0]), "row": str(at[1])}, where)
            face = peak_trace.squares(best, motion)
            surfaces[f"{site[0]},{site[1]}"] = face.round(2).tolist()
        path.write_text(json.dumps({"rows": rows, "surfaces": surfaces}))
        print(sector, i, j, len(surfaces), f"{time.time() - began:.0f} s", flush=True)


def gather(work: Path) -> None:
    for sector in NAMES:
        cores = [json.loads((work / f"moving-{sector}-{i}-{j}.json").read_text()) for i, j in EVERY]
        control.write(OUT / f"moving-{sector}.tsv", [r for c in cores for r in c["rows"]])
        surfaces = {k: v for c in cores for k, v in c["surfaces"].items()}
        (OUT / f"surfaces-{sector}.json").write_text(json.dumps(surfaces) + "\n")
        print(sector, sum(len(c["rows"]) for c in cores), "planted,", len(surfaces), "surfaces")


def aim(sector: str) -> None:
    ccd.set_sector(sector)
    ccd.set_camera("1")
    ccd.set_ccd("4" if sector == "19" else "3")


def plant(sector: str, binned: Path, stage2: Path, work: Path, cores: list[tuple[int, int]]) -> None:
    aim(sector)
    work.mkdir(parents=True, exist_ok=True)
    for name in ("mosaic.npy", "grids.npy", "tiles.json", "tiles", sector):
        if not (work / name).exists():
            (work / name).symlink_to((stage2 / name).resolve())
    for i, j in cores:
        if (ccd.search_folder(work, "grid7", "stage3", "V4") / f"core-{i}-{j}.tsv").exists():
            continue
        began = time.time()
        with mock.patch.object(ccd, "grid7_injections", lambda c0, r0, i=i, j=j: around(i, j, c0, r0)):
            ccd.search_cores(binned, work, ["grid7"], [(i, j)], "stage3", "V4", batch_wcs=True)
        print(f"{sector} core {i},{j}: {time.time() - began:.0f} s", flush=True)


def collect(work: Path) -> None:
    """Each planted body with the highest peak within CLOSE pixels of it, and the errors of the place and the motion."""
    held = dict(zip(NAMES, one.sectors(), strict=True))
    OUT.mkdir(exist_ok=True)
    for sector, where in NAMES.items():
        rows = []
        for i, j in EVERY:
            listed = peaks_of(work / sector / "search3-V4-grid7" / f"core-{i}-{j}.tsv")
            rows += [matched(site, 0.0, listed, where, held[sector]) for site in sites_of(i, j, 45, 1)]
        control.write(OUT / f"{sector}.tsv", rows)
        print(sector, len(rows), "planted,", sum(r["score"] != "-" for r in rows), "found")


def clipped() -> str:
    """The first comparison: sums of two losses at the true motion. The surfaces reached 6 arcsec a day, so the loss of
    a body whose peak is farther off is not known, and its share counts from none to all."""
    both = []
    for sector in NAMES:
        rows = control.table(OUT / f"surface-{sector}.tsv")
        slips = {(r["column"], r["row"]): (r["d_east"], r["d_north"]) for r in control.table(OUT / f"{sector}.tsv")}
        far = [max(abs(float(v)) for v in slips[r["column"], r["row"]]) > FIRST_REACH for r in rows]
        loss = [float(r["surface_peak"]) ** 2 - float(r["at_true_motion"]) ** 2 for r in rows]
        both.append((np.where(far, 0.0, loss), np.where(far, np.inf, loss)))
    text = ["losses of squared score at the true motions of two bodies planted at rest"]
    for r in control.table(peak_trace.OUT / "joint.tsv"):
        least, most = (np.mean(both[0][k][:, None] + both[1][k][None] >= float(r["loss"])) for k in (0, 1))
        text.append(f"  as large as that of {r['name']}, {float(r['loss']):.2f}: from {least:.4f} to {most:.4f}")
    return "\n".join(text) + "\n"


def surfaces(sector: str) -> tuple[np.ndarray, np.ndarray]:
    """The kept surfaces of a sector and the errors of motion of their peaks."""
    rows = {f"{float(r['column'])},{float(r['row'])}": r for r in control.table(OUT / f"moving-{sector}.tsv")}
    kept = json.loads((OUT / f"surfaces-{sector}.json").read_text())
    low, high = SCORES[sector]
    if set(kept) != {k for k, r in rows.items() if r["score"] != "-" and low <= float(r["score"]) < high}:
        raise SystemExit(f"the surfaces of sector {sector} are not those of its bodies")
    slips = np.array([[float(rows[k]["d_east"]), float(rows[k]["d_north"])] for k in kept])
    return np.array(list(kept.values()), float), slips


def fitted(turns: np.ndarray) -> np.ndarray:
    """The least losses of all pairs of planted bodies over orbits whose motions differ from the true one by `turns`,
    [orbit, (east19, north19, east45, north45)]: the two free numbers that the fit of a real pair has."""
    scores, tops = [], []
    for sector, k in zip(NAMES, (0, 2), strict=True):
        faces, slips = surfaces(sector)
        scores.append(
            np.stack([peak_trace.read_at(f, turns[:, k : k + 2] - s) for f, s in zip(faces, slips, strict=True)]) ** 2
        )
        tops.append(faces.max((1, 2)) ** 2)
    out = [(tops[0][a] + tops[1] - (scores[0][a] + scores[1]).max(1)) for a in range(len(tops[0]))]
    return np.concatenate(out)


def least_chi(turns: np.ndarray, first: np.ndarray, second: np.ndarray) -> np.ndarray:
    """The least chi-square of every pair of errors of motion, [body, (east, north)] in each sector, over the orbits
    whose motions differ from the true one by `turns`: a model of the linker, which refuses control.LEVEL and more."""
    gaps = [((turns[None, :, k : k + 2] - s[:, None]) ** 2).sum(-1) for s, k in ((first, 0), (second, 2))]
    return np.stack([(a + gaps[1]).min(1) for a in gaps[0]]) / control.HAN**2


def chi_of(item: tuple[np.ndarray, np.ndarray, np.ndarray]) -> np.ndarray:
    return least_chi(*item)


def refused() -> str:
    held = {s: json.loads((peak_trace.OUT / f"{s}.json").read_text()) for s in NAMES}
    slips = [surfaces(s)[1] for s in NAMES]
    (known,) = [r for r in control.table(one.OUT / "bodies.tsv") if r["body"] == one.FAINT]
    own = np.array([[float(known[k]) for k in ("east19", "north19", "east45", "north45")]])
    text = [f"least chi-square of the planted pairs at {control.HAN:g} arcsec a day over the orbits of a real pair"]
    here, there = (peak_trace.turns(name, held) for name in (one.FAINT, "pair"))
    still, mark = np.zeros((1, 2)), float(known["chi_linker"])
    tasks = [(here, *slips), (there, *slips), (here, slips[0], still), (here, still, slips[1])]
    faint, pair, first, second = parallel.ordered_map(chi_of, tasks, min_items=2)
    for name, chi in ((one.FAINT, faint), ("pair", pair)):
        line = f"  {name}: median {np.median(chi):.2f}, {np.mean(chi >= control.LEVEL):.4f} would be refused, "
        text.append(line + f"{np.mean(chi >= mark):.4f} at {mark:.2f} or more")
        if name == one.FAINT:
            text.append(
                f"    its own errors give {least_chi(here, own[:, :2], own[:, 2:])[0, 0]:.2f}, the linker {mark:.2f}; "
                f"refused by the errors of sector 19 alone {np.mean(first >= control.LEVEL):.4f}, of sector 45 "
                f"alone {np.mean(second >= control.LEVEL):.4f}"
            )
    return "\n".join(text) + "\n"


def fair() -> str:
    held = {s: json.loads((peak_trace.OUT / f"{s}.json").read_text()) for s in NAMES}
    beyond = [np.abs(surfaces(s)[1]).max(1) > peak_trace.HALF for s in NAMES]
    unread = (beyond[0][:, None] | beyond[1][None]).ravel()
    text = [
        "losses at the best orbit through both places, for pairs of planted bodies and for each real pair; "
        f"{sum(b.sum() for b in beyond)} with a peak beyond the surface, whose pairs count from none to all"
    ]
    real = control.table(peak_trace.OUT / "joint.tsv")
    losses = parallel.ordered_map(fitted, [peak_trace.turns(r["name"], held) for r in real], min_items=2)
    for r, loss in zip(real, losses, strict=True):
        large = loss >= float(r["loss"])
        text.append(
            f"  {r['name']}: {float(r['loss']):.2f}; planted median {np.median(loss):.2f}, 0.95 under "
            f"{np.quantile(loss, 0.95):.2f}, as large for {np.mean(large & ~unread):.4f} to "
            f"{np.mean(large | unread):.4f} of {len(loss)}"
        )
    return "\n".join(text) + "\n"


def seen_again() -> str:
    """How often a body passes the lead's best link in sector 19, by the brightness it was planted at, and how many of
    that brightness score near the lead in sector 45."""
    (lead,) = control.table(one.OUT / "lead.tsv")
    level = max(float(lead[f"best_{c}_forward"]) for c in ("ccd3", "ccd4") if lead[f"best_{c}_forward"] != "-")
    tables = {s: control.table(OUT / f"moving-{s}.tsv") for s in NAMES}
    text = [f"bodies of each planted brightness within 0.4 of {float(lead['value']):.2f} in sector 45, and over "]
    text[0] += f"{level:.2f} in sector 19"
    for f in FACTORS:
        first, second = (
            np.array([0.0 if r["score"] == "-" else float(r["score"]) for r in tables[s] if float(r["factor"]) == f])
            for s in NAMES
        )
        like = np.abs(second - float(lead["value"])) < 0.4
        text.append(f"  {f:g}: {like.mean():.2f} and {(first >= level).mean():.2f}")
    return "\n".join(text) + "\n"


def rms(v: np.ndarray) -> float:
    return float(np.sqrt((v * v).mean())) if v.size else float("nan")


def found(sector: str, kind: str) -> dict[str, np.ndarray]:
    rows = control.table(OUT / f"{kind}{sector}.tsv")
    if len(rows) != 16 * len(EVERY):
        raise SystemExit(f"{len(rows)} planted bodies in sector {sector}")
    names = ("delta_au", *FOUND)
    return {k: np.array([float(r[k]) for r in rows if r["score"] != "-"]) for k in names}


def reading(kind: str) -> str:
    text = ["bodies between pixels and at orbital speed" if kind else "bodies at rest on the centers of pixels"]
    for name, some in (*((f"sector {s}", (s,)) for s in NAMES), ("both sectors", tuple(NAMES))):
        held = [found(s, kind) for s in some]
        d = {k: np.concatenate([h[k] for h in held]) for k in held[0]}
        slip = np.stack([d["d_east"], d["d_north"]], 1)
        text.append(f"{name}: {len(slip)} bodies found of {16 * len(EVERY) * len(some)}")
        for low, high in BINS:
            m = (d["score"] >= low) & (d["score"] < high)
            line = f"  score {low:g} to {high:g}: {m.sum()} bodies"
            if m.any():
                worst = np.abs(slip[m]).max(1)
                line += f", rms east {rms(slip[m, 0]):.2f} north {rms(slip[m, 1]):.2f} both {rms(slip[m]):.2f}, "
                line += (
                    f"median of the larger {np.median(worst):.2f}, {np.mean(worst >= MISS):.3f} off by {MISS:g} or more"
                )
            text.append(line)
        some_score = (d["score"] >= 5.5) & (d["score"] < 7.5)
        near, far = some_score & (d["delta_au"] < 30), some_score & (d["delta_au"] > 30)
        text.append(
            f"  score 5.5 to 7.5: rms {rms(slip[near]):.2f} of {near.sum()} at 28 au, "
            f"{rms(slip[far]):.2f} of {far.sum()} beyond"
        )
    return "\n".join(text) + "\n"


def whole() -> str:
    return reading("") + clipped() + reading("moving-") + refused() + fair() + seen_again()


def main(argv: list[str]) -> int:
    if argv[:1] in (["plant"], ["moving"]) and len(argv) in (5, 6):
        cores = [(int(c.split(",")[0]), int(c.split(",")[1])) for c in argv[5].split(";")] if len(argv) == 6 else EVERY
        stage = plant if argv[0] == "plant" else moving
        stage(argv[1], Path(argv[2]), Path(argv[3]), Path(argv[4]), cores)
        return 0
    if argv[:1] == ["collect"] and len(argv) == 2:
        collect(Path(argv[1]))
        return 0
    if argv[:1] == ["gather"] and len(argv) == 2:
        gather(Path(argv[1]))
        return 0
    if argv == ["report"]:
        text = whole()
        (OUT / "reading.txt").write_text(text)
        print(text, end="")
        return 0
    if argv == ["report", "--check"]:
        same = (OUT / "reading.txt").read_text() == whole()
        print("the retained text" if same else "NOT the retained text")
        return int(not same)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
