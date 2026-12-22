"""One qpu:ascella job that asks whether the serving mesh sets the outcomes of the postselected CZ gate.

docs/design/ascella-cz-one-job-case.md fixes the request and its readings. The gate, the eight truth-table settings and
the binding of returned iterations are those of scripts/ascella_cz_ensemble_case.py (imported as ens). The job holds 60
iterations: every setting under six new compilation seeds, and four anchors, the truth-table settings of the tomography
of 2026-11-09 under the seeds they had there, each three times, one anchor in every five iterations. The six seeds of a
setting read the change with the mesh, the repeats of an anchor read drift inside the job, and the anchors against
November read drift on one mesh over weeks.

--build writes cases.json, circuit.json and power.json; --check compares them with a rebuild and binds the request;
--admit PLAN refuses the live figures of a plan below the HOM floor or past the time cut;
--analyze RUN prints the preregistered readings of the collected run. Nothing here contacts the provider: the job goes
through scripts/qd_platform.py plan, submit and collect on the owner's approval.

Usage: "$PYTHON" scripts/ascella_cz_one_job_case.py (--build | --check | --admit PLAN | --analyze RUN)
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import ascella_cz_ensemble_case as ens  # noqa: E402
import ascella_cz_tomography_case as tomo  # noqa: E402
import billing_rule_v2  # noqa: E402
import qd_platform  # noqa: E402

import qd_records  # noqa: E402
from parallel import ordered_map  # noqa: E402

FAMILY = "ascella_cz_one_job"
CASE = ROOT / "results/quandela/cases" / FAMILY / "job-00"
DESIGN = "docs/design/ascella-cz-one-job-case.md"
DRAW = "docs/evidence/anu_qrng/draw-2026-12-22T211139Z.json"
ITERATIONS = 60
SEEDS = 6
# An anchor sits in the middle of every five settings, so a drift that peaks between two of them moves both kinds alike.
ANCHOR_SLOTS = tuple(range(2, ITERATIONS, 5))
REPEATS = 3
# The truth-table settings that the tomography of 2026-11-09 holds, with the job that ran each.
ANCHORS = {"in-0+-ZX": "job-00", "in-1+-ZX": "job-01", "in-+0-XZ": "job-00", "in-+1-XZ": "job-01"}
NOVEMBER = {
    "job-00": "results/quandela/runs/2026-11-09T174125Z-qpu_ascella-ascella_cz_tomography_reference-job-00",
    "job-01": "results/quandela/runs/2026-11-09T175201Z-qpu_ascella-ascella_cz_tomography_reference-job-01",
}
# An iteration took 3.07 s at 4,000 samples (2026-10-31) and 3.72 s at 27,583 on average (2026-11-09), so the line
# through both gives 3.62 s at 24,000. Shots scale with the samples from the cap of ascella_cz_ensemble.
SAMPLES = 24000
SCALE = SAMPLES // ens.SAMPLES_PER_ITERATION
SHOTS = SCALE * ens.JOB_SHOTS["job-00"]
EXPECTED_SECONDS = 217
ALPHA = 0.01
# The mesh reading needs two settings that reject and a scatter of the seeds, without the setting that scatters most, of
# at least this multiple of the scatter of the anchors. A change from iteration to iteration moves seeds and anchors
# alike, and one bad iteration moves one setting (power.json).
SCATTER_RATIO = 2.5
# The least stored HOM of a qpu:ascella submission is 86.54 %; below this floor the source carries too little
# interference.
HOM_FLOOR = 85.0
NOVEMBER_HOM = 88.42
# Changes of the correct fraction for the power study. "mesh" and "time" are normal spreads for each seed and for each
# iteration; 0.0176 and 0.0294 are the stored spreads for one mesh (docs/evidence/quandela/ascella-cz-designs).
# "straight" is the total of a line over the job, "wave" the amplitude and number of cycles, "spike" one iteration
# moved. "forecast" starts from 0.77 on the four interference settings and 0.98 on the others in place of one fraction,
# and "only_interference" keeps the mesh spread to those four. "interference" is an iteration spread on them alone (1.5
# points of HOM at 0.019 a point, the larger of two estimates), and "rail" the log-normal spread of the target rail's
# weight.
SCENARIOS: dict[str, dict[str, float]] = {
    "nothing changes": {},
    "mesh 0.018": {"mesh": 0.0176},
    "mesh 0.029": {"mesh": 0.0294},
    "mesh 0.029 and a straight change of 0.03": {"mesh": 0.0294, "straight": 0.03},
    "mesh 0.029 and iteration spread 0.010": {"mesh": 0.0294, "time": 0.01},
    "iteration spread 0.010": {"time": 0.01},
    "iteration spread 0.018": {"time": 0.0176},
    "iteration spread 0.029": {"time": 0.0294},
    "straight change of 0.03": {"straight": 0.03},
    "straight change of 0.06": {"straight": 0.06},
    "one wave of 0.03": {"wave": 0.03, "cycles": 1.0},
    "two waves of 0.025": {"wave": 0.025, "cycles": 2.0},
    "one iteration moved by 0.15": {"spike": 0.15},
    "mesh 0.018, fractions of the forecast": {"mesh": 0.0176, "forecast": 1.0},
    "mesh 0.029 on the interference settings alone": {"mesh": 0.0294, "forecast": 1.0, "only_interference": 1.0},
    "interference spread 0.029": {"interference": 0.0285},
    "rail weight spread 0.12": {"rail": 0.12},
}
POWER_DATASETS = 20000
CORRECT_FRACTION = 0.87
# The correct fraction of these four settings falls from 1 to 1/3 for distinguishable photons; the other four keep 1.
FORECAST_FRACTIONS = (0.77, 0.98)
INTERFERING = ("in-1+-ZX", "in-1--ZX", "in-+0-XZ", "in--0-XZ")
require = ens.require


@cache
def november() -> dict[str, dict[str, Any]]:
    """Seed, parameters, eligible outcomes and mesh digest of each anchor's setting on 2026-11-09."""
    found: dict[str, dict[str, Any]] = {}
    for job, run in NOVEMBER.items():
        settings = json.loads((ROOT / run / "cases.json").read_text(encoding="utf-8"))["settings"]
        entries = json.loads((ROOT / run / "results.json").read_text(encoding="utf-8"))["iterations"]
        for setting, entry in zip(settings, entries, strict=True):
            if ANCHORS.get(setting["name"]) != job:
                continue
            require(
                entry["iteration"]["compilation_seed"] == setting["compilation_seed"], f"{run}: entries out of order"
            )
            eligible = [0, 0, 0, 0]
            for key, count in entry["counts"].items():
                outcome = tomo.outcome_of([1 if n else 0 for n in tomo.parse_state(key)])
                if outcome is not None:
                    eligible[outcome] += count
            found[setting["name"]] = {
                "seed": setting["compilation_seed"],
                "circuit_params": setting["circuit_params"],
                "eligible": eligible,
                "digest": qd_platform.sha256_bytes(entry["result_fields"]["computed_circuit"].encode()),
            }
    require(set(found) == set(ANCHORS), "the tomography of 2026-11-09 lacks an anchor")
    return found


