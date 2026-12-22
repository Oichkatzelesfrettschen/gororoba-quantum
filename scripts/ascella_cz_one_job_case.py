"""One qpu:ascella job that asks whether the serving mesh sets the outcomes of the postselected CZ gate.

docs/design/ascella-cz-one-job-case.md fixes the request and its readings. The gate, the eight truth-table settings and
the binding of returned iterations are those of scripts/ascella_cz_ensemble_case.py (imported as ens). The job holds 60
iterations: every setting under six new compilation seeds, and four anchors, the truth-table settings of the tomography
of 2026-11-09 under the seeds they had there, each at three positions. The six seeds of a setting read the change with
the mesh, the three positions of an anchor read drift inside the job, and the anchors against November read drift on
one mesh over weeks.

--build writes cases.json, circuit.json and power.json; --check compares them with a rebuild and binds the request;
--analyze RUN prints the preregistered readings of the collected run. Nothing here contacts the provider: the job goes
through scripts/qd_platform.py plan, submit and collect on the owner's approval.

Usage: "$PYTHON" scripts/ascella_cz_one_job_case.py (--build | --check | --analyze RUN)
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
SEEDS_PER_SEGMENT = 3
ANCHOR_STARTS = (0, 28, 56)
# The truth-table settings that the tomography of 2026-11-09 holds, with the job that ran each.
ANCHORS = {"in-0+-ZX": "job-00", "in-1+-ZX": "job-01", "in-+0-XZ": "job-00", "in-+1-XZ": "job-01"}
NOVEMBER = {
    "job-00": "results/quandela/runs/2026-11-09T174125Z-qpu_ascella-ascella_cz_tomography_reference-job-00",
    "job-01": "results/quandela/runs/2026-11-09T175201Z-qpu_ascella-ascella_cz_tomography_reference-job-01",
}
# An iteration took 3.07 s at 4,000 samples (2026-10-31) and 3.72 s at 27,583 on average (2026-11-09), so the line
# through both gives 3.40 s at 16,000. Shots scale with the samples from the cap of ascella_cz_ensemble.
SAMPLES = 16000
SCALE = SAMPLES // ens.SAMPLES_PER_ITERATION
SHOTS = SCALE * ens.JOB_SHOTS["job-00"]
EXPECTED_SECONDS = 204
ALPHA = 0.01
# The mesh reading also needs the scatter of the seeds to exceed this multiple of the scatter of the anchors, since a
# change from iteration to iteration moves both alike and four anchors can miss it (power.json, "changes_in_time").
SCATTER_RATIO = 2.5
# Spreads of the correct fraction for one mesh: the 12 stored settings with one ideal outcome and the four of the truth
# tables (docs/evidence/quandela/ascella-cz-designs/result.json).
MESH_SPREADS = (0.0176, 0.0294)
TIME_SPREADS = (0.01, 0.0176, 0.0294)
TOTAL_CHANGES = (0.03, 0.06)
POWER_DATASETS = 20000
CORRECT_FRACTION = 0.87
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
    """The 60 iterations in request order. Each segment between two anchor blocks holds three seeds of every setting."""
    plan, bases = draw_plan(), {row["name"]: row for row in ens.base_settings()}
    keys = iter(plan["order"])
    rows: list[dict[str, Any]] = []
    for position, _ in enumerate(ANCHOR_STARTS):
        for name in ANCHORS:
            rows.append(
                {
                    **bases[name],
                    "name": f"{name}-a{position}",
                    "setting": name,
                    "role": "anchor",
                    "anchor_position": position,
                    "compilation_seed": november()[name]["seed"],
                }
            )
        if position == len(ANCHOR_STARTS) - 1:
            break
        members = []
        for name, row in bases.items():
            for s in range(position * SEEDS_PER_SEGMENT, (position + 1) * SEEDS_PER_SEGMENT):
                index, seed = plan["seeds"][name][s]
                members.append(
                    {
                        **row,
                        "name": f"{name}-s{s + 1}",
                        "setting": name,
                        "role": "ensemble",
                        "seed_index": s + 1,
                        "segment": position,
                        "compilation_seed": seed,
                        "draw_index": index,
                    }
                )
        rows += ens.ranked(members, [next(keys) for _ in members])
    require(len(rows) == ITERATIONS, f"{len(rows)} iterations")
    require(all(rows[start]["role"] == "anchor" for start in ANCHOR_STARTS), "an anchor block is out of place")
    return tuple(rows)


def job_reading(anchors: Mapping[str, float], ensemble: Mapping[str, float], ratio: float) -> str:
    """The reading of the job from the p-values of its anchor and mesh tests and the ratio of their scatters."""
    if min(anchors.values()) <= ALPHA / len(anchors):
        return "undecided: the chip moved inside the job"
    if min(ensemble.values()) > ALPHA / len(ensemble):
        return "no mesh dependence seen"
    return "the serving mesh sets the outcomes" if ratio >= SCATTER_RATIO else "undecided: the anchors scatter as much"


def scatter_ratio(seeds: Sequence[np.ndarray], anchors: Sequence[np.ndarray]) -> np.ndarray:
    """Pearson statistic for each degree of freedom of the seed tables over that of the anchor tables."""

    def scatter(tables: Sequence[np.ndarray]) -> np.ndarray:
        freedom = sum(3 * (table.shape[-2] - 1) for table in tables)
        return np.asarray(np.sum([ens.pearson(table.astype(float)) for table in tables], axis=0) / freedom)

    with np.errstate(divide="ignore", invalid="ignore"):
        return np.asarray(scatter(seeds) / scatter(anchors))


def month_reading(name: str, digests: Sequence[str | None], p: float) -> str:
    """What one anchor says about the weeks since November; only the mesh of November can say it."""
    if set(digests) != {november()[name]["digest"]}:
        return "another mesh: no comparison"
    return "moved on one mesh" if p <= ALPHA / len(ANCHORS) else "steady on one mesh"


def preregistered() -> dict[str, Any]:
    plan = draw_plan()
    return {
        "observable": "the outcome among the four eligible ones of each setting, as in ascella_cz_ensemble",
        "mesh_variance": {"kind": "replicate_seeds", "seeds_per_setting": SEEDS, "degrees_of_freedom": SEEDS - 1},
        "test": f"Monte Carlo homogeneity of an R x 4 table of eligible outcomes ({ens.MC_TABLES} tables with the "
        "observed totals, the exact conditional null)",
        "drift_in_the_job": f"per anchor, its three positions at {ALPHA} / {len(ANCHORS)}",
        "mesh": f"per setting, its six seeds at {ALPHA} / {len(ens.base_settings())}",
        "scatter_ratio": "summed Pearson statistic over its degrees of freedom, 120 for the seeds and 24 for the "
        "anchors",
        "weeks": f"per anchor, its pooled positions against its counts of 2026-11-09 at {ALPHA} / {len(ANCHORS)}, only "
        "when all three positions return the computed_circuit of that day",
        "readings": {
            "the serving mesh sets the outcomes": "every anchor is steady, at least one setting rejects, and "
            f"the scatter of the seeds is at least {SCATTER_RATIO:g} times that of the anchors",
            "no mesh dependence seen": "every anchor is steady and no setting rejects; power.json states what the job "
            "could have seen",
            "undecided": "an anchor rejects, the scatter ratio is smaller, an anchor returns more than one mesh, "
            f"the job does not complete, or an iteration holds fewer than {ens.MIN_ELIGIBLE} eligible events",
        },
        "scores": f"mean over the six seed indices of the rate-weighted score of each table, with a two-sided "
        f"{ens.SCORE_LEVEL} Student-t interval on 5 degrees of freedom; reported beside the reading",
        "hom": "recorded at the plan and compared with 88.42 % of 2026-11-09; no HOM floor holds this case, since "
        "every deciding comparison lies inside one job",
        "monte_carlo_seed": {"draw": DRAW, "index": plan["analysis"][0]},
    }


def power_item(item: tuple[float, float, float, np.random.SeedSequence]) -> dict[str, str]:
    """Shares of the readings over synthetic jobs: the correct fraction of an iteration changes with its mesh and from
    iteration to iteration by normal spreads, and by a straight line of a given total over the job. The tests use the
    chi-square limit of their null law."""
    from scipy.stats import chi2

    mesh, time, total, stream = item
    generator = np.random.default_rng(stream)
    forecast = json.loads((ens.FAMILY_DIR / ens.FORECAST).read_text(encoding="utf-8"))["expected_by_setting"]
    groups: dict[tuple[str, str], list[int]] = {}
    for position, row in enumerate(schedule()):
        groups.setdefault((row["role"], row["setting"]), []).append(position)
    tables: dict[str, list[np.ndarray]] = {"anchor": [], "ensemble": []}
    for (role, name), positions in groups.items():
        shape = (POWER_DATASETS, len(positions))
        correct = CORRECT_FRACTION + total * (np.array(positions) / (ITERATIONS - 1) - 0.5)
        correct = correct + generator.normal(0, time, shape)
        if role == "ensemble":
            correct = correct + generator.normal(0, mesh, shape)
        correct = np.clip(correct, 0.0, 1.0)
        laws = np.stack([correct, *[(1 - correct) / 3] * 3], axis=-1)
        events = round(SCALE * forecast[name]["eligible_events_per_iteration"])
        tables[role].append(generator.multinomial(events, laws))
    rejects = {
        role: np.any(
            [ens.pearson(t.astype(float)) > chi2.isf(ALPHA / len(ts), 3 * (t.shape[-2] - 1)) for t in ts], axis=0
        )
        for role, ts in tables.items()
    }
    ratio = scatter_ratio(tables["ensemble"], tables["anchor"])
    seen = ~rejects["anchor"] & rejects["ensemble"]
    return {
        "mesh_sets_the_outcomes": f"{np.mean(seen & (ratio >= SCATTER_RATIO)):.3f}",
        "no_dependence_seen": f"{np.mean(~rejects['anchor'] & ~rejects['ensemble']):.3f}",
        "undecided": f"{np.mean(rejects['anchor'] | (seen & (ratio < SCATTER_RATIO))):.3f}",
    }


def power() -> dict[str, Any]:
    """How often the job gives each reading when the mesh, the time or neither changes the correct fraction."""
    grid = [(0.0, 0.0, 0.0), *((s, 0.0, 0.0) for s in MESH_SPREADS)]
    grid += [(0.0, s, 0.0) for s in TIME_SPREADS] + [(0.0, 0.0, t) for t in TOTAL_CHANGES]
    streams = np.random.SeedSequence(draw_plan()["power"][1]).spawn(len(grid))
    shares = ordered_map(power_item, [(*g, stream) for g, stream in zip(grid, streams, strict=True)], min_items=1)
    rows = [
        {"mesh_spread": f"{m:.4f}", "iteration_spread": f"{t:.4f}", "straight_change": f"{c:.2f}", "readings": share}
        for (m, t, c), share in zip(grid, shares, strict=True)
    ]
    return {
        "schema": "ascella-cz-one-job-power-v1",
        "model": f"correct fraction {CORRECT_FRACTION} before the changes, the rest shared equally by the three wrong "
        "outcomes; events a setting from the forecast of ascella_cz_ensemble at four times its samples",
        "datasets": POWER_DATASETS,
        "changes_with_mesh": rows[: 1 + len(MESH_SPREADS)],
        "changes_in_time": rows[1 + len(MESH_SPREADS) :],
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
    worst = EXPECTED_SECONDS + SCALE * (ens.worst_case_seconds("job-00") - tomo.ITERATION_SECONDS * ITERATIONS)
    require(worst <= ens.MAX_DURATION, f"every iteration at its cap takes {worst:.0f} s")
    print(f"{FAMILY}: {ITERATIONS} iterations bound, {EXPECTED_SECONDS} s expected, {worst:.0f} s at the shot cap")


def summarize(tallies: Sequence[Mapping[str, Any]], missing: int, status: str | None) -> dict[str, Any]:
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
            name: {"p": weeks[name], "reading": month_reading(name, meshes[name], weeks[name])} for name in weeks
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
    return {**summarize(tallies, missing, ens.run_status(record.collected)), "hom_percent": perfs.get("HOM (%)")}


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--analyze", type=Path, metavar="RUN")
    args = parser.parse_args()
    if args.analyze:
        print(json.dumps(analyze(args.analyze), indent=1))
        return
    if args.build:
        CASE.mkdir(parents=True, exist_ok=True)
        for name, data in documents().items():
            (CASE / name).write_bytes(data)
    check()


if __name__ == "__main__":
    main()
