"""Validate the retention case before sending and before decoding its immutable registers."""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from gram_transfer_check import _verify  # noqa: E402


def forecast(record: dict[str, Any]) -> dict[str, float]:
    """Invert six-decimal serialization only when it identifies unique simulated counts."""
    import numpy as np

    import gram_retention
    from gram_decoder import require

    n = gram_retention.SHOTS
    samples = {}
    group = record["groups"][0]
    for member in group["members"]:
        probabilities = np.array([row["noisy"] for row in member["replicas"]])
        counts = np.rint(probabilities * n)
        require(
            bool(
                np.all(counts >= 0)
                and np.all(counts.sum(axis=1) == n)
                and np.allclose(counts / n, probabilities, rtol=0, atol=0.000000501)
            ),
            "model counts",
        )
        samples[member["name"]] = np.stack(
            [np.repeat(np.arange(16, dtype=np.uint8), row.astype(int)) for row in counts]
        )
    sites = gram_retention.evaluate(samples)["sites"]
    return {
        "min_assignment": min(min(s["assignment"]) for s in sites) / n,
        "min_product": min(min(s["signed"].values()) for s in sites) / n,
        "max_null": max(max(map(abs, s["nulls"].values())) for s in sites) / n,
        "min_gain": min(p["rotated"] - p["oracle"] for s in sites for p in s["pairs"].values()) / (2 * n),
    }


def screen(record: dict[str, Any]) -> dict[str, float]:
    from gram_decoder import require

    group = record["groups"][0]
    calibration = group["placed_qubit_calibration"]
    require(set(calibration) == {str(q) for r in group["replicas"] for q in r["physical_qubits"]}, "calibration set")
    require(all(0 <= c["readout_error"] <= 0.04 for c in calibration.values()), "readout screen")
    values = forecast(record)
    require(
        values["min_assignment"] >= 0.90
        and values["min_product"] >= 0.50
        and values["max_null"] <= 0.10
        and values["min_gain"] >= 0.20,
        "model margin",
    )
    return values


def interpret(report: dict[str, Any]) -> dict[str, Any]:
    """Resolve the reverse simultaneous bounds and keep diagnostics separate from health."""
    n = report["shots"]
    for row in report["sites"]:
        row["contradiction"] = (
            min(row["signed"].values()) * 20 < -n
            or max(map(abs, row["nulls"].values())) * 5 > n
            or any(8 * (pair["oracle"] - pair["rotated"]) > n for pair in row["pairs"].values())
        )
    if report["status"] == "unresolved" and any(row["contradiction"] for row in report["sites"]):
        report["status"] = "refuted"
    plus, minus = report["delta_totals"]
    exposure = n * len(report["sites"])
    valid = report["status"] != "void"
    report["fixed_state_resolved"] = valid and 10 * minus > exposure
    report["interaction_resolved"] = valid and 5 * (minus - plus) > exposure
    return report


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
                    **interpret(gram_retention.evaluate(archive.samples)),
                ),
                indent=2,
                sort_keys=True,
            )
        )
    else:
        print(seconds, screen(json.loads((run / "record.json").read_bytes())))
