#!/usr/bin/env python3
"""Decomposes retained acquisitions from their raw records: settings, counts, budgets and estimators.

--out FILE writes the record, --check FILE compares a fresh build with it byte for byte, and
--self-test mutates counts and requires every stored estimator to move.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import re
import sys
from collections import Counter
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import chi2 as chi2_dist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qd_records  # noqa: E402
import qi_records  # noqa: E402

RECORD = ROOT / "docs/evidence/acquisition-decomposition/result.json"
IQM = "results/iqm/runs/"
QD = "results/quandela/"
QI = "results/quantum_inspire/runs/"
Z95 = 1.959963984540054

FAMILIES: dict[str, dict[str, str]] = {}
Row = dict[str, Any]


def sig(value: float) -> float:
    return float(f"{value:.10g}")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


class Files:
    """Reads files of one run and keeps the sha256 of each."""

    def __init__(self, run: str) -> None:
        self.run = run
        self.seen: dict[str, str] = {}

    def text(self, name: str, run: str | None = None) -> str:
        relative = f"{run or self.run}/{name}"
        data = (ROOT / relative).read_bytes()
        self.seen[relative] = hashlib.sha256(data).hexdigest()
        return data.decode("utf-8")

    def json(self, name: str, run: str | None = None) -> Any:
        return json.loads(self.text(name, run))

    def note(self, *names: str) -> None:
        """Keep the digest of files whose content a validated reader of gororoba_quantum/ supplies."""
        for name in names:
            self.text(name)


def wilson(k: int, n: int) -> Row:
    require(0 <= k <= n and n > 0, f"not a binomial count: {k} of {n}")
    p, z2 = k / n, Z95 * Z95
    center = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z95 * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return {"numerator": k, "denominator": n, "value": sig(p), "ci95": [sig(center - half), sig(center + half)]}


def occupation(state: str) -> list[int]:
    return [int(v) for v in state.strip().strip("|>").split(",")]


# Estimators: each is a pure function of the stored rows.


def acceptance(rows: list[Row]) -> Row:
    """Shots kept after zero heralding over shots requested, all circuits of one job."""
    return wilson(sum(sum(r["counts"].values()) for r in rows), sum(r["requested"] for r in rows))


def marked_by_depth(rows: list[Row]) -> Row:
    """Kept shots on the marked string 101 over kept shots, pooled over the circuits of one depth."""
    out = {}
    for depth in sorted({r["depth"] for r in rows if r.get("depth")}):
        part = [r for r in rows if r.get("depth") == depth]
        out[f"k{depth}"] = wilson(
            sum(r["counts"].get("101", 0) for r in part), sum(sum(r["counts"].values()) for r in part)
        ) | {"ideal": part[0]["ideal_marked"], "predicted": part[0]["predicted_marked"]}
    return out


def durations(rows: list[Row]) -> Row:
    """Billed seconds over the provider estimate, and execution seconds per thousand requested circuit shots."""
    (r,) = rows
    return {
        "billed_over_estimate": sig(r["billed_seconds"] / r["estimate_seconds"]),
        "execution_over_estimate": sig(r["execution_seconds"] / r["estimate_seconds"]),
        "billed_over_case_expected": sig(r["billed_seconds"] / r["case_expected_seconds"]),
        "execution_ms_per_thousand_shots": sig(1e6 * r["execution_seconds"] / r["requested_shots"]),
    }


def character_contrast(rows: list[Row]) -> Row:
    """D = (N_omega - N_0)/(N_omega + N_0) per setting; contrast = D_octonion - D_other per pair, then the mean."""
    d: dict[str, dict[str, tuple[float, float]]] = {}
    for r in rows:
        hits = {0: 0, r["omega"]: 0}
        for state, count in r["counts"].items():
            photons = occupation(state)
            modes = [m for m, n in enumerate(photons) if n]
            require(len(modes) != 1 or sum(photons) == 1, f"a one-mode state with several photons: {state}")
            if len(modes) == 1 and modes[0] in hits:
                hits[modes[0]] += count
        n = hits[r["omega"]] + hits[0]
        value = (hits[r["omega"]] - hits[0]) / n
        p = hits[r["omega"]] / n
        d.setdefault(r["pair"], {})[r["arm"]] = (value, 4 * p * (1 - p) / n)
    out: Row = {"settings": {k: {a: sig(v[0]) for a, v in arms.items()} for k, arms in sorted(d.items())}}
    for name, other in (("versus_control", "clifford_control"), ("versus_null", "diagonal_null")):
        deltas = [arms["octonion"][0] - arms[other][0] for arms in d.values()]
        variance = sum(arms["octonion"][1] + arms[other][1] for arms in d.values())
        out[name] = {"mean_contrast": sig(sum(deltas) / len(deltas)), "std_error": sig(math.sqrt(variance) / len(d))}
    return out


def predecessor_classes(row: Row) -> Counter[str]:
    """Plus, minus, other logical two-click counts and counts with a click in a sentinel mode of the case file."""
    classes: Counter[str] = Counter()
    logical, sentinel = set(row["logical_modes"]), set(row["sentinel_modes"])
    for state, count in row["counts"].items():
        photons = occupation(state)
        modes = [m for m, n in enumerate(photons) if n]
        require(set(modes) <= logical | sentinel, f"a mode the case file does not name: {state}")
        if sentinel.intersection(modes):
            classes["sentinel"] += count
        elif len(modes) == 2:
            require(sum(photons) == 2, f"a two-mode state with other than two photons: {state}")
            pair = f"{modes[0]}{modes[1]}"
            classes["plus" if pair in row["plus"] else "minus" if pair in row["minus"] else "other"] += count
        else:
            classes["not_two_modes"] += count
    return classes


def predecessor_endpoints(rows: list[Row]) -> Row:
    """d = (plus - minus)/(plus + minus + other) per target setting; sentinel fraction per role and predecessor."""
    out: Row = {"d": {}, "leakage": {}}
    leak: dict[str, list[int]] = {}
    for r in rows:
        classes = predecessor_classes(r)
        cell = leak.setdefault(f"{r['role']}/{r['pred']}", [0, 0])
        cell[0] += classes["sentinel"]
        cell[1] += sum(r["counts"].values())
        if r["role"] == "target":
            n = classes["plus"] + classes["minus"] + classes["other"]
            value = (classes["plus"] - classes["minus"]) / n
            square = (classes["plus"] + classes["minus"]) / n
            out["d"][r["name"]] = {"value": sig(value), "denominator": n, "se": sig(math.sqrt((square - value**2) / n))}
    out["leakage"] = {key: wilson(*value) for key, value in sorted(leak.items())}
    return out


def homogeneity(rows: list[Row]) -> Row:
    """Pearson chi-square of two count tables per setting, cells with an expected count below 5 pooled; summed."""
    total, dof, per = 0.0, 0, {}
    for r in rows:
        a, b = r["first"], r["repeat"]
        na, nb = sum(a.values()), sum(b.values())
        share = min(na, nb) / (na + nb)
        cells, rest = [], [0, 0]
        for state in sorted(set(a) | set(b)):
            x, y = a.get(state, 0), b.get(state, 0)
            if (x + y) * share >= 5:
                cells.append((x, y))
            else:
                rest = [rest[0] + x, rest[1] + y]
        if sum(rest) * share >= 5 or (sum(rest) and not cells):
            cells.append((rest[0], rest[1]))
        elif sum(rest):
            smallest = min(range(len(cells)), key=lambda i: sum(cells[i]))
            cells[smallest] = (cells[smallest][0] + rest[0], cells[smallest][1] + rest[1])
        value = sum(
            (x - na * (x + y) / (na + nb)) ** 2 / (na * (x + y) / (na + nb))
            + (y - nb * (x + y) / (na + nb)) ** 2 / (nb * (x + y) / (na + nb))
            for x, y in cells
        )
        per[r["name"]] = {"chi2": sig(value), "dof": len(cells) - 1}
        total += value
        dof += len(cells) - 1
    return {"chi2": sig(total), "dof": dof, "p": sig(float(chi2_dist.sf(total, dof))), "settings": per}


def returned_samples(rows: list[Row]) -> Row:
    """Samples returned and iterations returned over iterations requested."""
    return {
        "iterations_returned": sum(1 for r in rows if r["counts"]),
        "iterations_listed": len(rows),
        "samples": sum(sum(r["counts"].values()) for r in rows),
    }


def one_photon(rows: list[Row]) -> Row:
    """Samples with exactly one photon over all returned samples."""
    total = sum(sum(r["counts"].values()) for r in rows)
    hit = sum(c for r in rows for s, c in r["counts"].items() if sum(occupation(s)) == 1)
    return wilson(hit, total)


def expected_fraction(rows: list[Row]) -> Row:
    """Shots on the expected string over shots, per circuit; a circuit without shots is skipped by name."""
    return {
        r["name"]: wilson(r["counts"].get(r["expected"], 0), sum(r["counts"].values()))
        if r["counts"]
        else {"skipped": r["status"]}
        for r in rows
    }


def read_one(rows: list[Row]) -> Row:
    """Per qubit: shots that read 1 where the circuit expects 0, or 0 where it expects 1, over shots."""
    out: Row = {}
    for r in rows:
        if not r["counts"]:
            continue
        n = sum(r["counts"].values())
        flips = {}
        for q in r["active"]:
            position = len(r["expected"]) - 1 - q if r["rightmost_is_q0"] else q
            flips[f"q{q}"] = wilson(sum(c for s, c in r["counts"].items() if s[position] != r["expected"][position]), n)
        out[r["name"]] = flips
    return out


def selector_terms(rows: list[Row]) -> Row:
    """m4, m11: read-1 frequencies of selectors q4 and q11. witness-b gives p_b1 - p_b2 = m11 - m4."""
    out: Row = {}
    for r in rows:
        if not r["counts"]:
            out[r["name"]] = {"skipped": r["status"]}
            continue
        require(all(len(s) == 17 for s in r["counts"]), "a 17-qubit string with qubit 0 rightmost")
        n = sum(r["counts"].values())
        m4 = sum(c for s, c in r["counts"].items() if s[16 - 4] == "1") / n
        m11 = sum(c for s, c in r["counts"].items() if s[16 - 11] == "1") / n
        both = sum(c for s, c in r["counts"].items() if s[16 - 4] == "1" and s[16 - 11] == "1") / n
        variance = (m4 * (1 - m4) + m11 * (1 - m11) - 2 * (both - m4 * m11)) / n
        out[r["name"]] = {"shots": n, "m4": sig(m4), "m11": sig(m11), "m11_minus_m4": sig(m11 - m4)}
        out[r["name"]] |= {
            "se": sig(math.sqrt(max(variance, 0.0))),
            "ideal_m4": r["ideal_m4"],
            "ideal_m11": r["ideal_m11"],
        }
    return out


def timing(rows: list[Row]) -> Row:
    """Line elapsed = start + seconds_per_unit_progress * progress over the first poll at each progress value."""
    out: Row = {}
    for r in rows:
        first: dict[float, int] = {}
        for t, p in r["polls"]:
            first.setdefault(p, t)
        points = [(p, t) for p, t in first.items() if 0 < p < 1]
        x, y = np.array([p for p, _ in points]), np.array([t for _, t in points])
        slope, intercept = np.polyfit(x, y, 1)
        residual = y - (slope * x + intercept)
        out[r["name"]] = {
            "advancing_polls": len(points),
            "seconds_after_last_advance": r["polls"][-1][0] - max(first.values()),
            "seconds_per_unit_progress": sig(round(float(slope), 6)),
            "intercept_seconds": sig(round(float(intercept), 6)),
            "rms_residual_seconds": sig(round(float(np.sqrt(np.mean(residual**2))), 6)),
        }
    return out


def mock_against_hardware(rows: list[Row]) -> Row:
    """Hardware seconds over the mock's estimate and over the mock's billed seconds, per submitted shot count."""
    return {
        r["name"]: {
            "hardware_billed_over_mock_estimate": sig(r["hardware"]["billed_seconds"] / r["mock"]["estimate_seconds"]),
            "hardware_billed_over_mock_billed": sig(r["hardware"]["billed_seconds"] / r["mock"]["billed_seconds"]),
            "hardware_execution_over_mock_execution": sig(
                r["hardware"]["execution_seconds"] / r["mock"]["execution_seconds"]
            ),
            "hardware_accepted_over_mock_accepted": sig(r["hardware"]["accepted_shots"] / r["mock"]["accepted_shots"]),
        }
        for r in rows
    }


def duration_spread(rows: list[Row]) -> Row:
    """Mean and sample standard deviation of the reported seconds of completed jobs that share one request shape."""
    out: Row = {}
    for shape in sorted({r["shape"] for r in rows}):
        values = [r["duration_seconds"] for r in rows if r["shape"] == shape and r["state"] == "completed"]
        mean = sum(values) / len(values)
        spread = math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1)) if len(values) > 1 else None
        out[shape] = {"jobs": len(values), "mean": sig(mean), "sd": None if spread is None else sig(spread)}
    return out


def mode_clicks(rows: list[Row]) -> Row:
    """Per setting, the samples returned and those with a click in each output mode."""
    out: Row = {}
    for r in rows:
        if not r["counts"]:
            continue
        states = [(occupation(state), count) for state, count in r["counts"].items()]
        clicks = [0] * len(states[0][0])
        for occupied, count in states:
            for mode, photons in zip(range(len(clicks)), occupied, strict=True):
                clicks[mode] += count if photons else 0
        out[r.get("name", str(r.get("index")))] = {"samples": sum(r["counts"].values()), "clicks": clicks}
    return out


def character_arms(rows: list[Row]) -> Row:
    """D_octonion - D_reversed per pair, and per arm the samples that are not one photon in mode 0 or omega."""
    d: dict[str, dict[str, tuple[float, float]]] = {}
    outside: dict[str, list[int]] = {}
    for r in rows:
        inside = {0: 0, r["omega"]: 0}
        for state, count in r["counts"].items():
            photons = occupation(state)
            modes = [m for m, n in enumerate(photons) if n]
            if sum(photons) == 1 and modes[0] in inside:
                inside[modes[0]] += count
        n = inside[0] + inside[r["omega"]]
        total = sum(r["counts"].values())
        p = inside[r["omega"]] / n
        d.setdefault(r["pair"], {})[r["arm"]] = (2 * p - 1, 4 * p * (1 - p) / n)
        cell = outside.setdefault(r["arm"], [0, 0])
        cell[0] += total - n
        cell[1] += total
    deltas = [arms["octonion"][0] - arms["reversed"][0] for arms in d.values()]
    variance = sum(arms["octonion"][1] + arms["reversed"][1] for arms in d.values())
    return {
        "octonion_minus_reversed": {
            "mean_contrast": sig(sum(deltas) / len(deltas)),
            "std_error": sig(math.sqrt(variance) / len(d)),
        },
        "outside": {arm: wilson(*value) for arm, value in sorted(outside.items())},
    }


def qubit_ones(rows: list[Row]) -> Row:
    """Per circuit, the read-1 count of every qubit and its fraction minus that of the baseline circuit."""
    ones: dict[str, tuple[int, list[int]]] = {}
    for r in rows:
        if not r["counts"]:
            continue
        width = len(next(iter(r["counts"])))
        hits = [0] * width
        for string, count in r["counts"].items():
            for position, bit in enumerate(string):
                if bit == "1":
                    hits[width - 1 - position if r["rightmost_is_q0"] else position] += count
        ones[r["name"]] = (sum(r["counts"].values()), hits)
    out: Row = {}
    for r in rows:
        if r["name"] not in ones:
            continue
        shots, hits = ones[r["name"]]
        row: Row = {"shots": shots, "read_one": hits}
        if r.get("baseline") in ones and r["baseline"] != r["name"]:
            base_shots, base = ones[r["baseline"]]
            row["minus_baseline"] = [sig(a / shots - b / base_shots) for a, b in zip(hits, base, strict=True)]
        out[r["name"]] = row
    return out


def shot_order(rows: list[Row]) -> Row:
    """Pooled two-proportion z test of each bit position, first half against second, Bonferroni within one job."""
    jobs: dict[str, list[tuple[float, str, int, float]]] = {}
    for r in rows:
        n1, n2 = r["n_first"], r["n_second"]
        tests = jobs.setdefault(r["job"], [])
        for position, (x, y) in enumerate(zip(r["first"], r["second"], strict=True)):
            pooled = (x + y) / (n1 + n2)
            if pooled in (0, 1):
                continue
            z = (y / n2 - x / n1) / math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
            tests.append((math.erfc(abs(z) / math.sqrt(2)), r["name"], position, z))
    out: Row = {}
    for job, tests in sorted(jobs.items()):
        if not tests:
            out[job] = {"tests": 0}
            continue
        p, name, position, z = min(tests)
        corrected = min(1.0, p * len(tests))
        out[job] = {"tests": len(tests), "smallest_p_at": [name, position], "z": sig(z), "corrected_p": sig(corrected)}
        out[job]["counts_against_no_drift"] = corrected < 0.01
    return out


def halves(name: str, job: str, shots: list[str]) -> Row:
    """Read-1 counts of each string position in the first floor(n / 2) shots and in the rest."""
    cut = len(shots) // 2
    first, second = (
        [sum(column) for column in zip(*([int(b) for b in s] for s in part), strict=True)]
        for part in (shots[:cut], shots[cut:])
    )
    row = {"name": name, "job": job, "n_first": cut, "n_second": len(shots) - cut}
    return row | {"first": first, "second": second}


ESTIMATORS: dict[str, Callable[[list[Row]], Row]] = {
    f.__name__: f
    for f in (
        acceptance,
        marked_by_depth,
        durations,
        character_contrast,
        predecessor_endpoints,
        homogeneity,
        returned_samples,
        one_photon,
        expected_fraction,
        read_one,
        selector_terms,
        timing,
        mock_against_hardware,
        duration_spread,
        mode_clicks,
        character_arms,
        qubit_ones,
        shot_order,
    )
}


def estimate(tables: dict[str, list[Row]], names: dict[str, str]) -> Row:
    return {name: ESTIMATORS[name](tables[table]) for name, table in names.items()}


def entry(
    files: Files, identity: Row, budget: Row, tables: dict[str, list[Row]], names: dict[str, str], **extra: Any
) -> Row:
    return {
        "identity": identity | {"run": files.run},
        "budget": budget,
        "tables": tables,
        "estimator_tables": names,
        "estimates": estimate(tables, names),
        "files": dict(sorted(files.seen.items())),
    } | extra


# Providers


def iqm(run: str) -> Row:
    files = Files(IQM + run)
    record = iqm_records.read_run(ROOT / files.run)
    submission, results, job, case_job = record.submission, record.results, record.job, record.row
    files.note("cases.json", "submission.json", "results.json", *(f"raw/{name}" for name in results["raw_sha256"]))
    prediction = files.json("prediction.json")
    raw = json.loads(record.raw["measurement_counts.json"])
    arms = prediction.get("arms", {})
    rows = []
    for circuit, counts in zip(case_job["circuits"], raw, strict=True):
        name = Path(circuit["file"]).stem
        row = {"name": name, "requested": case_job["shots"], "counts": dict(sorted(counts["counts"].items()))}
        if name in arms and "iterations" in arms[name] and "predicted_marked" in arms[name]:
            arm = arms[name]
            row |= {"depth": arm["iterations"], "ideal_marked": sig(arm["ideal_marked"])}
            row["predicted_marked"] = sig(arm["predicted_marked"])
        rows.append(row)
    require([sum(r["counts"].values()) for r in rows] == results["shots_per_circuit"], f"{run}: shot totals differ")
    shots = record.completed_measurements()
    ordered, strings = [], []
    for row, block in zip(rows, shots, strict=True):
        ((_, records),) = block.items()
        joined = ["".join(str(b) for b in bits) for bits in records]
        forward, backward = Counter(joined), Counter(s[::-1] for s in joined)
        require(row["counts"] in (forward, backward), f"{run}: {row['name']} ordered shots differ from the counts")
        ordered.append(halves(row["name"], results["job_id"], joined))
        if "grover" in run:
            strings.append({"name": row["name"], "eight": [row["counts"].get(f"{v:03b}", 0) for v in range(8)]})
    metrics = results["metrics"]
    clock = {
        "name": "job",
        "billed_seconds": metrics["billed_seconds"],
        "execution_seconds": metrics["execution_seconds"],
        "runtime_seconds": metrics["runtime_seconds"],
        "compilation_seconds": metrics["compilation_seconds"],
        "estimate_seconds": results["compilation"]["execution_runtime_estimate_seconds"],
        "case_expected_seconds": case_job["expected_seconds"],
        "requested_shots": case_job["shots"] * len(rows),
    }
    mock = submission["qc"].endswith(":mock")
    names = {"acceptance": "circuits", "durations": "clock", "shot_order": "halves"}
    if any(r.get("depth") for r in rows) and not mock:
        names["marked_by_depth"] = "circuits"
    identity = {
        "provider": "iqm",
        "job_ids": [results["job_id"]],
        "backend": submission["qc"],
        "mode": "mock" if mock else "hardware",
        "state": results["status"],
        "created": job["timeline"][0]["timestamp"],
        "last_event": job["timeline"][-1]["timestamp"],
        "calibration_set_requested": case_job["options"]["calibration_set_id"].get("garnet"),
        "calibration_set_used": results["compilation"]["calibration_set_id"],
    }
    budget = {
        "shots_requested_per_circuit": case_job["shots"],
        "circuits": len(rows),
        "shots_accepted": sum(results["shots_per_circuit"]),
        "charge_credits": results["credits_charged"],
        "max_credits": submission["max_credits"],
    }
    tables = {"circuits": rows, "clock": [clock], "halves": ordered}
    if strings:
        tables["strings"] = strings
    return entry(files, identity, budget, tables, names)


def usage_totals(usage: list[Row]) -> Row:
    (scope,) = usage
    return {
        "jobs": sum(u["nb_jobs"] for u in scope["usage"]),
        "credits": sum(u["credits"] + u["free_credits"] for u in scope["usage"]),
    }


def quandela_run(files: Files) -> qd_records.Run:
    """The run as its shared reader validates it: receipt, digests, and the raw result against the collection."""
    record = qd_records.read_run(ROOT / files.run)
    files.note("cases.json", "submission.json", "results.json", "raw/result.json")
    return record


def quandela_iterations(summary: Row | None) -> list[Row]:
    """Counts per iteration of a validated run's summary; an iteration without an answer keeps its position."""
    rows: list[Row] = []
    for index, item in enumerate((summary or {}).get("iterations", [])):
        if "counts" not in item:
            rows.append({"index": index, "counts": {}, "missing": item["missing"]})
            continue
        counts = {",".join(str(n) for n in occupation(state)): n for state, n in item["counts"].items()}
        seed = item["iteration"].get("compilation_seed")
        rows.append({"index": index, "compilation_seed": seed, "counts": dict(sorted(counts.items()))})
    return rows


