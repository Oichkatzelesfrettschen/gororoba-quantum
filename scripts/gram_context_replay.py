"""Recompute exploratory contrasts from the same bound raw registers as the registered report."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import gram_archive
import gram_contrasts
import gram_retention
from gram_decoder import require

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    data = gram_archive.read_retention(args.run)
    prior = json.loads((args.run / "retention.json").read_bytes())
    require(
        prior
        == dict(job=data.job, digests=data.digests, layouts=data.layouts, **gram_retention.evaluate(data.samples)),
        "report mismatch",
    )
    print(
        json.dumps(
            dict(job=data.job, digests=data.digests, **gram_contrasts.analyze(data.samples)), indent=2, sort_keys=True
        )
    )
