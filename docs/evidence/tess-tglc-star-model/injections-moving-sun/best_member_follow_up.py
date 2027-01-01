"""Follow-up of a sector 59 peak in sector 73 of CCD 4 by the best score over the members near the peak.

    best_member_follow_up.py ROOT BINNED --kernel DE440S --stage STAGE --out FILE

STAGE is geometry, control, false-alarms, peaks, power or more. PREDICTIONS-best-member.md beside this file states the
rules. The score of a peak is the largest forced score over its members. The null is the same largest score with all
members moved together to every other place of the image, so the number of members enters both alike. Two kinds of
place are left out: one where a member shares more than a tenth of its bins with the track of the best member, since a
body would light it up, and one where fewer members have a score than at the peak. The caller holds the
lock of a shared card."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[3] / "gororoba_quantum")]
import nbody_injections as nb  # noqa: E402

import parallel  # noqa: E402

REACH = 120  # places (dx, dy) up to this many pixels away; the image is 357 by 171 pixels at most
NEAR_PX = 3
SHARED = 0.1
LEAST_PLACES = 200
ALPHA = 0.01
BODIES = 64
FLUXES = (0.72, 1.0, 1.5, 2.5)
Array = np.ndarray


class Images:
    """Forced score maps of track shapes in one image cube, normalized as the retained follow-up normalizes them."""

    def __init__(self, data: dict[str, Any], cube: Array, shifts: list[Array]) -> None:
        import blind_s19_cross_search as xs
        import blind_search_s19 as s19

        from tess.blind_search import huber_kappa, matched_filter, score_images

        ccd, times = xs._ccd(), data["times"]
        residual, variance = ccd.stage3_background(np.asarray(cube, dtype=np.float64), times, ccd.BACKGROUND3)
        f, w = matched_filter(residual, variance, xs.gaussian_kernel())
        pad = int(max(np.max(np.abs(s)) for s in shifts)) + 1
        split = int(np.argmax(np.diff(times))) + 1
        self.gpu = ccd.GpuStack(score_images(f, w), f, w, (w > 0).astype(np.float64), split, pad)
        self.kappa, self.cover = huber_kappa(), s19.MIN_COVERAGE * len(times)
        self.shape = cube.shape[1:]
        window = (0, self.shape[0], 0, self.shape[1])
        mean, scale = ccd.empirical_null(self.gpu, shifts, window, self.kappa, self.cover)
        self.torch = self.gpu.torch
        example = self.gpu.stack(shifts[0][:, 0], shifts[0][:, 1])
        self.mean, self.scale = (
            self.torch.as_tensor(x, dtype=example.dtype, device=example.device) for x in (mean, scale)
        )

    def forced(self, shift: Array) -> Any:
        """The forced score at every midpoint pixel, -inf where there is none."""
        t = self.torch
        acc = self.gpu.stack(shift[:, 0], shift[:, 1]).sum(0)
        z = (acc[0] / (np.sqrt(self.kappa) * t.sqrt(t.clamp(acc[2], min=1e-30))) - self.mean) / self.scale
        z = t.where((acc[3] >= self.cover) & (acc[2] > 0) & t.isfinite(z), z, -t.inf)
        z = t.nn.functional.max_pool2d(z[None, None], 3, stride=1, padding=1)[0, 0]
        out = t.full_like(z, -t.inf)
        out[1:-1, 1:-1] = z[1:-1, 1:-1]
        return out


def shared_bins(tracks: Array, best: Array, reach: int = REACH) -> Array:
    """shared[reach + dy, reach + dx]: the largest number of bins, over the member tracks (members, bins, 2) moved by
    (dx, dy), in which a member lies within NEAR_PX (Chebyshev) of the track BEST (bins, 2)."""
    from scipy.ndimage import uniform_filter

    # Bins up to NEAR_PX outside the range count for the places at its rim.
    room, width = reach + NEAR_PX, 2 * NEAR_PX + 1
    side = 2 * room + 1
    most = np.zeros((side, side), dtype=np.int64)
    for track in tracks:
        d = best - track + room
        d = d[((d >= 0) & (d < side)).all(axis=1)]
        hits = np.zeros((side, side))
        np.add.at(hits, (d[:, 1], d[:, 0]), 1.0)
        count = np.rint(uniform_filter(hits, width, mode="constant") * width**2).astype(np.int64)
        np.maximum(most, count, out=most)
    return most[NEAR_PX:-NEAR_PX, NEAR_PX:-NEAR_PX]


def read(images: Images, data: dict[str, Any], members: list[int], at: tuple[int, int] = (0, 0)) -> dict[str, Any]:
    """Best score of the MEMBERS moved by AT, its member and its rank among the other places."""
    import blind_s19_cross_search as xs

    times, t, reach = data["times"], images.torch, REACH
    none = {"score": None, "p": 1.0, "members": len(members), "scored": 0, "places": 0, "best": None}
    if not members:
        return none
    shifts, groups, reference, _ = xs.build_trials(data["pixels"][members], times, times, 0.5 * (times[0] + times[-1]))
    centers = np.rint(reference).astype(np.int64)
    side, (ny, nx) = 2 * reach + 1, images.shape
    grid = count = None
    own = np.full(len(members), -np.inf)
    for shift, group in zip(shifts, groups, strict=True):
        z = images.forced(np.asarray(shift, dtype=np.int64))
        if grid is None:
            grid = t.full((side, side), -t.inf, dtype=z.dtype, device=z.device)
            count = t.zeros((side, side), dtype=t.int32, device=z.device)
        padded = t.nn.functional.pad(z, (reach, reach, reach, reach), value=-t.inf)
        for m in group:
            cx, cy = centers[m]
            if not (0 <= cx < nx and 0 <= cy < ny):
                continue
            part = padded[cy : cy + side, cx : cx + side]
            grid = t.maximum(grid, part)
            count = count + t.isfinite(part)
            own[m] = float(part[reach + at[1], reach + at[0]])
    if grid is None or count is None or not np.isfinite(own).any():
        return none
    k = int(np.argmax(own))
    score = float(own[k])
    tracks = np.empty((len(members), len(times), 2), dtype=np.int64)
    for shift, group in zip(shifts, groups, strict=True):
        for m in group:
            tracks[m] = centers[m] + shift
    shared = shared_bins(tracks, tracks[k] + np.array(at))
    values, have = grid.cpu().numpy(), count.cpu().numpy()
    null = values[(shared <= SHARED * len(times)) & (have >= have[reach + at[1], reach + at[0]]) & np.isfinite(values)]
    p = float((1 + np.count_nonzero(null >= score)) / (1 + len(null))) if len(null) >= LEAST_PLACES else 1.0
    return {
        "score": score,
        "p": p,
        "members": len(members),
        "scored": int(np.isfinite(own).sum()),
        "places": len(null),
        "best": int(members[k]),
    }


class Search:
    """The retained family, images and pixel maps of CCD 4, and the members near a body in sector 59."""

    def __init__(self, root: Path, binned: Path, kernel: str) -> None:
        import blind_s19_cross_data as cd
        import blind_s19_cross_search as xs

        self.xs, self.kernel = xs, kernel
        self.frame, self.skies, _ = cd.setup(root, binned, cd.CANDIDATES["ccd4-0,7"])
        self.d59 = xs.load_dir(root / "59-1-4")
        self.d73 = {key: xs.load_dir(root / key) for key in nb.SEEDS_73}
        pixels = self.d59["pixels"]
        self.column = len(self.d59["times"]) // 2
        self.order = np.argsort(pixels[:, self.column, 0])
        self.ranked = np.asfortranarray(pixels[self.order, self.column].astype(np.float64))
        self.match = {k: xs.match_members(self.d59["params"], d["params"]) for k, d in self.d73.items()}
        self.ok = {k: np.isfinite(d["pixels"]).all(axis=(1, 2)) for k, d in self.d73.items()}
        self.shapes: dict[str, list[Array]] = {}
        for k, d in self.d73.items():
            t = d["times"]
            self.shapes[k] = xs.build_trials(d["pixels"], t, t, 0.5 * (t[0] + t[-1]))[0]

    def images(self, key: str, cube: Array) -> Images:
        return Images(self.d73[key], cube, self.shapes[key])

    def spaced(self, key: str, count: int) -> Array:
        usable = np.flatnonzero(self.ok[key])
        return np.asarray(usable[np.linspace(0, len(usable) - 1, count).round().astype(int)])

    def tracks(self, key: str, data: dict[str, Any], params: Array) -> dict[str, Array]:
        sky = self.skies[key]
        kept = np.isin(sky.times, data["times"])
        r0, v0 = self.frame.states(params)
        items = [(self.kernel, self.frame.t0, sky.times, r, v) for r, v in zip(r0, v0, strict=True)]
        moving = np.stack([nb.project(sky, p) for p in parallel.ordered_map(nb.path_about_sun, items, min_items=2)])
        return {
            "sun_at_rest": sky.track(self.frame, params)[:, kept],
            "sun_moving": moving[:, kept].astype(np.float32),
        }

    def near(self, key: str, paths59: Array) -> list[list[int]]:
        """The distinct usable sector 73 members within 1 pixel of each sector 59 path at every bin."""
        found = nb.members_near(
            self.d59["pixels"], self.order, self.ranked, self.column, paths59, self.xs.MEMBER_TOLERANCE_PX
        )
        return [self.xs.sector73_members(f, self.match[key], self.ok[key]) for f in found]


def control(s: Search, retained: dict[str, Any]) -> dict[str, Any]:
    """The 16 retained bodies in one image copy: best scores against the retained record, and their new ranks."""
    rows, off = [], []
    for key in s.d73:
        chosen, d = s.spaced(key, 16), s.d73[key]
        at73, at59 = s.tracks(key, d, d["params"][chosen]), s.tracks("59-1-4", s.d59, d["params"][chosen])
        for flux in (0.0, 0.72):
            for arm in nb.ARMS:
                cube = s.xs.gaussian_inject(d["cube"], at73[arm], flux) if flux else d["cube"]
                images = s.images(key, cube)
                for m, members in zip(chosen, s.near(key, at59[arm]), strict=True):
                    got = {"key": key, "arm": arm, "flux": flux, "member": int(m), **read(images, d, members)}
                    rows.append(got)
                    (want,) = [
                        r
                        for r in retained["sector73"]
                        if (r["key"], r["arm"], r["flux"], r["member"]) == (key, arm, flux, int(m))
                    ]
                    if got["scored"] != want["near"] or abs((got["score"] or 0) - (want["best_score"] or 0)) > 0.01:
                        off.append([key, arm, flux, int(m), got["score"], want["best_score"]])
                print(key, arm, flux, sum(r["p"] <= ALPHA for r in rows[-16:]), "off", len(off), flush=True)
    return {"rows": rows, "control_rows_off": off}


def false_alarms(s: Search) -> dict[str, Any]:
    """The retained null tracks as peaks: the members near each one's state, moved to its place, ranked without flux."""
    import qrng_seeds

    rows = []
    for key, ref in nb.SEEDS_73.items():
        d = s.d73[key]
        images = s.images(key, d["cube"])
        draws = s.xs.random_track_draws(qrng_seeds.resolve(ref)[0], np.flatnonzero(s.ok[key]))
        drawn = np.array([m for m, _, _ in draws])
        paths = s.skies["59-1-4"].track(s.frame, d["params"][drawn])
        paths = paths[:, np.isin(s.skies["59-1-4"].times, s.d59["times"])]
        for (m, ox, oy), members in zip(draws, s.near(key, paths), strict=True):
            rows.append({"key": key, "member": m, **read(images, d, members, (round(ox), round(oy)))})
        for row in s.near(key, s.tracks("59-1-4", s.d59, d["params"][s.spaced(key, BODIES)])["sun_at_rest"]):
            rows.append({"key": key, "member": None, **read(images, d, row)})
    from scipy.stats import binomtest

    rejected = []
    for key in nb.SEEDS_73:
        scored = [
            r["p"] <= ALPHA for r in rows if r["key"] == key and r["member"] is not None and r["score"] is not None
        ]
        print(key, "null tracks that pass", sum(scored), "of", len(scored), flush=True)
        if binomtest(sum(scored), len(scored), ALPHA, alternative="greater").pvalue < 0.05:
            rejected.append(key)
    return {"rows": rows, "rejected": rejected}


