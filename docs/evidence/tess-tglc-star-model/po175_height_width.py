"""One score from the height and the blur width of a map peak, against the PO175 map rule on unread sector 86 maps.

The record is PREDICTIONS-po175-height-width.md beside this file.

    places --calib CALIB --out OUT                          the map places of each band, places.tsv.gz and places.json
    read --calib CALIB --strip DIR --out OUT --band NAME    every place, bare and planted; read-NAME.tsv.gz
    noise --calib CALIB --out OUT --seed REF                the same readings on white noise; read-noise.tsv.gz
    fit --out OUT                                           the score and its cutoffs from the old band; score.json
    judge --out OUT --seed REF                              the verdict on the new bands; verdict.json
    check --out OUT                                         recompute the records from the retained tables

--calib holds wider86-bins.npz, --strip a row strip of tess_ffi_strips.py, OUT the table known-bodies-86.tsv of
known_bodies_ccd.py.  Work runs through parallel.py.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_map_null as mn  # noqa: E402
import po175_peak_shape as shape  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_sector86_null as s86  # noqa: E402

# One-based detector rows of each band.  The old band is read; the two others are not.
BANDS = {"old": (1470, 1717), "low": (1, 1469), "high": (1718, 2048)}
NEW = ("low", "high")
COLUMNS = (45, 2092)
# Accepted frames, all frames and live bins of sector 86 camera 1 CCD 4, known from the old strip.
FRAMES = {
    "frames": 11207,
    "accepted": 7378,
    "bins_with_data": 152,
    "frame_list_sha256": "8ee2ffb8093b742ec5016221e7c6b35f8781461742d9c24948270d133b3202b4",
}
SHIFTS = np.vstack([[0.0, 0.0], s86.OFFSETS_86])
# Distance of 2018 PO175 from TESS at mid-sector, au: a nearer body covers a longer path.
TRACK_AU = 38.9
# Planted sources, e/s, by turns: the map rule recovers about a third and three fifths of them on the old band.
FLUXES = (0.7, 0.9)
BLURS = shape.BLURS
# A planted source counts as recovered when a rule passes a peak within this distance of it.
FOUND_PX = 2.0
# The score is height - weight * width.
RULES = ("map_rule", "height", "joint")
PAIRS = (("joint", "map_rule"), ("joint", "height"), ("height", "map_rule"))
# Sides of the resampled blocks in px: squares, and slabs of columns over all rows (stars, straps, scattered light).
SQUARE, SLAB = (240, 240), (120, 4096)
RESAMPLES = 4000
# Largest share of places without a reading at which a verdict is given, and most recovery the score may lose.
FAILED_SHARE = 0.02
RECOVERY_LOSS = 0.05
# White noise of unit spread: this flux gives heights like those of FLUXES on the sky.
NOISE_MAPS, NOISE_FLUX, NOISE_BLUR = 960, 1.0, 0.80
LEAST_HEIGHT = 2.75


def known_bodies(out: Path) -> list[dict[str, str]]:
    with (out / "known-bodies-86.tsv").open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def body_near(center: tuple[int, int], box: s86.Box, body: dict[str, str]) -> bool:
    """Whether one of the 65 maps at this center could read a pixel the body crosses.  The reach holds half the track,
    half the path of the body (longer the nearer it is), the raw reach of two maps and 10 px of slack, with room in y
    for a path that is tilted against the track."""
    span = box.track.max(0) - box.track.min(0)
    middle = (box.track.max(0) + box.track.min(0)) / 2
    nearer = TRACK_AU / float(body["delta_au"])
    slack = np.array([10.0, 10.0 + 0.35 * span[0] * max(0.0, nearer - 1.0)])
    reach = (span + span * max(1.0, nearer)) / 2 + 2 * mn.RAW_HALF + slack
    at = np.asarray(s86.BOX_CORNER) + middle + np.asarray(center) + SHIFTS
    away = np.abs(at - np.array([float(body["column"]), float(body["row"])]))
    return bool((away <= reach).all(1).any())


def band_places(box: s86.Box, bodies: list[dict[str, str]], band: str) -> tuple[list[tuple[int, int]], int]:
    """The centers of a band that no known body comes near, and how many centers the band holds in all."""
    first, last = BANDS[band]
    home = (s86.BOX_CORNER[0] - COLUMNS[0], s86.BOX_CORNER[1] - first)
    strip = s86.Strip(Path(), np.zeros(0, int), home, (last - first + 1, COLUMNS[1] - COLUMNS[0] + 1))
    every = s86.centers(strip, box)
    return [c for c in every if not any(body_near(c, box, b) for b in bodies)], len(every)


def digest(centers: list[tuple[int, int]]) -> str:
    return hashlib.sha256(";".join(f"{x},{y}" for x, y in centers).encode()).hexdigest()


def places_cmd(calib: Path, out: Path) -> None:
    box, _, _ = s86.load_box(calib)
    bodies = known_bodies(out)
    record, rows = {}, []
    for band, (first, last) in BANDS.items():
        kept, total = band_places(box, bodies, band)
        record[band] = {"rows": [first, last], "centers": total, "kept": len(kept), "sha256": digest(kept)}
        rows += [{"strip": band, "cx": x, "cy": y} for x, y in kept]
    mn.write_rows(out / "places.tsv.gz", rows)
    ps.write_json(out / "places.json", record)
    print(json.dumps(record, indent=1))


def load_places(out: Path, band: str) -> list[tuple[int, int]]:
    rows = [r for r in mn.read_table(out / "places.tsv.gz") if r["strip"] == band]
    centers = [(int(r["cx"]), int(r["cy"])) for r in rows]
    if digest(centers) != json.loads((out / "places.json").read_text())[band]["sha256"]:
        raise ValueError("the places are not the recorded ones")
    return centers


@dataclass
class Reader:
    """The map of one place as it is, and with a source planted, each through its own fit of the background."""

    strip: s86.Strip
    box: s86.Box
    scale: float
    band: str
    fluxes: tuple[float, ...] = ()  # every place takes all of them; none gives one of FLUXES by turns

    def reading(self, cube: np.ndarray) -> dict[str, Any]:
        images, by_gram = s86.filtered(cube, self.box.times)
        sector = ps.Sector(
            s86.SECTOR,
            cube,
            self.box.times,
            self.box.track,
            s86.registered_bins(self.box, images),
            s86.OFFSETS_86,
            None,
        )
        scored = ps.reproduce(sector, images, self.scale)
        mean, sd = scored["control_mean"], scored["control_sd"]
        raw, _, count = ps.map_scores(sector, images, np.zeros(2), self.scale)
        fit = ps.fit_peak((raw - mean) / sd)
        tops = np.array([ps.map_scores(sector, images, o, self.scale)[0].max() for o in s86.OFFSETS_86])
        reached = ps.reached(fit["zmax"], (tops - mean) / sd)
        bins = ps.map_support(sector, images, np.zeros(2), ps.GRID)
        held = mn.as_images(np.ascontiguousarray(images, dtype=np.float32))
        found = shape.readings(held, self.box.track, self.box.times, np.array(fit["peak"]), bins, (mean, sd))
        return {
            "height": fit["zmax"],
            "width": found["shape_width"],
            "misfit": found["shape_misfit"],
            "gx": fit["peak"][0],
            "gy": fit["peak"][1],
            "edge": int(fit["edge"]),
            "reached": reached,
            "passes": int(ps.passes(fit["edge"], reached)),
            "mean": mean,
            "sd": sd,
            "bins": count,
            "by_gram": by_gram,
        }

    def __call__(self, item: tuple[int, tuple[int, int]]) -> list[dict[str, Any]]:
        import blind_s19_cross_search as xs

        index, center = item
        cube = self.strip.cut(self.box, center)
        at, blur = ps.placement(index + 1)[1], BLURS[index % len(BLURS)]
        rows = []
        for flux in (0.0, *(self.fluxes or (FLUXES[index // len(BLURS) % len(FLUXES)],))):
            here = xs.gaussian_inject(cube, (self.box.track + at)[None], flux, blur) if flux else cube
            head = {"strip": self.band, "cx": center[0], "cy": center[1], "flux": flux, "blur": blur if flux else 0.0}
            head |= {"px": float(at[0]), "py": float(at[1])}
            try:
                rows.append({**head, "failed": 0, **self.reading(here)})
            except ValueError, np.linalg.LinAlgError:
                rows.append({**head, "failed": 1, **dict.fromkeys(READ_KEYS, 0)})
        return rows


READ_KEYS = ("height", "width", "misfit", "gx", "gy", "edge", "reached", "passes", "mean", "sd", "bins", "by_gram")


def gate_strip(directory: Path, band: str) -> None:
    """The strip holds the band's rows and columns and the known counts of frames and bins.  No pixel is read."""
    held = json.loads((directory / "provenance.json").read_text())
    want = {"sector": s86.SECTOR, "camera": 1, "ccd": 4, "rows": list(BANDS[band]), "columns": list(COLUMNS), **FRAMES}
    wrong = {k: held.get(k) for k, v in want.items() if held.get(k) != v}
    if wrong:
        raise SystemExit(f"the strip is another one: {wrong}")


