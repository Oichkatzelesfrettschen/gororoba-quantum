"""Replay the published robust scores from the per-bin amplitudes and variances of this directory.

Checks each file against manifest.tsv, runs `gls_forced_recovery.py robust` on the files that each published table
names and compares every score cell. Exits 1 on a digest, row or cell that differs.
"""

import csv
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
TABLES = ("gls-robust/heldout.tsv", "gls-robust/spent.tsv", "gls-gap/robust.tsv")


def read(text: str) -> list[list[str]]:
    return list(csv.reader(text.splitlines(), delimiter="\t"))


def main() -> int:
    """Return 0 when every digest and every published cell agrees."""
    failures = 0
    by_source = {}
    for name, source, size, digest in read((HERE / "manifest.tsv").read_text())[1:]:
        data = (HERE / name).read_bytes()
        if len(data) != int(size) or hashlib.sha256(data).hexdigest() != digest:
            print(f"FAIL digest {name}")
            failures += 1
        if name.endswith(".npz"):
            by_source[source] = name
    for table in TABLES:
        published = read((STUDY / table).read_text())
        files = [str(HERE / by_source[row[0]]) for row in published[1:]]
        run = subprocess.run(  # noqa: S603 - fixed argv over the study's own script
            [sys.executable, str(STUDY / "gls_forced_recovery.py"), "robust", *files],
            capture_output=True,
            text=True,
            check=True,
        )
        replayed = read(run.stdout)
        if len(files) == 0 or [row[1:] for row in replayed] != [row[1:] for row in published]:
            print(f"FAIL {table}")
            failures += 1
        else:
            print(f"PASS {table}: {len(files)} rows, {len(files) * (len(published[0]) - 1)} cells")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
