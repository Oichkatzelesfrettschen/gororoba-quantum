"""Difference-image cutouts of ZTF along the track of an admitted TESS place, under one byte ceiling.

Usage: ztf_second_stage_fetch.py plan CCD PLACE BINNED TABLES STORE
       ztf_second_stage_fetch.py fetch CCD PLACE BINNED TABLES STORE

CCD is ccd3 or ccd4 and PLACE the row of ztf-second-stage/places-CCD-forward.tsv, from 0. BINNED is the binned field of
the CCD, TABLES the directory with its frame tables and tess-vectors.json (stage query of ztf_second_stage_depth.py),
STORE the directory of all fetched places. A place gets STORE/CCD-NNN with place-frames.csv, a link to the vectors and
frames/, where each cutout keeps the name of its image, so the stack's own reader opens it.

plan   the images, the cutout sizes and the bytes they come to; asks for nothing
fetch  the cutouts and the PSF files; every file is a line of STORE/manifest.tsv, and no request starts that could pass
       CEILING over the whole store

The owner's word is for the new places in reach, forward tracks alone. Nothing here stacks or scores a place.
"""

from __future__ import annotations

import collections
import concurrent.futures
import csv
import fcntl
import hashlib
import http.client
import io
import sys
import threading
import time
import urllib.error
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_checks as checks  # noqa: E402
import ztf_second_stage_depth as depth  # noqa: E402

CEILING = 70_000_000_000
PSF_BYTES, PSF_MARK = 6000, "diffimgpsf"
REACH_OUT = 1.45  # a TESS peak fixes a distance to about 20 percent; the near families end at this factor too
TRIES = 4
WAIT_S = 5.0
# The archive serves few requests of one client at a time. Some hang for minutes, and while they do it answers the
# client's others with 503 within 0.1 s. Measured 2026-12-29: 33 of 36 probes were refused beside four connections of
# this tool, whatever name the client gave, and none of 20 answered once those had stopped. So few are opened, a hung
# file gives its place up at once and is asked for again after all others, and one file never ends the others. A hung
# request connects within 0.02 s and gets no first byte, so the wait is at the archive and not on the way.
CONNECTIONS = 2
# The cut holds for one read: an answer that keeps sending bytes, however slowly, has no limit in all.
CUT_S = 15  # of 1,974 files served in the nine hours with hung requests, 13 took longer
PASSES = 6
REST_S = 60.0
# measured over 2,300 requests: three or more in one second draw HTTP 503. Below that a slower pace gains nothing: 2 to
# 4 percent are refused at 1.0 a second and 8 to 20 at 0.35, in spells of the server's own
START_S, FASTEST_S, SLOWEST_S, GROUP_S = 0.9, 0.7, 1.2, 5.0


class Pace:
    """One request at a time from all connections, at an interval that a refusal lengthens and an answer shortens."""

    def __init__(self) -> None:
        self.interval, self.due, self.eased, self.lock = START_S, 0.0, 0.0, threading.Lock()

    def wait(self) -> None:
        with self.lock:
            now = time.monotonic()
            start = max(self.due, now)
            self.due = start + self.interval
        time.sleep(start - now)

    def answered(self, served: bool) -> None:
        with self.lock:
            change = 0.997
            if not served:
                # refusals come in groups, and one group slows the pace once
                now = time.monotonic()
                change = 1.2 if now - self.eased > GROUP_S else 1.0
                self.eased = now if change > 1.0 else self.eased
            self.interval = min(max(self.interval * change, FASTEST_S), SLOWEST_S)


class Budget:
    """The bytes of the store, those on disk and those asked for; it refuses what could pass the ceiling."""

    def __init__(self, manifest: Path, ceiling: int = CEILING) -> None:
        self.manifest, self.ceiling, self.lock = manifest, ceiling, threading.Lock()
        rows = checks.read(manifest) if manifest.exists() else []
        self.known = {r["file"]: r for r in rows}
        self.spent = sum(int(r["bytes"]) for r in rows)
        # places share images, and the PSF file of an image is the same at each
        self.shared = {r["file"].partition("/")[2]: r for r in rows if PSF_MARK in r["file"] and int(r["bytes"])}
        self.asked, self.pace = 0, Pace()
        self.retried: collections.Counter[str] = collections.Counter()
        if not rows:
            manifest.write_text("place\tfile\tbytes\tsha256\turl\n")

    def ask(self, most: int) -> None:
        with self.lock:
            if self.spent + self.asked + most > self.ceiling:
                raise SystemExit(f"{self.spent} bytes held and {self.asked + most} asked for would pass {self.ceiling}")
            self.asked += most

    def note(self, began: float, kind: str, reason: str) -> None:
        """One attempt: its start, its kind, its answer and its seconds; a refusal slows the pace of all."""
        self.pace.answered(reason in ("200", "404"))
        with self.lock:
            if reason not in ("200", "404"):
                self.retried[reason] += 1
            with self.manifest.with_name("attempts.tsv").open("a") as handle:
                handle.write(f"{began:.2f}\t{kind}\t{reason}\t{time.time() - began:.2f}\n")

    def drop(self, most: int) -> None:
        """Give back the bytes of a file that did not arrive."""
        with self.lock:
            self.asked -= most

    def settle(self, most: int, row: dict[str, str]) -> None:
        with self.lock:
            self.asked -= most
            self.spent += int(row["bytes"])
            self.known[row["file"]] = row
            with self.manifest.open("a") as handle:
                handle.write("\t".join(row[k] for k in ("place", "file", "bytes", "sha256", "url")) + "\n")


