"""What the forced sector 20 read loses for a body between the members of its orbit family.

  blind_s19_cross_gaps.py tracks ROOT BINNED OUT --seed qrng:<draw>#<index>
  blind_s19_cross_gaps.py bodies ROOT BINNED OUT FLUX [--tail] --seed qrng:<draw>#<index>
  blind_s19_cross_gaps.py places ROOT OUT
  blind_s19_cross_gaps.py thinned DIR OUT FLUX
  blind_s19_cross_gaps.py shifted DIR OUT FLUX
  blind_s19_cross_gaps.py report OUT [--check]

ROOT is the directory of blind_s19_cross_data.py with the camera 3 CCD 2 cutouts, BINNED its binned sector 19 cube and
DIR a stand-in of blind_s19_cross_standin.py. The gap of a track is its distance from the nearest member in the bin
where the two are farthest apart, the measure of the family's 1 px rule.

`tracks` reads no pixels: for 3,000 orbits drawn from the family's envelope it gives the gap and the response of the
read. A trial that stands d px from a body of sigma 0.8 px keeps exp(-d^2 / 2.56) of the score; the response is the mean
over the bins, the largest over the family's shift sequences and the 3 x 3 pixels about each midpoint. `bodies` injects
the first 48 of those orbits into the sector 20 cutout, three at each registered place, and beside each the nearest
member's track at the same place and flux. `thinned` injects 16 members of a stand-in and reads each with the family
that is left once every member within a gap of 0.25, 0.5, 0.75 or 1 px is removed.

`bodies --tail` takes the drawn orbits at least 0.5 px from every member. `places` reads the registered places without
a body, so that a gain, the score that a body adds, can be formed. `shifted` repeats `thinned` on 16 other members,
removes a member if any of its 3 x 3 pixel steps lies within the gap, and keeps the normalization of the whole family.
The record is PREDICTIONS-blind-s19-cross-gaps.md.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_s19_cross_search as cross  # noqa: E402

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

CANDIDATE, KEY = "cam3-ccd2-0,7", "20-3-4"
STANDINS = ("sector20-row5", "sector20-row85", "sector20-dense-row85")
FLUXES = (0.26, 0.4, 0.5, 0.6, 0.7, 0.8)
THIN_FLUX = 0.5
GAPS = (0.0, 0.25, 0.5, 0.75, 1.0)
ORBITS, BODIES = 3000, 48
TAIL_PX, TAIL = 0.5, 34  # the drawn orbits at least TAIL_PX from every member, and their count under the record's seed
STEPS = [np.array([x, y]) for x in (-1, 0, 1) for y in (-1, 0, 1)]


def gaps(pixels: np.ndarray, track: np.ndarray) -> np.ndarray:
    """Every member's distance from a track in the bin where the two are farthest apart."""
    return np.linalg.norm(pixels - track, axis=2).max(axis=1)


def member_paths(data: dict, pixels: np.ndarray) -> np.ndarray:
    """The whole pixels that the read stacks for each member: its shifts about its midpoint pixel."""
    times = data["times"]
    shifts, members_of, reference, _ = cross.build_trials(pixels, times, times, 0.5 * (times[0] + times[-1]))
    out = np.full(pixels.shape, np.nan)
    for shift, members in zip(shifts, members_of, strict=True):
        out[members] = np.rint(reference[members])[:, None] + shift
    return out


def kept(off: np.ndarray) -> np.ndarray:
    """The share of a perfect match that is left at these offsets (..., bins, 2) of a trial from a body."""
    return np.exp(-(off**2).sum(axis=-1) / (4.0 * cross.SIGMA_PX**2)).mean(axis=-1)


def _response(item: tuple[np.ndarray, np.ndarray]) -> list[float]:
    bodies, path = item
    return [max(kept(body - path - s).max() for s in STEPS) for body in bodies]


def responses(data: dict, bodies: np.ndarray, pixels: np.ndarray | None = None) -> np.ndarray:
    """The share of its score that the read keeps for each body, from the tracks alone."""
    every = member_paths(data, data["pixels"] if pixels is None else pixels)
    path = np.unique(every[np.isfinite(every).all(axis=(1, 2))], axis=0)
    items = [(bodies[k : k + 100], path) for k in range(0, len(bodies), 100)]
    return np.concatenate(parallel.ordered_map(_response, items, min_items=4))


def _nearest(item: tuple[np.ndarray, np.ndarray]) -> list[tuple[int, float]]:
    bodies, pixels = item
    held = [gaps(pixels, body) for body in bodies]
    return [(int(g.argmin()), float(g.min())) for g in held]


def nearest(pixels: np.ndarray, bodies: np.ndarray) -> list[tuple[int, float]]:
    """The nearest member of each body and its gap."""
    items = [(bodies[k : k + 250], pixels) for k in range(0, len(bodies), 250)]
    return [n for part in parallel.ordered_map(_nearest, items, min_items=4) for n in part]


