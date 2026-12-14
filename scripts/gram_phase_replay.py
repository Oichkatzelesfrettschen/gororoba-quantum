"""Replay the phase cube using pinned IBM registers and integer counts without random draws."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import gram_archive  # noqa: E402
import gram_phase  # noqa: E402
import gram_standalone  # noqa: E402
import parallel  # noqa: E402
from gram_decoder import require  # noqa: E402


def replay(item: tuple[dict[str, Any], bool]) -> dict[str, Any]:
    row, standalone = item
    live = (ROOT / "results/live").resolve()
    name = row["directory"]
    require(isinstance(name, str) and Path(name).name == name and name not in ("", ".", ".."), "directory")
    path = live / name
    require(path.parent == live and path.resolve(strict=True) == path, "run path")
    a = gram_archive.read_standalone(path) if standalone else gram_archive.read(path)
    require((a.job, a.digests, a.shots) == (row["job"], row["digests"], row["shots"]), "binding")
    excluded = row["excluded"]
    if standalone:
        require(excluded == [], "standalone selection")
        status = gram_standalone.evaluate(a)["status"]
    else:
        controls = gram_archive.analyze(a, excluded, [512])
        require(not a.transfer or controls["original_status"] in ("pass", "fail"), "transfer health")
        status = "historical"
    return dict(status=status, **gram_phase.summarize(a, excluded))


def build_result() -> list[dict[str, Any]]:
    base = ROOT / "docs/evidence"
    rows = json.loads((base / "gram-register/runs.json").read_bytes())["runs"]
    rows += json.loads((base / "gram-pattern-contrast/additions.json").read_bytes())
    extra = json.loads((base / "gram-phase-pairs/standalone.json").read_bytes())
    require(len(rows) == 5 and len({r["job"] for r in [*rows, extra]}) == 6, "cohort")
    jobs = parallel.ordered_map(replay, [(r, False) for r in rows] + [(extra, True)], min_items=2)
    require(jobs[-1]["status"] == "void" and sum(len(j["sites"]) for j in jobs[:-1]) == 78, "health")
    historical = jobs[:-1]
    for job in historical:
        require(job["shots"] == 8192, "historical exposure")
        even, odd = job["energy"]["aligned"]
        require(odd > even, "aligned odd dominance")
    for key in ("32", "64"):
        totals = [sum(j["batches"][key][k] for j in historical) for k in range(3)]
        require(totals[0] * int(key) == 78 * 16 * 8192 and totals[2] < totals[1], "pooled comparison")
    require(any(j["batches"]["32"][2] > j["batches"]["32"][1] for j in historical), "missing counterexample")
    return jobs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        blocks = gram_phase.tower.basis_blocks()
        require(len(gram_phase.partners(blocks)) == 8, "pair count")
        try:
            gram_phase.partners(blocks[:-1] + [blocks[0]])
        except ValueError as error:
            require(str(error) == "duplicate pattern", "unexpected rejection")
        else:
            raise ValueError("duplicate admitted")
    else:
        data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        if args.check:
            require(data == args.check.read_bytes(), "phase record differs")
        else:
            args.out.write_bytes(data)
