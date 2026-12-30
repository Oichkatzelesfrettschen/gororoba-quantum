"""Every field of the raw files of the retained IBM jobs, and where the code names it.

A path joins the keys; [] is an item of a list and * a name that a job chose, such as a register. The last columns
count the lines that hold the last key in quotes, and give three, over the tracked Python files outside the tests and this
directory that name a raw file of an IBM job. Of the circuits of a job the first is read. A line that names a key need
not read it, and a key read as an attribute is missed. The columns are of the commit that the table was written at.

Usage: "$PYTHON" docs/evidence/ibm-recorded-fields/fields.py
"""

from __future__ import annotations

import functools
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402

LIVE = ROOT / "results/live"
CODE = ("*.py", ":!tests", ":!docs/evidence/ibm-recorded-fields")
# A name of a raw file of an IBM job, or of the folder that holds them.
OPENS = re.compile(r"pub_\*|pub_\{|pub_0|result_metadata|job_metrics|acquisition-index|[\"/]raw[\"/]")
OTHER = re.compile(r"iqm|(^|/)(qi|qd|oq)_|quandela|tuna|belenos|ascella|garnet|provider_|tess")
CHOSEN = {"registers", "files", "circuit_metadata", "sha256", "pubs", "members"}


def walk(value: Any, path: str, found: dict[str, str], parent: str = "") -> None:
    if path:
        found.setdefault(path, type(value).__name__)
    if isinstance(value, dict):
        for key, item in value.items():
            name = "*" if parent in CHOSEN or re.fullmatch(r"[0-9]+|[0-9a-f]{32,}|.*\.json", key) else key
            walk(item, f"{path}.{name}" if path else name, found, key)
    elif isinstance(value, list):
        for item in value[:50]:
            walk(item, f"{path}[]", found, parent)


def read(folder: str) -> dict[str, str]:
    out = {}
    for file in sorted((LIVE / folder).glob("*.json")):
        kind = (
            "pub"
            if file.name.startswith("pub_")
            else file.stem.split("-")[0]
            if re.search("[0-9a-f]{32}", file.stem)
            else file.stem
        )
        if kind == "pub" and file.name != "pub_00.json":
            continue
        found: dict[str, str] = {}
        walk(json.loads(file.read_text(encoding="utf-8")), "", found)
        out.update({f"{kind}: {path}": kind_of for path, kind_of in found.items()})
    return out


@functools.cache
def opens_a_job(path: str) -> bool:
    return not OTHER.search(path) and bool(OPENS.search((ROOT / path).read_text(encoding="utf-8")))


def named_in(key: str) -> list[str]:
    done = subprocess.run(
        ["git", "grep", "-n", "-F", f'"{key}"', "--", *CODE], cwd=ROOT, capture_output=True, text=True
    )
    hits = [":".join(line.split(":", 2)[:2]) for line in done.stdout.splitlines()]
    return [hit for hit in hits if opens_a_job(hit.split(":")[0])]


def main() -> int:
    folders = sorted({str(p.parent.relative_to(LIVE)) for p in LIVE.glob("*/raw/*/pub_*.json")})
    jobs: dict[str, int] = defaultdict(int)
    types: dict[str, set[str]] = defaultdict(set)
    for one in parallel.ordered_map(read, folders, min_items=1):
        for path, kind in one.items():
            jobs[path] += 1
            types[path].add(kind)
    last = {
        path: next((p for p in reversed(re.split(r"\.|: ", path.replace("[]", ""))) if p != "*"), "") for path in jobs
    }
    lines = {key: named_in(key) for key in sorted(set(last.values()))}
    rows = ["field\tjobs\ttype\tlines that name it\tfirst three"]
    for path in sorted(jobs):
        hits = lines[last[path]]
        rows.append(
            "\t".join([path, str(jobs[path]), "|".join(sorted(types[path])), str(len(hits)), " ".join(hits[:3])])
        )
    (HERE / "fields.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(folders)} job folders, {len(jobs)} fields, {sum(1 for p in jobs if not lines[last[p]])} named nowhere")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
