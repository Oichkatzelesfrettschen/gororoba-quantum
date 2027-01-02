"""Planted bodies through the whole CCD 4 chain: the sector 59 search, its peak, and the sector 73 rank at that peak.

    search_chain.py ROOT BINNED --kernel DE440S --stage STAGE --out FILE

STAGE is control or bodies. PREDICTIONS-search-chain.md beside this file states the rules. A body is planted in the
images of both sectors. The unchanged search reads sector 59, the local maximum nearest the body within 2 pixels is its
peak, and the members near the track of that peak's best member are ranked in sector 73 as best_member_eight.py ranks
them. The same image is also read at the members near the true path. The caller holds the lock of a shared card.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import best_member_eight as be  # noqa: E402
import best_member_follow_up as bm  # noqa: E402

FLUX = 1.0
APART_PX = 12.0
NEAR_BODIES = 16
NEAR_SHARE = 0.02
PEAK_PX = 2
Array = np.ndarray


def reuse_trials(xs: Any, pixels: Array) -> None:
    """Let every pass over the one sector 59 family share the trial shapes, which hold no image."""
    build = xs.build_trials

    @cache
    def family(times: bytes, at: bytes, t0: float) -> Any:
        return build(pixels, np.frombuffer(times), np.frombuffer(at), t0)

    def trials(given: Array, times: Array, at: Array, t0: float) -> Any:
        if given is not pixels:
            return build(given, times, at, t0)
        return family(np.asarray(times, dtype=np.float64).tobytes(), np.asarray(at, dtype=np.float64).tobytes(), t0)

    xs.build_trials = trials


def apart(paths: Array) -> list[Array]:
    """The bodies (bodies, bins, 2) in groups for one image each: in one bin no two of a group lie within APART_PX."""
    groups: list[list[int]] = []
    for i, path in enumerate(paths):
        for group in groups:
            if np.linalg.norm(paths[group] - path, axis=2).min() > APART_PX:
                group.append(i)
                break
        else:
            groups.append([i])
    return [np.array(group) for group in groups]


class Chain(be.Search):
    def __init__(self, root: Path, binned: Path, kernel: str) -> None:
        super().__init__(root, binned, kernel)
        reuse_trials(self.xs, self.d59["pixels"])
        times = self.d59["times"]
        self.middle = 0.5 * (times[0] + times[-1])
        record = HERE.parent / "blind-s19-candidate/cross-sector/59-1-4/threshold.txt"
        self.limit = float(record.read_text().split()[1])

    def places(self, paths: Array) -> Array:
        return np.asarray(self.xs.interpolate_tracks(paths, self.d59["times"], np.array([self.middle]))[:, 0])

    def near_side(self, key: str) -> Array:
        """NEAR_BODIES usable members, evenly spaced in rank, of the NEAR_SHARE of the family that is nearest."""
        usable = np.flatnonzero(self.ok[key])
        ranked = usable[np.argsort(self.d73[key]["params"][usable, 0], kind="stable")]
        last = int(NEAR_SHARE * len(ranked)) - 1
        return np.asarray(ranked[np.linspace(0, last, NEAR_BODIES).round().astype(int)])

    def search(self, paths: Array, flux: float) -> list[dict[str, Any]]:
        """The sector 59 peak of each of the bodies, all planted in one copy of the images."""
        from tess.blind_search import local_peaks

        cube = self.xs.gaussian_inject(self.d59["cube"], paths, flux) if flux else self.d59["cube"]
        got = self.xs._search_pass(self.d59, cube, reverse=False)
        snr = got["snr"]
        peaks = [p for p in local_peaks(snr, np.isfinite(snr)) if p[0] > self.limit]
        places = self.places(paths)
        gaps = np.linalg.norm(places[:, None] - places[None], axis=2) + 1e9 * np.eye(len(places))
        out = []
        for at, gap in zip(places, gaps.min(axis=1), strict=True):
            x, y = (int(v) for v in np.rint(at))
            patch = snr[max(0, y - PEAK_PX) : y + PEAK_PX + 1, max(0, x - PEAK_PX) : x + PEAK_PX + 1]
            row: dict[str, Any] = {
                "at59": [float(at[0]), float(at[1])],
                "gap": float(gap),
                "snr59": float(np.nanmax(patch)) if np.isfinite(patch).any() else None,
                "peak": None,
            }
            close = [p for p in peaks if max(abs(p[1] - x), abs(p[2] - y)) <= PEAK_PX]
            if close:
                score, px, py = min(close, key=lambda p: (float(np.hypot(p[1] - at[0], p[2] - at[1])), -p[0]))
                best = int(got["members_of"][int(got["trial"][py, px])][0])
                row["peak"] = {"score": float(score), "x": px, "y": py, "best_member": best}
            out.append(row)
        return out

    def members(self, key: str, peak: dict[str, Any], path: Array) -> tuple[list[int], dict[str, Any]]:
        """The sector 73 members of a measured peak, with how far its track lies from the true path of the body."""
        pixels, best = self.d59["pixels"], peak["best_member"]
        found, fallback = bm.members_near_peak(pixels, self.d59["times"], self.middle, (peak["x"], peak["y"]), best)
        track = np.rint(pixels[best] - self.places(pixels[best : best + 1])[0]) + np.array([peak["x"], peak["y"]])
        off = float(np.linalg.norm(track - path, axis=1).max())
        return self.xs.sector73_members(found, self.match[key], self.ok[key]), {"fallback": fallback, "track_off": off}


def control(s: Chain) -> dict[str, Any]:
    """The 16 retained bodies of sector 59 at 0.72 e/s and without flux: scores as in ccd4.json."""
    want = {
        (r["flux"], r["member"]): r["snr"]
        for r in json.loads((HERE / "ccd4.json").read_text())["sector59"]
        if r["arm"] == "sun_at_rest"
    }
    usable = np.flatnonzero(np.isfinite(s.d59["pixels"]).all(axis=(1, 2)))
    picks = usable[np.linspace(0, len(usable) - 1, 16).round().astype(int)]
    paths = s.tracks("59-1-4", s.d59, s.d59["params"][picks])["sun_at_rest"]
    rows, off = [], []
    for flux in (0.0, 0.72):
        for m, row in zip(picks, s.search(paths, flux), strict=True):
            rows.append({"flux": flux, "member": int(m), **row})
            if abs(row["snr59"] - want[flux, int(m)]) > 1e-3:
                off.append([flux, int(m), row["snr59"], want[flux, int(m)]])
    return {"rows": rows, "control_rows_off": off}


def bodies(s: Chain, partial: Path) -> dict[str, Any]:
    """The 64 spaced bodies and the near-side bodies of each chip at FLUX, in both arms."""
    rows: list[dict[str, Any]] = []
    for key, d in s.d73.items():
        for group, chosen in (("spaced", s.spaced(key, bm.BODIES)), ("near_side", s.near_side(key))):
            at73, at59 = s.tracks(key, d, d["params"][chosen]), s.tracks("59-1-4", s.d59, d["params"][chosen])
            for arm in bm.nb.ARMS:
                found: dict[int, dict[str, Any]] = {}
                for index in apart(at59[arm]):
                    found.update(zip(index.tolist(), s.search(at59[arm][index], FLUX), strict=True))
                for i, (m, true) in enumerate(zip(chosen, s.near(key, at59[arm]), strict=True)):
                    images = s.images(key, s.xs.gaussian_inject(d["cube"], at73[arm][i : i + 1], FLUX))
                    row = {
                        "key": key,
                        "group": group,
                        "arm": arm,
                        "member": int(m),
                        "d_au": float(d["params"][m, 0]),
                        **found[i],
                        "true_path": be.read(images, d, true),
                        "measured": None,
                    }
                    if found[i]["peak"]:
                        members, how = s.members(key, found[i]["peak"], at59[arm][i])
                        row["measured"] = {**how, **be.read(images, d, members)}
                    rows.append(row)
                partial.write_text(json.dumps(rows, indent=1, allow_nan=False) + "\n")
                print(key, group, arm, "done", flush=True)
    return {"rows": rows}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path)
    parser.add_argument("binned", type=Path)
    parser.add_argument("--kernel", required=True)
    parser.add_argument("--stage", choices=("control", "bodies"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    begin = time.time()
    s = Chain(a.root, a.binned, a.kernel)
    print(f"loaded in {time.time() - begin:.0f} s", flush=True)
    got = control(s) if a.stage == "control" else bodies(s, a.out.with_suffix(".partial.json"))
    rows = ",\n".join(json.dumps(r, allow_nan=False) for r in got.pop("rows"))
    rest = json.dumps({**got, "seconds": round(time.time() - begin)}, allow_nan=False)
    a.out.write_text(f'{{"rows": [\n{rows}\n],\n{rest[1:]}\n')
    if got.get("control_rows_off"):
        raise SystemExit("the control differs from ccd4.json")


if __name__ == "__main__":
    main()