def require_report(rows: list[Row], report: Row, run: str) -> None:
    """The retained report's target observations and sentinel counts equal the ones decomposed here."""
    estimates = predecessor_endpoints(rows)
    targets = {(r["pair_index"], r["route"], r["pred"]): r["name"] for r in rows if r["role"] == "target"}
    observed = report["target_observations"]
    require(len(observed) == len(targets), f"{run}: target settings differ from the report")
    for item in observed:
        mine = estimates["d"][targets[item["pair_index"], item["route"], item["pred"]]]
        require(mine["denominator"] == item["focal_samples"], f"{run}: focal samples differ from the report")
        close = math.isclose(mine["value"], item["d_observable"], rel_tol=0, abs_tol=1e-9)
        require(close, f"{run}: d differs from the report")
    leakage = {
        f"{role}/{pred}": (cell["sentinel_events"], cell["total_events"])
        for role, cells in report["sentinel_leakage"].items()
        for pred, cell in cells.items()
    }
    mine_leakage = {key: (v["numerator"], v["denominator"]) for key, v in estimates["leakage"].items()}
    require(mine_leakage == leakage, f"{run}: sentinel counts differ from the report")


def quandela(run: str, kind: str) -> Row:
    files = Files(QD + run)
    record = quandela_run(files)
    cases, submission, results = record.manifest, record.submission, record.collected
    rows = quandela_iterations(record.summary)
    data, status = results["data"], results["status"]
    platform = submission["platform"]
    before = usage_totals(submission["usage_before"])
    after = usage_totals(results["usage_after"])
    identity = {
        "provider": "quandela",
        "job_ids": [results["job_id"]],
        "backend": platform,
        "mode": "hardware" if platform.startswith("qpu:") else "emulator",
        "state": data["status"],
        "status_message": status.get("status_message"),
        "created": data["created_date"],
        "started": data["start_time"],
        "submitted": submission["submitted_utc"],
        "collected": results["collected_utc"],
    }
    budget = {
        "max_samples": submission["max_samples"],
        "max_shots": submission["max_shots"],
        "shots_per_iteration_reported": data["shots"],
        "samples_returned": results["samples"],
        "duration_seconds": data["duration"],
        "progress": status.get("progress"),
        "expected_seconds": submission["expected_seconds"],
        "estimated_credits": submission["estimated_credits"],
        "usage_delta_credits": sig(round(after["credits"] - before["credits"], 6)),
        "usage_delta_jobs": after["jobs"] - before["jobs"],
    }
    settings = cases.get("settings") or []
    names: dict[str, str] = {}
    tables = {"iterations": rows}
    if len(settings) == len(rows):
        for row, setting in zip(rows, settings, strict=True):
            row["name"] = setting.get("name", str(row["index"]))
    if rows:
        names = {"returned_samples": "iterations"}
        if kind in ("predecessor", "rehearsal", "character"):
            names["mode_clicks"] = "iterations"
    if kind == "character":
        for row, s in zip(rows, settings, strict=True):
            row |= {"pair": f"{s['pair'][0]},{s['pair'][1]}", "arm": s["arm"], "omega": s["omega_target"]}
        names["character_contrast"] = "iterations"
        names["character_arms"] = "iterations"
    if kind == "predecessor" and len(settings) == len(rows):
        import ascella_associator_predecessor as predecessor

        for row, s in zip(rows, settings, strict=True):
            row |= {"role": s["role"], "pred": s["pred"], "pair_index": s["pair_index"], "route": s["route"]}
            row |= {"logical_modes": cases["logical_modes"], "sentinel_modes": cases["sentinel_modes"]}
            row |= {"plus": sorted(predecessor.PLUS_PAIRS), "minus": sorted(predecessor.MINUS_PAIRS)}
        names["predecessor_endpoints"] = "iterations"
        require_report(rows, files.json("analysis_report.json"), run)
    if kind == "coherence":
        names["one_photon"] = "iterations"
    log = ROOT / files.run / "status-log.jsonl"
    if log.exists():
        polls = [json.loads(line) for line in files.text("status-log.jsonl").splitlines() if line]
        seconds = [_seconds(p["utc"]) for p in polls]
        tables["status"] = [
            {
                "name": "polls",
                "polls": [
                    [t - seconds[0], p["progress"]]
                    for t, p in zip(seconds, polls, strict=True)
                    if p["progress"] is not None
                ],
            }
        ]
        names["timing"] = "status"
    return entry(files, identity, budget, tables, names)