@cache
def draw_plan() -> dict[str, Any]:
    """(draw index, value) of every seed: nonzero values in index order, repeats and the anchor seeds skipped."""
    values = json.loads((ROOT / DRAW).read_text(encoding="utf-8"))["values"]
    taken = {row["seed"] for row in november().values()}
    usable: list[tuple[int, int]] = []
    for index, value in enumerate(values):
        if value != 0 and value not in taken:
            taken.add(value)
            usable.append((index, value))
    names = [row["name"] for row in ens.base_settings()]
    count = len(names) * SEEDS
    return {
        "seeds": {name: usable[k * SEEDS : (k + 1) * SEEDS] for k, name in enumerate(names)},
        "order": usable[count : 2 * count],
        "analysis": usable[2 * count],
        "power": usable[2 * count + 1],
    }


@cache
def schedule() -> tuple[dict[str, Any], ...]:
    """The 60 iterations in request order: six rounds of the eight settings, each round in drawn order with one new seed
    a setting, and an anchor at every slot of ANCHOR_SLOTS, the four in a rotated order each time."""
    plan, bases = draw_plan(), {row["name"]: row for row in ens.base_settings()}
    keys = iter(plan["order"])
    ensemble: list[dict[str, Any]] = []
    for s in range(SEEDS):
        members = [
            {
                **row,
                "name": f"{name}-s{s + 1}",
                "setting": name,
                "role": "ensemble",
                "seed_index": s + 1,
                "compilation_seed": plan["seeds"][name][s][1],
                "draw_index": plan["seeds"][name][s][0],
            }
            for name, row in bases.items()
        ]
        ensemble += ens.ranked(members, [next(keys) for _ in members])
    names = list(ANCHORS)
    anchors = [
        {
            **bases[name],
            "name": f"{name}-a{repeat}",
            "setting": name,
            "role": "anchor",
            "anchor_position": repeat,
            "compilation_seed": november()[name]["seed"],
        }
        for repeat in range(REPEATS)
        for name in names[repeat:] + names[:repeat]
    ]
    waiting, fixed = iter(ensemble), iter(anchors)
    rows = tuple(next(fixed) if k in ANCHOR_SLOTS else next(waiting) for k in range(ITERATIONS))
    require(len(ANCHOR_SLOTS) == len(anchors) and next(waiting, None) is None, "the slots do not match the settings")
    return rows


