"""What the velocity, the time bins and the shape of a peak add to its height.

High maxima of source-free maps are compared with planted sources of like height, and the sector 59 peak with both.

    read --calib CALIB --wide WIDE --out OUT --strip NAME    readings of every map, bare and planted; shape-NAME.tsv.gz
    stars --calib CALIB --wide WIDE --out OUT                the blur of real stars on 59-1-4; star-blur.json
    judge --out OUT                                          shape.json from the retained tables
    check --out OUT                                          the recorded shape.json from the retained tables
"""

import argparse
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "gororoba_quantum")]
import po175_map_null as mn  # noqa: E402
import po175_peak_controls as pc  # noqa: E402
import po175_sector as ps  # noqa: E402

LEAST_Z = 3.5
PLANT_FLUX = 0.55  # e/s: heights of 3.5 to 4.5 are common to plants and chance maxima
# Sigma of the planted blur in px: the filter's own, and about that of the stars on 59-1-4 (star-blur.json: 0.71).
BLURS = (0.80, 0.69)
END_AXIS = np.arange(-4.0, 4.01, 0.5)  # px of drift at either end of the sector
FADE_RING = 2.0
SHAPE_AXIS = np.arange(-2.0, 2.01, 0.25)
SHAPE_RADIUS = 1.75
SEGMENTS = 6
NEAR_PEAK = (4.2, 4.8)
STAR_FLUX = (300.0, 6000.0)
SECTORS = ("59-1-4", "73-1-3", "86-1-4")
FEATURES = ("drift_px", "drift_gain", "fade", "bin_dispersion", "segment_dispersion", "shape_misfit", "shape_width")