def _seconds(utc: str) -> int:
    from datetime import datetime

    return int(datetime.fromisoformat(utc.replace("Z", "+00:00")).timestamp())


ONE = {
    "I": [[1, 0], [0, 1]],
    "X": [[0, 1], [1, 0]],
    "Y": [[0, -1j], [1j, 0]],
    "Z": [[1, 0], [0, -1]],
    "H": [[2**-0.5, 2**-0.5], [2**-0.5, -(2**-0.5)]],
    "S": [[1, 0], [0, 1j]],
    "Sdag": [[1, 0], [0, -1j]],
    "T": [[1, 0], [0, complex(2**-0.5, 2**-0.5)]],
    "Tdag": [[1, 0], [0, complex(2**-0.5, -(2**-0.5))]],
}


HALF = {"X90": ("X", 1), "mX90": ("X", -1), "Y90": ("Y", 1), "mY90": ("Y", -1)}
GATES = {*ONE, *HALF, "Rx", "Ry", "Rz", "CNOT", "CZ", "reset"}


def rotation(axis: str, angle: float) -> np.ndarray:
    generator = np.array(ONE[axis], dtype=complex)
    return math.cos(angle / 2) * np.eye(2) - 1j * math.sin(angle / 2) * generator


def ideal(source: str, rightmost_is_q0: bool) -> tuple[str, list[int], float, dict[int, float]]:
    """The most probable string of a cQASM 3 circuit, the qubits its gates touch, its probability and P(q reads 1)."""
    import re

    size = int(re.search(r"qubit\[(\d+)\]", source).group(1))  # type: ignore[union-attr]
    lines = []
    for line in source.splitlines():
        line = line.strip()
        if not line or line.startswith(("version", "qubit", "bit", "b =", "barrier", "wait", "init")):
            continue
        name = line.split()[0].split("(")[0]
        found = re.search(r"\(([^)]*)\)", line)
        lines.append(
            (name, float(found.group(1)) if found else None, [int(q) for q in re.findall(r"q\[(\d+)\]", line)])
        )
    active = sorted({q for _, _, qubits in lines for q in qubits})
    index = {q: i for i, q in enumerate(active)}
    state = np.zeros((2,) * len(active), dtype=complex)
    state[(0,) * len(active)] = 1
    for name, angle, qubits in lines:
        axes = [index[q] for q in qubits]
        if name in ("CNOT", "CZ"):
            moved = np.moveaxis(state, axes, [0, 1]).copy()
            if name == "CNOT":
                moved[1] = moved[1][::-1].copy()
            else:
                moved[1, 1] *= -1
            state = np.moveaxis(moved, [0, 1], axes)
            continue
        if name == "reset":
            moved = np.moveaxis(state, axes[0], 0)
            one = float(np.sum(np.abs(moved[1]) ** 2))
            require(min(one, 1 - one) < 1e-9, "reset of a superposed qubit is not supported")
            if one > 0.5:
                moved = np.stack([moved[1], moved[0]])
            state = np.moveaxis(moved, 0, axes[0])
            continue
        if name in HALF:
            gate = rotation(HALF[name][0], HALF[name][1] * math.pi / 2)
        elif name in ("Rx", "Ry", "Rz"):
            require(angle is not None, f"{name} needs an angle")
            gate = rotation(name[1].upper(), float(angle))  # type: ignore[arg-type]
        else:
            require(name in ONE, f"unknown gate {name}")
            gate = np.array(ONE[name], dtype=complex)
        state = np.moveaxis(np.tensordot(gate, np.moveaxis(state, axes[0], 0), axes=1), 0, axes[0])
    probability = np.abs(state) ** 2
    best = np.unravel_index(int(np.argmax(probability)), probability.shape)
    bits = ["0"] * size
    for q, i in index.items():
        bits[q] = str(int(best[i]))
    text = "".join(reversed(bits)) if rightmost_is_q0 else "".join(bits)
    marginals = {q: float(np.moveaxis(probability, i, 0)[1].sum()) for q, i in index.items()}
    return text, active, float(probability[best]), marginals


