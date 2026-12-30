"""Admission and receipt checks for eight ordered Kingston windows."""

from __future__ import annotations

import math
from datetime import UTC, datetime
from itertools import pairwise
from typing import Any

WINDOWS = 8
WIDTH = 142
SHOTS = 512
LIMIT = 10
MIN_WIDTH = 2.60
CAP = 80
RESERVE = 60
DELAY = 0.00002
BACKEND = "ibm_kingston"


class Refusal(ValueError):
    """A failed admission or a receipt that cannot authorize another window."""


def require(condition: Any, reason: str) -> None:
    if not condition:
        raise Refusal(reason)


def reserve(charges: list[int], remaining: float) -> int:
    """Reserve every unsent ceiling, including the next send, against both limits."""
    require(len(charges) <= WINDOWS and all(type(c) is int and 2 <= c <= LIMIT for c in charges), "unsettled charge")
    outstanding = LIMIT * (WINDOWS - len(charges))
    require(sum(charges) + outstanding <= CAP, "series ceiling")
    require(
        type(remaining) in (int, float) and math.isfinite(remaining) and remaining >= RESERVE + outstanding,
        "quota or reserve",
    )
    return outstanding


def screen(props: Any, sources: list[dict[str, Any]]) -> dict[str, Any]:
    """Bound failure of the 461-correct rule under the fixed independent-shot model."""
    from scipy.stats import binom

    wires = [q for source in sources for path in source["placements"] for q in path]
    require(len(wires) == 72 and len(set(wires)) == 50, "wire set")
    rates = {}
    for q in sorted(set(wires)):
        pair = [props.qubit_property(q, key)[0] for key in ("prob_meas1_prep0", "prob_meas0_prep1")]
        require(all(type(p) in (int, float) and 0 <= p <= 1 for p in pair), "missing asymmetric rate")
        rates[q] = pair
    cells = [(q, bit, rates[q][bit]) for q in wires for bit in (0, 1)]
    failures = binom.sf(SHOTS - 461, SHOTS, [c[2] for c in cells])
    worst = cells[int(failures.argmax())]
    return {
        "cells": len(cells),
        "worst": list(worst),
        "lower": 1 - (1 - float(max(failures))) ** WINDOWS,
        "upper": min(1.0, WINDOWS * float(sum(failures))),
        "rates": {str(q): p for q, p in rates.items()},
    }


def instant(stamp: str) -> datetime:
    value = datetime.fromisoformat(stamp)
    require(value.utcoffset() is not None, "missing clock offset")
    return value.astimezone(UTC)


def window(
    metrics: dict[str, Any], metadata: dict[str, Any], calibration: str, previous: str | None, charge: int
) -> dict[str, Any]:
    usage = metrics["usage"]
    billed = usage["qpu_charge_time_seconds"]
    require(
        usage["status"] == "complete" and type(billed) is int and billed == charge and 2 <= billed <= LIMIT,
        "invalid settlement",
    )
    stamps = metrics["timestamps"]
    created, running, finished = (instant(stamps[k]) for k in ("created", "running", "finished"))
    chunks = metadata["executor"]["chunk_timing"]
    require(len(chunks) == 1, "split window")
    chunk = chunks[0]
    parts = chunk["parts"]
    require(
        len(parts) == WIDTH
        and all(type(p["idx_item"]) is int and type(p["size"]) is int and p["size"] == 1 for p in parts)
        and {p["idx_item"] for p in parts} == set(range(WIDTH)),
        "incomplete scalar membership",
    )
    start, stop = instant(chunk["start"]), instant(chunk["stop"])
    require(
        instant(calibration) <= created <= running <= start < stop <= finished
        and (previous is None or instant(previous) <= created),
        "job chronology",
    )
    require((finished - instant(calibration)).total_seconds() <= 7200, "expired calibration")
    require(billed <= math.ceil((finished - running).total_seconds()), "inconsistent charge")
    width = (stop - start).total_seconds()
    require(MIN_WIDTH <= width <= LIMIT, "window width")
    return {
        "finished": finished.isoformat(),
        "midpoint": (start + (stop - start) / 2).isoformat(),
        "width": width,
        "charge": billed,
    }


def span(windows: list[dict[str, Any]]) -> float:
    require(len(windows) == WINDOWS, "partial series")
    times = [instant(w["midpoint"]) for w in windows]
    seconds = (times[-1] - times[0]).total_seconds()
    require(
        seconds >= 60 and all(0 < (b - a).total_seconds() <= seconds / 2 for a, b in pairwise(times)), "time support"
    )
    require(all(w["width"] <= seconds / 10 for w in windows), "temporal resolution")
    return seconds


