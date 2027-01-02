"""The members within a wider circle about a measured peak, by PREDICTIONS-wider-circle.md.

    wider_circle.py tune ROOT BINNED --kernel DE440S --out FILE
    wider_circle.py bodies ROOT BINNED --kernel DE440S --radius PX --out FILE
    wider_circle.py null ROOT BINNED --kernel DE440S --radius PX --fields FIELDS --bodies FILE --out FILE
    wider_circle.py score TUNE [BODIES NULL]

tune reads the planted bodies of best-member/chain/bodies.json again in sector 73, at their recorded peaks, with the
members within each of RADII. bodies takes 128 others through the whole chain at 1 pixel and at the chosen radius. null
reads the groups of their peaks in images without a planted body. The caller holds the lock of a shared card.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import best_member_batched as batched  # noqa: E402
import chain_null  # noqa: E402
import more_images as mi  # noqa: E402
import search_chain as sc  # noqa: E402
from best_member_score import loss  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 21.
SEED = 6465
RADII = (1.0, 1.5, 2.0, 3.0)
ARMS = ("sun_at_rest", "sun_moving")
NULL_READS = 500
Array = np.ndarray


class Circle(chain_null.Near):
    """The sector 59 members within any radius of the track of a peak, or the nearest one where there is none."""

    def within(self, peak: tuple[int, int], best: int, radii: tuple[float, ...]) -> list[list[int]]:
        far = self.far(peak, best)
        out = []
        for radius in radii:
            near = self.torch.nonzero(far <= radius)[:, 0].tolist()
            out.append(near or [int(far.argmin())])
        return out


def between(s: sc.Chain, key: str) -> Array:
    """As many usable members as the spaced bodies, evenly spaced and halfway between places of a grid of twice that."""
    usable, count = np.flatnonzero(s.ok[key]), sc.bm.BODIES
    chosen = np.asarray(usable[np.linspace(0, len(usable) - 1, 2 * count + 1).round().astype(int)[1::2]])
    if set(chosen.tolist()) & set(s.spaced(key, count).tolist()):
        raise SystemExit(f"{key}: a body of the earlier test is among the new ones")
    return chosen


def slim(got: dict[str, Any]) -> dict[str, Any]:
    return {k: got[k] for k in ("score", "p", "members", "best")}


def reads(
    s: sc.Chain, circle: Circle, key: str, images: Any, peak: dict[str, Any], radii: tuple[float, ...]
) -> dict[str, Any]:
    """The rank of the members within each radius of a peak, in the images of one planted body."""
    near = circle.within((peak["x"], peak["y"]), peak["best_member"], radii)
    members = [s.xs.sector73_members(n, s.match[key], s.ok[key]) for n in near]
    return {f"{r:g}": slim(batched.read(images, s.d73[key], m)) for r, m in zip(radii, members, strict=True)}


def tune(s: sc.Chain, out: Path) -> None:
    circle, rows = Circle(s), []
    recorded = [r for r in json.loads(chain_null.RECORD.read_text())["rows"] if r["group"] == "spaced"]
    for key, d in s.d73.items():
        chosen = s.spaced(key, sc.bm.BODIES)
        at73 = s.tracks(key, d, d["params"][chosen])
        for old in (r for r in recorded if r["key"] == key):
            row = {k: old[k] for k in ("key", "arm", "member", "peak")}
            row["true_path"] = old["true_path"]["p"]
            if old["peak"]:
                i = int(np.flatnonzero(chosen == old["member"])[0])
                images = s.images(key, s.xs.gaussian_inject(d["cube"], at73[old["arm"]][i : i + 1], sc.FLUX))
                row["radii"] = reads(s, circle, key, images, old["peak"], RADII)
                if any(row["radii"]["1"][k] != old["measured"][k] for k in ("p", "score", "members")):
                    raise SystemExit(f"W0 fails: {key} {old['arm']} {old['member']}")
            rows.append(row)
        print(key, "read", flush=True)
    write(out, {"rows": rows})


def bodies(s: sc.Chain, radius: float, out: Path) -> None:
    circle, rows = Circle(s), []
    for key, d in s.d73.items():
        chosen = between(s, key)
        at73, at59 = s.tracks(key, d, d["params"][chosen]), s.tracks("59-1-4", s.d59, d["params"][chosen])
        for arm in ARMS:
            found: dict[int, dict[str, Any]] = {}
            for index in sc.apart(at59[arm]):
                found.update(zip(index.tolist(), s.search(at59[arm][index], sc.FLUX), strict=True))
            for i, (m, true) in enumerate(zip(chosen, s.near(key, at59[arm]), strict=True)):
                images = s.images(key, s.xs.gaussian_inject(d["cube"], at73[arm][i : i + 1], sc.FLUX))
                row = {"key": key, "arm": arm, "member": int(m), **found[i]}
                row["true_path"] = batched.read(images, d, true)["p"]
                if row["peak"]:
                    row["radii"] = reads(s, circle, key, images, row["peak"], (1.0, radius))
                rows.append(row)
            print(key, arm, "read", flush=True)
    write(out, {"radius": radius, "rows": rows})


def null(s: sc.Chain, radius: float, fields: Path, source: Path, root: Path, out: Path) -> None:
    """NULL_READS reads in each further image of groups drawn from the peaks of SOURCE, moved at random."""
    want = {
        (x["key"], x["image"]): x["cube_sha256"]
        for x in json.loads((HERE / "best-member/more-images.json").read_text())["images"]
    }
    for (key, n), digest in want.items():
        if hashlib.sha256((fields / key / str(n) / "cube.npy").read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{key} {n}: another field than the recorded one")
    circle, images = Circle(s), []
    found = [r for r in json.loads(source.read_text())["rows"] if r["peak"]]
    for k, (key, d) in enumerate(s.d73.items()):
        peaks = sorted({(r["peak"]["x"], r["peak"]["y"], r["peak"]["best_member"]) for r in found if r["key"] == key})
        groups = [
            s.xs.sector73_members(circle.within(p[:2], p[2], (radius,))[0], s.match[key], s.ok[key]) for p in peaks
        ]
        some = np.flatnonzero([len(g) for g in groups])
        held = np.isfinite(np.load(root / key / "cube.npy", mmap_mode="r")).any(axis=(1, 2))
        for n in range(mi.EXTENDED):
            maps = s.images(key, np.load(fields / key / str(n) / "cube.npy")[held])
            draws = s.xs.random_track_draws([SEED, k, n], some, NULL_READS)
            got = [batched.read(maps, d, groups[g], (round(x), round(y))) for g, x, y in draws]
            images.append(
                {
                    "key": key,
                    "image": n,
                    "p": [round(r["p"], 7) for r in got],
                    "scored": [int(r["score"] is not None) for r in got],
                }
            )
            print(key, n, "read", flush=True)
    write(out, {"radius": radius, "rows": images})


def write(out: Path, record: dict[str, Any]) -> None:
    rows = ",\n".join(json.dumps(r, separators=(",", ":"), allow_nan=False) for r in record.pop("rows"))
    out.write_text(f'{{{json.dumps(record)[1:-1]}{", " if record else ""}"rows": [\n{rows}\n]}}\n')


def passes(rows: list[dict[str, Any]], radius: str) -> list[bool]:
    return [bool(r["peak"]) and r["radii"][radius]["p"] <= mi.CUT for r in rows]


def at_true_path(rows: list[dict[str, Any]]) -> list[bool]:
    return [bool(r["peak"]) and r["true_path"] <= mi.CUT for r in rows]


def choose(rows: list[dict[str, Any]]) -> str:
    """The radius at which most bodies of both chips and arms pass; the smaller one of two alike."""
    return max((f"{r:g}" for r in RADII), key=lambda r: (sum(passes(rows, r)), -float(r)))


def gain_of_bodies(rest: list[dict[str, Any]], moving: list[dict[str, Any]], radius: str) -> tuple[float, float]:
    """The share of passes gained over 1 pixel and its one-sided 95 percent lower limit. The body is the unit: its two
    arms share the noise."""
    if [(r["key"], r["member"]) for r in rest] != [(r["key"], r["member"]) for r in moving]:
        raise SystemExit("the two arms hold other bodies")
    each = np.mean(
        [np.subtract(passes(arm, radius), passes(arm, "1"), dtype=np.float64) for arm in (rest, moving)], axis=0
    )
    return float(each.mean()), float(each.mean() - 1.645 * each.std(ddof=1) / np.sqrt(len(each)))


def score(paths: list[Path]) -> list[str]:
    records = [json.loads(p.read_text()) for p in paths]
    rows, lines = records[0]["rows"], []
    for arm in ARMS:
        mine = [r for r in rows if r["arm"] == arm]
        counts = {f"{r:g}": sum(passes(mine, f"{r:g}")) for r in RADII}
        lines.append(f"seen bodies, {arm}: {counts} of {len(mine)}, true path {sum(at_true_path(mine))}")
    lines.append(f"chosen radius {choose(rows)}")
    if len(records) == 1:
        return lines
    new, noise = records[1], records[2]
    radius = f"{new['radius']:g}"
    if radius != choose(rows) or noise["radius"] != new["radius"]:
        raise SystemExit("the records hold another radius than the rule gives")
    by_arm = {arm: [r for r in new["rows"] if r["arm"] == arm] for arm in ARMS}
    got = {}
    for arm, mine in by_arm.items():
        one, wide, true = passes(mine, "1"), passes(mine, radius), at_true_path(mine)
        got[arm] = (loss(wide, one), loss(true, wide), wide)
        found = sum(bool(r["peak"]) for r in mine)
        lines.append(
            f"new bodies, {arm}: found {found}, true path {sum(true)}, 1 pixel {sum(one)}, {radius} pixels {sum(wide)}"
        )
        lines.append(f"  gain {got[arm][0]}")
        lines.append(f"  price of the peak {got[arm][1]}")
        for key in sorted({r["key"] for r in mine}):
            part = [r for r in mine if r["key"] == key]
            lines.append(f"  {key}: 1 pixel {sum(passes(part, '1'))}, {radius} pixels {sum(passes(part, radius))}")
    gain = gain_of_bodies(by_arm["sun_at_rest"], by_arm["sun_moving"], radius)
    sun = loss(got["sun_at_rest"][2], got["sun_moving"][2])
    rates = {}
    for key in sorted({x["key"] for x in noise["rows"]}):
        shares = [
            float(np.mean(np.array(x["p"])[np.array(x["scored"]) == 1] <= mi.CUT))
            for x in noise["rows"]
            if x["key"] == key
        ]
        rates[key] = tuple(100 * v for v in mi.limits(np.array(shares)))
    for name, holds, seen in (
        ("W1", gain[1] > 0, gain),
        ("W2", all(mean <= 1 and low <= 1 for mean, low, _ in rates.values()), rates),
        ("W3", got["sun_at_rest"][1]["high"] < 0.15, got["sun_at_rest"][1]),
        ("W4", sun["high"] < 0.25, sun),
    ):
        lines.append(f"{name} {'holds' if holds else 'FAILS'} {seen}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("tune", "bodies", "null", "score"))
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--kernel")
    parser.add_argument("--radius", type=float)
    parser.add_argument("--fields", type=Path)
    parser.add_argument("--bodies", type=Path)
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    if a.stage == "score":
        print("\n".join(score(a.paths)))
        return
    begin, (root, binned) = time.time(), a.paths
    s = sc.Chain(root, binned, a.kernel)
    print(f"loaded in {time.time() - begin:.0f} s", flush=True)
    if a.stage == "tune":
        tune(s, a.out)
    elif a.stage == "bodies":
        bodies(s, a.radius, a.out)
    else:
        null(s, a.radius, a.fields, a.bodies, root, a.out)
    print(f"{time.time() - begin:.0f} s", flush=True)


if __name__ == "__main__":
    main()
