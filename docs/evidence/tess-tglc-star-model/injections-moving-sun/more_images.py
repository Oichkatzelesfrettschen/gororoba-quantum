"""Null tracks of the best-member ranks on further images of the two chips (PREDICTIONS-more-images.md).

    more_images.py places
    more_images.py control ROOT FIELDS
    more_images.py cover ROOT BINNED --kernel DE440S
    more_images.py fetch ROOT FIELDS [--images 16]
    more_images.py null ROOT BINNED FIELDS --kernel DE440S --out FILE [--images 16]
    more_images.py score FILE

FIELDS is a scratch directory with one cutout for each image. The downloads go to anonymous temporary files, so an
archive of 1.6 GB leaves no copy. The caller holds the lock of a shared card.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[3] / "gororoba_quantum")]
import best_member_eight as ei  # noqa: E402

import parallel  # noqa: E402

SEED = 50573
IMAGES, EXTENDED = 8, 16
TRACKS = 1000
LEAST_SCORED = 900
CUT, RATE = 0.0082, 0.01


def places() -> dict[str, list[tuple[int, int]]]:
    """The one-based (column, row) of the first pixel of each further field, from the grid clear of the held one."""
    import blind_s19_cross_data as cd

    rng, out = np.random.default_rng(SEED), {}
    for key in ei.SEEDS:
        _, _, _, (c0, c1), (r0, r1) = cd.target_box(key)
        wide, high = c1 - c0 + 1, r1 - r0 + 1
        grid = [
            (c, r)
            for c in range(cd.SCIENCE_COLUMNS[0], cd.SCIENCE_COLUMNS[1] - wide + 2, wide)
            for r in range(cd.SCIENCE_ROWS[0], cd.SCIENCE_ROWS[1] - high + 2, high)
            if c > c1 or c + wide <= c0 or r > r1 or r + high <= r0
        ]
        chosen = rng.permutation(len(grid))[:EXTENDED]
        out[key] = [grid[i] for i in chosen]
    return out


def tile(item: tuple[str, str, int, int]) -> dict[str, Any]:
    """One TESScut tile as bin means; its npz and json in FIELDS make a stopped fetch resumable."""
    import blind_s19_cross_data as cd
    from astropy.io import fits

    folder, key, col, row = Path(item[0]), *item[1:]
    done = folder / f"c{col}r{row}.json"
    if done.exists():
        return dict(json.loads(done.read_text()))
    sector, camera, ccd, _, _ = cd.target_box(key)
    ra, dec = cd.pixel_center_sky(sector, camera, ccd, col + cd.TILE // 2, row + cd.TILE // 2)
    size = {"y": cd.TILE, "x": cd.TILE, "units": "px", "sector": sector}
    url = f"{cd.TESSCUT}?{urllib.parse.urlencode({'ra': f'{ra:.9f}', 'dec': f'{dec:.9f}', **size})}"
    for attempt in range(5):
        try:
            with tempfile.TemporaryFile(dir=folder) as archive, tempfile.TemporaryFile(dir=folder) as member:
                digest = hashlib.sha256()
                with urllib.request.urlopen(url, timeout=3600) as response:  # noqa: S310
                    for block in iter(lambda: response.read(1 << 23), b""):
                        archive.write(block)
                        digest.update(block)
                archive.seek(0)
                with zipfile.ZipFile(archive) as z:
                    names = []
                    for name in z.namelist():
                        with z.open(name) as f, fits.open(f) as h:
                            if [h[0].header.get(k) for k in ("SECTOR", "CAMERA", "CCD")] == [sector, camera, ccd]:
                                names.append(name)
                    if len(names) != 1:
                        raise ValueError(f"c{col}r{row}: {len(names)} members for CCD {ccd}")
                    with z.open(names[0]) as f:
                        shutil.copyfileobj(f, member, 1 << 23)
                member.flush()
                # fits.open takes a read-only map, which an open handle in update mode refuses.
                got = cd.bin_tile(f"/proc/self/fd/{member.fileno()}")
            break
        except (OSError, zipfile.BadZipFile):
            if attempt == 4:
                raise
            time.sleep(30 * (attempt + 1))
    np.savez(folder / f"c{col}r{row}.npz", mean=got["mean"])
    meta = {k: got[k] for k in ("t_first", "frames", "accepted", "corner")} | {"url": url, "sha256": digest.hexdigest()}
    done.write_text(json.dumps(meta))
    return meta


def field(out: Path, root: Path, key: str, corner: tuple[int, int]) -> np.ndarray:
    """The bin means of the field at CORNER, of the size and on the time grid of the held field of the chip."""
    import blind_s19_cross_data as cd

    (c0, r0), held = corner, np.load(root / key / "cube.npy", mmap_mode="r")
    _, high, wide = held.shape
    out.mkdir(parents=True, exist_ok=True)
    # One pixel more on every side, since the corner of a tile lands within a pixel of the one asked for.
    items = [
        (str(out), key, c, r)
        for c in cd.tile_starts(max(c0 - 1, 1), c0 + wide)
        for r in cd.tile_starts(max(r0 - 1, 1), r0 + high)
    ]
    metas = parallel.ordered_map(tile, items, min_items=1)
    cube, covered = np.full(held.shape, np.nan, np.float32), np.zeros((high, wide), bool)
    for (_, _, c, r), meta in zip(items, metas, strict=True):
        mean = np.load(out / f"c{c}r{r}.npz")["mean"]
        if len(mean) != len(cube) or meta["t_first"] != metas[0]["t_first"]:
            raise ValueError(f"{key} {corner}: a tile has another time grid")
        x, y = meta["corner"][0] - c0, meta["corner"][1] - r0
        x0, x1 = max(x, 0), min(x + mean.shape[2], wide)
        y0, y1 = max(y, 0), min(y + mean.shape[1], high)
        if x1 > x0 and y1 > y0:
            cube[:, y0:y1, x0:x1] = mean[:, y0 - y : y1 - y, x0 - x : x1 - x]
            covered[y0:y1, x0:x1] = True
    if not covered.all():
        raise ValueError(f"{key} {corner}: {(~covered).sum()} pixels are outside every tile")
    if abs(metas[0]["t_first"] + 0.5 / cd.BINS_PER_DAY - float(np.load(root / key / "time.npy")[0])) > 1e-3:
        raise ValueError(f"{key} {corner}: the first bin differs from the held field")
    np.save(out / "cube.npy", cube)
    record = {"column0": c0, "row0": r0, "tiles": metas}
    (out / "field.json").write_text(json.dumps(record))
    return cube


def control(root: Path, fields: Path) -> None:
    """The held field of CCD 3 through the fetch of this script against the held bytes."""
    key, begin = "73-1-3", time.time()
    origin = json.loads((root / key / "origin.json").read_text())
    got = field(fields / "control", root, key, (origin["column0"], origin["row0"]))
    held = np.load(root / key / "cube.npy")
    gap = np.nanmax(np.abs(got - held))
    print("equal", bool(np.array_equal(got, held, equal_nan=True)), "largest difference", float(gap))
    print("seconds", round(time.time() - begin), flush=True)
    if not np.array_equal(got, held, equal_nan=True):
        raise SystemExit("F0 fails: no further field is fetched")


def fetch(root: Path, fields: Path, images: int) -> None:
    for n in range(images):
        for key, chosen in places().items():
            out, begin = fields / key / str(n), time.time()
            if not (out / "field.json").exists():
                field(out, root, key, chosen[n])
                print(key, n, chosen[n], round(time.time() - begin), "s", flush=True)


def cover(s: Any) -> None:
    """Where the midpoints of the recorded null tracks fall in the held field, in squares of 24 pixels."""
    for key, d in s.d73.items():
        draws = s.xs.random_track_draws(ei.SEEDS[key], np.flatnonzero(s.ok[key]), ei.NULL_TRACKS)
        middle = d["pixels"][[m for m, _, _ in draws], d["pixels"].shape[1] // 2] + np.array([x[1:] for x in draws])
        _, high, wide = d["cube"].shape
        inside = ((middle >= 0) & (middle < [wide, high])).all(1)
        met = np.unique(middle[inside] // 24, axis=0)
        cells = int(np.ceil(wide / 24) * np.ceil(high / 24))
        print(key, "field", (wide, high), "inside", int(inside.sum()), "squares met", len(met), "of", cells)
        print("   5 to 95 percent of x, y", np.quantile(middle, [0.05, 0.5, 0.95], axis=0).round().tolist(), flush=True)


def tracks(s: Any, key: str, seed: Any, count: int) -> tuple[list[Any], list[list[int]]]:
    """COUNT null draws of a chip and the members near the state of each, as best_member_eight.null takes them."""
    d, sky = s.d73[key], s.skies["59-1-4"]
    draws = s.xs.random_track_draws(seed, np.flatnonzero(s.ok[key]), count)
    paths = sky.track(s.frame, d["params"][np.array([m for m, _, _ in draws])])
    return draws, s.near(key, paths[:, np.isin(sky.times, s.d59["times"])])


def null(s: Any, root: Path, fields: Path, partial: Path, images: int) -> dict[str, Any]:
    rows: list[dict[str, Any]] = json.loads(partial.read_text()) if partial.exists() else []
    done = {(r["key"], r["image"]) for r in rows}
    want = json.loads((HERE / "best-member/eight/null.json").read_text())["rows"]
    for key, d in s.d73.items():
        maps, old = s.images(key, d["cube"]), [r for r in want if r["key"] == key]
        draws, near = tracks(s, key, ei.SEEDS[key], ei.NULL_TRACKS)
        for (m, ox, oy), members, r in list(zip(draws, near, old, strict=True))[:100]:
            got = ei.read(maps, d, members, (round(ox), round(oy)))
            if m != r["member"] or (got["score"] is None) != (r["score"] is None):
                raise SystemExit(f"F1 fails on {key}")
            if got["score"] is not None and (abs(got["score"] - r["score"]) > 1e-4 or abs(got["p"] - r["p"]) > 2e-4):
                raise SystemExit(f"F1 fails on {key}: {got['score']} {r['score']} {got['p']} {r['p']}")
    print("F1 holds", flush=True)
    for n in range(images):
        for k, (key, d) in enumerate(s.d73.items()):
            if (key, n) in done:
                continue
            cube = np.load(fields / key / str(n) / "cube.npy")
            keep = np.isfinite(np.load(root / key / "cube.npy", mmap_mode="r")).any(axis=(1, 2))
            if not np.isfinite(cube[keep]).any(axis=(1, 2)).all():
                raise ValueError(f"{key} {n}: a bin of the held field is empty")
            maps = s.images(key, cube[keep])
            draws, near = tracks(s, key, [SEED, k, n], TRACKS)
            for (m, ox, oy), members in zip(draws, near, strict=True):
                got = ei.read(maps, d, members, (round(ox), round(oy)))
                rows.append({"key": key, "image": n, "member": m, **got})
            partial.write_text(json.dumps(rows, allow_nan=False))
            print(key, n, "read", flush=True)
    return {"rows": rows}


def limits(shares: np.ndarray) -> tuple[float, float, float]:
    """The mean of the shares and its one-sided 97.5 percent limits, with the image as the unit."""
    from scipy.stats import t

    mean = float(shares.mean())
    half = float(t.ppf(0.975, len(shares) - 1) * shares.std(ddof=1) / np.sqrt(len(shares)))
    return mean, mean - half, mean + half


def score(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ei.SEEDS:
        mine = [r for r in rows if r["key"] == key and r["score"] is not None]
        groups = [[r for r in mine if r["image"] == n] for n in sorted({r["image"] for r in mine})]
        used = [g for g in groups if len(g) >= LEAST_SCORED]
        got: dict[str, Any] = {"scored": [len(g) for g in groups], "images": len(used)}
        if len(used) < 6:
            out[key] = got | {"verdict": None}
            continue
        middle = float(np.median([max(r["extent"]) for g in used for r in g]))
        sets = {"all": used, "wide": [[r for r in g if max(r["extent"]) > middle] for g in used]}
        for name, some in sets.items():
            eight = np.array([np.mean([r["p"] <= CUT for r in g]) for g in some])
            first = np.array([np.mean([r["p_one"] <= RATE for r in g]) for g in some])
            got[name] = {"eight": limits(eight), "first": limits(first), "eight_by_image": eight.tolist()}
            got[name]["first_by_image"] = first.tolist()
        got["F2"] = got["all"]["eight"][1] <= RATE
        got["F3"] = got["all"]["eight"][0] <= RATE
        got["read_the_next_eight"] = len(groups) <= IMAGES and abs(got["all"]["eight"][0] - RATE) <= 0.0025
        got["F4"] = got["wide"]["eight"][1] <= RATE
        out[key] = got
    if out["73-1-4"]["images"] >= 6:
        out["F6"] = out["73-1-4"]["all"]["first"][0] >= 0.005
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("places", "control", "cover", "fetch", "null", "score"))
    parser.add_argument("paths", type=Path, nargs="*")
    parser.add_argument("--kernel")
    parser.add_argument("--images", type=int, default=IMAGES, choices=(IMAGES, EXTENDED))
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    if a.stage == "places":
        print(json.dumps(places()))
    elif a.stage == "fetch":
        fetch(a.paths[0], a.paths[1], a.images)
    elif a.stage == "control":
        control(a.paths[0], a.paths[1])
    elif a.stage == "cover":
        cover(ei.Search(a.paths[0], a.paths[1], a.kernel))
    elif a.stage == "score":
        print(json.dumps(score(json.loads(a.paths[0].read_text())["rows"]), indent=1))
    else:
        root, binned, fields = a.paths
        got = null(ei.Search(root, binned, a.kernel), root, fields, a.out.with_suffix(".partial.json"), a.images)
        a.out.write_text('{"rows": [\n' + ",\n".join(json.dumps(r, allow_nan=False) for r in got["rows"]) + "\n]}\n")


if __name__ == "__main__":
    main()