def job_reading(anchors: Mapping[str, float], ensemble: Mapping[str, float], ratio: float) -> str:
    """The reading of the job from the p-values of its anchor and mesh tests and the ratio of their scatters."""
    rejecting = sum(p <= ALPHA / len(ensemble) for p in ensemble.values())
    if rejecting >= 2 and ratio >= SCATTER_RATIO:
        return "the serving mesh sets the outcomes"
    if rejecting == 0 and min(anchors.values()) > ALPHA / len(anchors):
        return "no mesh dependence seen"
    return "undecided"


def scatter_ratio(seeds: Sequence[np.ndarray], anchors: Sequence[np.ndarray]) -> np.ndarray:
    """Pearson statistic for each degree of freedom of the seed tables, without the table that scatters most, over that
    of the anchor tables or 1, the value of pure counting, whichever is larger."""
    found = np.array([ens.pearson(table.astype(float)) for table in seeds])
    freedom = 3 * (seeds[0].shape[-2] - 1) * (len(seeds) - 1)
    drift = np.sum([ens.pearson(table.astype(float)) for table in anchors], axis=0)
    drift = drift / (3 * (anchors[0].shape[-2] - 1) * len(anchors))
    return np.asarray((found.sum(axis=0) - found.max(axis=0)) / freedom / np.maximum(1.0, drift))


def month_reading(name: str, digests: Sequence[str | None], p: float, hom: float | None) -> str:
    """What one anchor says about the weeks since November, on the mesh and near the photon quality of that day."""
    if set(digests) != {november()[name]["digest"]}:
        return "another mesh: no comparison"
    if hom is None or abs(hom - NOVEMBER_HOM) > ens.HOM_READING_POINTS:
        return "another photon quality: no comparison"
    return "moved on one mesh" if p <= ALPHA / len(ANCHORS) else "steady on one mesh"


