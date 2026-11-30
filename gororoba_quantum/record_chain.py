"""Append-only change files over a digest-pinned base record.

A base record that claims and frozen bundles pin by sha256 keeps its bytes. Each later refresh writes one change
file NNNN.json in the base's chain directory (the base's name up to its first dot, plus ".chain": result.json and
result.json.gz both chain in result.chain/). A change file holds the runs the refresh adds or replaces, keyed by
run name, the header keys it sets and drops, the key order and run order of the refreshed record, and the sha256 of
the serialized record before and after it. fold() applies the files in order and refuses a link whose previous
sha256 differs from the record it folds onto, so two refreshes written from one state fork the chain and fail, and
a folded record whose digest differs from the recorded one fails. A record here is a JSON object with a "runs" list
of objects that each name their "run".
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

SCHEMA = "record-chain-v1"
CHANGE_NAME = re.compile(r"^(\d{4})\.json$")

Serialize = Callable[[dict[str, Any]], str]


def chain_dir(base: Path) -> Path:
    return base.with_name(base.name.split(".")[0] + ".chain")


def changes(base: Path) -> list[Path]:
    """The change files of base's chain, in order; their numbers run 0001, 0002, ... without a gap."""
    directory = chain_dir(base)
    found = sorted(p for p in directory.glob("*.json") if CHANGE_NAME.match(p.name)) if directory.is_dir() else []
    for position, path in enumerate(found, start=1):
        number = int(CHANGE_NAME.match(path.name).group(1))  # type: ignore[union-attr]
        if number != position:
            raise RuntimeError(f"{directory}: change {path.name} where {position:04d}.json belongs")
    return found


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def change(previous: dict[str, Any], refreshed: dict[str, Any], serialize: Serialize) -> dict[str, Any]:
    """The change file that turns previous into refreshed."""
    before = {run["run"]: run for run in previous["runs"]}
    order = [run["run"] for run in refreshed["runs"]]
    if len(set(order)) != len(order):
        raise RuntimeError("a refreshed record names a run twice")
    return {
        "schema": SCHEMA,
        "previous_sha256": digest(serialize(previous)),
        "sha256": digest(serialize(refreshed)),
        "keys": list(refreshed),
        "header": {k: v for k, v in refreshed.items() if k != "runs" and (k not in previous or previous[k] != v)},
        "order": order,
        "runs": {run["run"]: run for run in refreshed["runs"] if before.get(run["run"]) != run},
    }


def apply(previous: dict[str, Any], step: dict[str, Any], serialize: Serialize, name: str = "change") -> dict[str, Any]:
    """previous with one change file applied; refuses a broken link or a folded digest that differs."""
    if step.get("schema") != SCHEMA:
        raise RuntimeError(f"{name}: schema {step.get('schema')!r}, not {SCHEMA}")
    if digest(serialize(previous)) != step["previous_sha256"]:
        raise RuntimeError(f"{name}: written over another record than the one it follows (a forked chain)")
    runs = {run["run"]: run for run in previous["runs"]}
    runs.update(step["runs"])
    missing = [n for n in step["order"] if n not in runs]
    if missing:
        raise RuntimeError(f"{name}: order names runs no record holds: {missing}")
    values = {**previous, **step["header"], "runs": [runs[n] for n in step["order"]]}
    absent = [k for k in step["keys"] if k not in values]
    if absent:
        raise RuntimeError(f"{name}: keys {absent} are neither retained nor set")
    folded = {k: values[k] for k in step["keys"]}
    if digest(serialize(folded)) != step["sha256"]:
        raise RuntimeError(f"{name}: the folded record differs from the one the change recorded")
    return folded


def fold(base: Path, read: Callable[[Path], dict[str, Any]], serialize: Serialize) -> dict[str, Any]:
    """The base record with every change file of its chain applied in order."""
    record = read(base)
    for path in changes(base):
        record = apply(record, json.loads(path.read_text(encoding="utf-8")), serialize, path.as_posix())
    return record


def append(
    base: Path, refreshed: dict[str, Any], read: Callable[[Path], dict[str, Any]], serialize: Serialize
) -> Path | None:
    """Write the change from the folded record to refreshed as the next change file; None when nothing changed."""
    current = fold(base, read, serialize)
    if serialize(current) == serialize(refreshed):
        return None
    step = change(current, refreshed, serialize)
    if serialize(apply(current, step, serialize)) != serialize(refreshed):
        raise RuntimeError(f"{base}: a change file would not reproduce the refreshed record")
    path = chain_dir(base) / f"{len(changes(base)) + 1:04d}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(step, indent=1) + "\n", encoding="utf-8")
    return path


def latest(base: Path) -> Path | None:
    """The newest change file of base's chain, or None for an unchanged base."""
    found = changes(base)
    return found[-1] if found else None


def main(argv: list[str]) -> int:
    """latest BASE: print the newest change file's path without its .json suffix, or BASE's stem when none exists."""
    if len(argv) != 2 or argv[0] != "latest":
        print("usage: record_chain.py latest BASE", file=sys.stderr)
        return 2
    base = Path(argv[1])
    newest = latest(base)
    print((newest.with_suffix("") if newest else base.with_name(base.name.split(".")[0])).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
