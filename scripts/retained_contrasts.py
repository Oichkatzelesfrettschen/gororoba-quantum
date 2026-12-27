"""Compare the retained Gram spacing and Kingston observations as deterministic JSON.

The producer formats define sample identity. A Gram pair shares one sample index
within the later record. Packed placements share one shot vector for inference.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from statistics import stdev
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from quantum_ledger import inspect  # noqa: E402
from replay_values import require_replay  # noqa: E402

MOMENT = (
    "docs/evidence/cd-gram-moment-levels/result.json",
    "36b74e1ecdbc65b3b4726cad72c16abec7659af80023dea52241d875d4d93795",
    "/gap/supports",
)
SPACING = (
    "docs/evidence/cd-gram-level-spacing/result.json",
    "e090d81179909d658344aef9968a482c29d9962bf97fc4cb271ce46b617cb95b",
    "/samples/8",
)
KINGSTON = (
    "docs/evidence/gram-context/result.json",
    "382811988dd01257a804db8fa102bef47cc120a351ac9ba0f64df3c0686f119e",
    "/direct",
)
FILTER = {
    "unit": ("compressed-zero-omitted", "norm-omitted", "relative-root-merge"),
    "unit_with_norm": ("compressed-zero-omitted", "norm-included", "relative-root-merge"),
    "moment": ("zeros-included", "norm-included", "exact-radical"),
}


def pinned(root: Path, source: tuple[str, str, str]) -> dict[str, Any]:
    path, digest, pointer = source
    row = inspect(root, path, pointer)
    if row["file_sha256"] != digest:
        raise ValueError(f"retained source digest mismatch: {path}")
    return row


def pair_differences(
    left: list[int], right: list[int], left_filter: tuple[str, ...], right_filter: tuple[str, ...]
) -> list[int]:
    if len(left) != len(right) or not left:
        raise ValueError("Gram series have an unmatched sample index")
    if (left_filter, right_filter) != (FILTER["unit"], FILTER["unit_with_norm"]):
        raise ValueError("Gram pair must differ only by the retained norm policy")
    if any(type(value) is not int or not 0 <= value <= 100_000 for value in [*left, *right]):
        raise ValueError("invalid retained gap ratio")
    return [after - before for before, after in zip(left, right, strict=True)]


def kingston_interaction(direct: dict[str, Any]) -> dict[str, Any]:
    shots = direct["anchor"]["denominator"]
    if type(shots) is not int or shots != 8192:
        raise ValueError("Kingston uncertainty requires 8192 packed shot vectors per setting")
    record = direct["interaction"]
    total, scale = record["total"], record["denominator"]
    if type(total) is not int or type(scale) is not int or scale != 8 * shots or abs(total) > 4 * scale:
        raise ValueError("Kingston effect scale must match packed shots times placements")
    lower, upper, radius = (record[field] for field in ("lower", "upper", "radius"))
    if any(type(value) is not int for value in (lower, upper, radius)) or radius <= 0:
        raise ValueError("Kingston uncertainty requires integer interval endpoints and a positive radius")
    if (lower, upper) != (total - radius, total + radius):
        raise ValueError("Kingston uncertainty endpoints must match the reported radius")
    return {
        "effect": [total, scale],
        "retained_interval": {"lower": [lower, scale], "upper": [upper, scale], "radius": [radius, scale]},
        "experimental_unit": "packed-shot-vector",
        "shots_per_setting": shots,
        "placements_per_shot": scale // shots,
        "estimator": "difference of phase contrasts",
    }


def project(root: Path = ROOT) -> dict[str, Any]:
    moment, spacing, kingston = (pinned(root, source) for source in (MOMENT, SPACING, KINGSTON))
    pairs = pair_differences(
        spacing["value"]["unit"], spacing["value"]["unit_with_norm"], FILTER["unit"], FILTER["unit_with_norm"]
    )
    if len(pairs) != 600:
        raise ValueError("retained dimension-256 Gram cohort must contain 600 pairs")
    earlier = [row for row in moment["value"] if row["n"] == 8]
    if len(earlier) != 300:
        raise ValueError("retained dimension-256 moment cohort must contain 300 supports")
    mean = Fraction(sum(pairs), len(pairs) * 100_000)
    return {
        "schema": "retained-contrasts-v2",
        "sources": [
            {k: row[k] for k in ("source_file", "file_sha256", "pointer")} for row in (moment, spacing, kingston)
        ],
        "gram_norm_addition": {
            "status": "paired",
            "dimension": 256,
            "experimental_unit": "support at sample index",
            "estimator": "mean within-support difference of mean adjacent-gap ratios",
            "filters": {key: FILTER[key] for key in ("unit", "unit_with_norm")},
            "pairs": len(pairs),
            "ratio_denominator": 100_000,
            "mean": [mean.numerator, mean.denominator],
            "standard_error": round(stdev(pairs) / (len(pairs) ** 0.5 * 100_000), 10),
            "undefined": 0,
        },
        "gram_between_records": {
            "status": "incompatible",
            "reasons": ["unmatched cohort", "zero policy", "root multiplicity policy"],
            "moment_filter": FILTER["moment"],
            "unmatched_moment_samples": len(earlier),
            "unmatched_spacing_samples": len(pairs),
            "undefined_moment_samples": sum(row["r_nano"] is None for row in earlier),
        },
        "kingston_interaction": kingston_interaction(kingston["value"]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, help="compare the projection to a retained JSON file")
    args = parser.parse_args()
    text = json.dumps(project(), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        require_replay(json.loads(text), json.loads(args.check.read_bytes()), float_tolerance=1e-10)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