def read_cmd(calib: Path, directory: Path, out: Path, band: str, fluxes: tuple[float, ...]) -> None:
    import parallel

    target = out / f"read-{band}.tsv.gz"
    if target.exists():
        raise SystemExit(f"{target.name} exists; a band is read once")
    gate_strip(directory, band)
    box, _, _ = s86.load_box(calib)
    strip = s86.load_strip(directory, box)
    items = list(enumerate(load_places(out, band)))
    start = time.perf_counter()
    rows = parallel.ordered_map(Reader(strip, box, ps.kappa(), band, fluxes), items, min_items=2)
    mn.write_rows(target, [r for found in rows for r in found])
    print(f"{band}: {len(items)} places, {time.perf_counter() - start:.0f} s", flush=True)


@dataclass
class Noise:
    """Reader.reading on one box of white noise, bare and planted."""

    box: s86.Box
    seed: int
    scale: float

    def __call__(self, index: int) -> list[dict[str, Any]]:
        import blind_s19_cross_search as xs

        rng = np.random.default_rng([self.seed, index])
        cube = 100.0 + rng.standard_normal((len(self.box.times), *self.box.shape))
        at = ps.placement(index + 1)[1]
        reader = Reader(s86.Strip(Path(), np.zeros(0, int), (0, 0), self.box.shape), self.box, self.scale, "noise")
        rows = []
        for flux in (0.0, NOISE_FLUX):
            here = xs.gaussian_inject(cube, (self.box.track + at)[None], flux, NOISE_BLUR) if flux else cube
            head = {"strip": "noise", "cx": index, "cy": 0, "flux": flux, "blur": NOISE_BLUR if flux else 0.0}
            rows.append({**head, "px": float(at[0]), "py": float(at[1]), "failed": 0, **reader.reading(here)})
        return rows


