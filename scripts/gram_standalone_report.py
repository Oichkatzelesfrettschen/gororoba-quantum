"""Validate a submitted Kingston record against its case and score the archived raw words."""

import argparse
import json
from pathlib import Path

from gram_transfer_check import verify_standalone

import gram_archive
import gram_standalone


def report(run: Path, case: Path) -> str:
    verify_standalone(run, case)
    return json.dumps(gram_standalone.evaluate(gram_archive.read_standalone(run)), indent=2, sort_keys=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    print(report(args.run, args.case))
