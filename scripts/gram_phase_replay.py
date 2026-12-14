"""Replay the phase cube using pinned IBM registers and integer counts without random draws."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import numpy as np  # noqa: E402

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
        status = controls["original_status"] if a.transfer else "basis"
    result = dict(status=status, **gram_phase.summarize(a, excluded))
    if excluded:
        result["unfiltered_sensitivity"] = gram_phase.summarize(a, [])["batches"]
    return result


def build_result() -> list[dict[str, Any]]:
    base = ROOT / "docs/evidence"
    manifests = (
        ("gram-register/runs.json", "7094214f3a1057b19e810028cb0af36865854d71fd3a95c48ee668a1df1f3721"),
        ("gram-pattern-contrast/additions.json", "bd280361cbba315dcedcd5199c949e17d161029ab0dc6576f238e4cfa22aeee9"),
        ("gram-phase-pairs/standalone.json", "2d11e4edcf3d087bf3712b72bf976a455311e47d4d979548b457b5f168f5ebb5"),
    )
    inputs = []
    for name, digest in manifests:
        data = (base / name).read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest, "cohort manifest")
        inputs.append(json.loads(data))
    rows = inputs[0]["runs"] + inputs[1]
    extra = inputs[2]
    require(len(rows) == 5 and len({r["job"] for r in [*rows, extra]}) == 6, "cohort")
    jobs = parallel.ordered_map(replay, [(r, False) for r in rows] + [(extra, True)], min_items=2)
    require(jobs[-1]["status"] == "void" and sum(len(j["sites"]) for j in jobs[:-1]) == 78, "health")
    return jobs


def validate(jobs: list[dict[str, Any]]) -> None:
    """Check the retrospective claims separately from data generation."""
    historical = jobs[:-1]
    for job in historical:
        require(job["shots"] == 8192, "historical exposure")
        for label in ("aligned", "misaligned"):
            even, odd = job["energy"][label]
            require(odd > even, f"{label} odd dominance")
    for key in ("32", "64"):
        totals = [sum(j["batches"][key][k] for j in historical) for k in range(3)]
        require(totals[0] * int(key) == 78 * 16 * 8192 and totals[2] < totals[1], "pooled comparison")
        restored = [j.get("unfiltered_sensitivity", j["batches"])[key] for j in historical]
        require(sum(r[1] for r in restored) < sum(r[2] for r in restored), "site sensitivity")
        shifts = 2 * historical[0]["shots"] // int(key)
        require(sum(j["batches"][key][3] for j in historical) < totals[2] * shifts, "order sensitivity")
    require(any(j["batches"]["32"][2] > j["batches"]["32"][1] for j in historical), "missing counterexample")
    directions: list[tuple[int, int]] = []
    signs = set()
    for j in historical:
        groups = {(r["imaginary"], r["diagonal"]): r for r in j["rows"] if r["aligned"]}
        require(len(groups) == 4, "aligned groups")
        special = groups[True, 1]
        signs.add((special["odd"] > 0) - (special["odd"] < 0))
        require(all(r["odd"] > 0 for r in groups.values() if r is not special), "orientation")
        require(special["common"][1] > 0 > groups[True, -1]["common"][1], "fixed-state contrast")
        left, right = (groups[True, d]["common_by_orientation_and_site"][1] for d in (1, -1))
        directions.extend(zip(left, right, strict=True))
    require(sum(x > y for x, y in directions) == 76, "direction count")
    require(sum(x > 0 > y for x, y in directions) == 74, "opposite signs")
    require(signs == {-1, 1}, "variable orientation")
    others = [j["batches"]["32"] for j in historical if j["backend"] != "ibm_marrakesh"]
    require(sum(r[1] for r in others) < sum(r[2] for r in others), "backend sensitivity")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        sample = np.array([[1, 1, 5, 5]], dtype=np.uint8)
        require(gram_phase.compare(sample, sample, 4, True) == [2, 2, 1, 3], "paired ties")
        blocks = gram_phase.tower.basis_blocks()
        require(len(gram_phase.partners(blocks)) == 8, "pair count")
        try:
            gram_phase.partners(blocks[:-1] + [blocks[0]])
        except ValueError as error:
            require(str(error) == "duplicate pattern", "unexpected rejection")
        else:
            raise ValueError("duplicate admitted")
    else:
        jobs = build_result()
        data = (json.dumps(jobs, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        if args.check:
            validate(jobs)
            require(data == args.check.read_bytes(), "phase record differs")
        else:
            args.out.write_bytes(data)