def noise_cmd(calib: Path, out: Path, seed: int) -> None:
    import parallel

    box, _, _ = s86.load_box(calib)
    rows = parallel.ordered_map(Noise(box, seed, ps.kappa()), range(NOISE_MAPS), min_items=2)
    mn.write_rows(out / "read-noise.tsv.gz", [r for found in rows for r in found])


@dataclass
class Table:
    """Columns of the bare maps and of the planted ones, in the same order of places."""

    bare: dict[str, np.ndarray]
    planted: dict[str, np.ndarray]
    failed: int
    places: int

    def take(self, keep: np.ndarray) -> Table:
        return Table({k: v[keep] for k, v in self.bare.items()}, {k: v[keep] for k, v in self.planted.items()}, 0, 0)

    def off_edge(self) -> np.ndarray:
        return self.bare["edge"] == 0

    def found(self) -> np.ndarray:
        """Planted maps whose highest point is off the edge and at the source."""
        p = self.planted
        near = np.hypot(p["gx"] - p["px"], p["gy"] - p["py"]) <= FOUND_PX
        return near & (p["edge"] == 0)

    def values(self, rule: str, weight: float) -> tuple[np.ndarray, np.ndarray]:
        """The value of a rule on the bare and the planted maps, -inf where no cutoff can pass it.  The map rule gives
        1 and -inf."""
        result = []
        for rows, able in ((self.bare, self.off_edge()), (self.planted, self.found())):
            if rule == "map_rule":
                result.append(np.where(able & (rows["passes"] == 1), 1.0, -np.inf))
            else:
                score = rows["height"] - (weight if rule == "joint" else 0.0) * rows["width"]
                result.append(np.where(able, score, -np.inf))
        return result[0], result[1]


