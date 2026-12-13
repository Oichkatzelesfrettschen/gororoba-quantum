"""Replay exact substitution distances across the pinned five-job cohort."""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import gram_archive  # noqa: E402
from gram_decoder import WALSH, require  # noqa: E402
from gram_standalone import SHOTS, replacements  # noqa: E402
from pathion_gram_moment_tower import aligned, basis_blocks  # noqa: E402


def main() -> None:
    evidence = ROOT / "docs/evidence"
    entries = json.loads((evidence / "gram-register/runs.json").read_bytes())["runs"]
    entries += json.loads((evidence / "gram-pattern-contrast/additions.json").read_bytes())
    require(len(entries) == len({e["job"] for e in entries}) == 5, "wrong cohort")
    live = (ROOT / "results/live").resolve()
    for entry in entries:
        name = entry["directory"]
        path = (live / name).resolve(strict=True)
        require(path.parent == live and path.name == name, "redirected run")
        archive = gram_archive.read(path)
        require(
            archive.digests == entry["digests"] and archive.job == entry["job"] and archive.shots == 8192, "binding"
        )
        blocks = basis_blocks()
        words = np.stack([archive.samples[b.name + "_p2"] for b in blocks])
        excluded = entry["excluded"]
        require(
            len(set(excluded)) == len(excluded) and all(type(i) is int and 0 <= i < words.shape[1] for i in excluded),
            "exclusions",
        )
        words = np.delete(words, excluded, axis=1).reshape(len(blocks), -1, SHOTS)
        s = np.array(WALSH[12])[words].sum(-1)
        h = np.array(WALSH[15])[words].sum(-1)
        distances = [
            replacements(2 * int(x) - SHOTS, int(x - y) // 2, 1 if aligned(b) else -1)
            for b, selectors, joints in zip(blocks, s, h, strict=True)
            for x, y in zip(selectors, joints, strict=True)
        ]
        agreement, vote = zip(*distances, strict=True)
        print(archive.job, len(distances), min(agreement), min(vote))


if __name__ == "__main__":
    main()