def preregistered() -> dict[str, Any]:
    plan = draw_plan()
    seeds = {"kind": "replicate_seeds", "seeds_per_setting": SEEDS, "degrees_of_freedom": SEEDS - 1}
    return {
        "observable": "the outcome among the four eligible ones of each setting, as in ascella_cz_ensemble",
        "test": f"homogeneity of an R x 4 table of eligible outcomes, its p-value from {ens.MC_TABLES} tables "
        "drawn from the exact conditional null (observed row and column totals)",
        "drift_in_the_job": {
            "mesh_variance": {"kind": "anchors", "anchors": len(ANCHORS), "repeats_per_anchor": REPEATS},
            "rule": f"homogeneity over the three repeats of each anchor at {ALPHA} / {len(ANCHORS)}",
        },
        "mesh": {
            "mesh_variance": seeds,
            "rule": f"homogeneity over the six seeds of each setting at {ALPHA} / {len(ens.base_settings())}",
        },
        "ratio": {
            "mesh_variance": seeds,
            "rule": "Pearson statistic for each degree of freedom of the seeds, without the setting that "
            "scatters most, over the larger of 1 and the same figure of the anchors",
        },
        "weeks": {
            "mesh_variance": {"kind": "anchors", "anchors": len(ANCHORS), "repeats_per_anchor": REPEATS},
            "rule": f"homogeneity of each anchor's pooled repeats against its counts of 2026-11-09 at {ALPHA} / "
            f"{len(ANCHORS)}, only on the computed_circuit of that day and within {ens.HOM_READING_POINTS:g} "
            f"point of its HOM, {NOVEMBER_HOM} %",
        },
        "readings": {
            "the serving mesh sets the outcomes": f"at least two settings reject and the ratio is "
            f"{SCATTER_RATIO:g} or more",
            "no mesh dependence seen": "no setting and no anchor rejects",
            "undecided": "any other pattern, an anchor that returns more than one mesh, a job that does not "
            f"complete, or an iteration with fewer than {ens.MIN_ELIGIBLE} eligible events",
        },
        "scores": f"mean over the six seed indices of the rate-weighted score of each table, with a two-sided "
        f"{ens.SCORE_LEVEL} Student-t interval on 5 degrees of freedom; reported beside the reading",
        "hom": f"the job is submitted at a HOM of {HOM_FLOOR:g} % or more; the floor of 90 % is lifted for this case",
        "monte_carlo_seed": {"draw": DRAW, "index": plan["analysis"][0]},
    }


