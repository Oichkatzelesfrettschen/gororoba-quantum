"""Rebuild paired losses and placement contrasts from the pinned Gram acquisitions."""

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import gram_archive  # noqa: E402
import gram_contrast  # noqa: E402
import parallel  # noqa: E402
from gram_decoder import require  # noqa: E402


def replay(entry: dict[str, Any]) -> dict[str, Any]:
    live = (ROOT / "results/live").resolve()
    name = entry["directory"]
    require(Path(name).name == name and name not in ("", ".", ".."), "directory")
    path = (live / name).resolve(strict=True)
    require(path.parent == live and path.name == name, "redirected")
    a = gram_archive.read(path)
    require((a.job, a.digests, a.shots) == (entry["job"], entry["digests"], entry["shots"]), "binding")
    return gram_contrast.contrast(a, entry["excluded"], [16, 32, 64, 128, 256, 512])


if __name__ == "__main__":
    docs = ROOT / "docs/evidence"
    runs = json.loads((docs / "gram-register/runs.json").read_bytes())["runs"]
    runs += json.loads((docs / "gram-pattern-contrast/additions.json").read_bytes())
    require(len(runs) == 5, "cohort")
    jobs = parallel.ordered_map(replay, runs, min_items=2)
    require([j["job"] for j in jobs] == [r["job"] for r in runs], "job order")
    print(json.dumps(gram_contrast.summary(jobs), sort_keys=True, indent=1))