def qi(run: str, kind: str) -> Row:
    files = Files(QI + run)
    loaded = qi_records.load_run(ROOT / files.run)
    acquisition = qi_records.validate_run(loaded, f"Quantum Inspire run {run}")
    cases, submission, results = loaded["cases"], loaded["submission"], loaded["results"]
    files.note("cases.json", "submission.json", "results.json")
    failure = files.json("provider-failure.json") if (ROOT / files.run / "provider-failure.json").exists() else None
    rightmost = cases.get("backend") != "Rydberg"
    declared = {c["file"]: c for c in cases.get("circuits", []) if isinstance(c, dict)}
    rows, jobs, ordered = [], [], []
    baseline = {"probe": "tuna-idle.cq", "replicated": "readout-0.cq"}[kind]
    if cases.get("backend") == "QXsinglenodesimulator":
        baseline = "qx-idle.cq"
    for item, validated in zip(results["jobs"], acquisition.jobs, strict=True):
        job, name = item["job"], validated.file
        source = files.text(name)
        shots = list(validated.raw or ())
        counts = dict(sorted(Counter(shots).items()))
        row = {"name": name, "status": job["status"], "counts": counts}
        row |= {"rightmost_is_q0": rightmost, "baseline": baseline}
        if counts:
            files.note(f"raw/{name}.json")
            ordered.append(halves(name, str(job["id"]), shots))
        if name == "witness-b.cq":
            pairs = [re.findall(r"q\[(\d+)\]", line) for line in source.splitlines() if line.startswith("CZ ")]
            row["cz_per_qubit"] = [sum(str(q) in pair for pair in pairs) for q in range(17)]
        if "expected" in declared.get(name, {}):
            ((expected, _),) = declared[name]["expected"].items()
            active: list[int] = []
            row["expected_derived"] = bool(counts)
            if counts:
                text, active, probability, _ = ideal(source, rightmost)
                require(probability > 1 - 1e-9 and text == expected, f"{run}: {name} gives {text}, declares {expected}")
            row |= {"expected": expected, "active": active, "rightmost_is_q0": rightmost}
            if name == "tuna-idle.cq":
                row["active"] = list(range(17))
        if kind == "replicated":
            marginals = ideal(source, True)[3]
            row |= {f"ideal_m{q}": sig(round(marginals.get(q, 0.0), 9)) for q in (4, 11)}
        rows.append(row)
        jobs.append(
            {
                "file": name,
                "job_id": job["id"],
                "batch": job["batch_job_id"],
                "status": job["status"],
                "created": job["created_on"],
                "finished": job["finished_at"],
                "shots": job["number_of_shots"],
                "message": " ".join(str(job.get("message") or "").split())[:400],
            }
        )
    if kind == "probe":
        names = {"expected_fraction": "circuits"}
        if submission.get("backend_type_id", cases.get("backend_type_id")) == 7:
            names["read_one"] = "circuits"
    else:
        names = {"selector_terms": "circuits"}
    names |= {"qubit_ones": "circuits", "shot_order": "halves"}
    identity = {
        "provider": "quantum_inspire",
        "job_ids": [j["job_id"] for j in jobs],
        "backend": cases.get("backend", "tuna_17"),
        "mode": "emulator" if cases.get("backend") in ("Rydberg", "QXsinglenodesimulator") else "hardware",
        "state": dict(sorted(Counter(j["status"] for j in jobs).items())),
        "collected": results["collected_utc"],
    }
    budget = {
        "jobs": jobs,
        "shots_requested": sum(j["shots"] for j in jobs),
        "shots_returned": sum(sum(r["counts"].values()) for r in rows),
        "transactions_listed": sum(len(item.get("transactions", [])) for item in results["jobs"]),
        "collection_transactions": len(results.get("transactions", [])),
    }
    extra = {} if failure is None else {"provider_failure": failure["message"]}
    return entry(files, identity, budget, {"circuits": rows, "halves": ordered}, names, **extra)