def power(s: Search, partial: Path) -> dict[str, Any]:
    """BODIES bodies per chip, each in its own image copy. The deciding flux comes from the Sun at rest alone."""
    rows: list[dict[str, Any]] = []
    deciding: dict[str, float] = {}
    for key, d in s.d73.items():
        chosen = s.spaced(key, BODIES)
        at73, at59 = s.tracks(key, d, d["params"][chosen]), s.tracks("59-1-4", s.d59, d["params"][chosen])
        near = {arm: s.near(key, at59[arm]) for arm in nb.ARMS}

        def run(
            arm: str, flux: float, key: str = key, d: Any = d, chosen: Any = chosen, at73: Any = at73, near: Any = near
        ) -> int:
            for i, m in enumerate(chosen):
                images = s.images(key, s.xs.gaussian_inject(d["cube"], at73[arm][i : i + 1], flux))
                base = {"key": key, "arm": arm, "flux": flux, "member": int(m)}
                rows.append({**base, "test": "members", **read(images, d, near[arm][i])})
                rows.append({**base, "test": "same_state", **read(images, d, [int(m)])})
            passed = [r for r in rows if (r["key"], r["arm"], r["flux"], r["test"]) == (key, arm, flux, "members")]
            partial.write_text(json.dumps(rows, indent=1, allow_nan=False) + "\n")
            print(key, arm, flux, sum(r["p"] <= ALPHA for r in passed), "of", len(passed), flush=True)
            return sum(r["p"] <= ALPHA for r in passed)

        for flux in FLUXES:
            if run("sun_at_rest", flux) >= BODIES // 2:
                deciding[key] = flux
                break
        for flux in sorted({FLUXES[0], *([deciding[key]] if key in deciding else [])}):
            run("sun_moving", flux)
    return {"rows": rows, "deciding_flux": deciding}


