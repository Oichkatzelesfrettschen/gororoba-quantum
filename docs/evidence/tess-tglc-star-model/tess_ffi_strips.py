"""Row strips of TESS calibrated full-frame images, read by HTTP range from the public archive and binned to 3 hours.

Usage: tess_ffi_strips.py SECTOR CAMERA CCD ROWS COLUMNS OUT [--bins=FIRST,LAST] [--workers=N]

ROWS and COLUMNS are one-based inclusive ranges A,B on the CCD (columns within the science area 45 to 2092). The
calibrated images (*_ffic.fits) of the sector, camera and CCD are listed from the public archive bucket. For each
image two range requests read the extension header (TSTART, TSTOP, DQUALITY and the WCS) and the contiguous bytes of
rows A to B; the image extension is uncompressed big-endian float32, so a band of rows is one byte range. Frames with
DQUALITY 0 are binned to 3 hours from the first accepted frame with the labels of blind_s19_cross_data.py, and each
bin is the per-pixel mean of its finite values, as that tool's TESScut path computes it. OUT receives the cutout
interface of blind_s19_cross_data.py (cube.npy, time.npy, wcs.txt from the extension header nearest the middle frame,
origin.json) plus frames.tsv.gz (key, TSTART, TSTOP, DQUALITY, bin) and provenance.json (frame-list sha256, per-bin
sha256 of the raw strip bytes in frame order, bytes read). --bins builds only bins FIRST to LAST, for a calibration
against a retained cube; the header pass still reads every frame, so the labels are those of the full sector.
"""

import concurrent.futures
import gzip
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blind_s19_cross_data import SCIENCE_COLUMNS, SCIENCE_ROWS, bin_labels, write_cutout  # noqa: E402

BUCKET = "https://stpubdata.s3.amazonaws.com"
BLOCK = 2880
CARD = 80
HEADER_READ = 16 * BLOCK


def read_range(url, start, end, attempts=5):
    """Bytes start to end inclusive of url, checked for length; retried with a growing pause on a network error."""
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
            with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310
                data = response.read()
            if len(data) != end - start + 1:
                raise OSError(f"{url}: {len(data)} bytes for range {start}-{end}")
            return data
        except OSError:
            if attempt == attempts - 1:
                raise
            time.sleep(5 * (attempt + 1))
    raise AssertionError("unreachable")


def list_page(prefix, delimiter, attempts=5):
    """Keys and common prefixes under prefix, every page, each request retried with a growing pause."""
    keys, prefixes, token = [], [], None
    while True:
        query = {"list-type": "2", "prefix": prefix}
        if delimiter:
            query["delimiter"] = "/"
        if token:
            query["continuation-token"] = token
        url = f"{BUCKET}/?{urllib.parse.urlencode(query)}"
        for attempt in range(attempts):
            try:
                with urllib.request.urlopen(url, timeout=120) as response:  # noqa: S310
                    text = response.read().decode()
                break
            except OSError:
                if attempt == attempts - 1:
                    raise
                time.sleep(5 * (attempt + 1))
        keys += re.findall(r"<Key>([^<]+)</Key>", text)
        prefixes += re.findall(r"<Prefix>([^<]+)</Prefix>", text.split("</Prefix>", 1)[1] if delimiter else "")
        found = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", text)
        if not found:
            return keys, prefixes
        token = found.group(1)


def list_keys(sector, camera, ccd):
    """Archive keys of the calibrated images of one sector, camera and CCD, sorted, listed one day at a time."""
    root = f"tess/public/ffi/s{sector:04}/"
    _, years = list_page(root, True)
    days = [d for y in years for d in list_page(y, True)[1]]
    suffix = f"-s{sector:04}-{camera}-{ccd}-"
    keys = []
    for day in days:
        found, _ = list_page(f"{day}{camera}-{ccd}/", False)
        keys += [k for k in found if suffix in k and k.endswith("_ffic.fits")]
    return sorted(keys)