# Acquisitions

A5 = "-a5-complex-kernel-garnet-"
ACQUISITIONS: dict[str, tuple[str, Callable[[], Row]]] = {}


def register(family: str, ident: str, build: Callable[[], Row]) -> None:
    ACQUISITIONS[ident] = (family, build)


def cross_a5(done: dict[str, Row]) -> Row:
    """The mock estimate, mock billed seconds and hardware billed seconds of the same submitted shots."""
    rows: list[Row] = []
    files: dict[str, str] = {}
    for label, mock, hardware in (
        ("5800", "2026-11-28T034252Z-garnet_mock" + A5 + "kernel", "2026-11-28T034418Z-garnet" + A5 + "kernel"),
        (
            "replicate-3800",
            "2026-11-30T211951Z-garnet_mock" + A5 + "replicate-kernel",
            "2026-11-30T212019Z-garnet" + A5 + "replicate-kernel",
        ),
    ):
        row: Row = {"name": label}
        for side, run in (("mock", mock), ("hardware", hardware)):
            record = iqm(run)
            (clock,) = record["tables"]["clock"]
            row[side] = clock | {"accepted_shots": record["budget"]["shots_accepted"]}
            files |= record["files"]
        rows.append(row)
    return {
        "tables": {"pairs": rows},
        "estimator_tables": {"mock_against_hardware": "pairs"},
        "estimates": estimate({"pairs": rows}, {"mock_against_hardware": "pairs"}),
        "files": dict(sorted(files.items())),
    }


def cross_bdsc(done: dict[str, Row]) -> Row:
    rows = [
        {
            "name": ident,
            "shape": f"{len(r['tables']['iterations']) or 12} iterations",
            "state": r["identity"]["state"],
            "duration_seconds": r["budget"]["duration_seconds"],
        }
        for ident, r in done.items()
        if ident.startswith("qd-bdsc-")
    ]
    return {
        "tables": {"jobs": rows},
        "estimator_tables": {"duration_spread": "jobs"},
        "estimates": estimate({"jobs": rows}, {"duration_spread": "jobs"}),
    }


def cross_predecessor(done: dict[str, Row]) -> Row:
    first, repeat = (done[f"qd-ascella-associator-predecessor-{n}"] for n in ("first", "repeat"))
    rows = []
    for a, b in zip(first["tables"]["iterations"], repeat["tables"]["iterations"], strict=True):
        require(a["name"] == b["name"], "the two jobs list their settings in different orders")
        rows.append({"name": a["name"], "first": a["counts"], "repeat": b["counts"]})
    import ascella_associator_predecessor as predecessor

    reports = {}
    for label, job in (("first", "job-00"), ("repeat", "job-01")):
        run = f"{QD}cases/ascella_associator_predecessor/{job}"
        retained = Files(run).json("analysis_report.json")
        reports[label] = {
            "differences": differences(retained, predecessor.analyze(ROOT / run)),
            "retained": retained["verdicts"],
        }
    return {
        "tables": {"pairs": rows},
        "estimator_tables": {"homogeneity": "pairs"},
        "estimates": estimate({"pairs": rows}, {"homogeneity": "pairs"}),
        "report_replay": reports,
        "served_mesh": served_mesh(),
    }


def served_unitary(text: str) -> np.ndarray:
    """The unitary of one served circuit; one pool item."""
    from perceval.serialization import deserialize

    return np.array(deserialize(text).compute_unitary(), dtype=complex)


def served_mesh() -> Row:
    """Served unitaries of the two predecessor jobs, setting by setting, on all elements and as photon-column moduli."""
    import ascella_associator_predecessor as predecessor

    columns = sorted(predecessor.ALGEBRA_TO_LOGICAL[m] for m in predecessor.PHOTON_ALGEBRA_MODES)
    files: Row = {}
    wanted, strings, seeds, names = {}, {}, {}, {}
    for job in ("job-00", "job-01"):
        reader = Files(f"{QD}cases/ascella_associator_predecessor/{job}")
        record = quandela_run(reader)
        settings, iterations = record.manifest["settings"], record.collected["iterations"]
        names[job] = [s["name"] for s in settings]
        wanted[job] = [np.array(s["operator"]["real"]) + 1j * np.array(s["operator"]["imaginary"]) for s in settings]
        strings[job] = [i["result_fields"]["computed_circuit"] for i in iterations]
        seeds[job] = [i["iteration"].get("compilation_seed") for i in iterations]
        files |= reader.seen
    both = parallel.ordered_map(served_unitary, strings["job-00"] + strings["job-01"], 2)
    served = {"job-00": both[: len(strings["job-00"])], "job-01": both[len(strings["job-00"]) :]}
    require(names["job-00"] == names["job-01"], "the two jobs list their settings in different orders")

    def moduli(u: np.ndarray) -> np.ndarray:
        return np.abs(u[:, columns]) ** 2

    def short(x: float) -> float:
        return float(f"{x:.4g}")

    def worst(a: list[np.ndarray], b: list[np.ndarray]) -> float:
        return short(unitary_distance([moduli(u) for u in a], [moduli(u) for u in b]))

    return {
        "photon_columns": columns,
        "settings": len(names["job-00"]),
        "max_abs_element_difference": short(unitary_distance(served["job-00"], served["job-01"])),
        "max_abs_modulus_squared_difference": worst(served["job-00"], served["job-01"]),
        "served_minus_requested_modulus_squared": {job: worst(served[job], wanted[job]) for job in served},
        "byte_equal_strings": sum(a == b for a, b in zip(strings["job-00"], strings["job-01"], strict=True)),
        "equal_compilation_seeds": sum(a == b for a, b in zip(seeds["job-00"], seeds["job-01"], strict=True)),
        "rows": [
            [n, short(float(np.max(np.abs(a - b)))), short(float(np.max(np.abs(moduli(a) - moduli(b)))))]
            for n, a, b in zip(names["job-00"], served["job-00"], served["job-01"], strict=True)
        ],
        "files": dict(sorted(files.items())),
    }


def cross_slots(first: str, repeat: str, done: dict[str, Row]) -> Row:
    """Homogeneity of two sim:belenos jobs over the settings both returned, when their requests are equal."""
    requests = []
    for ident in (first, repeat):
        run = done[ident]["identity"]["run"]
        requests.append([(s["name"], s["circuit_params"]) for s in quandela_run(Files(run)).manifest["settings"]])
    require(requests[0] == requests[1], f"{first} and {repeat} request different settings")
    by_name = [
        {r["name"]: r["counts"] for r in done[i]["tables"]["iterations"] if r["counts"]} for i in (first, repeat)
    ]
    rows = [
        {"name": n, "first": by_name[0][n], "repeat": by_name[1][n]} for n in sorted(set(by_name[0]) & set(by_name[1]))
    ]
    return {
        "jobs": [first, repeat],
        "tables": {"pairs": rows},
        "estimator_tables": {"homogeneity": "pairs"},
        "estimates": estimate({"pairs": rows}, {"homogeneity": "pairs"}),
    }