def more(s: Search, partial: Path) -> dict[str, Any]:
    """New bodies of chip 4, three between each two neighbors of the first 64, at 1.0 e/s, for the second look."""
    key, flux = "73-1-4", 1.0
    d, usable = s.d73[key], np.flatnonzero(s.ok[key])
    first = np.linspace(0, len(usable) - 1, BODIES)
    places = (first[:-1, None] + np.array([0.25, 0.5, 0.75]) * (first[1] - first[0])).ravel()
    chosen = usable[places.round().astype(int)]
    if len(np.unique(chosen)) != len(chosen) or np.isin(chosen, s.spaced(key, BODIES)).any():
        raise ValueError("a new body repeats another")
    at73, at59 = s.tracks(key, d, d["params"][chosen]), s.tracks("59-1-4", s.d59, d["params"][chosen])
    rows: list[dict[str, Any]] = []
    for arm in nb.ARMS:
        near = s.near(key, at59[arm])
        for i, m in enumerate(chosen):
            images = s.images(key, s.xs.gaussian_inject(d["cube"], at73[arm][i : i + 1], flux))
            base = {"key": key, "arm": arm, "flux": flux, "member": int(m)}
            rows.append({**base, "test": "members", **read(images, d, near[i])})
            rows.append({**base, "test": "same_state", **read(images, d, [int(m)])})
        partial.write_text(json.dumps(rows, indent=1, allow_nan=False) + "\n")
        print(arm, "done", len(chosen), flush=True)
    return {"rows": rows}


