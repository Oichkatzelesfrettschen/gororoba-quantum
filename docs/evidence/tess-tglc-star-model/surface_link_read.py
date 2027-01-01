"""Read the score surfaces of surface_link.py: do they link two sectors better than one motion a peak does?

Usage: surface_link_read.py gather WORK
       surface_link_read.py pairs CCD [rolled]
       surface_link_read.py report [--check]

gather  the surfaces of the listed peaks of CCDs 3 and 4 of sector 19 and of sector 45, and of the planted bodies, from
        the folders ccd3, ccd4, 45, plants-19 and plants-45 of WORK; surface-link/NAME.npz
pairs   the least loss and the least chi-square of every pair of a peak of CCD, ccd3 or ccd4, and one of sector 45 over
        the allowed orbits through both places; those under KEPT_LOSS or KEPT_CHI go to surface-link/pairs-CCD.npz.
        With rolled each peak of CCD has the motion and surface of the one ROLL ranks on, which makes every pair one of
        chance; surface-link/pairs-CCD-rolled.npz
report  the share of planted pairs that both linkers keep where they let in equally many chance pairs, and the verdicts;
        surface-link/reading.txt

The loss of a pair is what the two squared scores together drop from their peaks to the best allowed orbit through both
places. An orbit off either surface has no loss here, so a pair without another reads infinite; it would lose the whole
square of a peak, 30 and more. No random number is drawn. The record is PREDICTIONS-surface-link.md.
"""

from __future__ import annotations

import json
import sys
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import faint_motion  # noqa: E402
import one_sector_set as one  # noqa: E402
import peak_trace  # noqa: E402
import sector_link_control as control  # noqa: E402

import parallel  # noqa: E402
from tess import sector_link  # noqa: E402

OUT = HERE / "surface-link"
DEPTH = {"ccd4": 250, "ccd3": 250, "45": 1000}
PASSES = ("forward", "reverse")
CHANCE = (("forward", "reverse"), ("reverse", "forward"), ("reverse", "reverse"))  # passes of sector 19 and of 45
KEPT_LOSS, KEPT_CHI = 30.0, 16.0
BAND, BRIGHT = (5.0, 6.5), (6.5, 99.0)  # scores of the planted bodies compared, and of those added after the reading
JOINT = 3.0, 6.88  # the joint bar: a chi-square under the first or a loss of at most the second
PROMISED, GAIN = 11.2, 0.05  # the bar of SL-2, and the gain of SL-3 that would change the linker
ROLL, ENOUGH = 125, 25  # ranks that a motion moves on, and the links of chance that decide between two linkers
OLD_TOP, OLD_LINKS = 250, 13  # the lists of the linker of record and its chance links on them
HALF = peak_trace.HALF


def scaled(face: Any) -> np.ndarray:
    return np.rint(np.asarray(face, float) * 1000).astype(np.int16)


def gather(work: Path) -> None:
    OUT.mkdir(exist_ok=True)
    for where, depth in DEPTH.items():
        for name in PASSES:
            held: dict[tuple[int, int], tuple[float, np.ndarray]] = {}
            for path in sorted((work / where).glob(f"faces-{where}-{name}-*.npz")):
                d = np.load(path)
                for place, best, face in zip(d["place"], d["best"], d["face"], strict=True):
                    held[int(place[0]), int(place[1])] = float(best), face
            rows = one.peaks(where, name)[:depth]
            found = [held[int(r["column"]), int(r["row"])] for r in rows]
            worst = max(abs(b - float(r["value"])) for (b, _), r in zip(found, rows, strict=True))
            if worst > 2e-3:
                raise SystemExit(f"a peak of {where} {name} lies {worst:.4f} from its listed score")
            np.savez_compressed(OUT / f"{where}-{name}.npz", face=scaled([f for _, f in found]))
            print(where, name, len(rows), "surfaces, scores within", f"{worst:.1e}")
    for sector in faint_motion.NAMES:
        cores = [
            json.loads((work / f"plants-{sector}" / f"moving-{sector}-{i}-{j}.json").read_text())
            for i, j in faint_motion.EVERY
        ]
        placed = {f"{float(r['column'])},{float(r['row'])}": r for c in cores for r in c["rows"]}
        faces = {k: v for c in cores for k, v in c["surfaces"].items()}
        kept, _ = faint_motion.surfaces(sector)
        earlier = json.loads((faint_motion.OUT / f"surfaces-{sector}.json").read_text())
        apart = max(np.abs(np.array(faces[k]) - np.array(v)).max() for k, v in earlier.items())
        slips = [[float(placed[k][c]) for c in ("d_east", "d_north")] for k in faces]
        np.savez_compressed(
            OUT / f"plants-{sector}.npz",
            face=scaled(list(faces.values())),
            slip=np.array(slips),
            score=np.array([float(placed[k]["score"]) for k in faces]),
        )
        print(
            sector, len(placed), "planted,", len(faces), "surfaces;", len(kept), "kept before, within", f"{apart:.3f}"
        )


