"""Exercise the exact transfer, strict cutoff and quadrature controls."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/evidence/cd-gram-tail"))
import block  # noqa: E402
import quadrature  # noqa: E402
import witness  # noqa: E402


def test_recursive_trace() -> None:
    witness.self_test()
    if witness.trace_table()[-1]["quartic"] != 91625968984:
        raise AssertionError("dimension 1048576")


def test_skew_quadrature() -> None:
    quadrature.self_test()
    block.self_test()
    good = quadrature.summarize(16384, [dict(tail=0.006, half=0.006) for _ in range(8)])
    if not good["held"]:
        raise AssertionError("missed positive control")
    for tail, half in [(0.01, 0.01), (0.006, 0.008)]:
        record = quadrature.summarize(16384, [dict(tail=tail, half=half) for _ in range(8)])
        if record["held"]:
            raise AssertionError("missed refutation")


def test_retained_quadrature() -> None:
    paths = sorted(quadrature.HERE.glob("edge-*.json"))
    if not paths:
        raise AssertionError("missing quadrature records")
    for path in paths:
        record = json.loads(path.read_text())
        rows = record["samples"]
        summary = quadrature.summarize(record["dimension"], rows)
        if summary["held"] != record["held"]:
            raise AssertionError(path.name)
        if min(row["nearest_ritz"] for row in rows) <= 1e-9:
            raise AssertionError(f"inspect threshold sensitivity in {path.name}")
