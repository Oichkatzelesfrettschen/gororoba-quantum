"""The best-member follow-up ranked against eight orientations of the member group, for a false-alarm rate of 1 percent.

    best_member_eight.py ROOT BINNED --kernel DE440S --stage STAGE --out FILE

STAGE is control, null, peaks or bodies. PREDICTIONS-eight-orientations.md beside this file states the rules. The
largest score over the members of a peak is ranked against the same largest score at every other place, as in
best_member_follow_up.py, and against that of the group flipped in x, in y and in both, and transposed. Each
orientation has a normalization of its own. Left out in every orientation: a place where a member shares more than a
tenth of its bins with the track of the best member, and a place where fewer members have a score than at the peak.
The caller holds the lock of a shared card.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import best_member_follow_up as bm  # noqa: E402

NULL_TRACKS = 2000
SEED_CHIP4 = 9976
SEED_CHIP3 = 45631
SEEDS = {"73-1-4": SEED_CHIP4, "73-1-3": SEED_CHIP3}
FLUX = 1.0
MARGIN = 160
BATCH = 128
Array = np.ndarray
TURNS = [
    np.array(turn, dtype=np.int64)
    for turn in (
        ((1, 0), (0, 1)),
        ((-1, 0), (0, 1)),
        ((1, 0), (0, -1)),
        ((-1, 0), (0, -1)),
        ((0, 1), (1, 0)),
        ((0, -1), (1, 0)),
        ((0, 1), (-1, 0)),
        ((0, -1), (-1, 0)),
    )
]


class Turned:
    """The shapes of a family under one turn, made when one is asked for."""

    def __init__(self, shifts: list[Array], turn: Array) -> None:
        self.shifts, self.turn = shifts, turn

    def __len__(self) -> int:
        return len(self.shifts)

    def __getitem__(self, i: int) -> Array:
        return np.asarray(self.shifts[i] @ self.turn)


class Images(bm.Images):
    """The images of one cube with the normalization of each orientation."""

    def __init__(self, data: dict[str, Any], cube: Array, shifts: list[Array]) -> None:
        import blind_s19_cross_search as xs

        super().__init__(data, cube, shifts)
        window, t = (0, self.shape[0], 0, self.shape[1]), self.torch
        self.scales = [(self.mean, self.scale)]
        for turn in TURNS[1:]:
            got = xs._ccd().empirical_null(self.gpu, Turned(shifts, turn), window, self.kappa, self.cover)
            self.scales.append(tuple(t.as_tensor(x, dtype=self.mean.dtype, device=self.mean.device) for x in got))

    def forced_many(self, shifts: list[Array]) -> Any:
        """forced of each of SHIFTS in turn, from partial sums that the tracks share; float32 sums in another order."""
        t, pool = self.torch, self.torch.nn.functional.max_pool2d
        for stacks in self.gpu.stacks(shifts, budget_bytes=2e9, batch=32):
            acc = stacks.sum(1)
            z = (acc[:, 0] / (np.sqrt(self.kappa) * t.sqrt(t.clamp(acc[:, 2], min=1e-30))) - self.mean) / self.scale
            z = t.where((acc[:, 3] >= self.cover) & (acc[:, 2] > 0) & t.isfinite(z), z, -t.inf)
            best = pool(z[:, None], 3, stride=1, padding=1)[:, 0]
            out = t.full_like(best, -t.inf)
            out[:, 1:-1, 1:-1] = best[:, 1:-1, 1:-1]
            yield from out

    def turn_to(self, k: int) -> None:
        self.mean, self.scale = self.scales[k]


def shared_bins(t: Any, device: Any, tracks: Array, best: Array, reach: int = bm.REACH, block: int = 256) -> Any:
    """bm.shared_bins on the card."""
    room, width = reach + bm.NEAR_PX, 2 * bm.NEAR_PX + 1
    side = 2 * room + 1
    most = t.zeros((side, side), device=device)
    for i in range(0, len(tracks), block):
        d = t.as_tensor(best[None] - tracks[i : i + block] + room, device=device)
        inside = ((d >= 0) & (d < side)).all(-1)
        which = t.arange(len(d), device=device)[:, None].expand(inside.shape)
        flat = (which * side * side + d[..., 1] * side + d[..., 0])[inside]
        hits = t.zeros(len(d) * side * side, device=device)
        hits.index_add_(0, flat, t.ones(len(flat), device=device))
        boxes = t.nn.functional.avg_pool2d(hits.view(-1, 1, side, side), width, stride=1, padding=bm.NEAR_PX)
        most = t.maximum(most, t.round(boxes * width**2).amax(0)[0])
    return most[bm.NEAR_PX : -bm.NEAR_PX, bm.NEAR_PX : -bm.NEAR_PX]


def windows(t: Any, padded: Any, corners: Array, side: int) -> Any:
    """The squares of SIDE pixels of a map whose first pixels (x, y) are CORNERS, as (corners, side, side)."""
    step = t.arange(side, device=padded.device)
    x, y = (t.as_tensor(corners[:, i], device=padded.device)[:, None] + step for i in (0, 1))
    return padded[y[:, :, None], x[:, None, :]]


def read(images: Images, data: dict[str, Any], members: list[int], at: tuple[int, int] = (0, 0)) -> dict[str, Any]:
    """Best score of the MEMBERS moved by AT, its rank among all eight orientations (p) and among its own (p_one)."""
    import blind_s19_cross_search as xs

    times, t, reach = data["times"], images.torch, bm.REACH
    none = {"score": None, "p": 1.0, "p_one": 1.0, "members": len(members), "scored": 0, "places": 0, "best": None}
    if not members:
        return none
    shifts, groups, reference, _ = xs.build_trials(data["pixels"][members], times, times, 0.5 * (times[0] + times[-1]))
    centers = np.rint(reference).astype(np.int64)
    middle = np.rint(centers.mean(axis=0)).astype(np.int64)
    side, (ny, nx), room = 2 * reach + 1, images.shape, reach + MARGIN
    own = np.full(len(members), -np.inf)
    above, places, winner, needed, one = 0, 0, 0, 0, 1.0
    by_turn: list[list[int]] = []
    best, extent = np.zeros((len(times), 2), dtype=np.int64), [0, 0]
    like = {"dtype": images.mean.dtype, "device": images.mean.device}
    for k, turn in enumerate(TURNS):
        images.turn_to(k)
        grid, count = t.full((side, side), -t.inf, **like), t.zeros((side, side), dtype=t.int32, device=like["device"])
        tracks = np.empty((len(members), len(times), 2), dtype=np.int64)
        moved = middle + (centers - middle) @ turn
        turns = [np.asarray(shift, dtype=np.int64) @ turn for shift in shifts]
        for turned, group, z in zip(turns, groups, images.forced_many(turns), strict=True):
            padded = t.nn.functional.pad(z, (room, room, room, room), value=-t.inf)
            tracks[group] = moved[group][:, None] + turned
            x, y = moved[group].T
            edge = 0 if k == 0 else MARGIN
            here = np.asarray(group)[(x >= -edge) & (x < nx + edge) & (y >= -edge) & (y < ny + edge)]
            for some in np.array_split(here, range(BATCH, len(here), BATCH)):
                if len(some) == 0:
                    continue
                part = windows(t, padded, moved[some] + MARGIN, side)
                grid = t.maximum(grid, part.amax(0))
                count = count + t.isfinite(part).sum(0)
                if k == 0:
                    own[some] = part[:, reach + at[1], reach + at[0]].cpu().numpy()
        if k == 0:
            if not np.isfinite(own).any():
                images.turn_to(0)
                return none
            winner = int(np.argmax(own))
            scored = np.isfinite(own)
            extent = [int(x) for x in np.ptp(tracks[scored], axis=0).max(axis=0)]
            best, needed = tracks[winner] + np.array(at), int(count[reach + at[1], reach + at[0]])
        shared = shared_bins(t, like["device"], tracks, best)
        kept = (shared <= bm.SHARED * len(times)) & (count >= needed) & t.isfinite(grid)
        by_turn.append([int((kept & (grid >= own[winner])).sum()), int(kept.sum())])
        above, places = above + by_turn[-1][0], places + by_turn[-1][1]
        if k == 0 and places >= bm.LEAST_PLACES:
            one = (1 + above) / (1 + places)
    images.turn_to(0)
    return {
        "score": float(own[winner]),
        "p": (1 + above) / (1 + places) if places >= bm.LEAST_PLACES else 1.0,
        "p_one": one,
        "members": len(members),
        "scored": int(np.isfinite(own).sum()),
        "extent": extent,
        "places": places,
        "by_turn": by_turn,
        "best": int(members[winner]),
    }


class Search(bm.Search):
    def images(self, key: str, cube: Array) -> Images:
        return Images(self.d73[key], cube, self.shapes[key])


def control(s: Search) -> dict[str, Any]:
    """The 16 retained bodies: score and rank among their own orientation as in best-member/control.json."""
    rows, off = [], []
    want = {
        (r["key"], r["arm"], r["flux"], r["member"]): r
        for r in json.loads((HERE / "best-member/control.json").read_text())["rows"]
    }
    for key, d in s.d73.items():
        chosen = s.spaced(key, 16)
        at73, at59 = s.tracks(key, d, d["params"][chosen]), s.tracks("59-1-4", s.d59, d["params"][chosen])
        for flux in (0.0, 0.72):
            for arm in bm.nb.ARMS:
                images = s.images(key, s.xs.gaussian_inject(d["cube"], at73[arm], flux) if flux else d["cube"])
                for m, members in zip(chosen, s.near(key, at59[arm]), strict=True):
                    got = {"key": key, "arm": arm, "flux": flux, "member": int(m), **read(images, d, members)}
                    old = want[key, arm, flux, int(m)]
                    rows.append(got)
                    if abs((got["score"] or 0) - (old["score"] or 0)) > 1e-4 or abs(got["p_one"] - old["p"]) > 2e-4:
                        off.append([key, arm, flux, int(m), got["score"], old["score"], got["p_one"], old["p"]])
                print(key, arm, flux, "off", len(off), flush=True)
    return {"rows": rows, "control_rows_off": off}


def null(s: Search) -> dict[str, Any]:
    """NULL_TRACKS fresh random tracks a chip, each read as a peak with the members near its state."""
    rows = []
    for key, d in s.d73.items():
        images = s.images(key, d["cube"])
        draws = s.xs.random_track_draws(SEEDS[key], np.flatnonzero(s.ok[key]), NULL_TRACKS)
        paths = s.skies["59-1-4"].track(s.frame, d["params"][np.array([m for m, _, _ in draws])])
        paths = paths[:, np.isin(s.skies["59-1-4"].times, s.d59["times"])]
        for (m, ox, oy), members in zip(draws, s.near(key, paths), strict=True):
            at = (round(ox), round(oy))
            rows.append({"key": key, "member": m, "at": at, **read(images, d, members, at)})
            if len(rows) % 250 == 0:
                print(key, len(rows), flush=True)
    return {"rows": rows}


def peaks(s: Search) -> dict[str, Any]:
    """The retained sector 59 peaks above their threshold."""
    rows, record = [], HERE.parent / "blind-s19-candidate/cross-sector/59-1-4"
    limit, t = float((record / "threshold.txt").read_text().split()[1]), s.d59["times"]
    for key, d in s.d73.items():
        images = s.images(key, d["cube"])
        for peak in s.xs._read_peaks(record / "peaks-forward.tsv"):
            if float(peak["score"]) > limit:
                place = (int(peak["x"]), int(peak["y"]))
                near, fallback = bm.members_near_peak(
                    s.d59["pixels"], t, 0.5 * (t[0] + t[-1]), place, int(peak["best_member"])
                )
                got = read(images, d, s.xs.sector73_members(near, s.match[key], s.ok[key]))
                rows.append({"key": key, "peak": int(peak["rank"]), "fallback": fallback, **got})
    return {"rows": rows}


def bodies(s: Search, partial: Path) -> dict[str, Any]:
    """The 64 bodies a chip of the first look at FLUX, in both arms, each in its own image copy."""
    rows: list[dict[str, Any]] = []
    for key, d in s.d73.items():
        chosen = s.spaced(key, bm.BODIES)
        at73, at59 = s.tracks(key, d, d["params"][chosen]), s.tracks("59-1-4", s.d59, d["params"][chosen])
        for arm in bm.nb.ARMS:
            for i, (m, members) in enumerate(zip(chosen, s.near(key, at59[arm]), strict=True)):
                images = s.images(key, s.xs.gaussian_inject(d["cube"], at73[arm][i : i + 1], FLUX))
                base = {"key": key, "arm": arm, "flux": FLUX, "member": int(m), "test": "members"}
                rows.append({**base, **read(images, d, members)})
            partial.write_text(json.dumps(rows, indent=1, allow_nan=False) + "\n")
            print(key, arm, "done", flush=True)
    return {"rows": rows}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path)
    parser.add_argument("binned", type=Path)
    parser.add_argument("--kernel", required=True)
    parser.add_argument("--stage", choices=("control", "null", "peaks", "bodies"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    begin = time.time()
    s = Search(a.root, a.binned, a.kernel)
    print(f"loaded in {time.time() - begin:.0f} s", flush=True)
    if a.stage == "bodies":
        got = bodies(s, a.out.with_suffix(".partial.json"))
    else:
        got = {"control": control, "null": null, "peaks": peaks}[a.stage](s)
    rows = ",\n".join(json.dumps(r, allow_nan=False) for r in got.pop("rows"))
    rest = json.dumps({**got, "seconds": round(time.time() - begin)}, allow_nan=False)
    a.out.write_text(f'{{"rows": [\n{rows}\n],\n{rest[1:]}\n')
    if got.get("control_rows_off"):
        raise SystemExit("the control differs from best-member/control.json")


if __name__ == "__main__":
    main()