def power_item(item: tuple[Mapping[str, float], np.random.SeedSequence]) -> dict[str, str]:
    """Shares of the readings over synthetic jobs of one scenario; the tests use the chi-square limit of their null."""
    from scipy.stats import chi2

    change, stream = item
    generator = np.random.default_rng(stream)
    forecast = json.loads((ens.FAMILY_DIR / ens.FORECAST).read_text(encoding="utf-8"))["expected_by_setting"]
    rows = schedule()
    size = (POWER_DATASETS, ITERATIONS)
    clock = np.arange(ITERATIONS) / (ITERATIONS - 1)
    seeded = np.array([row["role"] == "ensemble" for row in rows])
    interferes = np.array([row["setting"] in INTERFERING for row in rows])
    correct = np.full(size, CORRECT_FRACTION) + change.get("straight", 0.0) * (clock - 0.5)
    correct += change.get("wave", 0.0) * np.sin(2 * np.pi * change.get("cycles", 0.0) * clock)
    correct += generator.normal(0, change.get("time", 0.0), size)
    if change.get("forecast"):
        correct += np.where(interferes, FORECAST_FRACTIONS[0], FORECAST_FRACTIONS[1]) - CORRECT_FRACTION
    moved = seeded & interferes if change.get("only_interference") else seeded
    correct += generator.normal(0, change.get("mesh", 0.0), size) * moved
    correct += generator.normal(0, change.get("interference", 0.0), size) * interferes
    correct[np.arange(POWER_DATASETS), generator.integers(ITERATIONS, size=POWER_DATASETS)] -= change.get("spike", 0.0)
    correct = np.clip(correct, 0.0, 1.0)
    laws = np.stack([correct, *[(1 - correct) / 3] * 3], axis=-1)
    places = {name: ens.correct_outcome(row) for name, row in ((r["setting"], r) for r in rows)}
    laws = np.stack([np.roll(laws[:, k], places[row["setting"]], axis=-1) for k, row in enumerate(rows)], axis=1)
    laws[..., 1::2] *= np.exp(generator.normal(0, change.get("rail", 0.0), size))[..., None]
    laws /= laws.sum(axis=-1, keepdims=True)
    events = [round(SCALE * forecast[row["setting"]]["eligible_events_per_iteration"]) for row in rows]
    counts = generator.multinomial(np.array(events), laws)
    groups: dict[str, dict[str, list[int]]] = {"anchor": {}, "ensemble": {}}
    for position, row in enumerate(rows):
        groups[row["role"]].setdefault(row["setting"], []).append(position)
    tables = {role: [counts[:, places_of] for places_of in found.values()] for role, found in groups.items()}
    rejects = {
        role: np.sum(
            [ens.pearson(t.astype(float)) > chi2.isf(ALPHA / len(ts), 3 * (t.shape[-2] - 1)) for t in ts], axis=0
        )
        for role, ts in tables.items()
    }
    mesh = (rejects["ensemble"] >= 2) & (scatter_ratio(tables["ensemble"], tables["anchor"]) >= SCATTER_RATIO)
    none = (rejects["ensemble"] == 0) & (rejects["anchor"] == 0)
    return {
        "mesh_sets_the_outcomes": f"{np.mean(mesh):.3f}",
        "no_dependence_seen": f"{np.mean(none):.3f}",
        "undecided": f"{np.mean(~mesh & ~none):.3f}",
    }


def power() -> dict[str, Any]:
    """How often the job gives each reading in each scenario."""
    streams = np.random.SeedSequence(draw_plan()["power"][1]).spawn(len(SCENARIOS))
    shares = ordered_map(power_item, list(zip(SCENARIOS.values(), streams, strict=True)), min_items=1)
    return {
        "schema": "ascella-cz-one-job-power-v2",
        "model": f"correct fraction {CORRECT_FRACTION} before the changes, the rest shared equally by the three wrong "
        "outcomes; events a setting from the forecast of ascella_cz_ensemble at six times its samples",
        "datasets": POWER_DATASETS,
        "scenarios": [
            {"scenario": name, "change": {k: f"{v:g}" for k, v in change.items()}, "readings": share}
            for (name, change), share in zip(SCENARIOS.items(), shares, strict=True)
        ],
    }


