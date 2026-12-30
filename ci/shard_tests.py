#!/usr/bin/env python3
"""Print the test files of one shard: python3 ci/shard_tests.py K/N, with 1 <= K <= N.

Files go to the lightest shard in descending order of ci/test_seconds.tsv, the seconds each file took on a hosted
arm64 runner. A file the table does not list weighs DEFAULT_SECONDS, so a new or renamed test file runs without an
edit there. The N shards partition every test file under tests/ except the contract suites, which have their own job.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = "tests/gororoba_quantum/test_contract_suites.py"
DEFAULT_SECONDS = 0.3


def shards(files: list[str], seconds: dict[str, float], count: int) -> list[list[str]]:
    """Longest first, each to the lightest shard; ties go to the lower index and the lower path."""
    loads = [0.0] * count
    parts: list[list[str]] = [[] for _ in range(count)]
    for name in sorted(files, key=lambda f: (-seconds.get(f, DEFAULT_SECONDS), f)):
        index = min(range(count), key=lambda i: (loads[i], i))
        loads[index] += seconds.get(name, DEFAULT_SECONDS)
        parts[index].append(name)
    return [sorted(part) for part in parts]


def read_seconds(path: Path) -> dict[str, float]:
    rows = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()[1:]]
    return {name: float(value) for name, value in rows}


def main(argv: list[str]) -> int:
    first, slash, last = argv[0].partition("/") if len(argv) == 1 else ("", "", "")
    if not (slash and first.isdecimal() and last.isdecimal() and 1 <= int(first) <= int(last)):
        print("usage: shard_tests.py K/N with 1 <= K <= N", file=sys.stderr)
        return 2
    files = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").rglob("test_*.py"))
    files.remove(CONTRACTS)
    part = shards(files, read_seconds(ROOT / "ci" / "test_seconds.tsv"), int(last))[int(first) - 1]
    if not part:
        print(f"shard {argv[0]} holds no test file", file=sys.stderr)
        return 2
    print("\n".join(part))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