def geometry(row: dict[str, str], work: Path, binned: Path) -> Any:
    """The geometry of the depth tables, its far family carried on past 130 au where the trial distance asks for it.

    Of the 37 places beyond 90 au this adds one orbit at two, and at most 3.2 arcsec of displacement."""
    geo = depth.geometry(row, work, binned)
    geo.far = max(geo.far, REACH_OUT * float(row["delta_au"]))
    return geo


def requests(geo: Any, rows: list[dict[str, str]]) -> list[tuple[str, str, int]]:
    """Name, URL and most bytes of each cutout and each PSF file; a cutout is sized by its image's date."""
    times = np.array([float(r["btjd"]) for r in rows])
    path = geo.ground(geo.reference, times)
    spread = np.abs(geo.family(times)[2] - path).max((0, 2))
    ra, dec = geo.radec(path)
    out = []
    for k, r in enumerate(rows):
        side = depth.cutout_side(float(spread[k]), abs(float(times[k]) - stack.T0))
        folder, (image, psf) = stack.names(r)
        box = f"center={ra[k]:.6f},{dec[k]:.6f}&size={side * depth.PIXEL:.1f}arcsec&gzip=false"
        out.append((image, f"{folder}{image}?{box}", depth.bytes_of(side + 2)))
        out.append((psf, folder + psf, PSF_BYTES))
    return out


def fetch_one(task: tuple[Budget, Path, str, tuple[str, str, int]]) -> str:
    """held, copied, new, absent or late: an absent file is one the archive lacks, a line of the manifest with no bytes,
    and a late one did not arrive in this pass."""
    budget, folder, place, (name, url, most) = task
    label = f"{place}/{name}"
    if label in budget.known:
        if budget.known[label]["sha256"] == "absent":
            return "absent"
        path, size = folder / name, int(budget.known[label]["bytes"])
        if not path.exists() or path.stat().st_size != size:
            raise SystemExit(f"{label} stands in the manifest with {size} bytes and not so in the store")
        return "held"
    if name in budget.shared:
        row = budget.shared[name]
        body = (folder.parents[1] / row["file"].replace("/", "/frames/")).read_bytes()
        if hashlib.sha256(body).hexdigest() == row["sha256"]:
            budget.ask(len(body))
            (folder / name).write_bytes(body)
            budget.settle(len(body), {**row, "place": place, "file": label})
            return "copied"
    budget.ask(most)
    reason = ""
    for attempt in range(TRIES):
        budget.pace.wait()
        began = time.time()
        try:
            body, digest = stack.get(url, timeout=CUT_S), ""
            reason = "200" if body else "empty"
        except urllib.error.HTTPError as error:
            body, digest = b"", "absent"
            reason = str(error.code)
            error.close()
        except (OSError, http.client.HTTPException) as error:
            # a hang while the connection opens reaches here inside a URLError, and a cut body is no OSError
            hung = isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError)
            reason = "TimeoutError" if hung else type(error).__name__
        budget.note(began, "psf" if most == PSF_BYTES else "cutout", reason)
        if reason == "TimeoutError":
            break
        if reason not in ("200", "404"):
            time.sleep(WAIT_S * attempt + 2.0)
            continue
        if body and not body.startswith(b"SIMPLE  ="):
            raise SystemExit(f"{label}: the answer is no FITS file: {body[:80]!r}")
        if len(body) > most:
            raise SystemExit(f"{label}: {len(body)} bytes where {most} were allowed")
        if body:
            (folder / f"{name}.part").write_bytes(body)
            (folder / f"{name}.part").rename(folder / name)
        row = {"place": place, "file": label, "bytes": str(len(body)), "url": url}
        budget.settle(most, {**row, "sha256": digest or hashlib.sha256(body).hexdigest()})
        return digest or "new"
    budget.drop(most)
    return "late"