def cross_character(done: dict[str, Row]) -> Row:
    import ascella_associator_character as character

    out = {}
    for label, job in (("qpu", "job-00"), ("simulator", "sim-00")):
        run = f"{QD}cases/ascella_associator_character/{job}"
        replay = character.analyze(ROOT / run)
        record = {"verdicts": replay["verdicts"]}
        if (ROOT / run / "analysis_report.json").exists():
            record["differences"] = differences(Files(run).json("analysis_report.json"), replay)
        out[label] = record
    return out


def differences(retained: Any, fresh: Any, path: str = "") -> list[str]:
    """Paths where a replayed report differs from the retained one; floats compare to 2e-6."""
    if isinstance(retained, dict) and isinstance(fresh, dict):
        out = []
        for key in sorted(set(retained) | set(fresh)):
            if key not in retained or key not in fresh:
                out.append(f"{path}/{key}: present on one side")
            else:
                out += differences(retained[key], fresh[key], f"{path}/{key}")
        return out
    if isinstance(retained, list) and isinstance(fresh, list) and len(retained) == len(fresh):
        return [
            d for i, (a, b) in enumerate(zip(retained, fresh, strict=True)) for d in differences(a, b, f"{path}/{i}")
        ]
    if isinstance(retained, float) and isinstance(fresh, (float, int)):
        return [] if math.isclose(retained, fresh, rel_tol=1e-6, abs_tol=2e-6) else [f"{path}: {retained} != {fresh}"]
    return [] if retained == fresh else [f"{path}: {retained!r} != {fresh!r}"]


REPLAY_TOLERANCE = 1e-9


def unitary_distance(a: list[np.ndarray], b: list[np.ndarray]) -> float:
    return max(float(np.max(np.abs(x - y))) for x, y in zip(a, b, strict=True))


def cross_coherence(done: dict[str, Row]) -> Row:
    """Requested and served unitaries of the simulator replay against the QPU job it replays."""
    runs = {
        "replay": QD + "runs/2026-11-06T175319Z-sim_ascella-ascella_signed_coherence-job-02-sim-replay",
        "qpu": QD + "runs/2026-10-25T184636Z-qpu_ascella-ascella_signed_coherence-job-02",
    }
    requested: Row = {}
    strings: Row = {}
    names: Row = {}
    params: Row = {}
    files: dict[str, str] = {}
    for side, run in runs.items():
        reader = Files(run)
        record = quandela_run(reader)
        settings, iterations = record.manifest["settings"], record.collected["iterations"]
        names[side] = [s["name"] for s in settings]
        params[side] = [s["circuit_params"] for s in settings]
        requested[side] = [
            np.array(s["operator"]["real"]) + 1j * np.array(s["operator"]["imaginary"]) for s in settings
        ]
        strings[side] = [i["result_fields"]["computed_circuit"] for i in iterations]
        files |= reader.seen
    both = parallel.ordered_map(served_unitary, strings["replay"] + strings["qpu"], 2)
    served = {"replay": both[: len(strings["replay"])], "qpu": both[len(strings["replay"]) :]}
    require(names["replay"] == names["qpu"], "the replay lists other settings than the QPU job")
    return {
        "settings": len(names["qpu"]),
        "circuit_params_equal": params["replay"] == params["qpu"],
        "requested_max_abs_difference": sig(unitary_distance(requested["replay"], requested["qpu"])),
        "requested_within_tolerance": unitary_distance(requested["replay"], requested["qpu"]) <= REPLAY_TOLERANCE,
        "served_max_abs_difference": float(f"{unitary_distance(served['replay'], served['qpu']):.4g}"),
        "served_strings_byte_equal": sum(a == b for a, b in zip(strings["replay"], strings["qpu"], strict=True)),
        "files": dict(sorted(files.items())),
    }


CROSS: dict[str, Callable[[dict[str, Row]], Row]] = {}


register(
    "two-photon",
    "qd-ascella-two-photon-character-canceled",
    lambda: quandela("cases/ascella_two_photon_character/job-01", "canceled"),
)
register(
    "rehearsal",
    "qd-ascella-predecessor-acquisition-pair-sim-ascella",
    lambda: quandela("runs/2026-11-14T203025Z-sim_ascella-ascella_predecessor-sim-ascella-billing-rule", "rehearsal"),
)
for _ident, _run in (
    ("qd-bdsc-diagnostic-acquisition-pair-sim-belenos-b1-j1", "2026-11-14T203218Z-sim_belenos-bdsc_diagnostic-b1-j1"),
    ("qd-bdsc-diagnostic-acquisition-pair-sim-belenos-b1-j2", "2026-11-15T180000Z-sim_belenos-bdsc_diagnostic-b1-j2"),
    ("qd-bdsc-timing-sim-belenos-slot1-p1", "2026-11-20T231935Z-sim_belenos-bdsc_timing-p1"),
    ("qd-bdsc-timing-sim-belenos-slot2-p2", "2026-11-20T232303Z-sim_belenos-bdsc_timing-p2"),
    ("qd-bdsc-timing-sim-belenos-slot3-p2", "2026-11-20T232631Z-sim_belenos-bdsc_timing-p2"),
    ("qd-bdsc-timing-sim-belenos-slot4-p1", "2026-11-20T233005Z-sim_belenos-bdsc_timing-p1"),
):
    register("rehearsal", _ident, partial(quandela, "runs/" + _run, "rehearsal"))
register(
    "character",
    "qd-ascella-associator-character-qpu",
    lambda: quandela("cases/ascella_associator_character/job-00", "character"),
)
register(
    "character",
    "qd-ascella-associator-character-simulator",
    lambda: quandela("cases/ascella_associator_character/sim-00", "character"),
)
register(
    "predecessor",
    "qd-ascella-associator-predecessor-first",
    lambda: quandela("cases/ascella_associator_predecessor/job-00", "predecessor"),
)
register(
    "predecessor",
    "qd-ascella-associator-predecessor-repeat",
    lambda: quandela("cases/ascella_associator_predecessor/job-01", "predecessor"),
)
register(
    "coherence",
    "qd-sim-ascella-signed-coherence-job-02-sim-replay",
    lambda: quandela("runs/2026-11-06T175319Z-sim_ascella-ascella_signed_coherence-job-02-sim-replay", "coherence"),
)
CROSS |= {
    "a5": cross_a5,
    "rehearsal": cross_bdsc,
    "character": cross_character,
    "predecessor": cross_predecessor,
    "coherence": cross_coherence,
    "rehearsal-slots-p2": partial(
        cross_slots, "qd-bdsc-timing-sim-belenos-slot2-p2", "qd-bdsc-timing-sim-belenos-slot3-p2"
    ),
}
register(
    "grover",
    "iqm-garnet-grover-plane-mirrored-101",
    lambda: iqm("2026-11-23T162638Z-garnet-grover-plane-mirrored-101-grover"),
)
register(
    "grover",
    "iqm-garnet-mock-grover-plane-mirrored-101",
    lambda: iqm("2026-11-23T162130Z-garnet_mock-grover-plane-mirrored-101-grover"),
)
for _label, _run in (
    ("6500", "2026-11-28T003432Z-garnet_mock-a5-complex-kernel-garnet-kernel"),
    ("6000", "2026-11-28T025536Z-garnet_mock-a5-complex-kernel-garnet-kernel"),
    ("5800", "2026-11-28T034252Z-garnet_mock-a5-complex-kernel-garnet-kernel"),
    ("replicate-3800", "2026-11-30T211951Z-garnet_mock-a5-complex-kernel-garnet-replicate-kernel"),
):
    register("a5", "iqm-garnet-mock-a5-complex-kernel-" + _label, partial(iqm, _run))
for _ident, _run in (("qx", "qx"), ("rydberg", "ry"), ("tuna-17", "tuna")):
    register(
        "probe",
        f"qi-provider-probe-{_ident}-2026-11-24t0710",
        partial(qi, f"2026-11-24T0710Z-provider-probe-{_run}", "probe"),
    )
for _time in ("0630", "0700", "0850"):
    register(
        "replicated",
        f"qi-replicated-q11-tuna-17-2026-11-24t{_time}-rep-00",
        partial(qi, f"2026-11-24T{_time}Z-tuna17-replicated-q11-rep-00", "replicated"),
    )


