"""Null tracks of the best-member ranks on further images of the two chips (PREDICTIONS-more-images.md).

    more_images.py places
    more_images.py control FIELDS
    more_images.py cover ROOT BINNED --kernel DE440S
    more_images.py fetch FIELDS [--images 16]
    more_images.py null ROOT BINNED FIELDS --kernel DE440S --out FILE [--images 16]
    more_images.py keep FILE FIELDS --out more-images.json
    more_images.py score more-images.json
    more_images.py coverage more-images.json

FIELDS is a scratch directory with one cutout for each image. The fields come from the image cubes that MAST keeps in
the public bucket of the AWS open data registry: uncompressed, with the frames of a pixel side by side, so a row of a
field is one range of bytes and a field is a fifth of what TESScut sends. The caller holds the lock of a shared card.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import io
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[3] / "gororoba_quantum")]
import best_member_batched as batched  # noqa: E402
import best_member_eight as ei  # noqa: E402

import parallel  # noqa: E402

SEED = 50573
BOOTSTRAP_SEED = 10767
RESAMPLES = 100_000
BLOCK = 100  # samples that share one draw of resamples
IMAGES, EXTENDED = 8, 16
TRACKS = 1000
LEAST_SCORED = 900
CUT, RATE = 0.0082, 0.01
AGAIN = (0.0075, 0.0125)
BUCKET = "stpubdata.s3.amazonaws.com"
CONNECTIONS = 12  # 24 were no faster on a line of 57 MB/s
CONNECTION: dict[str, http.client.HTTPSConnection] = {}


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


def read_bytes(path: str, first: int, last: int, attempts: int = 6) -> bytes:
    """Bytes FIRST to LAST of an object of the public bucket; a worker keeps its connection between calls."""
    for attempt in range(attempts):
        try:
            if "s3" not in CONNECTION:
                CONNECTION["s3"] = http.client.HTTPSConnection(BUCKET, timeout=120)
            CONNECTION["s3"].request("GET", path, headers={"Range": f"bytes={first}-{last}"})
            response = CONNECTION["s3"].getresponse()
            data = response.read()
            if response.status != 206 or len(data) != last - first + 1:
                raise OSError(f"{path}: status {response.status}, {len(data)} bytes")
            return bytes(data)
        except OSError, http.client.HTTPException:
            CONNECTION.pop("s3", None)
            if attempt == attempts - 1:
                raise
            time.sleep(2 * (attempt + 1))
    raise AssertionError("unreachable")


def layout(path: str) -> dict[str, Any]:
    """The shape of an image cube, where its data start, and the three-hour bins of its frames as in bin_tile."""
    import blind_s19_cross_data as cd
    from astropy.io import fits

    head = read_bytes(path, 0, 4 * 2880 - 1)
    primary = fits.Header.fromstring(head[:2880].decode("ascii"))
    cube = fits.Header.fromstring(head[2880:].split(b"END" + b" " * 77, 1)[0].decode("ascii"))
    at = 2880 + (head[2880:].index(b"END" + b" " * 77) // 2880 + 1) * 2880
    if primary["NAXIS"] != 0 or cube["BITPIX"] != -32 or cube["NAXIS"] != 4 or cube["NAXIS1"] != 2:
        raise ValueError(f"{path}: not a cube of flux and error in float32")
    frames, wide, high = cube["NAXIS2"], cube["NAXIS3"], cube["NAXIS4"]
    behind = at + (8 * frames * wide * high + 2879) // 2880 * 2880
    connection = http.client.HTTPSConnection(BUCKET, timeout=120)
    connection.request("HEAD", path)
    size = int(connection.getresponse().headers["Content-Length"])
    empty = fits.PrimaryHDU().header.tostring().encode("ascii")
    with fits.open(io.BytesIO(empty + read_bytes(path, behind, size - 1))) as h:
        table = h[1].data
        times = (np.array(table["TSTART"], float) + np.array(table["TSTOP"], float)) / 2
        ok = (np.array(table["DQUALITY"]) == 0) & np.isfinite(times)
    if len(times) != frames or np.any(np.diff(times[ok]) <= 0):
        raise ValueError(f"{path}: the table does not fit the cube")
    label = cd.bin_labels(times, ok)
    bins = [np.flatnonzero(ok & (label == b)) for b in range(int(label[ok].max()) + 1)]
    return {"at": at, "frames": frames, "wide": wide, "bins": bins, "t_first": float(times[ok][0])}


def row(item: tuple[str, dict[str, Any], int, int, int]) -> np.ndarray:
    """The bin means of COUNT pixels of one image row, (bins, pixels). Their frames are one run of bytes in the cube."""
    path, plan, column, line, count = item
    first = plan["at"] + 8 * plan["frames"] * (plan["wide"] * (line - 1) + column - 1)
    raw = read_bytes(path, first, first + 8 * plan["frames"] * count - 1)
    flux = np.frombuffer(raw, ">f4").reshape(count, plan["frames"], 2)[:, :, 0].T.astype(np.float64)
    out = np.full((len(plan["bins"]), count), np.nan, np.float32)
    for b, rows in enumerate(plan["bins"]):
        finite = np.isfinite(flux[rows])
        seen = finite.sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            out[b] = np.where(seen > 0, np.where(finite, flux[rows], 0.0).sum(0) / seen, np.nan)
    return out


def field(out: Path, key: str, corner: tuple[int, int]) -> str:
    """Write the bin means of the field at CORNER, of the size of the held field of the chip; its sha256."""
    import blind_s19_cross_data as cd

    sector, camera, ccd, (c0, c1), (r0, r1) = cd.target_box(key)
    path = f"/tess/public/mast/tess-s{sector:04}-{camera}-{ccd}-cube.fits"
    plan, (column, line), out_cube = layout(path), corner, out / "cube.npy"
    items = [(path, plan, column, line + k, c1 - c0 + 1) for k in range(r1 - r0 + 1)]
    with ProcessPoolExecutor(CONNECTIONS) as pool:  # The work is waiting for the network: 0.01 s of CPU in a row.
        cube = np.stack(list(pool.map(row, items)), axis=1)
    out.mkdir(parents=True, exist_ok=True)
    np.save(out_cube, cube)
    digest = cd.sha256_file(out_cube)
    record = {"object": BUCKET + path, "column0": column, "row0": line, "t_first": plan["t_first"], "sha256": digest}
    (out / "field.json").write_text(json.dumps(record) + "\n")
    return str(digest)


def control(fields: Path) -> None:
    """Both held fields through the fetch of this script against the sha256 their provenance records."""
    import blind_s19_cross_data as cd

    for key in ei.SEEDS:
        _, _, _, (c0, _), (r0, _) = cd.target_box(key)
        record = HERE.parent / "blind-s19-candidate/cross-sector" / key / "provenance.json"
        want, begin = json.loads(record.read_text())["fetch"]["cube_sha256"], time.time()
        got = field(fields / "held" / key, key, (c0, r0))
        print(key, "equal" if got == want else "DIFFERS", round(time.time() - begin), "s", flush=True)
        if got != want:
            raise SystemExit("F0 fails: no further field is fetched")


def fetch(fields: Path, images: int) -> None:
    for n in range(images):
        for key, chosen in places().items():
            out, begin = fields / key / str(n), time.time()
            held = out / "field.json"
            if not held.exists() or "object" not in json.loads(held.read_text()):  # A field of TESScut has no object.
                digest = field(out, key, chosen[n])
                print(key, n, chosen[n], digest, round(time.time() - begin), "s", flush=True)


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


def uncovered(key: str, n: int) -> list[dict[str, Any]]:
    """The rows of a field that its tiles do not cover: no track has a score, so the image is reported and left out."""
    return [{"key": key, "image": n, "score": None, "p": 1.0, "p_one": 1.0, "extent": None} for _ in range(TRACKS)]


def null(s: Any, root: Path, fields: Path, partial: Path, images: int) -> dict[str, Any]:
    rows: list[dict[str, Any]] = json.loads(partial.read_text()) if partial.exists() else []
    done = {(r["key"], r["image"]) for r in rows}
    want = json.loads((HERE / "best-member/eight/null.json").read_text())["rows"]
    for key, d in s.d73.items():
        maps, old = s.images(key, d["cube"]), [r for r in want if r["key"] == key]
        draws, near = tracks(s, key, ei.SEEDS[key], ei.NULL_TRACKS)
        for (m, ox, oy), members, r in zip(draws, near, old, strict=True):
            got = batched.read(maps, d, members, (round(ox), round(oy)))
            if m != r["member"] or any(got[name] != r[name] for name in got):
                raise SystemExit(f"F1 fails on {key}: {got} {r}")
        print(f"F1 holds on {key}: {len(old)} tracks equal in {', '.join(got)}", flush=True)
    for n in range(images):
        for k, (key, d) in enumerate(s.d73.items()):
            if (key, n) in done:
                continue
            cube = np.load(fields / key / str(n) / "cube.npy")
            keep = np.isfinite(np.load(root / key / "cube.npy", mmap_mode="r")).any(axis=(1, 2))
            if not np.isfinite(cube[keep]).any(axis=(1, 2)).all():
                print(key, n, "left out: a bin of the held field is empty", flush=True)
                rows += uncovered(key, n)
                partial.write_text(json.dumps(rows, allow_nan=False))
                continue
            maps = s.images(key, cube[keep])
            draws, near = tracks(s, key, [SEED, k, n], TRACKS)
            for (m, ox, oy), members in zip(draws, near, strict=True):
                got = batched.read(maps, d, members, (round(ox), round(oy)))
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


def skewed_limit(shares: np.ndarray) -> float:
    """The one-sided 97.5 percent upper limit of the mean by the studentized bootstrap, which allows for skew."""
    if np.ptp(shares) == 0:
        return float(shares.mean())
    picks = np.random.default_rng(BOOTSTRAP_SEED).integers(0, len(shares), (RESAMPLES, len(shares)))
    drawn = shares[picks]
    spread = drawn.std(axis=1, ddof=1)
    mean, error = shares.mean(), shares.std(ddof=1) / np.sqrt(len(shares))
    pivot = (drawn.mean(axis=1) - mean)[spread > 0] / (spread[spread > 0] / np.sqrt(len(shares)))
    return float(mean - np.quantile(pivot, 0.025) * error)


def bootstrap_misses(item: tuple[int, np.ndarray, float, int]) -> int:
    """How many rows of a block of samples have a bootstrap upper limit under MEAN.

    All rows of the block meet one draw of resamples. A resample is the count of each member, so the means and spreads
    of all rows are two matrix products.
    """
    stream, drawn, mean, resamples = item
    n = drawn.shape[1]
    counts = (
        np.random.default_rng([BOOTSTRAP_SEED, 1, stream]).multinomial(n, np.full(n, 1 / n), resamples).astype(float)
    )
    middle, error = drawn.mean(axis=1), drawn.std(axis=1, ddof=1) / np.sqrt(n)
    centered = (drawn - middle[:, None]).T
    shift = counts @ centered / n
    variance = (counts @ centered**2 / n - shift**2) / (n - 1)
    held = variance > 1e-9 * error**2  # A resample of equal members has no spread.
    pivot = np.divide(shift, np.sqrt(np.where(held, variance, 1.0)), out=np.zeros_like(shift), where=held)
    low = np.quantile(pivot, 0.025, axis=0)
    for k in np.flatnonzero(~held.all(axis=0)):
        low[k] = np.quantile(pivot[held[:, k], k], 0.025) if held[:, k].any() else 0.0
    return int((middle - low * error < mean).sum())


def misses(shares: np.ndarray, samples: int = 6000, resamples: int = 3000) -> dict[str, tuple[float, float]]:
    """How often both upper limits lie under a known true mean, for three shapes with the mean and spread of SHARES.

    A limit with its nominal coverage misses 0.025 of the samples. The first number is the t limit, the second the
    studentized bootstrap.
    """
    from scipy.stats import t

    rng, n = np.random.default_rng([BOOTSTRAP_SEED, 1]), len(shares)
    mean, ratio = float(shares.mean()), float((shares.std(ddof=1) / shares.mean()) ** 2)
    shapes = {
        "the shares": rng.choice(shares, (samples, n)),
        "gamma": rng.gamma(1 / ratio, mean * ratio, (samples, n)),
        "lognormal": rng.lognormal(np.log(mean) - np.log1p(ratio) / 2, np.log1p(ratio) ** 0.5, (samples, n)),
    }
    blocks = [(x, at) for x in shapes.values() for at in range(0, samples, BLOCK)]
    items = [(stream, x[at : at + BLOCK], mean, resamples) for stream, (x, at) in enumerate(blocks)]
    under = np.array(parallel.ordered_map(bootstrap_misses, items, min_items=2)).reshape(len(shapes), -1).sum(axis=1)
    out = {}
    for (name, drawn), count in zip(shapes.items(), under, strict=True):
        error = drawn.std(axis=1, ddof=1) / np.sqrt(n)
        out[name] = (float(np.mean(drawn.mean(axis=1) + t.ppf(0.975, n - 1) * error < mean)), int(count) / samples)
    return out


def keep(rows: list[dict[str, Any]], fields: Path) -> str:
    """The retained record: one line for each image, with its field and for each track both ranks and the longer side
    of the box around its group."""
    corners, lines = places(), []
    for key, n in sorted({(r["key"], r["image"]) for r in rows}):
        mine = [r for r in rows if (r["key"], r["image"]) == (key, n)]
        cube = hashlib.sha256((fields / key / str(n) / "cube.npy").read_bytes()).hexdigest()
        line = {"key": key, "image": n, "corner": corners[key][n], "cube_sha256": cube}
        line |= {name: [round(r[name], 7) for r in mine] for name in ("p", "p_one")}
        lines.append(line | {"extent": [None if r["score"] is None else max(r["extent"]) for r in mine]})
    return (
        '{"images": [\n' + ",\n".join(json.dumps(x, separators=(",", ":"), allow_nan=False) for x in lines) + "\n]}\n"
    )


def tracks_of(record: dict[str, Any]) -> list[dict[str, Any]]:
    """The tracks of a retained record, as score reads them; the extent of one without a score is None."""
    return [
        {"key": image["key"], "image": image["image"], "p": p, "p_one": one, "extent": extent}
        for image in record["images"]
        for p, one, extent in zip(image["p"], image["p_one"], image["extent"], strict=True)
    ]


def score(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    between = False
    for key in ei.SEEDS:
        mine = [r for r in rows if r["key"] == key]
        images = sorted({r["image"] for r in mine})
        groups = [[r for r in mine if r["image"] == n and r["extent"] is not None] for n in images]
        used = [g for g in groups if len(g) >= LEAST_SCORED]
        got: dict[str, Any] = {"scored": [len(g) for g in groups], "images": len(used)}
        if len(used) < 6:
            out[key] = got | {"verdict": None}
            continue
        middle = float(np.median([r["extent"] for g in used for r in g]))
        sets = {"all": used, "wide": [[r for r in g if r["extent"] > middle] for g in used]}
        for name, some in sets.items():
            eight = np.array([np.mean([r["p"] <= CUT for r in g]) for g in some])
            first = np.array([np.mean([r["p_one"] <= RATE for r in g]) for g in some])
            if not all(some):
                raise ValueError(f"{key}: an image without a track of the set {name}")
            got[name] = {"eight": limits(eight), "first": limits(first), "eight_by_image": eight.tolist()}
            got[name]["first_by_image"] = first.tolist()
            got[name]["eight_upper_bootstrap"] = skewed_limit(eight)
        got["F2"] = got["all"]["eight"][1] <= RATE
        got["F3"] = got["all"]["eight"][0] <= RATE
        mean = round(got["all"]["eight"][0], 12)
        between |= len(images) <= IMAGES and AGAIN[0] <= mean <= AGAIN[1]
        got["F4"] = got["wide"]["eight"][1] <= RATE
        out[key] = got
    out["read_the_next_eight"] = between  # One chip in the band sends both chips to the next eight.
    if out["73-1-4"]["images"] >= 6:
        out["F6"] = out["73-1-4"]["all"]["first"][0] >= 0.005
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("places", "control", "cover", "fetch", "null", "keep", "score", "coverage"))
    parser.add_argument("paths", type=Path, nargs="*")
    parser.add_argument("--kernel")
    parser.add_argument("--images", type=int, default=IMAGES, choices=(IMAGES, EXTENDED))
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    if a.stage == "places":
        print(json.dumps(places()))
    elif a.stage == "fetch":
        fetch(a.paths[0], a.images)
    elif a.stage == "control":
        control(a.paths[0])
    elif a.stage == "cover":
        cover(ei.Search(a.paths[0], a.paths[1], a.kernel))
    elif a.stage == "keep":
        a.out.write_text(keep(json.loads(a.paths[0].read_text())["rows"], a.paths[1]))
    elif a.stage == "score":
        print(json.dumps(score(tracks_of(json.loads(a.paths[0].read_text()))), indent=1))
    elif a.stage == "coverage":
        found = score(tracks_of(json.loads(a.paths[0].read_text())))
        print(json.dumps({key: misses(np.array(found[key]["all"]["eight_by_image"])) for key in ei.SEEDS}, indent=1))
    else:
        root, binned, fields = a.paths
        got = null(ei.Search(root, binned, a.kernel), root, fields, a.out.with_suffix(".partial.json"), a.images)
        a.out.write_text('{"rows": [\n' + ",\n".join(json.dumps(r, allow_nan=False) for r in got["rows"]) + "\n]}\n")


if __name__ == "__main__":
    main()