def readings(
    images: mn.Images,
    track: np.ndarray,
    times: np.ndarray,
    at: np.ndarray,
    bins: np.ndarray,
    controls: tuple[float, float],
) -> dict[str, float]:
    """The readings of the point at on the bins of its map.  Scores are z against the mean and spread of the controls;
    the two dispersions carry no spread, since a high z selects maps whose spread is small."""
    mean, sd = controls
    kappa = ps.kappa()

    def pixels(path: np.ndarray, shifts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        xy = np.rint(path[bins][None] + at + shifts).astype(int)
        flat = (bins * images.shape[1] + xy[..., 1]) * images.shape[2] + xy[..., 0]
        values = images.flat[flat]
        return values.real.astype(float), values.imag.astype(float)

    def score(u: np.ndarray, w: np.ndarray) -> np.ndarray:
        return np.asarray((u.sum(1) / np.sqrt(kappa * w.sum(1)) - mean) / sd)

    u, w = (v[0] for v in pixels(track, np.zeros((1, 1, 2))))
    if not (w > 0).all():
        raise ValueError("a bin of the map carries no weight at the point")
    height = float(score(u[None], w[None])[0])
    middle = float((w * times[bins]).sum() / w.sum())
    lever = (times[bins] - middle) / float(np.abs(times[bins] - middle).max())
    ends = np.stack(np.meshgrid(END_AXIS, END_AXIS), -1).reshape(-1, 2)
    fading = score(*pixels(track, lever[None, :, None] * ends[:, None]))
    best = int(np.argmax(fading))
    ring = np.abs(np.hypot(*ends.T) - FADE_RING) < 0.26
    amplitude = u.sum() / w.sum()
    steady = float(((u - amplitude * w) ** 2 / w).sum() / kappa / (len(bins) - 1))
    blocks = np.array_split(np.arange(len(bins)), SEGMENTS)
    parts = [(u[b].sum(), w[b].sum()) for b in blocks]
    segments = sum((a - amplitude * b) ** 2 / b for a, b in parts) / kappa / (SEGMENTS - 1)
    shifts = np.stack(np.meshgrid(SHAPE_AXIS, SHAPE_AXIS), -1).reshape(-1, 2)
    shape = score(*pixels(track, shifts[:, None]))
    near = np.hypot(*shifts.T) <= SHAPE_RADIUS
    squared = (shifts[near] ** 2).sum(1)
    widths = np.arange(0.6, 3.01, 0.05)
    models = np.exp(-squared[None] / (2 * widths[:, None] ** 2))
    gains = (models * shape[near]).sum(1) / (models**2).sum(1)
    misfits = np.sqrt(((shape[near] - gains[:, None] * models) ** 2).mean(1))
    fitted = int(np.argmin(misfits))
    return {
        "height": height,
        "drift_px": float(np.hypot(*ends[best])),
        "drift_gain": float(fading[best] - height),
        "fade": float(1.0 - fading[ring].mean() / height),
        "bin_dispersion": steady,
        "segment_dispersion": float(segments),
        "shape_misfit": float(misfits[fitted] / height),
        "shape_width": float(widths[fitted]),
    }


@dataclass
class Reader:
    strip: mn.Strip

    def __call__(self, item: tuple[int, int, float, float, int]) -> list[dict[str, Any]]:
        import blind_s19_cross_search as xs

        cx, cy, mean, sd, index = item
        work = mn.CropCenter(self.strip, np.zeros(0), ps.kappa())
        cube = self.strip.cube(work.box((cx, cy)))
        track, times = self.strip.track - self.strip.crop[:2], self.strip.times
        filtered = ps.Filter(cube, times)
        rows = []
        for flux in (0.0, PLANT_FLUX) if (cx, cy) != (0, 0) else (0.0,):
            here, blur = cube, 0.0
            if flux:
                blur = BLURS[index % len(BLURS)]
                shift = ps.placement(index + 1)[1]
                here = xs.gaussian_inject(cube, (track + shift)[None], flux, blur)
            images = mn.as_images(np.ascontiguousarray(filtered(here), dtype=np.float32))
            if (cx, cy) == (0, 0):
                # the target's own controls; the null tables hold those of every other center
                places = [mn.position(images, track, offset.astype(float), ps.kappa()) for offset in mn.ALL_OFFSETS]
                ruled = mn.rule(places, mn.published(self.strip.sector)[0])
                mean, sd = ruled["mean"], ruled["sd"]
            raw, bins = mn.map_values(images, track, np.arange(len(track)), np.zeros(2), ps.kappa())
            z = (raw - mean) / sd
            peak = ps.fit_peak(z)
            on_track = float(z[int(np.argmin(np.hypot(*ps.GRID.T)))])
            row = {"strip": self.strip.name, "cx": cx, "cy": cy, "flux": flux, "blur": blur, "zmax": peak["zmax"]}
            row |= {"gx": peak["peak"][0], "gy": peak["peak"][1], "edge": int(peak["edge"]), "on_track": on_track}
            found = readings(images, track, times, np.array(peak["peak"]), bins, (mean, sd))
            rows.append({**row, **{k: round(v, 6) for k, v in found.items()}})
        return rows


def read_cmd(calib: Path, wide: Path, out: Path, name: str) -> None:
    import parallel

    strip = mn.load(calib, wide, name)
    if strip.target:
        nulls = mn.tables(pc.NULLS, "crop")[name]
        items = [(0, 0, 0.0, 1.0, 1)]
    else:
        strip = pc.neighbor_strip(strip)
        nulls, items = mn.tables(HERE / "blind-s19-ccd3/po175-peak-controls", "crop")[name], []
    items += [(int(r["cx"]), int(r["cy"]), r["mean"], r["sd"], k) for k, r in enumerate(nulls)]
    start = time.perf_counter()
    rows = parallel.ordered_map(Reader(strip), items, min_items=2)
    mn.write_rows(out / f"shape-{name}.tsv.gz", [r for found in rows for r in found])
    print(f"{name}: {len(items)} maps, {time.perf_counter() - start:.0f} s", flush=True)


def star_blur(image: np.ndarray) -> dict[str, float]:
    """Sigma and light share of a round Gaussian fitted to the isolated, unsaturated stars of a median image."""
    from scipy.optimize import least_squares

    y, x = np.mgrid[-3:4, -3:4]
    found = []
    for j in range(6, image.shape[0] - 6):
        for i in range(6, image.shape[1] - 6):
            patch = image[j - 5 : j + 6, i - 5 : i + 6]
            top = image[j, i] - np.median(patch)
            if image[j, i] != patch.max() or not STAR_FLUX[0] < top < STAR_FLUX[1]:
                continue
            ring = patch.copy()
            ring[2:9, 2:9] = -np.inf
            if ring.max() - np.median(patch) > 0.05 * top:
                continue
            core = image[j - 3 : j + 4, i - 3 : i + 4]

            def misfit(p: np.ndarray, core: np.ndarray = core, top: float = top) -> np.ndarray:
                model = p[4] + p[0] * np.exp(-((x - p[1]) ** 2 + (y - p[2]) ** 2) / (2 * p[3] ** 2))
                return np.asarray((model - core).ravel() / top)

            start = (np.ptp(core), 0.0, 0.0, 0.8, core.min())
            fit = least_squares(misfit, start, x_scale=(top, 1.0, 1.0, 1.0, top)).x
            light = (patch - np.median(np.concatenate([patch[0], patch[-1]]))).sum()
            found.append((abs(fit[3]), fit[0] * 2 * np.pi * fit[3] ** 2 / light))
    table = np.array(found)
    middle = np.median(table, 0)
    return {"stars": len(table), "sigma_px": float(middle[0]), "light_in_core": float(middle[1])}


def area(chance: np.ndarray, planted: np.ndarray) -> float:
    """The chance that a planted source reads above a chance maximum, ties counted half."""
    apart = planted[None] - chance[:, None]
    return float(((apart > 0) + 0.5 * (apart == 0)).mean())


def paired(chance: list[dict[str, Any]], planted: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """For each chance maximum, from the highest down, the planted source nearest in height that no other has taken."""
    if len(planted) < len(chance):
        raise ValueError("too few planted sources to pair one to one")
    free = list(planted)
    found: dict[int, dict[str, Any]] = {}
    for k in sorted(range(len(chance)), key=lambda i: -chance[i]["zmax"]):
        found[k] = free.pop(int(np.argmin([abs(p["zmax"] - chance[k]["zmax"]) for p in free])))
    return [found[k] for k in range(len(chance))]


def judge(out: Path) -> dict[str, Any]:
    rows = [r for f in sorted(out.glob("shape-59*.tsv.gz")) for r in mn.read_table(f)]
    if not rows:
        raise SystemExit("no table")
    peak = next(r for r in rows if r["strip"] == "59-1-4" and (r["cx"], r["cy"]) == (0.0, 0.0))
    kept = [r for r in rows if r is not peak and r["edge"] == 0 and r["zmax"] >= LEAST_Z]
    chance = [r for r in kept if r["flux"] == 0]
    # Half the width of a 95 percent interval of the area for two samples of this size without any difference.
    n = len(chance)
    band = 1.96 * float(np.sqrt((2 * n + 1) / (12 * n * n)))
    by_blur = {}
    for blur in BLURS:
        planted = [r for r in kept if r["flux"] > 0 and r["blur"] == blur]
        twins = paired(chance, planted)
        features = {}
        for name in FEATURES:
            a, b = (np.array([r[name] for r in s]) for s in (chance, twins))
            features[name] = {
                "chance_median": float(np.median(a)),
                "planted_median": float(np.median(b)),
                "area_under_curve": area(a, b),
                "at_peak": peak[name],
                "peak_rank_among_chance": float((a <= peak[name]).mean()),
                "peak_rank_among_planted": float((b <= peak[name]).mean()),
            }
        near = [r for r in planted if NEAR_PEAK[0] <= r["zmax"] < NEAR_PEAK[1]]
        by_blur[f"{blur:.2f}"] = {
            "planted_maxima": len(planted),
            "median_height": [float(np.median([r["zmax"] for r in s])) for s in (chance, twins)],
            "features": features,
            "as_high_as_the_peak": {
                "planted": len(near),
                "rank_of_the_peak": {k: float(np.mean([r[k] <= peak[k] for r in near])) for k in FEATURES},
            },
        }
    return {
        "chance_maxima": n,
        "no_difference_band": [0.5 - band, 0.5 + band],
        "by_blur": by_blur,
        "sectors_combined": combined(out),
    }


def combined(out: Path) -> dict[str, Any] | None:
    """The sum of the three on-track scores over sqrt(3) at the place of 2018 PO175, and on every triple of maps."""
    kept = json.loads((HERE / "blind-s19-ccd3/po175-sector/localize.json").read_text())
    target = [float(kept["sectors"][k]["z_on_track"]) for k in ("59", "73", "86")]
    tables = [out / f"shape-{s}.tsv.gz" for s in SECTORS[:2]]
    if not all(t.exists() for t in tables):
        return None
    nulls = [
        np.array([r["on_track"] for r in mn.read_table(t) if r["flux"] == 0 and (r["cx"], r["cy"]) != (0.0, 0.0)])
        for t in tables
    ]
    nulls.append(
        np.array([r["on_track"] for r in mn.read_table(HERE / "blind-s19-ccd3/po175-sector86-null/null86.tsv.gz")])
    )
    total = float(sum(target))
    last = np.sort(nulls[2])
    pairs = (nulls[0][:, None] + nulls[1][None]).ravel()
    above = int((len(last) - np.searchsorted(last, total - pairs, side="left")).sum())
    triples = len(pairs) * len(last)
    return {
        "on_track": target,
        "combined_z": total / float(np.sqrt(3.0)),
        "null_spread": [float(v.std()) for v in nulls],
        "null_mean": [float(v.mean()) for v in nulls],
        "alone": [float((v >= t).mean()) for v, t in zip(nulls, target, strict=True)],
        "maps": [len(v) for v in nulls],
        "triples": triples,
        "triples_at_or_above": above,
        "share": above / triples,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("read", "stars", "judge", "check"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--calib", type=Path)
    parser.add_argument("--wide", type=Path)
    parser.add_argument("--strip")
    args = parser.parse_args()
    if args.command == "read":
        read_cmd(args.calib, args.wide, args.out, args.strip)
        return
    if args.command == "stars":
        image = np.nanmedian(mn.load(args.calib, args.wide, "59-1-4").cube(), 0)
        ps.write_json(args.out / "star-blur.json", star_blur(image))
        print((args.out / "star-blur.json").read_text())
        return
    found = mn.finite(judge(args.out))
    if args.command == "judge":
        ps.write_json(args.out / "shape.json", found)
        print(json.dumps(found, indent=1))
    else:
        ps.compare(found, json.loads((args.out / "shape.json").read_text()), "shape", ps.TABLE_TOLERANCE)
        print("check passed")


if __name__ == "__main__":
    main()
