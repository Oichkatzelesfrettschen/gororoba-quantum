"""Validate a response block before send or replay both timestamped acquisitions."""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import gram_echo_check as custody

import selector_analysis
import selector_response as d
from gram_decoder import require

ROOT = Path(__file__).resolve().parents[1] / "results/live"
CASES = (ROOT / "2026-12-16T060230.010745Z", ROOT / "2026-12-16T060257.026735Z")


def replay(run: Path, index: int) -> dict[str, Any]:
    family = d.FAMILIES[index]
    custody.verify(CASES[index], run, block=family)
    return custody.report(run, block=family)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--report", type=Path)
    args = parser.parse_args()
    index = CASES.index(args.case.resolve(strict=True))
    first = None
    if index and not args.plan:
        first = replay(Path(os.environ["SELECTOR_FIRST_RUN"]), 0)
        require(first["health"] == "pass" and not first["diagnostic_only"], "first block")
    if args.report:
        data = replay(args.report, index)
        data["comparison"] = None
        if first and data["health"] == "pass" and not data["diagnostic_only"]:
            data["comparison"] = selector_analysis.compare(first, data)
        print(json.dumps(data, indent=2, sort_keys=True, allow_nan=False))
    else:
        run = args.case if args.plan else Path(os.environ["RUN"])
        print(custody.verify(args.case, run, args.plan, d.FAMILIES[index]))


if __name__ == "__main__":
    main()