def shifted_gaps(pixels: np.ndarray, track: np.ndarray) -> np.ndarray:
    """The gaps of every member after the one of the 3 x 3 pixel steps that brings it nearest to a track."""
    return np.min([gaps(pixels + s, track) for s in STEPS], axis=0)


def load(directory: Path) -> dict:
    data = cross.load_dir(directory)
    data["pixels"] = data["pixels"].astype(np.float64)
    return data


def envelope(root: Path, binned: Path, seed: int) -> tuple[dict, np.ndarray]:
    """The sector 20 cutout with its family, and the tracks of ORBITS orbits drawn evenly in the family's unit cube."""
    import blind_s19_cross_data as source

    data = load(root / KEY)
    frame, skies, _ = source.setup(root, binned, source.CANDIDATES[CANDIDATE])
    unit = 2.0 * np.random.default_rng(seed).uniform(size=(ORBITS, 4)) - 1.0
    (drawn,) = source.tracks(frame, [skies[KEY]], frame.params_from_unit(unit))
    kept = np.isin(np.load(root / KEY / "time.npy"), data["times"])
    return data, drawn[:, kept].astype(np.float64)


def read(data: dict, body: np.ndarray, place: tuple[int, int], flux: float) -> tuple[float, float]:
    """The score and the rank of a body injected at a place."""
    cube = cross.gaussian_inject(data["cube"], (body + np.array(place))[None], flux)
    best, exclude, _ = cross.bundle_places(data, cube)
    return cross.place_p_value(best, place, exclude)[:2]


def table(path: Path, head: str, rows: list[tuple[Any, ...]]) -> None:
    path.write_text(head + "\n" + "".join("\t".join(str(c) for c in r) + "\n" for r in rows))
    print(f"{path.name}: written")


def tracks_cmd(root: Path, binned: Path, out: Path, seed: int) -> None:
    data, drawn = envelope(root, binned, seed)
    pixels, path = data["pixels"], member_paths(data, data["pixels"])
    on_member, rows = responses(data, pixels), []
    for body, own, (m, gap) in zip(drawn, responses(data, drawn), nearest(pixels, drawn), strict=True):
        shares = (own, on_member[m], kept(body - pixels[m]), kept(body - path[m]))
        rows.append((f"{gap:.3f}", m, *(f"{s:.4f}" for s in shares)))
    head = "gap_px\tmember\tresponse\tresponse_member\tresponse_unrounded\tresponse_nearest_path"
    table(out / "envelope-tracks.tsv", head, rows)


def bodies_cmd(root: Path, binned: Path, out: Path, flux: float, seed: int, tail: bool = False) -> None:
    data, drawn = envelope(root, binned, seed)
    if tail:
        drawn = drawn[[gap >= TAIL_PX for _, gap in nearest(data["pixels"], drawn)]]
    else:
        drawn = drawn[:BODIES]
    rows = []
    for k, body in enumerate(drawn):
        place = cross.INJECT_PLACES[k % len(cross.INJECT_PLACES)]
        gap = gaps(data["pixels"], body)
        member = int(gap.argmin())
        cells = ["{:.4f}\t{:.6f}".format(*read(data, b, place, flux)) for b in (body, data["pixels"][member])]
        rows.append((*place, member, f"{gap[member]:.3f}", *cells))
    head = "dx\tdy\tmember\tgap_px\tscore_between\tp_between\tscore_member\tp_member"
    table(out / f"envelope-{'tail' if tail else 'bodies'}-{flux:g}.tsv", head, rows)


def thinned_cmd(directory: Path, out: Path, flux: float) -> None:
    data = load(directory)
    picks = cross.spaced_members(data, len(cross.INJECT_PLACES))
    rows = []
    for m, place in zip(picks, cross.INJECT_PLACES, strict=True):
        body = data["pixels"][m]
        gap = gaps(data["pixels"], body)
        for least in GAPS:
            left = data["pixels"][gap >= least]
            score, p = read({**data, "pixels": left}, body, place, flux)
            response = responses(data, body[None], left)[0]
            nearest = gap[gap >= least].min()
            cells = (f"{nearest:.3f}", f"{response:.4f}", f"{score:.4f}", f"{p:.6f}")
            rows.append((int(m), *place, least, len(left), *cells))
    head = "member\tdx\tdy\tleast_gap_px\tmembers_left\tnearest_px\tresponse\tscore\tp"
    table(out / f"{directory.name}-thinned-{flux:g}.tsv", head, rows)