def build_one(ident: str) -> Row:
    return ACQUISITIONS[ident][1]()


def build() -> Row:
    # perceval creates its data directory at import and warns when another process creates it first, so the parent
    # imports it before the pool starts.
    import perceval  # noqa: F401

    idents = list(ACQUISITIONS)
    done = dict(zip(idents, parallel.ordered_map(build_one, idents, 1), strict=True))
    for ident, record in done.items():
        record["family"] = ACQUISITIONS[ident][0]
    families = {record["family"] for record in done.values()}
    cross = {name: maker(done) for name, maker in CROSS.items() if name.split("-")[0] in families}
    return {"schema": "acquisition-decomposition-v1", "acquisitions": done, "cross": cross}


def dumps(value: Any, depth: int = 0) -> str:
    """Stable JSON: indented to four levels, one line below."""
    if depth < 4 and isinstance(value, (dict, list)) and value:
        pad, end = " " * (depth + 1), " " * depth
        if isinstance(value, dict):
            body = ",\n".join(f"{pad}{json.dumps(k)}: {dumps(v, depth + 1)}" for k, v in sorted(value.items()))
            return "{\n" + body + f"\n{end}}}"
        return "[\n" + ",\n".join(pad + dumps(v, depth + 1) for v in value) + f"\n{end}]"
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def serialize() -> str:
    return dumps(build()) + "\n"


def state_of(*modes: int) -> str:
    return ",".join(str(modes.count(m)) for m in range(12))


def fixtures() -> list[tuple[str, list[Row], Row]]:
    """Small inputs per estimator with values derived by hand; each expected entry is a part of the estimate."""
    q4, q11 = "0" * 12 + "1" + "0" * 4, "0" * 5 + "1" + "0" * 11
    both, none = "0" * 5 + "1" + "0" * 6 + "1" + "0" * 4, "0" * 17

    def arm(pair: str, name: str, hit: int, zero: int) -> Row:
        counts = {state_of(4): hit, state_of(0): zero, state_of(9): 7}
        return {"pair": pair, "arm": name, "omega": 4, "counts": counts}

    modes = {"logical_modes": [0, 1, 2, 3], "sentinel_modes": [4, 5, 6, 7, 8, 9, 10, 11]}
    two_click = {(0, 3): 5, (1, 2): 1, (0, 1): 2, (0, 2): 2, (0, 4): 3, (5, 7): 1, (2, 2): 1}
    target: Row = modes | {"name": "t", "role": "target", "pred": "hot", "plus": ["03", "12"], "minus": ["01", "23"]}
    target["counts"] = {state_of(*m): c for m, c in two_click.items()}
    mock = {"estimate_seconds": 4, "billed_seconds": 2, "execution_seconds": 1, "accepted_shots": 10}
    hardware = {"billed_seconds": 8, "execution_seconds": 3, "accepted_shots": 35}
    return [
        (
            "acceptance",
            [{"requested": 100, "counts": {"0": 20, "1": 30}}, {"requested": 100, "counts": {"0": 50}}],
            {"numerator": 100, "denominator": 200, "value": 0.5},
        ),
        (
            "marked_by_depth",
            [
                {"depth": 1, "ideal_marked": 1.0, "predicted_marked": 0.9, "counts": {"101": 3, "000": 1}},
                {"depth": 1, "ideal_marked": 1.0, "predicted_marked": 0.9, "counts": {"101": 1, "111": 3}},
                {"counts": {"101": 9}},
            ],
            {"k1": {"numerator": 4, "denominator": 8, "value": 0.5}},
        ),
        (
            "durations",
            [
                {
                    "billed_seconds": 8,
                    "execution_seconds": 6,
                    "estimate_seconds": 4,
                    "case_expected_seconds": 16,
                    "requested_shots": 3000,
                }
            ],
            {
                "billed_over_estimate": 2.0,
                "execution_over_estimate": 1.5,
                "billed_over_case_expected": 0.5,
                "execution_ms_per_thousand_shots": 2000.0,
            },
        ),
        (
            "character_contrast",
            [
                arm(pair, name, hit, 4 - hit)
                for pair in ("1,2", "3,4")
                for name, hit in (("octonion", 3), ("clifford_control", 1), ("diagonal_null", 2))
            ],
            {
                "versus_control": {"mean_contrast": 1.0, "std_error": 0.4330127019},
                "versus_null": {"mean_contrast": 0.5, "std_error": 0.4677071733},
            },
        ),
        (
            "predecessor_endpoints",
            [target],
            {
                "d": {"t": {"value": 0.4, "denominator": 10, "se": 0.2529822128}},
                "leakage": {"target/hot": {"numerator": 4, "denominator": 15}},
            },
        ),
        (
            "homogeneity",
            [
                {"name": "s", "first": {"a": 60, "b": 40, "c": 2}, "repeat": {"a": 40, "b": 60, "c": 2}},
                {"name": "t", "first": {"a": 60, "b": 40}, "repeat": {"a": 40, "b": 60}},
            ],
            {"chi2": 15.84615385, "dof": 2, "settings": {"s": {"chi2": 7.846153846, "dof": 1}}},
        ),
        (
            "returned_samples",
            [{"counts": {"x": 3}}, {"counts": {"x": 2, "y": 1}}, {"counts": {}}],
            {"iterations_returned": 2, "iterations_listed": 3, "samples": 6},
        ),
        (
            "one_photon",
            [{"counts": {state_of(0): 3, state_of(1, 2): 1}}],
            {"numerator": 3, "denominator": 4},
        ),
        (
            "expected_fraction",
            [
                {"name": "a", "expected": "10", "counts": {"10": 3, "00": 1}, "status": "completed"},
                {"name": "b", "expected": "10", "counts": {}, "status": "failed"},
            ],
            {"a": {"numerator": 3, "denominator": 4}, "b": {"skipped": "failed"}},
        ),
        (
            "read_one",
            [
                {
                    "name": "right",
                    "expected": "01",
                    "active": [0, 1],
                    "rightmost_is_q0": True,
                    "counts": {"01": 5, "00": 3, "11": 2},
                },
                {
                    "name": "left",
                    "expected": "10",
                    "active": [0, 1],
                    "rightmost_is_q0": False,
                    "counts": {"10": 5, "00": 3, "11": 2},
                },
            ],
            {
                "right": {"q0": {"numerator": 3}, "q1": {"numerator": 2}},
                "left": {"q0": {"numerator": 3}, "q1": {"numerator": 2}},
            },
        ),
        (
            "selector_terms",
            [{"name": "w", "ideal_m4": 0.0, "ideal_m11": 0.0, "counts": {both: 1, q4: 1, q11: 3, none: 5}}],
            {"w": {"shots": 10, "m4": 0.2, "m11": 0.4, "m11_minus_m4": 0.2, "se": 0.1897366596}},
        ),
        (
            "timing",
            [{"name": "p", "polls": [[30, 0.1], [40, 0.2], [50, 0.3], [500, 0.3]]}],
            {
                "p": {
                    "advancing_polls": 3,
                    "seconds_after_last_advance": 450,
                    "seconds_per_unit_progress": 100.0,
                    "intercept_seconds": 20.0,
                }
            },
        ),
        (
            "mock_against_hardware",
            [{"name": "m", "mock": mock, "hardware": hardware}],
            {
                "m": {
                    "hardware_billed_over_mock_estimate": 2.0,
                    "hardware_billed_over_mock_billed": 4.0,
                    "hardware_execution_over_mock_execution": 3.0,
                    "hardware_accepted_over_mock_accepted": 3.5,
                }
            },
        ),
        (
            "duration_spread",
            [
                {"shape": "s", "state": "completed", "duration_seconds": 10},
                {"shape": "s", "state": "completed", "duration_seconds": 14},
                {"shape": "s", "state": "canceled", "duration_seconds": 99},
            ],
            {"s": {"jobs": 2, "mean": 12.0, "sd": 2.828427125}},
        ),
        (
            "mode_clicks",
            [{"name": "s", "counts": {state_of(0, 1): 2, state_of(3, 3): 1}}],
            {"s": {"samples": 3, "clicks": [2, 2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0]}},
        ),
        (
            "character_arms",
            [arm("1,2", "octonion", 3, 1), arm("1,2", "reversed", 1, 3)],
            {
                "octonion_minus_reversed": {"mean_contrast": 1.0, "std_error": 0.6123724357},
                "outside": {"octonion": {"numerator": 7, "denominator": 11}},
            },
        ),
        (
            "qubit_ones",
            [
                {"name": "idle", "baseline": "idle", "rightmost_is_q0": True, "counts": {"00": 9, "01": 1}},
                {"name": "b", "baseline": "idle", "rightmost_is_q0": True, "counts": {"01": 3, "10": 1, "00": 6}},
                {"name": "left", "baseline": None, "rightmost_is_q0": False, "counts": {"10": 2, "00": 8}},
            ],
            {
                "idle": {"read_one": [1, 0]},
                "b": {"read_one": [3, 1], "minus_baseline": [0.2, 0.1]},
                "left": {"read_one": [2, 0]},
            },
        ),
        (
            "shot_order",
            [halves("a", "j", ["10"] * 40 + ["00"] * 60 + ["10"] * 60 + ["00"] * 40)],
            {"j": {"tests": 1, "z": 2.828427125, "corrected_p": 0.004677734981, "counts_against_no_drift": True}},
        ),
    ]