def table(rows: list[dict[str, Any]]) -> Table:
    """The readings by place.  A place with several planted sources enters once for each, and a place where a reading
    failed leaves every rule."""
    bare = {(r["strip"], r["cx"], r["cy"]): r for r in rows if r["flux"] == 0}
    planted = [r for r in rows if r["flux"] > 0]
    pairs = [(bare[r["strip"], r["cx"], r["cy"]], r) for r in planted]
    good = [(a, b) for a, b in pairs if not a["failed"] and not b["failed"]]
    if not good:
        raise ValueError("no place has both readings")
    names = [k for k in good[0][0] if k != "strip"]
    columns = [{k: np.array([pair[side][k] for pair in good]) for k in names} for side in (0, 1)]
    return Table(columns[0], columns[1], len(pairs) - len(good), len(pairs))


def cutoff(planted: np.ndarray, weights: np.ndarray, wanted: float) -> float:
    """The highest cutoff at which the planted maps at or above it weigh at least the wanted sum."""
    order = np.argsort(-planted, kind="stable")
    reach = np.cumsum(weights[order])
    at = int(np.searchsorted(reach, wanted - 1e-9))
    if at >= len(order) or not np.isfinite(planted[order[at]]):
        return -np.inf
    return float(planted[order[at]])


def shares(held: Table, weight: float, cutoffs: dict[str, float] | None, times: np.ndarray) -> dict[str, list[float]]:
    """False-pass share and recovered share of each rule, places counted times.  Without cutoffs, height and joint
    take the cutoff at which they recover as many planted sources as the map rule does here."""
    result, wanted = {}, 0.0
    for rule in RULES:
        bare, planted = held.values(rule, weight)
        if rule == "map_rule":
            cut = 1.0
            wanted = float(times[planted >= cut].sum())
        else:
            cut = cutoff(planted, times, wanted) if cutoffs is None else cutoffs[rule]
        hit = np.isfinite(bare) & (bare >= cut), np.isfinite(planted) & (planted >= cut)
        result[rule] = [float(times[h].sum() / times.sum()) for h in hit]
    return result


def equal_height(held: Table) -> dict[str, float]:
    """The chance that a planted source is wider than a chance maximum of like height, by one-to-one pairs."""
    chance = [
        {"zmax": float(h), "width": float(w)}
        for h, w, ok in zip(held.bare["height"], held.bare["width"], held.off_edge(), strict=True)
        if ok and h >= LEAST_HEIGHT
    ]
    planted = [
        {"zmax": float(h), "width": float(w)}
        for h, w, ok in zip(held.planted["height"], held.planted["width"], held.found(), strict=True)
        if ok and h >= LEAST_HEIGHT
    ]
    if len(planted) < len(chance):
        chance = chance[: len(planted)]
    twins = shape.paired(chance, planted)
    a, b = (np.array([r["width"] for r in rows]) for rows in (chance, twins))
    n = len(a)
    band = 1.96 * float(np.sqrt((2 * n + 1) / (12 * n * n)))
    return {
        "pairs": n,
        "area": shape.area(a, b),
        "no_difference_low": 0.5 - band,
        "no_difference_high": 0.5 + band,
        "median_width_chance": float(np.median(a)),
        "median_width_planted": float(np.median(b)),
    }


def width_weight(held: Table) -> float:
    """The width that offsets one unit of height: minus the ratio of the two slopes of a logistic regression that tells
    planted sources from the off-edge maxima of bare maps."""
    from scipy.optimize import minimize

    sides = ((held.bare, held.off_edge(), -1.0), (held.planted, held.found(), 1.0))
    x = np.concatenate([np.stack([r["height"][k], r["width"][k]], 1) for r, k, _ in sides])
    sign = np.concatenate([np.full(int(k.sum()), value) for _, k, value in sides])
    middle, spread = x.mean(0), x.std(0)
    scaled = np.column_stack([np.ones(len(x)), (x - middle) / spread])

    def loss(p: np.ndarray) -> tuple[float, np.ndarray]:
        margin = sign * (scaled @ p)
        chance = 1.0 / (1.0 + np.exp(np.clip(margin, -500, 500)))
        return float(np.logaddexp(0.0, -margin).sum()), -(scaled * (sign * chance)[:, None]).sum(0)

    fit = minimize(loss, np.zeros(3), jac=True, method="BFGS", options={"gtol": 1e-6})
    slopes = fit.x[1:] / spread
    if not slopes[0] > 0:
        raise ValueError("height does not tell planted sources from chance maxima")
    return float(-slopes[1] / slopes[0])


