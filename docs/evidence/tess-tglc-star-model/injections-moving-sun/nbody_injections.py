"""Score injected bodies that move about a moving Sun with the unchanged cross-sector searches of the TESS record.

    nbody_injections.py ccd3 ROOT FAMILY --kernel DE440S --out FILE [--flux F ...] [--count N]
    nbody_injections.py ccd4 ROOT BINNED --kernel DE440S --out FILE

PREDICTIONS.md beside this file states the arms and the thresholds. ROOT, FAMILY and BINNED are the folders of
blind_s19_ccd3_cross_score.py and blind_s19_cross_data.py. Card runs hold the shared card lock.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

TESS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TESS), str(TESS / "propagator-models"), str(TESS.parents[2] / "gororoba_quantum")]
import propagator_models as pm  # noqa: E402

import parallel  # noqa: E402

ARMS = ("sun_at_rest", "sun_moving")
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json#514"
SEEDS_73 = {
    "73-1-4": "qrng:docs/evidence/anu_qrng/draw-2026-12-21T032937Z.json#1",
    "73-1-3": "qrng:docs/evidence/anu_qrng/draw-2026-12-21T032937Z.json#10",
}
EDGE = (1.0, -1.0, -1.0)  # east, north and radial box coordinates; the distance follows from the admission rule
FLUXES = (0.0, 0.45, 0.68, 0.91, 1.5, 2.5)
KEYS = {59: "59-1-4", 73: "73-1-3"}
Array = np.ndarray


def project(sky: Any, body: Array) -> Array:
    """Pixels (bins, 2) of a heliocentric path at the bins of a sky, by the map of the search."""
    line = body - sky.tess
    x, y = sky.pixels(np.arctan2(line[:, 1], line[:, 0]), np.arcsin(line[:, 2] / np.linalg.norm(line, axis=1)))
    crop = getattr(sky, "crop", (0, 0))
    return np.stack([x - crop[0], y - crop[1]], axis=-1)


def path_about_sun(item: tuple[str, float, Array, Array, Array]) -> Array:
    """Heliocentric n-body path (times, 3) of a body with heliocentric state R0, V0 at T0."""
    kernel, t0, times, r0, v0 = item
    pm.T0 = t0
    path, suns = pm.n_body(pm.Bodies(kernel), r0, v0, times)
    difference: Array = path - suns
    return difference


def halfway(usable: Array, count: int, taken: Array) -> Array:
    """COUNT of the USABLE, evenly spaced and halfway between places of a grid of twice that, none of them TAKEN."""
    chosen = usable[np.linspace(0, len(usable) - 1, 2 * count + 1).round().astype(int)[1::2]]
    if len(set(chosen.tolist()) | set(taken.tolist())) != len(chosen) + len(taken):
        raise ValueError("a new body is among the earlier ones or taken twice")
    return np.asarray(chosen)


def ccd3(
    root: Path,
    famdir: Path,
    kernel: str,
    fluxes: tuple[float, ...],
    count: int,
    partial: Path,
    new: int = 0,
    edges: int = 0,
) -> dict[str, Any]:
    import blind_s19_ccd3_cross_score as sc
    import blind_s19_cross_data as cd
    import blind_s19_cross_search as xs

    _, _, tag = sc.parse_seed(SEED)
    family, space, world, device = sc.prepare(root, famdir)
    frame, null = world.frame, sc.null_directory(famdir, tag)
    offsets, maxima = np.load(null / "offsets.npy"), np.load(null / "maxima.npz")["J"]
    shifts = [[*(tuple(o[a : a + 2]) for o in offsets), (0, 0)] for a in (0, 2)]
    test = np.load(famdir / "test-orbits.npy")
    codes = sc.strip_codes(world, sc.all_tracks(world, test, device))
    usable = np.flatnonzero((codes[59] > 0) & (codes[73] > 0))
    usable = usable[np.argsort(test[usable, 0])]
    retained = usable[np.linspace(0, len(usable) - 1, 16).round().astype(int)]
    picks = np.concatenate([retained[:count], halfway(usable, new, retained)]) if new else retained[:count]
    units = np.array([(u, *EDGE) for u in np.linspace(-1, 1, 4001)])
    line = frame.params_global(units)
    anchor = world.sky19.track(frame, sc.reference_params(frame), device)[0]
    admitted = np.flatnonzero(sc.admit(frame, world.sky19, anchor, line, device))
    orbits = np.vstack([test[picks], line[admitted[0]]])
    print("edge body at unit distance", units[admitted[0], 0], "of", len(admitted), "admitted", flush=True)
    names = [*map(str, picks), "edge"]
    for k, other in enumerate(sc.halton(edges, 3) if edges else []):
        # The nearest admitted orbit at the three other coordinates of a point spread over the near side of the box.
        line = frame.params_global(np.array([(u, *other) for u in np.linspace(-1, 1, 4001)]))
        line = line[sc.admit(frame, world.sky19, anchor, line, device)]
        if len(line) and all(
            (c > 0).all() for c in sc.strip_codes(world, sc.all_tracks(world, line[:1], device)).values()
        ):
            orbits = np.vstack([orbits, line[:1]])
            names.append(f"edge-{k}")
    print(len(names) - len(picks) - 1, "of", edges, "further edge bodies lie in the box and on the strips", flush=True)
    if any((c == 0).any() for c in sc.strip_codes(world, sc.all_tracks(world, orbits, device)).values()):
        raise ValueError("a body leaves the strips of the search")

    planted: dict[tuple[str, bytes], Array] = {}
    search_track = sc.Sky.track

    def track(self: Any, frame: Any, P: Array, device: Any = None) -> Array:
        """The planted path of a body in the moving-Sun arm, and the track of the search for every other row."""
        rows = [(self.key, row.tobytes()) for row in np.asarray(P)] if len(P) <= len(orbits) else []
        if rows and all(row in planted for row in rows):
            return np.stack([planted[row] for row in rows])
        return search_track(self, frame, P, device)

    moving: dict[tuple[str, bytes], Array] = {}
    states = [tuple(x[0] for x in frame.states(orbit[None])) for orbit in orbits]
    items = [(kernel, frame.t0, world.skies[key].times, *state) for state in states for key in KEYS.values()]
    bent = iter(parallel.ordered_map(path_about_sun, items, min_items=2))
    shift_px = []
    for orbit, (r0, v0) in zip(orbits, states, strict=True):
        size = 0.0
        for key in KEYS.values():
            sky = world.skies[key]
            rest = project(sky, cd.kepler(r0[None], v0[None], sky.times - frame.t0)[0])
            if np.abs(rest - sky.track_numpy(frame, orbit[None])[0]).max() > 1e-6:
                raise ValueError("the pixel map differs from the one of the search")
            moving[key, orbit.tobytes()] = project(sky, next(bent))
            size = max(size, float(np.linalg.norm(moving[key, orbit.tobytes()] - rest, axis=1).max()))
        shift_px.append(size)
    sc.Sky.track = track
    strips = {key: world.strips[key].cube() for key in KEYS.values()}
    out: list[dict[str, Any]] = []
    for arm in ARMS:
        planted.clear()
        planted.update(moving if arm == "sun_moving" else {})
        started = time.time()
        groups = sc.injection_neighborhoods(world, family.slabs, orbits, KEYS, device)
        print(
            arm, "members near the bodies", [len(p) for p, _ in groups], round(time.time() - started), "s", flush=True
        )
        for name, orbit, size, (P, packed) in zip(names, orbits, shift_px, groups, strict=True):
            at = {k: world.skies[k].track(frame, orbit[None], device)[0] for k in KEYS.values()}
            gap = np.zeros(len(P))
            for key in KEYS.values():
                sky = world.skies[key]
                cover = sky.on_strip(at[key][None])[0]
                if len(P):
                    gaps = np.linalg.norm(sky.track(frame, P, device)[:, cover] - at[key][cover], axis=2)
                    gap = np.maximum(gap, gaps.max(axis=1))
            keep = gap <= sc.NEAR_PX
            P, packed, gap = P[keep], packed[keep], gap[keep]
            nearest = int(np.argmin(gap)) if len(gap) else -1
            base = {"arm": arm, "body": name, "d_au": float(orbit[0]), "near": len(P), "model_shift_px": size}
            base["nearest_px"] = float(gap[nearest]) if len(gap) else None
            base["nearest_d_au"] = float(P[nearest, 0]) if len(gap) else None
            for flux in fluxes if not name.startswith("edge-") else (None,):
                row = {**base, "flux": flux, "J": None, "p": 1.0, "S59": None, "S73": None, "best_d_au": None}
                out.append(row)
                if flux is None or not len(P):
                    continue
                scorers = {}
                for key in KEYS.values():
                    cube = xs.gaussian_inject(strips[key], at[key][None], flux, sc.KERNEL_SIGMA_PX)
                    images = sc.strip_products(cube, world.skies[key].times, sc.MODES, device)[0]
                    scorers[key] = sc.Scorer(world.skies[key], images, device)
                X = sc.sector_scores(world, scorers, P, packed, *shifts)
                z59, z73 = sc.loo_normalize(X[59]), sc.loo_normalize(X[73])
                J = sc.joint(z59, z73)[:, -1]
                if not np.isfinite(J).any():
                    continue
                m = int(np.nanargmax(J))
                row.update(J=float(J[m]), p=sc.p_value(J[m], maxima), best_d_au=float(P[m, 0]))
                row.update(S59=float(z59[m, -1]), S73=float(z73[m, -1]))
            print(
                arm,
                name,
                [(r["flux"], r["J"] and round(r["J"], 3), round(r["p"], 4)) for r in out[-len(fluxes) :]],
                flush=True,
            )
            partial.write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    sc.Sky.track = search_track
    off = []
    for flux in fluxes:
        path = TESS / f"blind-s19-ccd3/cross-sector/narrow/injections-pixel-{flux:g}.tsv"
        if not path.exists():
            continue
        with path.open() as f:
            kept = {row["orbit"]: row for row in csv.DictReader(f, delimiter="\t")}
        for got in out:
            if got["arm"] == "sun_at_rest" and got["flux"] == flux and got["body"] in kept:
                want = kept[got["body"]]
                same = abs((got["J"] or 0) - float(want["J"])) <= 0.01 and got["near"] == int(want["near"])
                if not same or abs(got["p"] - float(want["p"])) > 1e-6:
                    off.append([flux, got["body"], got["J"], float(want["J"]), got["p"], float(want["p"])])
    return {"rows": out, "control_rows_off": off, "null_maxima": len(maxima)}


def members_near(
    pixels: Array, order: Array, ranked: Array, column: int, paths: Array, tolerance: float
) -> list[Array]:
    """For each path the members whose track stays within TOLERANCE pixels of it at every bin. ORDER sorts the members
    by x at bin COLUMN and RANKED holds their (x, y) there in order; a near member must be near there too. The tracks
    lie bin by bin in memory, so the candidates of all paths narrow together, one bin after the other."""
    reach = tolerance + 0.01
    bounds = np.searchsorted(ranked[:, 0], paths[:, column, :1].astype(np.float64) + (-reach, reach))
    found = [
        np.sort(order[low:high][np.abs(ranked[low:high, 1] - y) <= reach])
        for (low, high), y in zip(bounds, paths[:, column, 1].astype(np.float64), strict=True)
    ]
    member, owner = np.concatenate(found), np.repeat(np.arange(len(paths)), [len(f) for f in found])
    for b in range(pixels.shape[1]):
        near = np.linalg.norm(pixels[member, b] - paths[owner, b], axis=1) <= tolerance
        member, owner = member[near], owner[near]
    return np.split(member, np.searchsorted(owner, np.arange(1, len(paths))))


def ccd4(root: Path, binned: Path, kernel: str) -> dict[str, Any]:
    import blind_s19_cross_data as cd
    import blind_s19_cross_search as xs

    import qrng_seeds

    frame, skies, _ = cd.setup(root, binned, cd.CANDIDATES["ccd4-0,7"])
    record = TESS / "blind-s19-candidate/cross-sector"

    def paths(key: str, data: dict[str, Any], params: Array) -> dict[str, Array]:
        """Both tracks of each parameter row at the bins that load_dir keeps."""
        sky = skies[key]
        kept = np.isin(sky.times, data["times"])
        r0, v0 = frame.states(params)
        rest = sky.track(frame, params)[:, kept]
        items = [(kernel, frame.t0, sky.times, r, v) for r, v in zip(r0, v0, strict=True)]
        bent = parallel.ordered_map(path_about_sun, items, min_items=2)
        moving = np.stack([project(sky, path) for path in bent])[:, kept]
        return {"sun_at_rest": rest, "sun_moving": moving.astype(np.float32)}

    d59 = xs.load_dir(root / "59-1-4")
    times, t59 = d59["times"], 0.5 * (d59["times"][0] + d59["times"][-1])
    usable = np.flatnonzero(np.isfinite(d59["pixels"]).all(axis=(1, 2)))
    picks = usable[np.linspace(0, len(usable) - 1, 16).round().astype(int)]
    tracks = paths("59-1-4", d59, d59["params"][picks])
    if np.abs(tracks["sun_at_rest"] - d59["pixels"][picks]).max() > 1e-3:
        raise ValueError("the rebuilt tracks differ from the family file")
    limit = float((record / "59-1-4/threshold.txt").read_text().split()[1])
    rows: list[dict[str, Any]] = []
    for flux in (0.0, 0.36, 0.72):
        result = None
        for arm in ARMS:
            if flux or result is None:
                cube = xs.gaussian_inject(d59["cube"], tracks[arm], flux) if flux else d59["cube"]
                result = xs._search_pass(d59, cube, reverse=False)
            for m, path in zip(picks, tracks[arm], strict=True):
                at = xs.interpolate_tracks(path[None], times, np.array([t59]))[0, 0]
                x, y, r = int(np.rint(at[0])), int(np.rint(at[1])), xs.INJECT_RADIUS_PX
                patch = result["snr"][max(0, y - r) : y + r + 1, max(0, x - r) : x + r + 1]
                best = float(np.nanmax(patch)) if np.isfinite(patch).any() else None
                rows.append(
                    {
                        "arm": arm,
                        "flux": flux,
                        "member": int(m),
                        "x": x,
                        "y": y,
                        "snr": best,
                        "passes": bool(best and best > limit),
                    }
                )
            print(arm, flux, sum(r["passes"] for r in rows[-16:]), flush=True)
    off = []
    for flux in (0.36, 0.72):
        with (record / f"59-1-4/injections-{flux:g}.tsv").open() as f:
            for want in csv.DictReader(f, delimiter="\t"):
                (row,) = [r for r in rows if (r["arm"], r["flux"], r["member"]) == (ARMS[0], flux, int(want["member"]))]
                if abs((row["snr"] or 0) - float(want["snr"])) > 0.01 or row["passes"] != bool(int(want["recovered"])):
                    off.append([flux, row["member"], row["snr"], float(want["snr"])])

    follow: list[dict[str, Any]] = []
    column = len(times) // 2
    order = np.argsort(d59["pixels"][:, column, 0])
    ranked = np.asfortranarray(d59["pixels"][order, column].astype(np.float64))  # each column in one piece
    for key, ref in SEEDS_73.items():
        d73 = xs.load_dir(root / key)
        usable73 = np.flatnonzero(np.isfinite(d73["pixels"]).all(axis=(1, 2)))
        chosen = usable73[np.linspace(0, len(usable73) - 1, 16).round().astype(int)]
        at73, at59 = paths(key, d73, d73["params"][chosen]), paths("59-1-4", d59, d73["params"][chosen])
        match = xs.match_members(d59["params"], d73["params"])
        begin = time.time()
        close = {
            arm: members_near(d59["pixels"], order, ranked, column, at59[arm], xs.MEMBER_TOLERANCE_PX) for arm in ARMS
        }
        print(key, "neighbors of 32 paths in", round(1000 * (time.time() - begin)), "ms", flush=True)
        for flux in (0.0, 0.72):
            for arm in ARMS:
                if flux or arm == ARMS[0]:  # without flux both arms read one cube
                    cube = xs.gaussian_inject(d73["cube"], at73[arm], flux) if flux else d73["cube"]
                    forced, ok = xs._forced_scorer(d73, cube)
                    draws = xs.random_track_draws(qrng_seeds.resolve(ref)[0], np.flatnonzero(ok))
                    null = np.array([forced(m, ox, oy) for m, ox, oy in draws])
                for i, m in enumerate(chosen):
                    own = forced(int(m), 0.0, 0.0)
                    members = xs.sector73_members(close[arm][i], match, ok)
                    scores = [forced(n, 0.0, 0.0) for n in members]
                    ps = [xs.rank_p_value(s, null) for s in scores if np.isfinite(s)]
                    top = members[int(np.nanargmax(scores))] if ps else None
                    follow.append(
                        {
                            "key": key,
                            "arm": arm,
                            "flux": flux,
                            "member": int(m),
                            "d_au": float(d73["params"][m, 0]),
                            "same_state_score": own if np.isfinite(own) else None,
                            "same_state_p": xs.rank_p_value(own, null) if np.isfinite(own) else 1.0,
                            "near": len(ps),
                            "best_score": float(np.nanmax(scores)) if ps else None,
                            "best_d_au": float(d73["params"][top, 0]) if ps else None,
                            "p": xs.peak_p73(ps),
                            "model_shift_px": float(
                                np.linalg.norm(at73["sun_moving"][i] - at73["sun_at_rest"][i], axis=1).max()
                            ),
                        }
                    )
                print(key, arm, flux, sum(r["p"] <= xs.ALPHA for r in follow[-16:]), flush=True)
        with (record / f"{key}/injections73-0.72-index{ref.split('#')[1]}.tsv").open() as f:
            for want in csv.DictReader(f, delimiter="\t"):
                (row,) = [
                    r
                    for r in follow
                    if (r["key"], r["arm"], r["flux"], r["member"]) == (key, ARMS[0], 0.72, int(want["member"]))
                ]
                score, p = float(want["score73"]), float(want["p_single"])
                if abs((row["same_state_score"] or 0) - score) > 0.01 or abs(row["same_state_p"] - p) > 1e-6:
                    off.append([key, row["member"], row["same_state_score"], score])
    return {"sector59": rows, "threshold": limit, "sector73": follow, "control_rows_off": off}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=("ccd3", "ccd4"))
    parser.add_argument("root", type=Path)
    parser.add_argument("other", type=Path, help="FAMILY (ccd3) or BINNED (ccd4)")
    parser.add_argument("--kernel", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--flux", type=float, nargs="+", default=list(FLUXES))
    parser.add_argument("--count", type=int, default=16, help="of the 16 retained bodies of ccd3")
    parser.add_argument("--edges", type=int, default=0, help="points of the near side of the ccd3 box, members only")
    parser.add_argument("--new", type=int, default=0, help="further bodies of ccd3, halfway between places of a grid")
    a = parser.parse_args()
    begin = time.time()
    if a.set == "ccd3":
        got = ccd3(
            a.root, a.other, a.kernel, tuple(a.flux), a.count, a.out.with_suffix(".partial.json"), a.new, a.edges
        )
    else:
        got = ccd4(a.root, a.other, a.kernel)
    got["seconds"] = round(time.time() - begin)
    a.out.write_text(json.dumps(got, indent=1, allow_nan=False) + "\n")
    print("control rows off:", len(got["control_rows_off"]))


if __name__ == "__main__":
    main()