def members_near_peak(
    pixels: Array, times: Array, t0: float, peak: tuple[int, int], best: int, block: int = 100_000
) -> tuple[list[int], bool]:
    """members_near_peak of the cross search, with the distances taken BLOCK members at a time: at once, the 1.9 million
    tracks of sector 59 need over 13 GB."""
    import blind_s19_cross_search as xs

    middle = xs.interpolate_tracks(pixels[best : best + 1], times, np.array([t0]))[0, 0]
    track = np.rint(pixels[best] - middle[None, :]) + np.asarray(peak, dtype=np.float64)[None, :]
    far = np.concatenate(
        [np.linalg.norm(pixels[i : i + block] - track[None], axis=2).max(axis=1) for i in range(0, len(pixels), block)]
    )
    far[~np.isfinite(far)] = np.inf
    near = np.flatnonzero(far <= xs.MEMBER_TOLERANCE_PX)
    return ([int(i) for i in near], False) if len(near) else ([int(np.argmin(far))], True)


def peaks(s: Search) -> dict[str, Any]:
    """The retained sector 59 peaks above their threshold, read again."""
    xs, rows = s.xs, []
    record = HERE.parent / "blind-s19-candidate/cross-sector/59-1-4"
    limit, t = float((record / "threshold.txt").read_text().split()[1]), s.d59["times"]
    for key, d in s.d73.items():
        images = s.images(key, d["cube"])
        for peak in xs._read_peaks(record / "peaks-forward.tsv"):
            if float(peak["score"]) <= limit:
                continue
            near, fallback = members_near_peak(
                s.d59["pixels"], t, 0.5 * (t[0] + t[-1]), (int(peak["x"]), int(peak["y"])), int(peak["best_member"])
            )
            got = read(images, d, xs.sector73_members(near, s.match[key], s.ok[key]))
            rows.append({"key": key, "peak": int(peak["rank"]), "fallback": fallback, **got})
            print(rows[-1], flush=True)
    return {"rows": rows}


