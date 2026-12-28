"""Replay the published GLS tables from the per-bin amplitudes and variances of this directory.

Each data file is held to manifest.tsv, each array to its shape and time order, and every published table to the runs
listed here. The score tables are recomputed by `gls_forced_recovery.py` and compared cell by cell; the track tables are
rewritten by its `write_table` and compared to 1e-9 relative. A file that no table reads is a failure. Exits 1 on any
failure. `--self-test` damages a temporary copy in twelve ways and requires each to fail.
"""

import contextlib
import csv
import hashlib
import io
import math
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import gls_forced_recovery as gls  # noqa: E402

parallel = gls.parallel

BASELINE = ("39/gls.npz", "66/gls.npz", "19/gls.npz", "59/gls.npz", "73/gls.npz")
SCORES = {
    "gls-robust/heldout.tsv": ("12/gls.npz", "104/gls.npz"),
    "gls-robust/spent.tsv": (
        "39/gls.npz",
        "66/gls.npz",
        "66/gls-tmax3.npz",
        "19/gls.npz",
        "59/gls.npz",
        "73/gls.npz",
        "19/gls-tmax3.npz",
        "73/gls-tmax3.npz",
    ),
    "gls-gap/robust.tsv": (
        "39/gls-gap.npz",
        "66/gls-gap.npz",
        "66/gls-gap-tmax3.npz",
        "19/gls-gap.npz",
        "59/gls-gap.npz",
        "73/gls-gap.npz",
        "19/gls-gap-tmax3.npz",
        "73/gls-gap-tmax3.npz",
    ),
    "gls-flux/robust.tsv": ("19/gls-flux.npz", "59/gls-flux.npz", "73/gls-flux.npz"),
}
COMBINED = "gls-flux/combine.tsv"
NAMES = {"39": "ed138", "66": "ed138", "12": "ed138", "104": "ed138", "19": "tno2", "59": "tno2", "73": "tno2"}


def track_tables() -> dict[str, str]:
    """Map each published track table to the source name of its array."""
    tables = {}
    for source in BASELINE:
        sector = source.split("/")[0]
        tables[f"gls-walsh/{NAMES[sector]}-{sector}.tsv"] = source
        tables[f"gls-window/{NAMES[sector]}-{sector}.tsv"] = f"{sector}/gls-tmax3.npz"
    for run in ("12/gls", "104/gls", "39/gls-gap", "66/gls-gap", "66/gls-gap-tmax3"):
        tables[f"gls-bins/ed138-{run.replace('/', '-')}.tsv"] = f"{run}.npz"
    return tables


def captured(function, *args, **kwargs) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        function(*args, **kwargs)
    return out.getvalue()


def rows(text: str) -> list[list[str]]:
    return list(csv.reader(text.splitlines(), delimiter="\t"))


def same(a: str, b: str) -> bool:
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=0.0) or a == b
    except ValueError:
        return a == b


def track_table_agrees(item: tuple[Path, str, Path]) -> bool:
    """Rewrite one track table from its array and compare it with the published one."""
    study, table, array = item
    with tempfile.TemporaryDirectory() as scratch, np.load(array) as arrays:
        captured(gls.write_table, Path(scratch) / "t.tsv", arrays["amplitudes"], arrays["variances"])
        a, b = rows((Path(scratch) / "t.tsv").read_text()), rows((study / table).read_text())
    cells = [(x, y) for p, q in zip(a, b, strict=False) for x, y in zip(p, q, strict=False)]
    return [len(r) for r in a] == [len(r) for r in b] and all(same(x, y) for x, y in cells)


def check(study: Path) -> list[str]:
    """Return the failures of the study directory; an empty list is a pass."""
    here, failures, by_source, listed = study / "gls-bins", [], {}, set()
    for line in rows((here / "manifest.tsv").read_text())[1:]:
        if len(line) != 4 or not (here / line[0]).is_file():
            return [f"manifest line {line}"]
        name, source, size, digest = line
        sector, _, run = source.partition("/")
        if name != f"{NAMES.get(sector)}-{sector}-{run}":
            return [f"source {source} of {name}"]
        if name in listed or source in by_source:
            failures.append(f"manifest repeats {name} or {source}")
        listed.add(name)
        by_source[source] = here / name
        data = (here / name).read_bytes()
        if len(data) != int(size) or hashlib.sha256(data).hexdigest() != digest:
            failures.append(f"digest of {name}")
    present = {p.name for p in here.iterdir() if p.suffix in (".npz", ".tsv")} - {"manifest.tsv"}
    failures += [f"{name} is unlisted or absent" for name in sorted(present ^ listed)]
    for path in by_source.values():
        if path.suffix != ".npz":
            continue
        with np.load(path) as arrays:
            if set(arrays.files) != {"amplitudes", "variances", "time"}:
                failures.append(f"arrays of {path.name}")
                continue
            time, shape = arrays["time"], (len(gls.OFFSETS) + 1, len(arrays["time"]))
            if arrays["amplitudes"].shape != shape or arrays["variances"].shape != shape:
                failures.append(f"shape of {path.name}")
                continue
            amps, variances = arrays["amplitudes"], arrays["variances"]
            finite = np.isfinite(amps)
            if np.isinf(amps).any() or np.isinf(variances).any() or (finite != np.isfinite(variances)).any():
                failures.append(f"masked bins of {path.name}")
            elif not (variances[finite] > 0).all():
                failures.append(f"variances of {path.name}")
            if not (np.isfinite(time).all() and (np.diff(time) > 0).all()):
                failures.append(f"time order of {path.name}")
    used = set()
    for table, sources in SCORES.items():
        used |= set(sources)
        published = rows((study / table).read_text())
        replayed = rows(captured(gls.robust, [str(by_source[s]) for s in sources], huber_solver="breakpoints"))
        for row, source in zip(replayed[1:], sources, strict=True):
            row[0] = source
        if replayed != published:
            failures.append(table)
    text = captured(gls.fluxcombine, [str(by_source[s]) for s in SCORES["gls-flux/robust.tsv"]])
    for source in SCORES["gls-flux/robust.tsv"]:
        text = text.replace(str(by_source[source]), source)
    if text != (study / COMBINED).read_text():
        failures.append(COMBINED)
    tracks = track_tables()
    used |= set(tracks.values())
    items = [(study, table, by_source[source]) for table, source in tracks.items()]
    agree = parallel.ordered_map(track_table_agrees, items, min_items=2)
    failures += [table for table, ok in zip(tracks, agree, strict=True) if not ok]
    failures += [f"{s} is read by no table" for s, p in by_source.items() if p.suffix == ".npz" and s not in used]
    checked = set(track_tables())
    failures += [f"{n} is read by no check" for n in listed if n.endswith(".tsv") and f"gls-bins/{n}" not in checked]
    return failures