def read_many(faces: np.ndarray, which: np.ndarray, shifts: np.ndarray) -> np.ndarray:
    """peak_trace.read_at for one motion on one of many surfaces each; every motion lies on its surface."""
    at = shifts + HALF
    low = np.minimum(at.astype(int), 2 * HALF - 1)
    (a, b), (e, n) = (at - low).T, low.T
    return np.asarray(
        (1 - b) * ((1 - a) * faces[which, n, e] + a * faces[which, n, e + 1])
        + b * ((1 - a) * faces[which, n + 1, e] + a * faces[which, n + 1, e + 1])
    )


def wide_nodes(line: np.ndarray, rate: np.ndarray, held: tuple[Any, Any]) -> one.Nodes | None:
    """one_sector_set.nodes for errors of the motion as large as a surface reaches, and not three times its scatter."""
    inverse, share = (v.ravel() for v in np.meshgrid(one.INVERSE, one.SHARES, indexing="ij"))
    x = np.stack([inverse, share * np.sqrt(2 * sector_link.GM * inverse)], -1)
    with np.errstate(all="ignore"):
        r, v, by = one.aimed(line, rate, x, held[1])
        good = sector_link.allowed(r, v)
        for radius in range(1, 18):
            for k in range(16):
                turn = radius * np.array([np.cos(k * np.pi / 8), np.sin(k * np.pi / 8)])
                good |= sector_link.allowed(r, v + by @ turn)
        good &= np.isfinite(v).all(1) & np.isfinite(by).all((1, 2))
        if not good.any():
            return None
        x, r, v, by = x[good], r[good], v[good], by[good]
        found = [one.then(r, v + by @ e, 1 / x[:, 0], held) for e in np.vstack([[0.0, 0.0], np.eye(2)])]
    base = np.nanmean(found[0][0], 0)
    base = base / np.linalg.norm(base)
    spots, rates = [one.plane(f[0], base) for f in found], [f[1] for f in found]
    slopes = [np.stack([w[k] - w[0] for k in (1, 2)], -1) for w in (spots, rates)]
    fine = np.isfinite(slopes[0]).all((1, 2)) & np.isfinite(slopes[1]).all((1, 2))
    fine[fine] &= np.abs(np.linalg.det(slopes[0][fine])) > 1e-9
    whole = (x, spots[0], rates[0], slopes[0], slopes[1], r, v, by)
    x, spot, turned, place_by, rate_by, r, v, by = (a[fine] for a in whole)
    return one.Nodes(x, spot, turned, place_by, rate_by, base, r, v, by)


