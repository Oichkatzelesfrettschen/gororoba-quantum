"""Validate the retention case before sending and before decoding its immutable registers."""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from gram_transfer_check import _verify  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--report", type=Path)
    args = parser.parse_args()
    run = args.case if args.plan else args.report or Path(os.environ["RUN"])
    seconds = _verify(run, args.case, standalone=False, retention=True, planning=args.plan)
    if args.report:
        import gram_archive
        import gram_retention

        archive = gram_archive.read_retention(run)
        print(
            json.dumps(
                dict(
                    job=archive.job,
                    digests=archive.digests,
                    layouts=archive.layouts,
                    **gram_retention.evaluate(archive.samples),
                ),
                indent=2,
                sort_keys=True,
            )
        )
    else:
        print(seconds)