def rewrite(study: Path, name: str, change) -> None:
    """Apply change to the arrays of one file and give the manifest its new digest."""
    path = study / "gls-bins" / name
    with np.load(path) as loaded:
        arrays = {k: loaded[k] for k in loaded.files}
    change(arrays)
    np.savez_compressed(path, **arrays)
    relist(study, name)


def relist(study: Path, name: str) -> None:
    manifest, data = study / "gls-bins/manifest.tsv", (study / "gls-bins" / name).read_bytes()
    lines = rows(manifest.read_text())
    for line in lines[1:]:
        if line[0] == name:
            line[2:] = [str(len(data)), hashlib.sha256(data).hexdigest()]
    manifest.write_text("".join("\t".join(line) + "\n" for line in lines))


def mutants() -> dict:
    """Name each way to damage a copy of the study."""

    def cut(study):
        path = study / "gls-robust/spent.tsv"
        path.write_text("".join(path.read_text().splitlines(keepends=True)[:2]))

    def swap(study):
        shutil.copyfile(study / "gls-robust/heldout.tsv", study / "gls-robust/spent.tsv")

    def scale(arrays):
        arrays["amplitudes"] = arrays["amplitudes"] * 1e6
        arrays["variances"] = arrays["variances"] * 1e12

    def reverse_bins(arrays):
        for key in ("amplitudes", "variances"):
            arrays[key] = arrays[key][:, ::-1]

    def reverse_offsets(arrays):
        for key in ("amplitudes", "variances"):
            arrays[key][1:-1] = arrays[key][1:-1][::-1].copy()

    def shift_time(arrays):
        arrays["time"] = arrays["time"][::-1]

    def infinite(arrays):
        masked = np.argwhere(np.isnan(arrays["amplitudes"]))[0]
        arrays["amplitudes"][tuple(masked)] = np.inf
        arrays["variances"][tuple(masked)] = np.inf

    def rename(study):
        path = study / "gls-bins/manifest.tsv"
        path.write_text(path.read_text().replace("\t104/gls.tsv\t", "\t104/gls-gap.tsv\t"))

    def track(study):
        path = study / "gls-bins/ed138-12-gls.tsv"
        path.write_text(path.read_text().replace("26.360", "26.361", 1))
        relist(study, "ed138-12-gls.tsv")

    def repeat(study):
        path = study / "gls-bins/manifest.tsv"
        path.write_text(path.read_text() + path.read_text().splitlines()[1] + "\n")

    def damaged(study):
        path = study / "gls-bins/ed138-39-gls-tmax3.npz"
        path.write_bytes(path.read_bytes()[:-1] + b"x")

    return {
        "a table cut to one row": cut,
        "a table replaced by another": swap,
        "amplitudes rescaled": lambda s: rewrite(s, "ed138-12-gls.npz", scale),
        "bins reversed": lambda s: rewrite(s, "ed138-12-gls.npz", reverse_bins),
        "offsets reversed": lambda s: rewrite(s, "ed138-39-gls-tmax3.npz", reverse_offsets),
        "time reversed": lambda s: rewrite(s, "tno2-19-gls-flux.npz", shift_time),
        "a masked bin made infinite": lambda s: rewrite(s, "ed138-39-gls.npz", infinite),
        "a source name changed": rename,
        "a track cell changed": track,
        "a manifest row repeated": repeat,
        "a byte changed": damaged,
        "an unlisted file": lambda s: shutil.copyfile(s / "gls-bins/ed138-12-gls.npz", s / "gls-bins/extra.npz"),
    }


def refused(label: str) -> bool:
    """Damage a temporary copy in the named way and report whether the replay fails on it."""
    with tempfile.TemporaryDirectory() as scratch:
        study = Path(scratch)
        for part in ("gls-bins", "gls-robust", "gls-gap", "gls-flux", "gls-walsh", "gls-window"):
            shutil.copytree(HERE.parent / part, study / part)
        mutants()[label](study)
        return bool(check(study))


def self_test() -> int:
    """Require every damaged copy to fail."""
    labels = list(mutants())
    caught = parallel.ordered_map(refused, labels, min_items=2)
    for label, ok in zip(labels, caught, strict=True):
        print(f"{'caught' if ok else 'MISSED'}: {label}")
    return 0 if all(caught) else 1


def main() -> int:
    """Return 0 when every check passes."""
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    failures = check(HERE.parent)
    for failure in failures:
        print(f"FAIL {failure}")
    if not failures:
        print(f"PASS {len(SCORES) + 1} score tables and {len(track_tables())} track tables from 23 arrays")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