def check_counts(block: list[dict[str, Any]], sources: list[dict[str, Any]], results: Any) -> dict[str, Any]:
    """Check all assignment bits and both conditional quadratures in this window alone."""
    import numpy as np

    layouts = dict(zip(("echo", "angle", "probe"), sources, strict=True))
    require(len(block) == len(results) == WIDTH, "result width")
    axes: dict[str, dict[str, float]] = {}
    retained: dict[str, dict[str, int]] = {}
    controls: set[tuple[str, str]] = set()
    cells = 0
    minimum = SHOTS
    for row, result in zip(block, results, strict=True):
        regs = layouts[row["family"]]["registers"]
        if row["pair"] == "readout":
            key = (row["family"], row["arm"])
            require(row["arm"] in {"0", "1"} and key not in controls, "assignment identity")
            controls.add(key)
            cells += 6 * len(regs)
        require(set(result.data) == set(regs), "register names")
        for name, path in regs.items():
            bits = result.data[name]
            require(bits.num_bits == 6 and bits.num_shots == SHOTS and bits.shape == (), "register exposure")
            if row["pair"] == "readout":
                ones = np.unpackbits(bits.array, axis=-1)[:, -6:].sum(axis=0)
                correct = ones if row["arm"] == "1" else SHOTS - ones
                minimum = min(minimum, int(min(correct)))
                require(minimum >= 461, "assignment failure")
            elif row["family"] == "probe" and path[:2] == [53, 39]:
                require(row["arm"] in {"x", "y"} and row["arm"] not in axes.get(row["pair"], {}), "duplicate axis")
                bit = int(row["pair"][1])
                data = bits.array[:, 0]
                kept = data[((data >> 1) & 1) == bit]
                require(len(kept) >= 384, "partner loss")
                retained.setdefault(row["pair"], {})[row["arm"]] = len(kept)
                sign = -1 if bit and row["pair"].endswith("-n1") else 1
                axes.setdefault(row["pair"], {})[row["arm"]] = sign * (1 - 2 * float((kept & 1).mean()))
    require(len(controls) == 6 and cells == 144, "assignment coverage")
    require(len(axes) == 8 and all(math.hypot(a["x"], a["y"]) >= 0.65 for a in axes.values()), "probe visibility")
    return {
        "minimum_correct": minimum,
        "conditional_axes": axes,
        "kept": retained,
        "conditional_phase": [phase_diagnostic(axes, retained, bit) for bit in (0, 1)],
        "physical_sign": "withheld pending readout bias qualification",
    }


def phase_diagnostic(axes: dict[str, dict[str, float]], kept: dict[str, dict[str, int]], bit: int) -> dict[str, Any]:
    """Check a shared zero reference on the circle under the independent conditional shot model."""
    values = []
    for depth in (0, 1, 4, 16):
        key = f"b{bit}-n{depth}"
        x, y = (axes[key][a] for a in "xy")
        radius = math.sqrt(2 * math.log(256 / 0.05) * sum(1 / kept[key][a] for a in "xy"))
        magnitude = math.hypot(x, y)
        if radius >= magnitude:
            return {"status": "uncertain vector"}
        values.append((math.atan2(y, x), math.asin(radius / magnitude)))
    (z, u), (a, v), (b, w), (c, t) = values
    short = math.remainder(a - z, math.tau)
    tolerance = v + (3 * u + w) / 4
    candidates = [math.remainder((b - z) / 4 + k * math.pi / 2, math.tau) for k in range(4)]
    compatible = [p for p in candidates if abs(math.remainder(p - short, math.tau)) <= tolerance]
    if len(compatible) != 1 or tolerance >= math.pi / 4 or abs(short) + u + v >= math.pi:
        return {"status": "ambiguous short branch"}
    residual = math.remainder(c - 4 * b + 3 * z, math.tau)
    bound = 3 * u + 4 * w + t
    if abs(residual) > bound or abs(residual) + bound >= math.pi:
        return {"status": "inconsistent or ambiguous long branch"}
    center = compatible[0] + residual / 16
    error = (u + t) / 16
    if abs(center) + error >= math.pi or abs(center - short) > u + v + error:
        return {"status": "wrapped interval"}
    return {"status": "conditional only", "radians_per_cz": center, "radius": error}