def parse_headers(raw):
    """The image extension header and the byte offset of its data, from the first bytes of a FITS file.

    Returns None when raw ends before the extension header does. The primary HDU must carry no data.
    """
    offset, headers = 0, []
    while len(headers) < 2:
        end = None
        for at in range(offset, len(raw) - CARD + 1, CARD):
            if raw[at : at + 8] == b"END     ":
                end = at
                break
        if end is None:
            return None
        header = fits.Header.fromstring(raw[offset : end + CARD].decode("ascii"))
        offset = (end // BLOCK + 1) * BLOCK
        if not headers and header.get("NAXIS", 0) != 0:
            raise ValueError("primary HDU carries data")
        headers.append(header)
    image = headers[1]
    if image["BITPIX"] != -32 or image["NAXIS"] != 2 or image.get("PCOUNT", 0) or image.get("GCOUNT", 1) != 1:
        raise ValueError("expected an uncompressed float32 image extension")
    return image, offset


def header_of(url):
    raw = b""
    while True:
        raw += read_range(url, len(raw), len(raw) + HEADER_READ - 1)
        parsed = parse_headers(raw)
        if parsed is not None:
            return parsed
        if len(raw) > 64 * HEADER_READ:
            raise ValueError(f"{url}: no extension header in the first {len(raw)} bytes")


def strip_of(url, offset, width, rows, fetch=read_range):
    """Rows A to B (one-based, inclusive) of the image whose data start at offset, as float64."""
    start = offset + (rows[0] - 1) * width * 4
    raw = fetch(url, start, start + (rows[1] - rows[0] + 1) * width * 4 - 1)
    return raw, np.frombuffer(raw, ">f4").reshape(rows[1] - rows[0] + 1, width).astype(np.float64)


def bin_mean(item):
    urls, offsets, width, rows, cols = item
    total = np.zeros((rows[1] - rows[0] + 1, cols[1] - cols[0] + 1))
    count = np.zeros(total.shape, np.int32)
    digest, size = hashlib.sha256(), 0
    for url, offset in zip(urls, offsets, strict=True):
        raw, band = strip_of(url, offset, width, rows)
        digest.update(raw)
        size += len(raw)
        block = band[:, cols[0] - 1 : cols[1]]
        finite = np.isfinite(block)
        total += np.where(finite, block, 0.0)
        count += finite
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(count > 0, total / count, np.nan).astype(np.float32)
    return mean, digest.hexdigest(), size


def main():
    flags = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--")}
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 6 or set(flags) - {"--bins", "--workers"}:
        raise SystemExit(__doc__)
    sector, camera, ccd = (int(a) for a in args[:3])
    rows = tuple(int(v) for v in args[3].split(","))
    cols = tuple(int(v) for v in args[4].split(","))
    if not (SCIENCE_ROWS[0] <= rows[0] <= rows[1] <= SCIENCE_ROWS[1]):
        raise SystemExit("rows outside the science area")
    if not (SCIENCE_COLUMNS[0] <= cols[0] <= cols[1] <= SCIENCE_COLUMNS[1]):
        raise SystemExit("columns outside the science area")
    out = Path(args[5])
    out.mkdir(parents=True, exist_ok=True)
    workers = int(flags.get("--workers", "24"))
    started = time.time()
    keys = list_keys(sector, camera, ccd)
    if not keys:
        raise SystemExit("no frames listed")
    urls = [f"{BUCKET}/{k}" for k in keys]
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        heads = list(pool.map(header_of, urls))
    width = {int(h["NAXIS1"]) for h, _ in heads}
    height = {int(h["NAXIS2"]) for h, _ in heads}
    if len(width) != 1 or len(height) != 1 or rows[1] > height.pop():
        raise ValueError("frames disagree on the image size or the rows lie outside it")
    width_px = width.pop()
    t = np.array([0.5 * (float(h["TSTART"]) + float(h["TSTOP"])) for h, _ in heads])
    order = np.argsort(t, kind="stable")
    keys, urls, heads, t = [keys[i] for i in order], [urls[i] for i in order], [heads[i] for i in order], t[order]
    quality = np.array([int(h["DQUALITY"]) for h, _ in heads])
    ok = (quality == 0) & np.isfinite(t)
    if np.any(np.diff(t[ok]) <= 0):
        raise ValueError("frame times are not increasing")
    label = bin_labels(t, ok).astype(np.int64)
    bins = int(label[ok].max()) + 1
    first, last = (int(v) for v in flags.get("--bins", f"0,{bins - 1}").split(","))
    items, built = [], []
    for b in range(first, last + 1):
        members = np.flatnonzero(ok & (label == b))
        if len(members):
            items.append(([urls[i] for i in members], [heads[i][1] for i in members], width_px, rows, cols))
            built.append(b)
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(bin_mean, items))
    cube = np.full((bins, rows[1] - rows[0] + 1, cols[1] - cols[0] + 1), np.nan, np.float32)
    for b, (mean, _, _) in zip(built, results, strict=True):
        cube[b] = mean
    times = t[ok][0] + (np.arange(bins) + 0.5) / 8.0
    middle = heads[int(np.flatnonzero(ok)[ok.sum() // 2])][0]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        cut = WCS(middle).slice((slice(rows[0] - 1, rows[1]), slice(cols[0] - 1, cols[1])))
    write_cutout(out, cube, times, cut, (cols[0], rows[0]), sector, camera, ccd)
    with gzip.open(out / "frames.tsv.gz", "wt") as f:
        f.write("key\ttstart\ttstop\tdquality\tbin\n")
        for k, (h, _), q, lab, good in zip(keys, heads, quality, label, ok, strict=True):
            f.write(f"{k}\t{h['TSTART']:.8f}\t{h['TSTOP']:.8f}\t{q}\t{lab if good else -1}\n")
    record = {
        "source": BUCKET + "/tess/public/ffi",
        "sector": sector,
        "camera": camera,
        "ccd": ccd,
        "rows": list(rows),
        "columns": list(cols),
        "frames": len(keys),
        "accepted": int(ok.sum()),
        "bins": bins,
        "bins_built": [first, last],
        "bins_with_data": len(built),
        "frame_list_sha256": hashlib.sha256("\n".join(keys).encode()).hexdigest(),
        "bin_strip_sha256": {str(b): r[1] for b, r in zip(built, results, strict=True)},
        "strip_bytes": int(sum(r[2] for r in results)),
        "seconds": round(time.time() - started, 1),
    }
    (out / "provenance.json").write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print(
        sector, camera, ccd, cube.shape, len(keys), int(ok.sum()), len(built), record["strip_bytes"], record["seconds"]
    )


if __name__ == "__main__":
    main()
