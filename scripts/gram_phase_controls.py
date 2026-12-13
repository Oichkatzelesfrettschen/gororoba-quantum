"""Reproduce the register contrasts, phase sweep and idealized panel sizing offline."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import gram_archive  # noqa: E402
import gram_controls as controls  # noqa: E402
import parallel  # noqa: E402
from gram_decoder import require  # noqa: E402


def replay(entry: dict[str, Any]) -> dict[str, Any]:
    live = (ROOT / "results/live").resolve()
    name = entry["directory"]
    run = (live / name).resolve(strict=True)
    require(run.parent == live and run.name == name, "invalid path")
    a = gram_archive.read(run)
    require((a.job, a.shots, a.digests) == (entry["job"], entry["shots"], entry["digests"]), "input mismatch")
    report = gram_archive.analyze(a, entry["excluded"], [512], False)
    require(not a.transfer or report["original_status"] in ("pass", "fail"), "void transfer")
    return controls.summarize(a, entry["excluded"])


def panel(task: tuple[int, int]) -> dict[str, int]:
    shots, effect = task
    return controls.sign_model(shots, 120, effect)


def main() -> None:
    runs = json.loads((ROOT / "docs/evidence/gram-register/runs.json").read_bytes())["runs"]
    require(len({e["job"] for e in runs}) == len(runs) == 4, "expected four jobs")
    jobs = parallel.ordered_map(replay, runs, min_items=2)
    blocks = gram_archive.tower.basis_blocks()
    require(len(blocks) == 16, "incomplete basis")
    interior = sum(parallel.ordered_map(controls.phase_check, blocks, min_items=2))
    tasks = [(n, f) for n in (128, 256, 512) for f in (-15, 0, 15)]
    models: dict[str, dict[str, dict[str, int]]] = {}
    for (n, f), bounds in zip(tasks, parallel.ordered_map(panel, tasks, min_items=2), strict=True):
        models.setdefault(str(n), {})[str(f)] = bounds
    print(
        json.dumps(
            dict(jobs=jobs, interior_full_rank=interior, sign_model_milli=models),
            indent=1,
            sort_keys=True,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