class Maps(NamedTuple):
    """The forced score map of every shift sequence of one cube, under the normalization of the whole family."""

    maps: list[tuple[np.ndarray, np.ndarray]]
    centers: np.ndarray
    exclude: int
    shape: tuple[int, int]

    def read(self, keep: np.ndarray, place: tuple[int, int]) -> tuple[float, float]:
        """The score and the rank of a place among the members of keep."""
        some = [(z, self.centers[m[keep[m]]]) for z, m in self.maps if keep[m].any()]
        return cross.place_p_value(cross.bundle_best(some, self.shape), place, self.exclude)[:2]


def score_maps(data: dict, cube: np.ndarray) -> Maps:
    maps, shifts, members_of, centers, shape = cross.trial_scores(data, cube)
    held = [(cross.forced_map(z), np.asarray(m)) for z, m in maps]
    return Maps(held, centers, cross.bundle_exclusion(shifts, members_of, centers), shape)


def places_cmd(root: Path, out: Path) -> None:
    data = load(root / KEY)
    maps, every = score_maps(data, data["cube"]), np.ones(len(data["pixels"]), dtype=bool)
    rows = [(*place, f"{maps.read(every, place)[0]:.4f}") for place in cross.INJECT_PLACES]
    table(out / "envelope-places.tsv", "dx\tdy\tscore", rows)


def shifted_cmd(directory: Path, out: Path, flux: float) -> None:
    data = load(directory)
    count = len(cross.INJECT_PLACES)
    picks = cross.spaced_members(data, 2 * count + 1)[1::2]
    plain, rows = score_maps(data, data["cube"]), []
    for m, place in zip(picks, cross.INJECT_PLACES, strict=True):
        body = data["pixels"][m]
        gap = shifted_gaps(data["pixels"], body)
        maps = score_maps(data, cross.gaussian_inject(data["cube"], (body + np.array(place))[None], flux))
        for least in GAPS:
            keep = gap >= least
            response = responses(data, body[None], data["pixels"][keep])[0]
            score, p = maps.read(keep, place)
            cells = (f"{gap[keep].min():.3f}", f"{response:.4f}", f"{score:.4f}", f"{p:.6f}")
            rows.append((int(m), *place, least, int(keep.sum()), *cells, f"{plain.read(keep, place)[0]:.4f}"))
    head = "member\tdx\tdy\tleast_gap_px\tmembers_left\tnearest_px\tresponse\tscore\tp\tscore_without"
    table(out / f"{directory.name}-shifted-{flux:g}.tsv", head, rows)