def cutoffs_at(held: Table, weight: float) -> dict[str, float]:
    """The cutoffs at which height and joint recover as many planted sources as the map rule does on these maps."""
    ones = np.ones(len(held.bare["height"]))
    wanted = float((held.values("map_rule", weight)[1] >= 1.0).sum())
    return {rule: cutoff(held.values(rule, weight)[1], ones, wanted) for rule in RULES[1:]}


def fit_record(out: Path) -> dict[str, Any]:
    """The weight and the cutoffs from the old band, and the same steps on each half of it, read on the other half."""
    rows = [r for r in mn.read_table(out / "read-old.tsv.gz") if r["flux"] in (0.0, *FLUXES)]
    held = table(rows)
    weight = round(width_weight(held), 3)
    cutoffs = {k: round(v, 3) for k, v in cutoffs_at(held, weight).items()}
    left = held.bare["cx"] < np.median(held.bare["cx"])
    halves = {}
    for name, keep in (("left", left), ("right", ~left)):
        fitted, other = held.take(keep), held.take(~keep)
        own = width_weight(fitted)
        read = shares(other, own, cutoffs_at(fitted, own), np.ones(int((~keep).sum())))
        halves[name] = {"weight": own, "read_on_the_other_half": read}
    ones = np.ones(len(left))
    off = held.off_edge()
    return {
        "weight": weight,
        "cutoffs": cutoffs,
        "maps": len({(r["cx"], r["cy"]) for r in rows}),
        "failed": held.failed,
        "old_band": shares(held, weight, cutoffs, ones),
        "halves": halves,
        "equal_height": equal_height(held),
        "width_correlation_off_edge": {
            k: float(np.corrcoef(held.bare["width"][off], held.bare[k][off])[0, 1]) for k in ("height", "mean", "sd")
        },
    }