def geometry(s: Search) -> dict[str, Any]:
    """Places left per bundle, and the time of one image copy and one bundle. Prints no score."""
    out = []
    for key, d in s.d73.items():
        begin = time.time()
        images = s.images(key, d["cube"])
        ready = time.time() - begin
        paths = s.tracks("59-1-4", s.d59, d["params"][s.spaced(key, 16)])["sun_at_rest"]
        for members in s.near(key, paths):
            begin = time.time()
            got = read(images, d, members)
            out.append([key, got["members"], got["places"], round(time.time() - begin, 2), round(ready, 1)])
    return {"rows": out}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path)
    parser.add_argument("binned", type=Path)
    parser.add_argument("--kernel", required=True)
    parser.add_argument(
        "--stage", choices=("geometry", "control", "false-alarms", "power", "peaks", "more"), required=True
    )
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    begin = time.time()
    s = Search(a.root, a.binned, a.kernel)
    print("loaded in", round(time.time() - begin), "s", flush=True)
    if a.stage == "control":
        got = control(s, json.loads((HERE / "ccd4.json").read_text()))
    elif a.stage in ("power", "more"):
        got = {"power": power, "more": more}[a.stage](s, a.out.with_suffix(".partial.json"))
    else:
        got = {"geometry": geometry, "false-alarms": false_alarms, "peaks": peaks}[a.stage](s)
    got["seconds"] = round(time.time() - begin)
    a.out.write_text(json.dumps(got, indent=1, allow_nan=False) + "\n")
    if got.get("control_rows_off"):
        raise SystemExit("B0 fails: no later stage may run")
    if got.get("rejected"):
        raise SystemExit(f"B1 rejects the test on {got['rejected']}: no later stage may run")


if __name__ == "__main__":
    main()