def documents() -> dict[str, bytes]:
    built = ordered_map(ens.build_setting, list(enumerate(schedule())), min_items=1)
    require(all(mesh == built[0][0] for mesh, _ in built), "the settings need more than one template mesh")
    settings = [setting for _, setting in built]
    for setting in settings:
        if setting["role"] == "anchor":
            require(
                setting["circuit_params"] == november()[setting["setting"]]["circuit_params"],
                f"{setting['name']}: the parameters differ from those of 2026-11-09",
            )
    circuit = {**built[0][0], "modes": tomo.MODES, "input_state": tomo.source_state()}
    circuit_bytes = (json.dumps(circuit, indent=1) + "\n").encode()
    manifest = {
        "schema": "qd-hypercomplex-cases-v1",
        "family": FAMILY,
        "job": "job-00",
        "platforms": [ens.PLATFORM],
        "command": "sample_count",
        "gate_form": "template",
        "iterations": ITERATIONS,
        "min_detected_photons": tomo.MIN_CLICKS,
        "max_samples": SAMPLES * ITERATIONS,
        "max_shots": SHOTS * ITERATIONS,
        "max_duration": ens.MAX_DURATION,
        "max_credits": round(ens.PER_JOB_CREDITS + ens.PRICE_PER_SHOT * SHOTS, 6),
        "mitigations": [],
        "output_modes": tomo.MODES,
        "logical_modes": list(range(tomo.WINDOW)),
        "layout": {"logical": ["c0", "c1", "t0", "t1", "h0", "h1"], "chip_modes": list(range(tomo.WINDOW))},
        "eligibility": "exactly two threshold clicks across all twelve returned modes, one on a control rail "
        "(modes 0, 1) and one on a target rail (modes 2, 3)",
        "outcomes": {"order": ["00", "01", "10", "11"], "meaning": "control rail then target rail of the click"},
        "design": DESIGN,
        "settings": settings,
        "circuit": {"file": "circuit.json", "sha256": qd_platform.sha256_bytes(circuit_bytes)},
        "compilation_seeds": {
            "draw": DRAW,
            "indices": [s["draw_index"] for s in settings if s["role"] == "ensemble"],
            "order_key_indices": [index for index, _ in draw_plan()["order"]],
            "rule": "nonzero draw values in index order, repeats and anchor seeds skipped: 6 seeds a setting in "
            "setting order, 48 order keys, the analysis seed, the power seed; an anchor keeps its seed of 2026-11-09",
        },
        "billing": billing_rule_v2.RULE,
        "preregistered": preregistered(),
    }
    return {
        "cases.json": (json.dumps(manifest, indent=1) + "\n").encode(),
        "circuit.json": circuit_bytes,
        "power.json": (json.dumps(power(), indent=1) + "\n").encode(),
    }


def check() -> None:
    for name, data in documents().items():
        require((CASE / name).read_bytes() == data, f"{name} differs from the builder's bytes")
    manifest, circuit, _ = qd_platform.load_case(CASE)
    experiment, settings = qd_platform.template_experiment(manifest, circuit)
    require(experiment is not None and len(settings) == ITERATIONS, "the template did not bind")
    refusal = qd_platform.scatter_check_refusal(
        manifest, qd_platform.sha256_bytes((CASE / "cases.json").read_bytes()), ens.PLATFORM
    )
    require(refusal is None, str(refusal))
    figures = tomo.perf_figures(ens.read_perfs())
    worst = worst_seconds(figures["transmittance"], figures["clock_mhz"])
    require(worst <= ens.MAX_DURATION, f"every iteration at its cap takes {worst:.0f} s")
    print(f"{FAMILY}: {ITERATIONS} iterations bound, {EXPECTED_SECONDS} s expected, {worst:.0f} s at the shot cap")


def worst_seconds(transmittance: float, clock_mhz: float) -> float:
    """Seconds of the job when every iteration runs to its shot cap."""
    rate = clock_mhz * 1e6 * (1.0 - (1.0 - transmittance) ** 2)
    return tomo.ITERATION_SECONDS * ITERATIONS + SHOTS * ITERATIONS / rate


def admit(perfs: Mapping[str, Any]) -> str:
    """Refuse the live figures of a plan below the HOM floor or at a transmittance whose shot cap passes the cut."""
    figures = tomo.perf_figures(dict(perfs))
    hom, transmittance = 100 * figures["hom"], figures["transmittance"]
    require(hom >= HOM_FLOOR, f"the HOM reads {hom:.2f} %, below the floor of {HOM_FLOOR:g} %")
    worst = worst_seconds(transmittance, figures["clock_mhz"])
    require(worst <= ens.MAX_DURATION, f"the shot cap takes {worst:.0f} s at a transmittance of {transmittance:.2%}")
    return f"admitted: HOM {hom:.2f} %, {worst:.0f} s at the shot cap"


