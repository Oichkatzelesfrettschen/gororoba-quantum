"""Replay integer Gram register scores, sliding windows and Walsh spectra without random draws."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import gram_archive  # noqa: E402
import parallel  # noqa: E402
from gram_decoder import RULES, decode, require, transform  # noqa: E402


def replay(task: tuple[Path, list[int], list[int], bool]) -> dict[str, Any]:
    run, excluded, widths, details = task
    return gram_archive.analyze(gram_archive.read(run), excluded, widths, details)


def build_result(manifest: Path, details: bool) -> dict[str, Any]:
    config = json.loads(manifest.read_bytes())
    live = (ROOT / "results/live").resolve()
    tasks = []
    for entry in config["runs"]:
        name = entry["directory"]
        require(Path(name).name == name and name not in ("", ".", ".."), "invalid directory")
        run = (live / name).resolve(strict=True)
        require(run.parent == live and run.is_dir(), "expected a retained run")
        tasks.append((run, entry["excluded"], config["widths"], details))
    require(bool(tasks), "empty manifest")
    jobs = parallel.ordered_map(replay, tasks, min_items=2)
    require(len({job["job"] for job in jobs}) == len(tasks), "duplicate acquisition")
    for entry, job in zip(config["runs"], jobs, strict=True):
        require(all(job[field] == entry[field] for field in ("job", "shots", "digests")), "untrusted inputs")
        if entry.get("resolved_sensitivity"):
            require(
                all(
                    not item["unresolved"]
                    for name in ("single", "omitted", "halves")
                    for item in job["sensitivity"][name]
                ),
                "unresolved sensitivity",
            )
        n = job["shots"] * (len(job["layouts"]) - len(job["excluded"]))
        require(
            len(job["patterns"]) == 16 and sum(p["aligned"] for p in job["patterns"].values()) == 8, "class balance"
        )
        for p in job["patterns"].values():
            if "minimum_gain_percent" in entry:
                require(100 * (p["walsh"][12] + p["walsh"][15]) > entry["minimum_gain_percent"] * n, "historical gain")
            require(
                p["words"] == n and p["walsh"][0] == n and 0 <= p["nearest_mixture_64n2"] <= 4 * p["distance_16n2"],
                "projection",
            )
        for cohort, windows in job["windows"].items():
            size = len(job["layouts"]) - (len(job["excluded"]) if cohort == "eligible" else 0)
            for k, rows in windows.items():
                for row in rows.values():
                    require(
                        0 <= row["miss"] + row["tie"] <= 16 * size * (job["shots"] - int(k) + 1)
                        and (row["min"] <= 0) == bool(row["miss"] + row["tie"]),
                        "window census",
                    )
    return dict(schema="gram-register-v1", rules=RULES, jobs=jobs)


def self_test() -> None:
    for high in (False, True):
        counts = [int((i >> 2 in (0, 3)) if high else i.bit_count() % 2 == 0) for i in range(16)]
        ideal = decode(counts)
        require(transform(ideal.spectrum) == tuple(16 * c for c in counts) and ideal.residual == 0, "ideal inversion")
        mutant = decode([counts[i ^ 4] for i in range(16)])
        require(mutant.scores[-1] == -ideal.scores[-1] != 0 and mutant.residual > 0, "inverted selector")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "docs/evidence/gram-register/runs.json")
    parser.add_argument("--details", action="store_true")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    self_test()
    if args.self_test:
        return
    result = build_result(args.manifest, args.details)
    raw = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        require(raw == args.check.read_bytes(), "replay differs")
    else:
        with args.out.open("xb") as stream:
            stream.write(raw)


if __name__ == "__main__":
    main()