def holds(expected: Any, got: Any) -> bool:
    """Every expected entry occurs in got; floats compare to 1e-9."""
    if isinstance(expected, dict):
        return all(key in got and holds(value, got[key]) for key, value in expected.items())
    if isinstance(expected, float):
        return math.isclose(expected, got, rel_tol=1e-9, abs_tol=1e-9)
    return bool(expected == got)


GATE_FIXTURES = (
    ("qubit[2] q\nX q[0]\nCNOT q[0], q[1]\n", "11"),
    ("qubit[2] q\nX q[0]\nH q[1]\nCZ q[0], q[1]\nH q[1]\n", "11"),
    ("qubit[2] q\nRx(3.14159265358979) q[1]\n", "10"),
    ("qubit[2] q\nRy(3.14159265358979) q[0]\nRz(0.7) q[0]\n", "01"),
    ("qubit[2] q\nX90 q[0]\nX90 q[0]\n", "01"),
    ("qubit[1] q\nX90 q[0]\nmX90 q[0]\n", "0"),
    ("qubit[1] q\nY90 q[0]\nH q[0]\n", "0"),
    ("qubit[1] q\nmY90 q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nH q[0]\nT q[0]\nT q[0]\nS q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nH q[0]\nTdag q[0]\nTdag q[0]\nSdag q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nH q[0]\nT q[0]\nTdag q[0]\nS q[0]\nSdag q[0]\nH q[0]\n", "0"),
    ("qubit[1] q\nmX90 q[0]\nS q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nmX90 q[0]\nT q[0]\nT q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nH q[0]\nZ q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nZ q[0]\n", "0"),
    ("qubit[1] q\nY q[0]\n", "1"),
    ("qubit[1] q\nH q[0]\nI q[0]\nH q[0]\n", "0"),
    ("qubit[1] q\nH q[0]\nRz(1.5707963267949) q[0]\nS q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nH q[0]\nRz(1.5707963267949) q[0]\nSdag q[0]\nH q[0]\n", "0"),
    ("qubit[1] q\nRx(1.5707963267949) q[0]\nmX90 q[0]\n", "0"),
    ("qubit[1] q\nRy(1.5707963267949) q[0]\nH q[0]\n", "0"),
    ("qubit[1] q\nH q[0]\nY q[0]\nH q[0]\n", "1"),
    ("qubit[1] q\nX q[0]\nI q[0]\n", "1"),
    ("qubit[2] q\nX q[0]\nX q[1]\nreset q[0]\n", "10"),
)
"""Circuits with one certain outcome, qubit 0 rightmost; together they use every gate of GATES."""


def check_fixtures() -> None:
    cases = fixtures()
    require({name for name, _, _ in cases} == set(ESTIMATORS), "an estimator without a hand fixture")
    for name, rows, expected in cases:
        require(holds(expected, ESTIMATORS[name](rows)), f"{name}: the hand fixture differs")
    for source, text in GATE_FIXTURES:
        got, _, probability, _ = ideal(source, True)
        require(got == text and probability > 1 - 1e-9, f"simulator: {source!r} gives {got}, not {text}")


def mutate(name: str, rows: list[Row]) -> list[Row]:
    """One count, clock reading or poll changed in the place the estimator NAME reads."""
    rows = copy.deepcopy(rows)
    row = next(
        r
        for r in rows
        if r.get("counts")
        or r.get("first")
        or r.get("billed_seconds")
        or r.get("polls")
        or r.get("mock")
        or r.get("duration_seconds")
    )
    if name == "shot_order":
        row["first"][0] = row["n_first"]
    elif name == "durations":
        row["billed_seconds"] += 1
        row["execution_seconds"] += 1
    elif name == "timing":
        row["polls"].append([row["polls"][-1][0] + 60, row["polls"][-1][1]])
    elif name in ("character_contrast", "character_arms"):
        for state in (state_of(0), state_of(row["omega"])):
            row["counts"][state] = row["counts"].get(state, 0) + (997 if state == state_of(0) else 1)
    elif name == "duration_spread":
        next(r for r in rows if r["state"] == "completed")["duration_seconds"] += 1
    elif name == "mock_against_hardware":
        row = rows[0]
        row["hardware"]["billed_seconds"] += 1
    elif name == "predecessor_endpoints":
        row = next(r for r in rows if r["role"] == "target")
        state = state_of(*(int(m) for m in row["minus"][0]))
        row["counts"][state] = row["counts"].get(state, 0) + 997
    else:
        if name == "homogeneity":
            row["first"]["mutated"] = 997
            return rows
        table = row["counts"]
        if name == "expected_fraction" or name == "read_one":
            flipped = "".join("1" if c == "0" else "0" for c in row["expected"])
            table[flipped] = table.get(flipped, 0) + 997
        elif name == "selector_terms":
            table["1" + "0" * 16] = table.get("1" + "0" * 16, 0) + 997
            flipped = "0" * 5 + "1" + "0" * 11
            table[flipped] = table.get(flipped, 0) + 997
        elif name == "marked_by_depth":
            row = next(r for r in rows if r.get("depth"))
            row["counts"]["101"] += 997
        elif name == "one_photon":
            table["0," * 11 + "0"] = table.get("0," * 11 + "0", 0) + 997
        else:
            state = max(sorted(table), key=table.__getitem__)
            table[state] += 997
    return rows


def self_test() -> None:
    check_fixtures()
    stored = json.loads(RECORD.read_text(encoding="utf-8"))
    checked: Counter[str] = Counter()
    records = list(stored["acquisitions"].values()) + [v for v in stored["cross"].values() if "tables" in v]
    for record in records:
        for name, table in record["estimator_tables"].items():
            rows = record["tables"][table]
            require(ESTIMATORS[name](rows) == record["estimates"][name], f"{name}: the stored estimate differs")
            if not any(
                r.get("counts")
                or r.get("first")
                or r.get("billed_seconds")
                or r.get("polls")
                or r.get("mock")
                or r.get("duration_seconds")
                for r in rows
            ):
                values = record["estimates"][name].values()
                require(all(set(v) == {"skipped"} for v in values), f"{name}: an estimate without data")
                continue
            changed = mutate(name, rows)
            require(ESTIMATORS[name](changed) != record["estimates"][name], f"{name}: a mutated record passes")
            checked[name] += 1
    identity = [np.eye(2, dtype=complex)]
    shifted = [np.eye(2, dtype=complex) + np.array([[1e-6, 0], [0, 0]])]
    require(unitary_distance(identity, identity) <= REPLAY_TOLERANCE, "equal unitaries read as different")
    require(unitary_distance(identity, shifted) > REPLAY_TOLERANCE, "a shifted unitary element passes")
    text, _, probability, _ = ideal("qubit[2] q\nX q[0]\nb = measure q\n", True)
    require(text == "01" and probability > 0.999, "bit order of the rightmost convention")
    require(ideal("qubit[2] q\nX q[0]\nb = measure q\n", False)[0] == "10", "bit order of the leftmost convention")
    require(wilson(50, 100)["ci95"] == [0.4038315304, 0.5961684696], "Wilson interval of 50 of 100")
    require(set(checked) == set(ESTIMATORS), f"estimators without a mutation: {sorted(set(ESTIMATORS) - set(checked))}")
    print(f"self-test: {sum(checked.values())} stored estimates of {len(checked)} estimators reject a mutation")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    text = serialize()
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check.read_text(encoding="utf-8") != text:
        print(f"{args.check}: differs from a fresh build", file=sys.stderr)
        return 1
    print(f"{args.check}: matches a fresh build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
