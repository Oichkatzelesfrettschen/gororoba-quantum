"""Partially identify listed and missed yields for each box size on the sector 19 injection grid.

Run selection.py --check selection.json first. Then run population.py --out population.json
or --check population.json. Exact fractions carry model weights and the finite response.
Independent populations never share a denominator. There are no random draws.

Optional --model PATH (once per alternative) takes a projected CFEPS L7 or OSSOS
resonant export, after orbit propagation, footprint intersection and band conversion.
This adapter reads the projected population before any detection cut. It does not
interpret another survey's detections as the intrinsic population. Use a JSON object:

  model: CFEPS L7 or OSSOS resonant
  source_sha256: digest of the source model
  projection_sha256: digest of the projection code and configuration
  sector: 19
  expected_bodies: total expected objects across the three fields, including every loss
  unknown_bodies: expected objects without a resolved cell
  cells: one row per distinct combination of the following fields
    camera_ccd, factor, au, east_au_day, north_au_day, phase_x, phase_y,
    spatial_law, psf, stage, bodies

Supply all numeric weights and coordinates as decimal strings or integers.
Factor units are 0.91 e/s. Velocities precede the observer's reflex motion.
Only spatial_law=uniform_cell_sites, psf=matched, stage=post_subtraction
at zero intrinsic motion, integer phase and an exact grid cell identify the
conditional response. The remaining mass has response in [0,1]. An upstream
projection must assign its out-of-support objects to unknown_bodies or keep
their explicit rows. The denominator must balance before a yield is reported.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any

from selection import DISTANCES, EXPECTED, FACTORS, FIELDS, SIZES, require

SOURCE = Path(__file__).with_name("selection.json")
MODELS = ("CFEPS L7", "OSSOS resonant")
KEYS = (
    "camera_ccd",
    "factor",
    "au",
    "east_au_day",
    "north_au_day",
    "phase_x",
    "phase_y",
    "spatial_law",
    "psf",
    "stage",
)
Record = dict[str, Any]
Cell = tuple[str, Fraction, Fraction]
Response = dict[int, dict[Cell, Fraction]]


def number(value: object) -> Fraction:
    require(
        type(value) in (str, int) and re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", str(value)),
        "expected integer or decimal string",
    )
    return Fraction(str(value))


def unique_keys(pairs: list[tuple[str, Any]]) -> Record:
    record = dict(pairs)
    require(len(record) == len(pairs), "duplicate JSON key")
    return record


def response(selection: Record) -> Response:
    """Map only joint cells to fractions. Drop the margins and the forced reads."""
    require(
        selection["sector"] == 19
        and set(selection["camera_ccd"]) == set(FIELDS)
        and selection["selection"]["endpoint"] == "listed peak within two pixels at t0"
        and selection["selection"]["flux_unit_e_s"] == 0.91,
        "wrong field or response policy",
    )
    expected = {(f, Fraction(str(x)), Fraction(d)) for f in FIELDS for x in FACTORS for d in DISTANCES}
    out: Response = {}
    for size, total in zip(SIZES, EXPECTED, strict=True):
        grid: dict[Cell, Fraction] = {}
        for field, data in selection["camera_ccd"].items():
            for row in data["box_px"][str(size)]["cells"]:
                if row["factor"] is None or row["au"] is None:
                    continue
                key = field, number(str(row["factor"])), number(str(row["au"]))
                k = row["listed"]
                require(key not in grid and row["planted"] == 16 and type(k) is int and 0 <= k <= 16, "invalid cell")
                grid[key] = Fraction(k, 16)
        require(set(grid) == expected and sum(grid.values()) * 16 == total, "selection grid mismatch")
        out[size] = grid
    return out


def projected(model: Record) -> tuple[Fraction, dict[Cell, Fraction]]:
    """Reject incomplete denominators and never round unsupported trajectories onto the grid."""
    keys = {"model", "sector", "source_sha256", "projection_sha256", "expected_bodies", "unknown_bodies", "cells"}
    require(set(model) == keys and model["sector"] == 19 and model["model"] in MODELS, "invalid model or sector")
    for name in ("source_sha256", "projection_sha256"):
        require(isinstance(model[name], str) and re.fullmatch("[0-9a-f]{64}", model[name]), f"invalid {name}")
    total, unknown = number(model["expected_bodies"]), number(model["unknown_bodies"])
    require(total > 0 and unknown >= 0 and isinstance(model["cells"], list), "invalid population mass")
    weights: dict[Cell, Fraction] = {}
    seen = set()
    accounted = unknown
    for row in model["cells"]:
        require(set(row) == {*KEYS, "bodies"}, "model cell schema differs")
        field, *values = (row[k] for k in KEYS)
        factor, au, east, north, x, y = map(number, values[:6])
        labels = tuple(values[6:])
        mass = number(row["bodies"])
        require(
            field in FIELDS
            and au > 0
            and factor >= 0
            and mass > 0
            and 0 <= x < 1
            and 0 <= y < 1
            and all(isinstance(s, str) and s for s in labels),
            "invalid model cell",
        )
        key = field, factor, au
        identity = key, east, north, x, y, labels
        require(identity not in seen, "duplicate population cell")
        seen.add(identity)
        accounted += mass
        if east == north == x == y == 0 and labels == ("uniform_cell_sites", "matched", "post_subtraction"):
            weights[key] = mass
    require(accounted == total, "population denominator does not balance")
    return total, weights


def bounds(grid: dict[Cell, Fraction], total: Fraction, weights: dict[Cell, Fraction]) -> Record:
    """Sharp bounds conditional on cell responses, before uncertainty in their transfer to new sources."""
    require(total > 0 and all(w >= 0 for w in weights.values()) and sum(weights.values()) <= total, "invalid weights")
    require(all(0 <= p <= 1 for p in grid.values()), "invalid response")
    supported = grid.keys() & weights.keys()
    known = sum((weights[k] for k in supported), Fraction())
    listed = sum((weights[k] * grid[k] for k in supported), Fraction())
    missing = known - listed
    free = total - known
    return {
        "expected_bodies": str(total),
        "unsupported_bodies": str(free),
        "expected_listed": [str(listed), str(listed + free)],
        "expected_missed": [str(missing), str(missing + free)],
        "missed_fraction": [str(missing / total), str((missing + free) / total)],
    }


def contrast(baseline: dict[Cell, Fraction], other: dict[Cell, Fraction]) -> Record:
    """A common mixture gives a convex combination of within-cell differences.

    Both endpoints are attainable by concentrating mass at a single measured cell.
    The weights may differ across cells but must agree across the two policies.
    """
    require(baseline and baseline.keys() == other.keys(), "incomparable policy support")
    change = {k: other[k] - baseline[k] for k in baseline}
    low, high = min(change.values()), max(change.values())

    def witness(v: Fraction) -> Record:
        field, f, d = min(k for k, delta in change.items() if delta == v)
        return {"camera_ccd": field, "factor": float(f), "au": int(d)}

    return {
        "difference_in_listed_fraction": [str(low), str(high)],
        "difference_by_camera_ccd": {
            f: [str(min(group)), str(max(group))]
            for f in sorted({cell[0] for cell in change})
            if (group := [v for k, v in change.items() if k[0] == f])
        },
        "minimum_cell": witness(low),
        "maximum_cell": witness(high),
        "decreased": sum(v < 0 for v in change.values()),
        "unchanged": sum(v == 0 for v in change.values()),
        "increased": sum(v > 0 for v in change.values()),
    }


def build_result(paths: list[Path]) -> Record:
    raw = SOURCE.read_bytes()
    grid = response(json.loads(raw, object_pairs_hook=unique_keys))
    # Every retained joint cell contributes exactly 16 fixed sites in the design standardization.
    weights = dict.fromkeys(grid[15], Fraction(16))
    trials = sum(weights.values(), Fraction())
    alternatives: dict[str, Record] = {name: {"status": "projected population unavailable"} for name in MODELS}
    for path in paths:
        data = path.read_bytes()
        model = json.loads(data, object_pairs_hook=unique_keys)
        total, masses = projected(model)
        name = model["model"]
        require("export_sha256" not in alternatives[name], "duplicate model")
        alternatives[name] = {
            "export_sha256": hashlib.sha256(data).hexdigest(),
            "source_sha256": model["source_sha256"],
            "projection_sha256": model["projection_sha256"],
            "box_px": {s: bounds(g, total, masses) for s, g in grid.items()},
        }
    return {
        "selection_sha256": hashlib.sha256(raw).hexdigest(),
        "conditional_endpoint": "listed peak after star subtraction, with each detector and size at its own T",
        "support": "Uniform over 16 sites per exact cell, integer phase, matched PSF and zero intrinsic motion.",
        "interval_meaning": "Unknown mass ranges from entirely missed to entirely listed at fixed cell responses.",
        "design_only_by_box_px": {s: bounds(g, trials, weights) for s, g in grid.items()},
        "arbitrary_common_mixture_over_measured_cells_vs_15_px": {s: contrast(grid[15], grid[s]) for s in (9, 7)},
        "projected_populations": alternatives,
        "sky_density": None,
        "limits": "The historical discoveries lack a common policy and a calibrated follow-up denominator.",
    }


def validate(result: Record) -> None:
    require(result["sky_density"] is None, "historical detections cannot normalize the response")
    for size, expected in zip(SIZES, EXPECTED, strict=True):
        finite = result["design_only_by_box_px"][size]
        require(
            finite["expected_listed"] == [str(expected)] * 2 and finite["expected_missed"] == [str(768 - expected)] * 2,
            "fixed design does not recover the retained counts",
        )


def self_test() -> None:
    cell = ("1/3", Fraction("0.65"), Fraction(33))
    result = bounds({cell: Fraction(1, 4)}, Fraction(10), {cell: Fraction(8)})
    require(result["expected_listed"] == ["2", "4"] and result["expected_missed"] == ["6", "8"], "bounds differ")
    try:
        bounds({}, Fraction(1), {cell: Fraction(2)})
    except ValueError as exc:
        require(str(exc) == "invalid weights", "wrong denominator error")
    else:
        raise ValueError("accepted excess mass")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, action="append", default=[])
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    modes.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result(args.model)
    validate(result)
    data = (json.dumps(result, sort_keys=True, indent=1, allow_nan=False) + "\n").encode()
    if args.check:
        require(data == args.check.read_bytes(), "population record differs")
    else:
        args.out.write_bytes(data)


if __name__ == "__main__":
    main()