def blocks(held: Table, size: tuple[int, int]) -> np.ndarray:
    """The block number of every place."""
    keys = np.stack([held.bare["cx"] // size[0], held.bare["cy"] // size[1]], 1)
    return np.asarray(np.unique(keys, axis=0, return_inverse=True)[1]).ravel()


def resampled(held: Table, score: dict[str, Any], seed: int, size: tuple[int, int]) -> dict[str, Any]:
    """95 percent intervals of the ratios of false passes and of the recovery differences.  A block keeps its bare and
    planted maps together, and the matched cutoffs are found again in every draw."""
    member = blocks(held, size)
    count = int(member.max()) + 1
    rng = np.random.default_rng([seed, *size])
    found: dict[str, dict[str, list[float]]] = {k: {} for k in ("frozen", "matched")}
    for _ in range(RESAMPLES):
        times = np.bincount(rng.integers(0, count, count), minlength=count)[member].astype(float)
        for kind, cuts in (("frozen", score["cutoffs"]), ("matched", None)):
            now = shares(held, score["weight"], cuts, times)
            for one, other in PAIRS:
                ratio = now[one][0] / now[other][0] if now[other][0] > 0 else np.inf
                found[kind].setdefault(f"{one}_over_{other}", []).append(ratio)
                found[kind].setdefault(f"{one}_recovery_less_{other}", []).append(now[one][1] - now[other][1])
            for rule in RULES:
                found[kind].setdefault(f"{rule}_false_share", []).append(now[rule][0])
    limits = {
        kind: {k: [float(v) for v in np.percentile(values, (2.5, 97.5))] for k, values in by.items()}
        for kind, by in found.items()
    }
    return {"blocks": count, **limits}


def verdict_record(out: Path, bands: tuple[str, ...], seed: int, source: str) -> dict[str, Any]:
    score = json.loads((out / "score.json").read_text())
    rows = [r for band in bands for r in mn.read_table(out / f"read-{band}.tsv.gz")]
    held = table(rows)
    ones = np.ones(len(held.bare["height"]))
    measured = {
        kind: shares(held, score["weight"], cuts, ones)
        for kind, cuts in (("frozen", score["cutoffs"]), ("matched", None))
    }
    spread = {name: resampled(held, score, seed, size) for name, size in (("squares", SQUARE), ("slabs", SLAB))}

    def worst(kind: str, key: str, side: int) -> float:
        ends = [spread[name][kind][key][side] for name in spread]
        return float(max(ends) if side else min(ends))

    whole = held.failed <= FAILED_SHARE * held.places
    beats = {
        other: worst("matched", f"joint_over_{other}", 1) < 1 and worst("frozen", f"joint_over_{other}", 1) < 1
        for other in ("map_rule", "height")
    }
    keeps = worst("frozen", "joint_recovery_less_map_rule", 0) > -RECOVERY_LOSS
    by_band = {}
    for band in bands:
        one = table([r for r in rows if r["strip"] == band])
        by_band[band] = shares(one, score["weight"], score["cutoffs"], np.ones(len(one.bare["height"])))
    return {
        **s86_seed("po175-height-width-blocks", seed, source),
        "places": held.places,
        "failed": held.failed,
        "measured": measured,
        "false_passes": {k: {r: round(v[0] * len(ones)) for r, v in by.items()} for k, by in measured.items()},
        "wilson_95": {k: {r: mn.wilson(v[0], len(ones)) for r, v in by.items()} for k, by in measured.items()},
        "intervals": spread,
        "by_band": by_band,
        "by_flux": {
            str(f): shares(
                held.take(held.planted["flux"] == f), score["weight"], score["cutoffs"], ones[held.planted["flux"] == f]
            )
            for f in FLUXES
        },
        "equal_height": equal_height(held),
        "beats": beats,
        "keeps_recovery": keeps,
        "verdict": "withheld" if not whole else "lower" if all(beats.values()) and keeps else "not shown",
    }


def s86_seed(experiment: str, seed: int, source: str) -> dict[str, Any]:
    import qrng_seeds

    script = "docs/evidence/tess-tglc-star-model/po175_height_width.py"
    return {"seed": seed, "seed_source": qrng_seeds.seed_record(script, "--seed", experiment, source)}


def noise_record(out: Path, seed: int, source: str) -> dict[str, Any]:
    held = table(mn.read_table(out / "read-noise.tsv.gz"))
    score = json.loads((out / "score.json").read_text())
    ones = np.ones(len(held.bare["height"]))
    return {
        **s86_seed("po175-height-width-noise", seed, source),
        "maps": len(ones),
        "equal_height": equal_height(held),
        "matched": shares(held, score["weight"], None, ones),
    }


def check_cmd(out: Path) -> None:
    again = {"score": fit_record(out)}
    if (out / "verdict.json").exists():
        stored = json.loads((out / "verdict.json").read_text())
        again["verdict"] = verdict_record(out, NEW, stored["seed"], stored["seed_source"]["sources"][0])
    if (out / "noise.json").exists():
        stored = json.loads((out / "noise.json").read_text())
        again["noise"] = noise_record(out, stored["seed"], stored["seed_source"]["sources"][0])
    for name, value in again.items():
        ps.compare(mn.finite(value), json.loads((out / f"{name}.json").read_text()), name, ps.TABLE_TOLERANCE)
    print("check passed:", ", ".join(again))


def main(argv: list[str] | None = None) -> None:
    import qrng_seeds

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("places", "read", "noise", "fit", "judge", "check"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--calib", type=Path)
    parser.add_argument("--strip", type=Path)
    parser.add_argument("--band", choices=tuple(BANDS))
    parser.add_argument("--bands", default=",".join(NEW), help="bands of the verdict; the old band rehearses it")
    parser.add_argument("--fluxes", default="", help="plant every one of these at every place")
    qrng_seeds.add_seed_argument(parser, "--seed", help="qrng:<draw>#<index>")
    args = parser.parse_args(argv)
    if args.command == "places":
        places_cmd(args.calib, args.out)
    elif args.command == "read":
        fluxes = tuple(float(f) for f in args.fluxes.split(",") if f)
        read_cmd(args.calib, args.strip, args.out, args.band, fluxes)
    elif args.command == "noise":
        noise_cmd(args.calib, args.out, args.seed)
        ps.write_json(args.out / "noise.json", noise_record(args.out, args.seed, args.seed_source))
    elif args.command == "fit":
        ps.write_json(args.out / "score.json", fit_record(args.out))
        print((args.out / "score.json").read_text())
    elif args.command == "judge":
        found = verdict_record(args.out, tuple(args.bands.split(",")), args.seed, args.seed_source)
        ps.write_json(args.out / "verdict.json", mn.finite(found))
        print((args.out / "verdict.json").read_text())
    else:
        check_cmd(args.out)


if __name__ == "__main__":
    main()