@cache
def listed(where: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Directions, motions and surfaces of the peaks of both passes of a field, the forward ones first."""
    rows = [r for name in PASSES for r in one.peaks(where, name)[: DEPTH[where]]]
    faces = np.concatenate([np.load(OUT / f"{where}-{name}.npz")["face"] for name in PASSES]) / 1000
    return *one.of_peaks(rows, where), faces


def across(line: np.ndarray, rate: np.ndarray, face: np.ndarray, others: Any, held: Any) -> tuple[Any, Any]:
    """Least loss and least chi-square of one peak of sector 45 with each of the `others` of sector 19."""
    lines, rates, faces = others
    loss, chi = np.full(len(lines), np.inf), np.full(len(lines), np.inf)
    n = wide_nodes(line, rate, held)
    if n is None:
        return loss, chi
    tops = faces.max((1, 2)) ** 2 + face.max() ** 2
    spots = one.plane(lines, n.base)
    for start in range(0, len(lines), 100):
        with np.errstate(all="ignore"):
            e = one.errors(n, spots[start : start + 100])
            node, k = np.nonzero((np.abs(e) <= HALF).all(-1))
            e = e[node, k]
            miss = n.rate[node] + np.einsum("nij,nj->ni", n.rate_by[node], e) - rates[start + k]
            near = (np.abs(miss) <= HALF).all(-1)
            node, k, e, miss = node[near], k[near] + start, e[near], miss[near]
            speed = n.v[node] + np.einsum("nij,nj->ni", n.by[node], e)
            good = sector_link.allowed(n.r[node], speed)
        k, e, miss = k[good], e[good], miss[good]
        both = read_many(faces, k, miss) ** 2 + read_many(face[None], np.zeros(len(k), int), e) ** 2
        np.minimum.at(loss, k, tops[k] - both)
        np.minimum.at(chi, k, ((e * e).sum(1) + (miss * miss).sum(1)) / control.HAN**2)
    return loss, chi


def moved_on(depth: int) -> np.ndarray:
    """The peak ROLL ranks on in the list of each pass, around its end."""
    return np.concatenate([start + (np.arange(depth) + ROLL) % depth for start in (0, depth)])


def rolled(ccd: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The peaks of a field with the motions and surfaces of each pass moved on by ROLL ranks."""
    lines, rates, faces = listed(ccd)
    source = moved_on(DEPTH[ccd])
    return lines, rates[source], faces[source]


def of_one(task: tuple[str, bool, int]) -> tuple[np.ndarray, np.ndarray]:
    ccd, turned, at = task
    line, rate, face = (a[at] for a in listed("45"))
    return across(line, rate, face, rolled(ccd) if turned else listed(ccd), one.sectors())


def pairs(ccd: str, turned: bool) -> None:
    found = parallel.ordered_map(of_one, [(ccd, turned, k) for k in range(2 * DEPTH["45"])], min_items=2)
    loss, chi = (np.stack([f[k] for f in found]) for k in (0, 1))
    second, first = np.nonzero((loss < KEPT_LOSS) | (chi < KEPT_CHI))
    np.savez_compressed(
        OUT / f"pairs-{ccd}{'-rolled' * turned}.npz",
        first=first.astype(np.int16),
        second=second.astype(np.int16),
        loss=loss[second, first].astype(np.float32),
        chi=chi[second, first].astype(np.float32),
    )
    print(f"{loss.size} pairs, {len(first)} kept")


Kept = dict[str, np.ndarray]


def joined(loss: np.ndarray, chi: np.ndarray) -> np.ndarray:
    return np.asarray((chi < JOINT[0]) | (loss <= JOINT[1]))


def pairing(held: Kept, first: str, second: str, top: int | None = None) -> np.ndarray:
    """Which of the kept pairs join these passes, and with `top` so many of the highest peaks of each list."""
    out = np.ones(len(held["first"]), bool)
    for key, name, depth in (("first", first, DEPTH["ccd4"]), ("second", second, DEPTH["45"])):  # CCD 3 is as deep
        rank = held[key] - depth * PASSES.index(name)
        out &= (rank >= 0) & (rank < (top or depth))
    return out


def planted(
    band: tuple[float, float] = BAND, orbits: str = one.FAINT
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Loss, chi-square and sum of the two squared scores of each pair of planted bodies of `band`, [body of 19, body of
    45], over the `orbits` of a real pair turned to their own motions; and how many bodies peak off their surface."""
    turns = peak_trace.turns(orbits, {s: json.loads((peak_trace.OUT / f"{s}.json").read_text()) for s in ("19", "45")})
    scores, tops, slips = [], [], []
    for sector, k in (("19", 0), ("45", 2)):
        d = np.load(OUT / f"plants-{sector}.npz")
        some = (d["score"] >= band[0]) & (d["score"] < band[1])
        faces, slip = d["face"][some] / 1000, d["slip"][some]
        read = [peak_trace.read_at(f, turns[:, k : k + 2] - s) for f, s in zip(faces, slip, strict=True)]
        scores.append(np.stack(read) ** 2)
        tops.append(faces.max((1, 2)) ** 2)
        slips.append(slip)
    loss = np.stack([t + tops[1] - (s + scores[1]).max(1) for s, t in zip(scores[0], tops[0], strict=True)])
    off = sum(int((np.abs(s).max(1) > HALF).sum()) for s in slips)
    return loss, faint_motion.least_chi(turns, *slips), tops[0][:, None] + tops[1], off


def error_of(gap: np.ndarray) -> float:
    """The standard error of the mean of a table of pairs whose rows and columns are bodies: each left out in turn."""
    total = 0.0
    for axis in (0, 1):
        some = gap.mean(1 - axis)
        total += some.var(ddof=1) / len(some)
    return float(np.sqrt(total))


def fresh_text(bar: float) -> list[str]:
    """The joint bar: what it keeps of planted pairs, and two sets of chance pairs that had no part in choosing it."""
    text = [f"joint bar: chi-square under {JOINT[0]:g} or a loss of at most {JOINT[1]:g}; planted pairs kept"]
    for band in (BAND, BRIGHT):
        loss, chi, _, _ = planted(band)
        old, new, both = chi < control.LEVEL, loss <= bar, joined(loss, chi)
        text.append(
            f"  {band[0]:g} to {band[1]:g}, {len(loss)} by {loss.shape[1]}: present {old.mean():.4f}, loss "
            f"{new.mean():.4f}, joint {both.mean():.4f}, joint less present {both.mean() - old.mean():+.4f} "
            f"{error_of(both * 1.0 - old):.4f}"
        )
    for ccd in ("ccd4", "ccd3"):
        held: Kept = dict(np.load(OUT / f"pairs-{ccd}.npz"))
        old, both = held["chi"] < control.LEVEL, joined(held["loss"], held["chi"])
        chance = np.any([pairing(held, *p) for p in CHANCE], 0)
        ahead = pairing(held, "forward", "forward")
        here = [int((a & b).sum()) for b in (chance, ahead) for a in (old, both)]
        text.append(
            f"  {ccd} with 45: {here[0]} chance pairs by the present linker and {here[1]} by the joint bar; "
            f"both lists forward {here[2]} and {here[3]}, where chance gives {here[0] / 3:.1f} and {here[1] / 3:.1f}"
        )
    text.append("  both lists forward on ccd3: place in 19, place in 45, scores, loss, chi-square")
    for k in np.flatnonzero(ahead & (old | both)):
        first = one.peaks("ccd3", "forward")[int(held["first"][k])]
        second = one.peaks("45", "forward")[int(held["second"][k])]
        text.append(
            f"    {first['column']},{first['row']} {second['column']},{second['row']} {first['value']} "
            f"{second['value']} {held['loss'][k]:.2f} {held['chi'][k]:.2f}"
        )
    apart = int((chance & (old != both)).sum())
    good = abs(here[1] - here[0]) <= 2 * apart**0.5
    text.append(f"SL-5 {'holds' if 25 <= here[0] <= 100 else 'fails'}: {here[0]} links of chance on CCD 3")
    text.append(f"SL-6 {'holds' if good else 'fails'}: {here[1]} by the joint bar, {apart} pairs linked by one alone")
    held = dict(np.load(OUT / "pairs-ccd4-rolled.npz"))
    old, both = held["chi"] < control.LEVEL, joined(held["loss"], held["chi"])
    links, others, apart = int(old.sum()), int(both.sum()), int((old != both).sum())
    good = abs(others - links) <= 2 * apart**0.5
    text.append(f"SL-7 {'holds' if 35 <= links <= 85 else 'fails'}: {links} links of chance in 1,000,000 rolled pairs")
    text.append(f"SL-8 {'holds' if good else 'fails'}: {others} by the joint bar, {apart} pairs linked by one alone")
    enough = "the joint bar" if good and links >= ENOUGH else "the present linker"
    text.append(f"lists with surfaces are read with {enough}")
    return text


def further_text(bar: float) -> list[str]:
    """Three readings outside the predictions: the orbits of the other real pairs, the rolled pairs on places not met
    before, and the loss as a share of the two squared scores."""
    text = ["faint planted pairs on the orbits of the other real pairs: present, loss less present, joint less present"]
    for name in [r["name"] for r in control.table(peak_trace.OUT / "joint.tsv") if r["name"] != one.FAINT]:
        loss, chi, _, _ = planted(BAND, name)
        old = chi < control.LEVEL
        gaps = [(kept * 1.0 - old) for kept in (loss <= bar, joined(loss, chi))]
        text.append(f"  {name}: {old.mean():.4f}, " + ", ".join(f"{g.mean():+.4f} {error_of(g):.4f}" for g in gaps))
    first, again = (dict(np.load(OUT / f"pairs-ccd4{kind}.npz")) for kind in ("", "-rolled"))
    met = set(zip(first["first"].tolist(), first["second"].tolist(), strict=True))
    fresh = np.array([p not in met for p in zip(again["first"].tolist(), again["second"].tolist(), strict=True)])
    old, both = again["chi"] < control.LEVEL, joined(again["loss"], again["chi"])
    text.append(
        f"rolled links on places that no kept pair of the first set joins: {int((old & fresh).sum())} by the present "
        f"linker, {int((both & fresh).sum())} by the joint bar, {int(((old != both) & fresh).sum())} by one alone"
    )
    squares = [listed(where)[2].max((1, 2)) ** 2 for where in ("ccd4", "45")]
    part = first["loss"] / (squares[0][first["first"]] + squares[1][first["second"]])
    chance = np.any([pairing(first, *p) for p in CHANCE], 0)
    top = float(np.sort(part[chance])[int((first["chi"][chance] < control.LEVEL).sum()) - 1])
    rolled_part = again["loss"] / (squares[0][moved_on(DEPTH["ccd4"])][again["first"]] + squares[1][again["second"]])
    text.append(
        f"chosen after the fact: a loss of at most {top:.4f} of the two squared scores, equal chance on the first set; "
        f"{int((rolled_part <= top).sum())} rolled links"
    )
    for band in (BAND, BRIGHT):
        loss, chi, whole, _ = planted(band)
        gap = (loss / whole <= top) * 1.0 - (chi < control.LEVEL)
        text.append(
            f"  planted {band[0]:g} to {band[1]:g}: {(loss / whole <= top).mean():.4f}, less the present "
            f"{gap.mean():+.4f} {error_of(gap):.4f}"
        )
    return text


def report_text() -> str:
    held: Kept = dict(np.load(OUT / "pairs-ccd4.npz"))
    chance = np.any([pairing(held, *p) for p in CHANCE], 0)
    losses, chis = np.sort(held["loss"][chance]), held["chi"][chance]
    loss, chi, _, off = planted()
    text = [
        f"{len(loss)} by {loss.shape[1]} planted bodies of score {BAND[0]:g} to {BAND[1]:g}, {off} off their surface"
    ]
    text.append(
        "at equal chance: bar of chi-square, chance pairs, planted kept; bar of loss, planted kept; gain, error"
    )

    def compare(level: float, count: int) -> tuple[float, float, str]:
        bar = float(losses[count - 1])
        new, old = loss <= bar, chi < level
        gap = float(new.mean() - old.mean())
        line = f"  {level:g} {count} {old.mean():.4f}; {bar:.3f} {new.mean():.4f}; "
        line += f"{gap:+.4f} {error_of(new * 1.0 - old):.4f}"
        return bar, gap, line

    for level in (1.0, 2.0, 3.0, control.LEVEL, 6.0, 9.0):
        count = int((chis < level).sum())
        text.append(compare(level, count)[2] if count else f"  {level:g} links no chance pair")
    links = int((chis < control.LEVEL).sum())
    bar, gain, _ = compare(control.LEVEL, links)
    text.append("the same with one standard deviation fewer and more chance pairs")
    text += [compare(control.LEVEL, links + s * round(links**0.5))[2] for s in (-1, 1)]
    for p in CHANCE:
        some = pairing(held, *p)
        few = some & pairing(held, *p, OLD_TOP)
        counts = [int((held["chi"][m] < control.LEVEL).sum()) for m in (some, few)]
        text.append(
            f"{p[0]} 19 with {p[1]} 45: {counts[0]} links of chance under {control.LEVEL:g}, {counts[1]} of them "
            f"of the {OLD_TOP} highest; {int((held['loss'][some] <= bar).sum())} lose {bar:.3f} or less"
        )
    old = sum(int((held["chi"][pairing(held, *p, OLD_TOP)] < control.LEVEL).sum()) for p in CHANCE)
    text.append(f"on the lists of the linker of record {old} chance links, where it counted {OLD_LINKS}")

    text.append("known pairs: loss and chi-square here, loss of peak-trace/")
    earlier = {r["name"]: float(r["loss"]) for r in control.table(peak_trace.OUT / "joint.tsv")}
    places = {w: [(r["column"], r["row"]) for r in one.peaks(w, "forward")[: DEPTH[w]]] for w in ("ccd4", "45")}
    traced = {s: json.loads((peak_trace.OUT / f"{s}.json").read_text()) for s in ("19", "45")}
    known, own = {}, set()
    for name, was in earlier.items():
        spots = [(traced[s][name]["row"]["column"], traced[s][name]["row"]["row"]) for s in ("19", "45")]
        at = places["ccd4"].index(spots[0]), places["45"].index(spots[1])
        own.add(at)
        hit = np.flatnonzero((held["first"] == at[0]) & (held["second"] == at[1]))
        pair = (float(held["loss"][hit[0]]), float(held["chi"][hit[0]])) if len(hit) else (np.inf, np.inf)
        known[name] = pair
        text.append(f"  {name}, rank {at[0] + 1} and {at[1] + 1}: {pair[0]:.2f} {pair[1]:.2f}, {was:.2f}")
    both = pairing(held, "forward", "forward")
    text.append(
        f"both lists forward: {int((held['chi'][both] < control.LEVEL).sum())} links under {control.LEVEL:g} and "
        f"{int((held['loss'][both] <= bar).sum())} by loss, where a pairing of chance gives {links / 3:.1f}"
    )
    text.append("  by loss alone, not the known pairs: place in 19, place in 45, scores, loss, chi-square")
    for k in np.flatnonzero(both & (held["loss"] <= bar) & (held["chi"] >= control.LEVEL)):
        a, b = int(held["first"][k]), int(held["second"][k])
        if (a, b) not in own:
            first, second = one.peaks("ccd4", "forward")[a], one.peaks("45", "forward")[b]
            text.append(
                f"    {first['column']},{first['row']} {second['column']},{second['row']} {first['value']} "
                f"{second['value']} {held['loss'][k]:.2f} {held['chi'][k]:.2f}"
            )
    many = int((losses <= PROMISED).sum())
    faint, sure = known[one.FAINT][0] <= bar, known[one.BODIES[0]][0] <= bar
    verdicts = (
        ("SL-1", 25 <= links <= 100, f"{links} links of chance in 750,000 pairs"),
        ("SL-2", many >= 2 * links, f"{many} at a loss of {PROMISED:g}, which keeps {np.mean(loss <= PROMISED):.4f}"),
        ("SL-3", gain < GAIN, f"a gain of {gain:+.4f} at equal chance"),
        (
            "SL-4",
            sure and not faint,
            f"2003 UP292 {'links' if faint else 'does not'}, 2003 VS2 {'does' if sure else 'not'}",
        ),
    )
    text += [f"{name} {'holds' if good else 'fails'}: {what}" for name, good, what in verdicts]
    text += fresh_text(bar) + further_text(bar)
    return "\n".join(text) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["gather"] and len(argv) == 2:
        gather(Path(argv[1]))
    elif argv[:1] == ["pairs"] and argv[1:2] in (["ccd3"], ["ccd4"]) and argv[2:] in ([], ["rolled"]):
        pairs(argv[1], argv[2:] == ["rolled"])
    elif argv == ["report"]:
        (OUT / "reading.txt").write_text(report_text())
        print((OUT / "reading.txt").read_text(), end="")
    elif argv == ["report", "--check"]:
        same = (OUT / "reading.txt").read_text() == report_text()
        print("the retained text" if same else "NOT the retained text")
        return int(not same)
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
