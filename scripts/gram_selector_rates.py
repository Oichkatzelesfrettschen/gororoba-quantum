"""Replay the exploratory marginal error comparison after the registered Kingston analysis."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import gram_context_check as check

from gram_decoder import require
from gram_marginals import rates

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    check.verify(args.case, args.run)
    registered = check.report(args.run)
    require(
        registered["health"] == "pass" and registered == json.loads((args.run / "context.json").read_bytes()),
        "registered replay",
    )
    raw = (args.run / "collect.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == registered["digests"]["collect.json"], "collection digest")
    _, data = json.loads(raw)
    print(json.dumps(dict(job=registered["job"], exploratory=rates(data["measured"])), indent=2, sort_keys=True))
