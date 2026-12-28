"""Reading of the two qpu:belenos jobs of 2026-12-14 on a five-mode encoding of a four-link Z2 gauge ring.

One photon enters mode 20; modes 16 .. 20 hold the five amplitude classes of the model. Five settings of each job send
it to one mode each (route0 .. route4). Every other setting prepares the ground state, evolves it for a time t and
rotates into the eigenbasis of an operator: loop (the Wilson flip W), axial (K - E), area (E) or, in the second job,
energy (H = K + E - W). A sample scores the eigenvalue of its mode when it holds one click there, and 0 otherwise; the
denominator is every recorded sample. H = axial + 2 area - loop, so the sum of three settings and the direct setting
read one number, and both stay constant in t on an ideal device.

Rules of the case texts (docs/evidence/quandela/gauge-quench/README.md): every route at least 0.80; first job, loop at
t = 1 less loop at t = 0 at least 0.30; second job, pooled over two port orders, each drift and each difference between
the direct energy and the sum at most 0.15 in magnitude. Standard errors hold counting alone.

The two readings take 45 ms together (five runs on the build host, 2026-12-24), so they stay in one process.

Usage:
    "$PYTHON" scripts/belenos_gauge_quench.py --out docs/evidence/quandela/gauge-quench/result.json
    "$PYTHON" scripts/belenos_gauge_quench.py --check docs/evidence/quandela/gauge-quench/result.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import qd_records  # noqa: E402

RUNS = {
    "quench": "results/quandela/runs/2026-12-14T030917Z-qpu_belenos-gauge_quench-job-00",
    "direct": "results/quandela/runs/2026-12-14T031935Z-qpu_belenos-gauge_direct-job-01",
}
BLOCK = range(16, 21)
ROUTE_FLOOR = 0.80
RISE_FLOOR = 0.30
ENERGY_LIMIT = 0.15
SUM_WEIGHTS = {"axial": 1.0, "area": 2.0, "loop": -1.0}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def single_clicks(row: Mapping[str, int]) -> tuple[list[float], int]:
    """Share of the samples with one click, alone, on each block mode, and the number of samples."""
    total = sum(row.values())
    require(total > 0, "a setting holds no sample")
    clicks = [0] * 24
    for pattern, count in row.items():
        bits = [int(b) for b in pattern.split(",")]
        require(len(bits) == 24, f"a pattern has {len(bits)} modes")
        if sum(bits) == 1:
            clicks[bits.index(1)] += count
    return [clicks[mode] / total for mode in BLOCK], total


def pattern(mode: int) -> str:
    return ",".join(str(int(m == mode)) for m in range(24))


def ideal_counts(setting: Mapping[str, Any]) -> dict[str, int]:
    """100,000 samples of an ideal device; rounding leaves at most twelve of them out."""
    weights = {pattern(mode): round(1e5 * abs(complex(*entry)) ** 2) for mode, entry in enumerate(setting["column"])}
    return {key: count for key, count in weights.items() if count}


def ideal_mean(setting: Mapping[str, Any]) -> float:
    column = [complex(*entry) for entry in setting["column"]]
    return sum(abs(column[mode]) ** 2 * value for mode, value in zip(BLOCK, setting["values"], strict=True))


def read(settings: Sequence[Mapping[str, Any]], rows: Sequence[Mapping[str, int]]) -> dict[str, dict[str, float]]:
    """Mean, counting variance and ideal value of each setting; a route holds its share alone."""
    found: dict[str, dict[str, float]] = {}
    for position, (setting, row) in enumerate(zip(settings, rows, strict=True)):
        shares, total = single_clicks(row)
        if setting["name"].startswith("route"):
            found[setting["name"]] = {"share": shares[position]}
            continue
        values = setting["values"]
        mean = sum(p * v for p, v in zip(shares, values, strict=True))
        square = sum(p * v * v for p, v in zip(shares, values, strict=True))
        found[setting["name"]] = {
            "mean": mean,
            "variance": (square - mean**2) / (total - 1),
            "ideal": ideal_mean(setting),
        }
    return found


def least_route(found: Mapping[str, Mapping[str, float]]) -> float:
    routes = [entry["share"] for name, entry in found.items() if name.startswith("route")]
    require(len(routes) == 5, f"{len(routes)} routes")
    return min(routes)


def total_energy(found: Mapping[str, Mapping[str, float]], suffix: str, field: str) -> float:
    power = 2 if field == "variance" else 1
    return sum(weight**power * found[f"{name}{suffix}"][field] for name, weight in SUM_WEIGHTS.items())


def quench(found: Mapping[str, Mapping[str, float]]) -> dict[str, Any]:
    rise = found["loop2"]["mean"] - found["loop0"]["mean"]
    drift = total_energy(found, "2", "mean") - total_energy(found, "0", "mean")
    error = math.sqrt(total_energy(found, "2", "variance") + total_energy(found, "0", "variance"))
    route = least_route(found)
    return {
        "least_route": text(route),
        "loop_rise": text(rise),
        "loop_rise_ideal": text(found["loop2"]["ideal"] - found["loop0"]["ideal"]),
        "loop_rise_counting_error": text(math.sqrt(found["loop2"]["variance"] + found["loop0"]["variance"])),
        "summed_energy": [text(total_energy(found, str(k), "mean")) for k in range(4)],
        "energy_ideal": text(total_energy(found, "0", "ideal")),
        "summed_energy_drift": text(drift),
        "summed_energy_drift_counting_error": text(error),
        "rule_met": route >= ROUTE_FLOOR and rise >= RISE_FLOOR,
    }


def direct(found: Mapping[str, Mapping[str, float]]) -> dict[str, Any]:
    energy = {(t, arm): found[f"energy_{t}_{arm}"]["mean"] for t in (0, 1) for arm in (0, 1)}
    summed = {(t, arm): total_energy(found, f"_{t}_{arm}", "mean") for t in (0, 1) for arm in (0, 1)}
    pooled = {name: [(e[t, 0] + e[t, 1]) / 2 for t in (0, 1)] for name, e in (("direct", energy), ("sum", summed))}
    drifts = {name: values[1] - values[0] for name, values in pooled.items()}
    gaps = [pooled["sum"][t] - pooled["direct"][t] for t in (0, 1)]
    errors = {
        "direct": math.sqrt(sum(found[f"energy_{t}_{a}"]["variance"] for t in (0, 1) for a in (0, 1))) / 2,
        "sum": math.sqrt(sum(total_energy(found, f"_{t}_{a}", "variance") for t in (0, 1) for a in (0, 1))) / 2,
    }
    route = least_route(found)
    within = all(abs(value) <= ENERGY_LIMIT for value in (*drifts.values(), *gaps))
    return {
        "least_route": text(route),
        "direct_energy_by_port_order": [[text(energy[t, arm]) for t in (0, 1)] for arm in (0, 1)],
        "summed_energy_by_port_order": [[text(summed[t, arm]) for t in (0, 1)] for arm in (0, 1)],
        "energy_ideal": text(found["energy_0_0"]["ideal"]),
        "drift": {name: text(value) for name, value in drifts.items()},
        "drift_counting_error": {name: text(value) for name, value in errors.items()},
        "sum_less_direct": [text(gap) for gap in gaps],
        "rule_met": route >= ROUTE_FLOOR and within,
    }


def text(value: float) -> str:
    return f"{value + 0.0:.4f}"


def measure() -> dict[str, Any]:
    readings = {}
    for name, rule in (("quench", quench), ("direct", direct)):
        run = qd_records.read_run(ROOT / RUNS[name])
        settings, rows = run.manifest["settings"], [entry["counts"] for entry in run.collected["iterations"]]
        ideal = [ideal_counts(setting) for setting in settings]
        require(rule(read(settings, ideal))["rule_met"], f"{name}: an ideal device fails the rule")
        lost = [{pattern(20): 1}, *ideal[1:]]
        require(not rule(read(settings, lost))["rule_met"], f"{name}: a device that loses one route passes")
        moved = {"loop2": 16, "energy_1_0": 20}
        shifted = [
            {pattern(moved[s["name"]]): 2000} if s["name"] in moved else row
            for s, row in zip(settings, ideal, strict=True)
        ]
        require(not rule(read(settings, shifted))["rule_met"], f"{name}: a device that misses a limit passes")
        readings[name] = {"run": RUNS[name], **rule(read(settings, rows))}
    return {"schema": "belenos-gauge-quench-reading-v1", "readings": readings}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    arguments = parser.parse_args()
    record = json.dumps(measure(), indent=1) + "\n"
    if arguments.out:
        arguments.out.write_text(record, encoding="utf-8")
        return 0
    if arguments.check.read_text(encoding="utf-8") != record:
        print(f"{arguments.check} differs from the recomputation")
        return 1
    print(f"{arguments.check}: recomputed, equal")
    return 0


if __name__ == "__main__":
    sys.exit(main())