def report(out: Path) -> str:
    def rows(name: str, count: int) -> dict[str, np.ndarray]:
        with (out / name).open() as handle:
            held = list(csv.DictReader(handle, delimiter="\t"))
        columns = {k: np.array([float(r[k]) for r in held]) for k in held[0]} if held else {}
        if len(held) != count or not all(np.isfinite(v).all() for v in columns.values()):
            raise ValueError(f"{name} does not hold {count} reads with a value")
        return columns

    def spread(values: np.ndarray) -> str:
        low, middle, high = np.quantile(values, (0.05, 0.5, 0.95))
        return f"{middle:.3f} ({low:.3f} to {high:.3f})"

    t = rows("envelope-tracks.tsv", ORBITS)
    ratio = t["response"] / t["response_member"]
    lines = [
        "median (5 and 95 percent) throughout",
        f"tracks: {ORBITS} orbits, gap {spread(t['gap_px'])} px, largest {t['gap_px'].max():.3f}",
        f"tracks: response over that of the nearest member {spread(ratio)}, least {ratio.min():.3f}",
    ]
    for name, pick in (("all", t["gap_px"] > 0), (f"at least {TAIL_PX} px", t["gap_px"] >= TAIL_PX)):
        s = {k: v[pick] for k, v in t.items()}
        lines.append(
            f"tracks, {name}: formula at the gap {np.median(np.exp(-(s['gap_px'] ** 2) / 2.56)):.3f}, "
            f"the unrounded nearest member {np.median(s['response_unrounded']):.3f}, "
            f"a body on a member {np.median(s['response_member']):.3f}, and over that "
            f"the path of the nearest member {np.median(s['response_nearest_path'] / s['response_member']):.3f} "
            f"and the whole read {np.median(s['response'] / s['response_member']):.3f} (medians of {pick.sum()}), "
            f"{s['response'].sum() / s['response_member'].sum():.3f} as a ratio of sums"
        )
    for flux in FLUXES:
        b = rows(f"envelope-bodies-{flux:g}.tsv", BODIES)
        pairs = spread(b["score_between"] / b["score_member"])
        lines.append(
            f"bodies, {flux:.2f} e/s: score between over score on the member {pairs}, "
            f"summed scores {b['score_between'].sum() / b['score_member'].sum():.3f}"
        )
    plain = rows("envelope-places.tsv", len(cross.INJECT_PLACES))
    without = dict(zip(zip(plain["dx"], plain["dy"], strict=True), plain["score"], strict=True))
    for name, count in [(f"bodies-{f:g}", BODIES) for f in FLUXES] + [(f"tail-{THIN_FLUX:g}", TAIL)]:
        b = rows(f"envelope-{name}.tsv", count)
        base = np.array([without[k] for k in zip(b["dx"], b["dy"], strict=True)])
        between, member = ((b[k] - base).sum() for k in ("score_between", "score_member"))
        found = [int((b[k] <= cross.ALPHA).sum()) for k in ("p_between", "p_member")]
        # three bodies share a place, so the spread among the places, not that among the bodies, is the error of a rate
        ranks = zip(b["dx"], b["dy"], b["p_between"], strict=True)
        at: dict[tuple[float, float], list[bool]] = {}
        for x, y, p in ranks:
            at.setdefault((x, y), []).append(bool(p <= cross.ALPHA))
        rates = [np.mean(v) for v in at.values()]
        error = np.std(rates, ddof=1) / len(rates) ** 0.5
        lines.append(
            f"{name}: gap {spread(b['gap_px'])} px, summed gain between over on members {between / member:.3f}, "
            f"found {found[0]} and {found[1]} of {count}, "
            f"rate over places {np.mean(rates):.2f} with a standard error of {error:.2f}"
        )
        agree = ((b["p_between"] <= cross.ALPHA) == (b["p_member"] <= cross.ALPHA)).sum()
        above, below = ([v for (_, y), v in at.items() if side * y >= 8] for side in (1, -1))
        none = [f"({x:.0f}, {y:.0f})" for (x, y), v in at.items() if not any(v)]
        whole = sum(all(v) for v in at.values())
        lines.append(
            f"{name}: pairs that agree {agree}, places that recover all {whole} of {len(at)}, "
            f"none {', '.join(none) or 'at no place'}; "
            f"rows above the family's place {sum(map(sum, above))} of {sum(map(len, above))}, "
            f"below {sum(map(sum, below))} of {sum(map(len, below))}"
        )
    for arm in ("thinned", "shifted"):
        held = [rows(f"{n}-{arm}-{THIN_FLUX:g}.tsv", len(GAPS) * len(cross.INJECT_PLACES)) for n in STANDINS]
        joined = {k: np.concatenate([h[k] for h in held]).reshape(-1, len(GAPS)) for k in held[0]}
        for j, least in enumerate(GAPS):
            near = joined["nearest_px"][:, j]
            text = (
                f"{arm} to {least:.2f} px: nearest {spread(near)} px, "
                f"score over the full family's {spread(joined['score'][:, j] / joined['score'][:, 0])}, "
                f"from the tracks {spread(joined['response'][:, j] / joined['response'][:, 0])}, "
                f"formula at that gap {spread(np.exp(-(near**2) / 2.56))}, "
                f"found {(joined['p'][:, j] <= cross.ALPHA).sum()} of {len(near)}"
            )
            if arm == "shifted":
                gain = (joined["score"] - joined["score_without"]).sum(axis=0)
                text += f", summed gain over the full family's {gain[j] / gain[0]:.3f}"
            lines.append(text)
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("tracks", "bodies"):
        s = sub.add_parser(name)
        for part in ("root", "binned", "out"):
            s.add_argument(part, type=Path)
        if name == "bodies":
            s.add_argument("flux", type=float)
            s.add_argument("--tail", action="store_true", help="the drawn orbits at least 0.5 px from every member")
        qrng_seeds.add_seed_argument(s, "--seed", required=True, help="qrng:<draw>#<index> of the drawn orbits")
    s = sub.add_parser("places")
    s.add_argument("root", type=Path)
    s.add_argument("out", type=Path)
    for name in ("thinned", "shifted"):
        s = sub.add_parser(name)
        s.add_argument("dir", type=Path)
        s.add_argument("out", type=Path)
        s.add_argument("flux", type=float)
    s = sub.add_parser("report")
    s.add_argument("out", type=Path)
    s.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.cmd == "report":
        text = report(args.out)
        if not args.check:
            (args.out / "summary.txt").write_text(text)
        elif (args.out / "summary.txt").read_text() != text:
            raise SystemExit("summary.txt differs from its recomputation")
        print(text, end="")
    elif args.cmd == "tracks":
        tracks_cmd(args.root, args.binned, args.out, args.seed)
    elif args.cmd == "places":
        places_cmd(args.root, args.out)
    elif args.flux <= 0:
        raise SystemExit(f"{args.cmd} takes a flux above 0")
    elif args.cmd == "bodies":
        bodies_cmd(args.root, args.binned, args.out, args.flux, args.seed, args.tail)
    else:
        (thinned_cmd if args.cmd == "thinned" else shifted_cmd)(args.dir, args.out, args.flux)


if __name__ == "__main__":
    main()