def summarize(
    tallies: Sequence[Mapping[str, Any]], missing: int, status: str | None, hom: float | None
) -> dict[str, Any]:
    """The preregistered readings from the tallies of one run in request order."""
    counts = [sum(t["eligible"]) for t in tallies]
    if status != "completed" or missing or len(tallies) != ITERATIONS or min(counts) < ens.MIN_ELIGIBLE:
        return {"reading": "undecided: incomplete", "status": status, "iterations": len(tallies)}
    groups = {name: [t for t in tallies if t["role"] == "anchor" and t["setting"] == name] for name in ANCHORS}
    meshes = {name: [t["digest"] for t in members] for name, members in groups.items()}
    if any(None in m or len(set(m)) != 1 for m in meshes.values()):
        return {"reading": "undecided: an anchor returned more than one mesh", "anchor_meshes": meshes}
    seeds = {
        row["name"]: sorted(
            (t for t in tallies if t["role"] == "ensemble" and t["setting"] == row["name"]),
            key=lambda t: t["seed_index"],
        )
        for row in ens.base_settings()
    }
    tables = [np.array([t["eligible"] for t in m]) for m in (*groups.values(), *seeds.values())]
    tables += [
        np.array([np.sum([t["eligible"] for t in m], axis=0), november()[name]["eligible"]])
        for name, m in groups.items()
    ]
    streams = np.random.SeedSequence(draw_plan()["analysis"][1]).spawn(len(tables))
    items = [(table, np.random.default_rng(s)) for table, s in zip(tables, streams, strict=True)]
    p = [r["p"] for r in ordered_map(ens.homogeneity_item, items, min_items=1)]
    drift = dict(zip(groups, p, strict=False))
    mesh = dict(zip(seeds, p[len(groups) :], strict=False))
    weeks = dict(zip(groups, p[len(groups) + len(seeds) :], strict=True))
    scores = {}
    for table, inputs in ens.TABLES.items():
        values = []
        for s in range(SEEDS):
            members = [seeds[f"in-{a}{b}-{table}"][s] for a, b in inputs]
            correct = np.array([t["eligible"][t["correct_outcome"]] for t in members])
            arrays = ens.tally_arrays(members)
            values.append(ens.table_scores(correct, arrays["eligible"].sum(axis=1), arrays["shots"])[0])
        scores[table] = ens.mean_interval(values)
    ratio = float(scatter_ratio(tables[len(groups) : len(groups) + len(seeds)], tables[: len(groups)]))
    return {
        "reading": job_reading(drift, mesh, ratio),
        "scatter_ratio": ratio,
        "drift_p": drift,
        "mesh_p": mesh,
        "weeks": {
            name: {"p": weeks[name], "reading": month_reading(name, meshes[name], weeks[name], hom)} for name in weeks
        },
        "scores": scores,
    }


def analyze(run: Path) -> dict[str, Any]:
    record = qd_records.read_run(run)
    wanted = qd_platform.sha256_bytes((CASE / "cases.json").read_bytes())
    require(record.cases_sha256 == wanted, f"{run}: not a run of {FAMILY}")
    entries = record.collected.get("iterations") or []
    tallies, missing = ens.bind_entries(str(run), record.manifest["settings"], entries)
    perfs = record.submission.get("perfs_at_plan") or {}
    hom = perfs.get("HOM (%)")
    return {**summarize(tallies, missing, ens.run_status(record.collected), hom), "hom_percent": hom}


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--admit", type=Path, metavar="PLAN", help="hold the saved output of qd_platform.py plan")
    mode.add_argument("--analyze", type=Path, metavar="RUN")
    args = parser.parse_args()
    if args.analyze:
        print(json.dumps(analyze(args.analyze), indent=1))
        return
    if args.admit:
        plan = json.loads(args.admit.read_text(encoding="utf-8"))
        wanted = qd_platform.sha256_bytes((CASE / "cases.json").read_bytes())
        require(plan["cases_sha256"] == wanted, "the plan is of another case")
        print(admit(plan["perfs_at_plan"]))
        return
    if args.build:
        CASE.mkdir(parents=True, exist_ok=True)
        for name, data in documents().items():
            (CASE / name).write_bytes(data)
    check()


if __name__ == "__main__":
    main()
