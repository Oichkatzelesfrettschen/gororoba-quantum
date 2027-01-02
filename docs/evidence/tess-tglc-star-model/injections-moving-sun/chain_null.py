"""The false-alarm rate of the sector 73 rank at the members of a measured peak (PREDICTIONS-chain-null.md).

    chain_null.py read ROOT BINNED FIELDS --kernel DE440S --out FILE
    chain_null.py score best-member/chain/null.json

FIELDS holds the cutouts that more_images.py fetch writes. The member groups are those of the sector 59 peaks in
best-member/chain/bodies.json. Each is moved by random offsets and read in images of sector 73 without a planted body.
The caller holds the lock of a shared card.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import best_member_batched as batched  # noqa: E402
import best_member_eight as ei  # noqa: E402
import more_images as mi  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 12.
SEED = 5657
RECORD = HERE / "best-member/chain/bodies.json"
FEW = 10  # members


class Near:
    """best_member_follow_up.members_near_peak on the card, where the 1.9 million tracks stay between peaks."""

    def __init__(self, s: Any, block: int = 100_000) -> None:
        import torch

        self.torch, self.s, self.times = torch, s, s.d59["times"]
        self.blocks = [
            torch.as_tensor(s.d59["pixels"][i : i + block], device="cuda")
            for i in range(0, len(s.d59["pixels"]), block)
        ]

    def far(self, peak: tuple[int, int], best: int) -> Any:
        """The largest distance (px) over the bins of every member from the track of BEST placed on PEAK."""
        t, pixels = self.torch, self.s.d59["pixels"]
        middle = np.array([0.5 * (self.times[0] + self.times[-1])])
        at = self.s.xs.interpolate_tracks(pixels[best : best + 1], self.times, middle)[0, 0]
        track = t.as_tensor(np.rint(pixels[best] - at[None, :]) + np.asarray(peak, dtype=np.float64), device="cuda")
        far = t.cat([(b.double() - track).square().sum(2).sqrt().amax(1) for b in self.blocks])
        return t.where(t.isfinite(far), far, t.inf)

    def __call__(self, peak: tuple[int, int], best: int) -> tuple[list[int], bool]:
        far = self.far(peak, best)
        near = self.torch.nonzero(far <= self.s.xs.MEMBER_TOLERANCE_PX)[:, 0].tolist()
        return (near, False) if near else ([int(far.argmin())], True)


def groups(s: Any) -> dict[str, list[dict[str, Any]]]:
    """The distinct sector 59 peaks of the planted bodies of each chip, with their sector 73 members."""
    near_peak = Near(s)
    found: dict[str, dict[tuple[int, int, int], dict[str, Any]]] = {key: {} for key in s.d73}
    for row in json.loads(RECORD.read_text())["rows"]:
        if row["peak"] is None:
            continue
        peak = (row["peak"]["x"], row["peak"]["y"], row["peak"]["best_member"])
        if peak not in found[row["key"]]:
            near, fallback = near_peak(peak[:2], peak[2])
            members = s.xs.sector73_members(near, s.match[row["key"]], s.ok[row["key"]])
            found[row["key"]][peak] = {"peak": peak, "fallback": fallback, "members": members}
        got = found[row["key"]][peak]
        if [len(got["members"]), got["fallback"]] != [row["measured"]["members"], row["measured"]["fallback"]]:
            raise SystemExit(f"N0 fails: {row['key']} {peak}")
    return {key: list(chosen.values()) for key, chosen in found.items()}


def read(s: Any, root: Path, fields: Path, out: Path) -> None:
    want = {
        (x["key"], x["image"]): x["cube_sha256"]
        for x in json.loads((HERE / "best-member/more-images.json").read_text())["images"]
    }
    for (key, n), digest in want.items():
        if hashlib.sha256((fields / key / str(n) / "cube.npy").read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{key} {n}: another field than the recorded one")
    chosen, images = groups(s), []
    sizes = {key: [len(g["members"]) for g in some] for key, some in chosen.items()}
    print("N0 holds;", {key: (len(v), v.count(0)) for key, v in sizes.items()}, "peaks and those without", flush=True)
    for k, (key, d) in enumerate(s.d73.items()):
        held = np.isfinite(np.load(root / key / "cube.npy", mmap_mode="r")).any(axis=(1, 2))
        some = np.flatnonzero(sizes[key])
        for n in range(mi.EXTENDED):
            maps = s.images(key, np.load(fields / key / str(n) / "cube.npy")[held])
            draws = s.xs.random_track_draws([SEED, k, n], some, mi.TRACKS)
            got = [batched.read(maps, d, chosen[key][g]["members"], (round(x), round(y))) for g, x, y in draws]
            images.append(
                {
                    "key": key,
                    "image": n,
                    "group": [g for g, _, _ in draws],
                    "p": [round(r["p"], 7) for r in got],
                    "scored": [int(r["score"] is not None) for r in got],
                }
            )
            print(key, n, "read", flush=True)
    lines = ",\n".join(json.dumps(x, separators=(",", ":"), allow_nan=False) for x in images)
    out.write_text(f'{{"members": {json.dumps(sizes)},\n"images": [\n{lines}\n]}}\n')


def score(record: dict[str, Any]) -> list[str]:
    lines = []
    for key, sizes in record["members"].items():
        size = np.array(sizes)
        lines.append(f"{key}: {len(size)} peaks, {(size == 0).sum()} without a member, median {np.median(size):g}")
        mine = [x for x in record["images"] if x["key"] == key]
        for name, low, high in (
            ("all", 1, 10**9),
            ("one member", 1, 1),
            (f"2 to {FEW}", 2, FEW),
            ("more", FEW + 1, 10**9),
        ):
            shares, count = [], 0
            for x in mine:
                at = np.isin(x["group"], np.flatnonzero((size >= low) & (size <= high))) & (np.array(x["scored"]) == 1)
                shares.append(float(np.mean(np.array(x["p"])[at] <= mi.CUT)))
                count += int(at.sum())
            mean, lower, upper = (100 * v for v in mi.limits(np.array(shares)))
            skewed = 100 * mi.skewed_limit(np.array(shares))
            lines.append(
                f"  {name}: {count} reads, {mean:.2f} percent pass ({lower:.2f} to {upper:.2f}, skewed {skewed:.2f})"
            )
            if name == "all":
                lines += [f"  N1 {'holds' if lower <= 1 else 'FAILS'}", f"  N2 {'holds' if mean <= 1 else 'FAILS'}"]
            if name == "one member":
                lines.append(f"  N3 {'holds' if lower <= 1 else 'FAILS'}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("read", "score"))
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--kernel")
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    if a.stage == "score":
        print("\n".join(score(json.loads(a.paths[0].read_text()))))
        return
    root, binned, fields = a.paths
    read(ei.Search(root, binned, a.kernel), root, fields, a.out)


if __name__ == "__main__":
    main()