def fetch_all(
    budget: Budget, folder: Path, label: str, wanted: list[tuple[str, str, int]]
) -> tuple[list[str], list[tuple[str, str, int]]]:
    """Every file in up to PASSES passes, each over what the pass before left: the states, and what is still late."""
    states: list[str] = []
    for k in range(PASSES):
        if k:
            time.sleep(REST_S)
        with concurrent.futures.ThreadPoolExecutor(CONNECTIONS) as pool:
            got = list(pool.map(fetch_one, [(budget, folder, label, w) for w in wanted]))
        states += [s for s in got if s != "late"]
        wanted = [w for w, s in zip(wanted, got, strict=True) if s == "late"]
        if not wanted:
            break
    return states, wanted


def prepare(ccd: str, number: int, binned: Path, tables: Path, store: Path) -> tuple[str, Path, Any, list[Any]]:
    """The place's folder with its frame list, its geometry and what it asks for."""
    row = checks.read(depth.TABLES / f"places-{ccd}-forward.tsv")[number]
    reach = checks.read(depth.TABLES / f"depth-{ccd}.tsv")[number]
    if number == 0 or reach["in_reach"] != "1":
        raise SystemExit(f"{ccd} place {number} is no new place in reach, and the owner's word covers those alone")
    body = (tables / f"{ccd}-{number:03d}.csv").read_bytes()
    if hashlib.sha256(body).hexdigest() != reach["table_sha256"]:
        raise SystemExit(f"{ccd} place {number}: the frame table is not the one the reach was read from")
    label = f"{ccd}-{number:03d}"
    folder = store / label
    (folder / "frames").mkdir(parents=True, exist_ok=True)
    if not (folder / "tess-vectors.json").exists():
        (folder / "tess-vectors.json").symlink_to((tables / "tess-vectors.json").resolve())
    geo = geometry(row, folder, binned)
    rows = depth.held(list(csv.DictReader(io.StringIO(body.decode()))), geo)
    for r in rows:
        r["btjd"] = f"{float(r['obsjd']) - 2457000.0 + 0.5 * float(r['exptime']) / 86400.0:.6f}"
        r["forward"], r["reversed"] = "1", "0"
    rows.sort(key=lambda r: (float(r["btjd"]), r["field"], r["ccdid"], r["qid"]))
    with (folder / "place-frames.csv").open("w", newline="") as handle:
        out = csv.DictWriter(handle, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    return label, folder, geo, requests(geo, rows)


def main(argv: list[str]) -> int:
    if len(argv) != 6 or argv[0] not in ("plan", "fetch") or argv[1] not in checks.KNOWN or not argv[2].isdigit():
        raise SystemExit(__doc__)
    store = Path(argv[5])
    label, folder, _, wanted = prepare(argv[1], int(argv[2]), Path(argv[3]), Path(argv[4]), store)
    most = sum(size for *_, size in wanted)
    print(f"{label}: {len(wanted) // 2} images, at most {most / 1e6:.0f} MB")
    if argv[0] == "plan":
        return 0
    with (store / "fetch.lock").open("w") as held:
        try:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"another fetch writes to {store}, and the ceiling is counted by one at a time") from None
        return fetch(Budget(store / "manifest.tsv"), folder, label, wanted, most)


def fetch(budget: Budget, folder: Path, label: str, wanted: list[tuple[str, str, int]], most: int) -> int:
    began = time.time()
    states, left = fetch_all(budget, folder / "frames", label, wanted)
    if left:
        print(f"{label}: {len(left)} of {len(wanted)} files did not arrive, the first {left[0][0]}", flush=True)
        return 1
    got = sum(int(r["bytes"]) for r in budget.known.values() if r["place"] == label)
    counts = ", ".join(f"{states.count(s)} {s}" for s in ("new", "copied", "held", "absent"))
    print(f"{label}: {counts}; {got / 1e6:.1f} MB, {got / most:.2f} of the most, {time.time() - began:.0f} s", end="; ")
    print(f"{1 / budget.pace.interval:.1f} requests a second at the end", end="; ")
    print("retries " + (", ".join(f"{n} {r}" for r, n in budget.retried.items()) or "none"), end="; ")
    print(f"store: {budget.spent / 1e9:.3f} GB of {CEILING / 1e9:.0f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
