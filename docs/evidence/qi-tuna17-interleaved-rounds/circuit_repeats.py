"""Repeated byte-identical circuits of the interleaved Tuna-17 series, and the size of a bracketed drive-context test.

Post hoc and descriptive: the split was written after the crosstalk flags were read, and it decides nothing about the
registered verdicts. The crosstalk arm flags a class-minus-all contrast against binomial variance plus a job-level
sigma taken from readout anchors, which hold no ladder. Two batches of that arm (the q1/q2 pair and the 128-pulse
condition) each hold the same all-17-driven 128-pulse circuit, byte for byte, 78 s apart. Their difference on each
qubit holds the job-to-job scatter of a driven circuit and no change of drive, but both jobs ran third in their batch
after different circuits, so elapsed time and job history stay confounded. No retained batch repeats a driven circuit
inside one batch.

Blocks of the record.
  ladder_repeat: per qubit the two readings, their difference and its registered contrast z.
  delay_repeats: per interleaved multiplier the root mean square over qubits of the differences between rounds.
  flags_against_repeat: every flagged 128-pulse contrast beside the repeat difference of the same qubit.
  sizing: power of a design of BATCHES batches per condition and class, each batch holding two jobs of one drive context
    and one of the other. Per batch the statistic is the class reading minus the all-17 reading (the mean of the two
    adjacent differences when the single job runs in the middle, the adjacent difference otherwise); per flag a
    one-sided t test on BATCHES values with the retained sign, at FAMILY_LEVEL over the flags of the four conditions.
    The scatter is an assumption bracketed by two models fitted to the 78 s repeat: a random walk scaled to the job
    spacing, and independent job offsets. Both apply the 128-pulse scatter to every condition, half the batches are
    taken as bracketed, and the shot term uses a population of 0.5.

Usage: python3 docs/evidence/qi-tuna17-interleaved-rounds/circuit_repeats.py OUT.json
"""

from __future__ import annotations

import datetime
import json
import math
import sys
from pathlib import Path
from typing import Any

from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import qi_tuna17_interleaved_cases as case  # noqa: E402

from parallel import ordered_map  # noqa: E402

RUNS = "results/quantum_inspire/runs"
SERIES = "2026-11-19T1735Z-t17-characterization_interleaved_tuna_17"
ANALYSIS = "results/quantum_inspire/characterization_interleaved_tuna_17_analysis.json"
LADDER = "xt-x90-128-all.cq"
CONDITIONS = ("x90-128", "x90-256", "t1-250", "t1-1000")
CLASSES = 2
BATCHES = 8
JOBS_PER_BATCH = 3
SHOTS = 2048
FAMILY_LEVEL = 0.05
JOB_SPACING_SECONDS = 8.0


def rms(values: list[float]) -> float:
    return math.sqrt(math.fsum(v * v for v in values) / len(values))


def read(pattern: str, count: int) -> list[dict[str, Any]]:
    runs = sorted((ROOT / RUNS).glob(f"{SERIES}-{pattern}"))
    if len(runs) != count:
        raise SystemExit(f"want {count} runs of {pattern}, found {len(runs)}")
    return case.read_batches(runs)


def start(batch: dict[str, Any], name: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(batch["started"][name])


def ladder_repeat(crosstalk: list[dict[str, Any]], sigmas: dict[int, float]) -> dict[str, Any]:
    pair = sorted((b for b in crosstalk if LADDER in b["rows"]), key=lambda b: start(b, LADDER))
    if len(pair) != 2:
        raise SystemExit(f"want two batches with {LADDER}, found {len(pair)}")
    first, second = pair
    texts = {(ROOT / RUNS / b["run"] / LADDER).read_bytes() for b in pair}
    if len(texts) != 1:
        raise SystemExit("the two ladder circuits differ")
    rows = []
    for qubit in range(first["nqubits"]):
        a, b = first["p1"][LADDER][qubit], second["p1"][LADDER][qubit]
        z = case.contrast_z(a, b, first["shots"], sigmas[qubit])
        rows.append({"qubit": qubit, "first": a, "second": b, "difference": a - b, "z": round(z, 6)})
    binomial = math.fsum(
        case.base.binomial_variance(r["first"], first["shots"])
        + case.base.binomial_variance(r["second"], first["shots"])
        for r in rows
    )
    differences = [r["difference"] for r in rows]
    return {
        "circuit": LADDER,
        "runs": [first["run"], second["run"]],
        "seconds_apart": round((start(second, LADDER) - start(first, LADDER)).total_seconds(), 1),
        "rows": rows,
        "above_flag_z": sum(abs(r["z"]) > case.FLAG_Z for r in rows),
        "rms_difference": round(rms(differences), 6),
        "scatter_variance": round((math.fsum(d * d for d in differences) - binomial) / len(rows), 8),
    }


def delay_row(item: tuple[str, list[dict[str, Any]]]) -> dict[str, Any]:
    name, batches = item
    ordered = sorted(batches, key=lambda b: start(b, name))
    out = []
    for a, b in zip(ordered, ordered[1:], strict=False):
        out.append(
            {
                "seconds_apart": round((start(b, name) - start(a, name)).total_seconds(), 1),
                "rms_difference": round(rms([x - y for x, y in zip(a["p1"][name], b["p1"][name], strict=True)]), 6),
            }
        )
    return {"circuit": name, "steps": out}


def delay_repeats(interleaved: list[dict[str, Any]]) -> list[dict[str, Any]]:
    names = sorted({n for b in interleaved for n in b["rows"] if not n.startswith(("readout-0", "t1-0-"))})
    return ordered_map(delay_row, [(n, [b for b in interleaved if n in b["rows"]]) for n in names])


def flags_against_repeat(
    crosstalk: list[dict[str, Any]], analysis: dict[str, Any], repeat: dict[str, Any]
) -> list[dict[str, Any]]:
    """Raw P(1) contrasts, on the scale of the repeat difference."""
    moved = {r["qubit"]: abs(r["difference"]) for r in repeat["rows"]}
    ladder = next(b for b in crosstalk if b["meta"].get("unit") == "x90-128")["p1"]
    rows = [
        {
            "qubit": r["qubit"],
            "context": r["context"],
            "contrast": ladder[f"xt-x90-128-{r['context']}.cq"][r["qubit"]] - ladder[LADDER][r["qubit"]],
        }
        for r in analysis["rows"]
        if r["unit"] == "x90-128" and r["flagged"]
    ]
    rows += [
        {"qubit": r["qubit"], "context": "alone", "contrast": r["alone"] - r["all_driven"]}
        for r in analysis["pair"]
        if r.get("flagged")
    ]
    for row in rows:
        row["contrast"] = round(row["contrast"], 6)
        row["repeat_difference"] = round(moved[row["qubit"]], 6)
        row["inside_repeat"] = abs(row["contrast"]) <= moved[row["qubit"]]
    return sorted(rows, key=lambda r: (r["qubit"], r["context"]))


def out_of_order(batches: list[dict[str, Any]]) -> int:
    """Batches whose executed starts do not follow the listed circuit order."""
    listed = [[start(b, name) for name in b["rows"]] for b in batches]
    return sum(starts != sorted(starts) for starts in listed)


def power(effect: float, sd: float, critical: float) -> float:
    return float(stats.nct.sf(critical, BATCHES - 1, effect * math.sqrt(BATCHES) / sd))


def sizing(analysis: dict[str, Any], repeat: dict[str, Any]) -> dict[str, Any]:
    flags = [r for r in analysis["rows"] if r["flagged"] and r["unit"] in CONDITIONS]
    critical = float(stats.t.isf(FAMILY_LEVEL / len(flags), BATCHES - 1))
    scatter = repeat["scatter_variance"]
    shot = 0.25 / SHOTS
    step = scatter * JOB_SPACING_SECONDS / repeat["seconds_apart"]
    offset = scatter / 2
    deviations = {
        "random_walk": math.sqrt((step / 2 + step) / 2 + 1.75 * shot),
        "independent_offsets": math.sqrt(1.75 * offset + 1.75 * shot),
    }
    rows = [
        {
            "unit": r["unit"],
            "context": r["context"],
            "qubit": r["qubit"],
            "retained": round(r["half_value"] - r["all_value"], 6),
            **{
                f"power_{model}": round(power(abs(r["half_value"] - r["all_value"]), sd, critical), 4)
                for model, sd in deviations.items()
            },
        }
        for r in flags
    ]
    batches = len(CONDITIONS) * CLASSES * BATCHES
    jobs = batches * JOBS_PER_BATCH
    waits = {"t1-250": 250, "t1-1000": 1000}
    seconds = sum(
        CLASSES
        * BATCHES
        * JOBS_PER_BATCH
        * (case.JOB_SECONDS + SHOTS * (case.SHOT_SECONDS + waits.get(unit, 0) * case.CYCLE_SECONDS))
        for unit in CONDITIONS
    )
    return {
        "conditions": list(CONDITIONS),
        "batches_per_condition_and_class": BATCHES,
        "batches": batches,
        "jobs": jobs,
        "shots_per_job": SHOTS,
        "shots": jobs * SHOTS,
        "expected_execution_seconds": round(seconds, 1),
        "flags": len(flags),
        "critical_t": round(critical, 6),
        "batch_sd": {k: round(v, 6) for k, v in deviations.items()},
        "effect_at_power_0.8": {
            model: next(e / 1000 for e in range(1, 1000) if power(e / 1000, sd, critical) >= 0.8)
            for model, sd in deviations.items()
        },
        "flags_with_power_0.8": {model: sum(r[f"power_{model}"] >= 0.8 for r in rows) for model in deviations},
        "rows": rows,
    }


def main(out: Path) -> None:
    analysis = json.loads((ROOT / ANALYSIS).read_text(encoding="utf-8"))["crosstalk"]
    sigmas = {r["qubit"]: r["sigma"] for r in analysis["pooled"]["flag_sigma_by_qubit"]}
    crosstalk = read("crosstalk-batch-*", 8)
    repeat = ladder_repeat(crosstalk, sigmas)
    record = {
        "schema": "qi-tuna17-circuit-repeats-v1",
        "ladder_repeat": repeat,
        "delay_repeats": delay_repeats(read("interleaved_t1-batch-*", 18)),
        "flags_against_repeat": flags_against_repeat(crosstalk, analysis, repeat),
        "crosstalk_batches_out_of_listed_order": out_of_order(crosstalk),
        "sizing": sizing(analysis, repeat),
    }
    out.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
