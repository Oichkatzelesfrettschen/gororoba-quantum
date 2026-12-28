"""Belenos mitigation pair: does the server's default still divide each mode's count by the calibration's t_out?

The retained [] job of 2026-11-28 shows that the default then did so (docs/evidence/belenos-mitigation-pair). The
server software has changed since. Three jobs repeat belenos_input_override/override (circuit, seeds, named input mode,
settings and samples): the key omitted, mitigations [], the key omitted. The two outer jobs measure the drift.

Usage: "$PYTHON" scripts/belenos_mitigation_pair.py
    (--build | --check | --power | --gate PLAN | --next PLAN RUN... | --read RUN RUN RUN)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import belenos_input_override as base  # noqa: E402
import belenos_offcone_mechanisms as offcone  # noqa: E402

FAMILY = "belenos_mitigation_pair"
DESIGN = "docs/design/belenos-mitigation-pair-case.md"
JOBS = ("default_1", "empty", "default_2")
# The modes that hold 0.005 or more on meshes 14a96ca6 and 29dc6ef8: the lit pair and the two beside it.
MODES_FITTED = (20, 21, 22, 23)
NOT_READ_ABOVE = 0.12
# Half-width of the two bands of k. The retained pairs of known policy read 0.81, 0.89 and -0.08, so the model misses by
# up to 0.19 where the standard error is 0.05: the bands are set on that calibration, not on the standard error alone.
BAND = 0.3
# A pair whose plan gives k a larger standard error than this is not submitted.
SUBMIT_ABOVE = 0.08
# Largest relative change of a fitted mode's t_out between the plans of the three jobs.
T_OUT_MOVED = 0.01
# k of the first default job over the last. Beyond it the range of the reading can lie wholly in a wrong band.
DRIFT_ABOVE = 0.5
DARK_GROUPS = ("modes_22_23", "other_dark_modes")
RECORD = ROOT / "docs/evidence/belenos-mitigation-pair/power.json"
# Retained default jobs of this circuit with the settings their records judge; their scatter sizes the reading.
SCATTER_RUNS = (
    (ROOT / "results/quandela/cases/belenos_job16_replay/job-00", 1),
    (ROOT / "results/quandela/runs/2026-12-22T205956Z-qpu_belenos-belenos_input_override-override", 0),
)


def preregistered() -> dict[str, Any]:
    return {
        "question": "whether the server's default still divides each mode's count by t_out",
        "observable": "k in log(default share / [] share) = c_mesh - k log t_out on modes 20 to 23 of both meshes, "
        "the default share from both outer jobs together, standard errors from the scatter of the retained default "
        "runs or of the arm itself, whichever is larger, t_out of the plan",
        "prediction": "k is 1",
        "readings": {
            "divides": f"k within {BAND} of 1",
            "does not divide": f"k within {BAND} of 0",
            "another processing": "any other k",
            "not read": f"a standard error above {NOT_READ_ABOVE}, a drift (k of the first default job over the last) "
            f"beyond {DRIFT_ABOVE} in size, or readings that differ between k and k plus or minus half the drift",
        },
        "void": "any setting outside the pass band of belenos_input_override (distance from ideal above "
        f"{base.PASS_LIMIT}, or another mesh), a mesh whose full digest differs between the jobs, or a t_out of "
        f"modes 20 to 23 that moves by more than {T_OUT_MOVED} of itself between the plans of the three jobs; "
        "a setting 0 outside the band on its own mesh leaves with setting 1",
        "secondary": "dark light default over [], modes 22 and 23 apart from the other dark modes; no verdict",
    }


def documents(job: str) -> dict[str, bytes]:
    files = base.documents("override")
    manifest = json.loads(files["cases.json"])
    manifest.update(family=FAMILY, job=job, design=DESIGN, preregistered=preregistered())
    if job == "empty":
        manifest["mitigations"] = []
    return {"cases.json": (json.dumps(manifest, indent=1) + "\n").encode(), "circuit.json": files["circuit.json"]}


def build(check_only: bool) -> None:
    for job in JOBS:
        for name, data in documents(job).items():
            path = offcone.CASES / FAMILY / job / name
            if check_only:
                offcone.require(path.exists() and path.read_bytes() == data, f"{path.relative_to(ROOT)} differs")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)


def fit(cells: Sequence[tuple[int, float, float, float]]) -> tuple[float, float]:
    """k and its standard error from (mesh, log share ratio, its standard error, log t_out), one intercept a mesh."""
    meshes = sorted({c[0] for c in cells})
    design = np.array([[1.0 if c[0] == m else 0.0 for m in meshes] + [-c[3]] for c in cells])
    values = np.array([c[1] for c in cells])
    sd = np.array([c[2] for c in cells])
    covariance = np.linalg.inv((design / sd[:, None] ** 2).T @ design)
    solution = covariance @ (design / sd[:, None] ** 2).T @ values
    return float(solution[-1]), math.sqrt(float(covariance[-1, -1]))


def reading(k: float, error: float, drift: float = 0.0) -> str:
    """The band that holds k and both ends of the range by which a one-way drift can have moved it."""
    if not (error <= NOT_READ_ABOVE and abs(drift) <= DRIFT_ABOVE and math.isfinite(k)):
        return "not read"
    found = {
        "divides" if abs(v - 1) <= BAND else "does not divide" if abs(v) <= BAND else "another processing"
        for v in (k - drift / 2, k, k + drift / 2)
    }
    return found.pop() if len(found) == 1 else "not read"


def relative_scatter(arch_rows: Sequence[np.ndarray]) -> np.ndarray:
    """Pooled relative standard deviation of each fitted mode's share between settings of one job and mesh."""
    total = np.zeros(len(MODES_FITTED))
    freedom = 0
    for shares in arch_rows:
        total += (shares.std(axis=0, ddof=1) / shares.mean(axis=0)) ** 2 * (len(shares) - 1)
        freedom += len(shares) - 1
    return np.sqrt(total / freedom)


def retained_module() -> Any:
    sys.path.insert(0, str(ROOT / "docs/evidence/belenos-mitigation-pair"))
    import retained

    return retained


def mode_scatter() -> np.ndarray:
    """Pooled relative scatter of each fitted mode between settings, from the retained default runs."""
    retained = retained_module()
    groups = []
    for run, skip in SCATTER_RUNS:
        rows = retained.entries(run)[skip:]
        for name in retained.MESHES:
            groups.append(retained.each_share([r for r in rows if r["mesh"] == name])[:, list(MODES_FITTED)])
    return relative_scatter(groups)


def error_of_k(out: np.ndarray, settings: int = 3) -> float:
    """The standard error of k for one [] job between two default jobs of the given settings a mesh, at this t_out."""
    sd = mode_scatter() * math.sqrt(1 / settings + 1 / (2 * settings))
    cells = [
        (m, 0.0, float(s), math.log(out[mode])) for m in range(2) for mode, s in zip(MODES_FITTED, sd, strict=True)
    ]
    return fit(cells)[1]


def arm_scatter(rows: Sequence[dict[str, Any]], meshes: Sequence[str]) -> np.ndarray:
    """Relative scatter of each fitted mode between settings: that of the retained runs, or that of this arm where it is
    larger, so that a noisy night widens the error. A shift between the two default jobs counts as scatter too."""
    retained = retained_module()
    groups = [retained.each_share([r for r in rows if r["mesh"] == name])[:, list(MODES_FITTED)] for name in meshes]
    return np.maximum(mode_scatter(), relative_scatter(groups))


def fit_pair(default: list[dict[str, Any]], empty: list[dict[str, Any]], meshes: Sequence[str], out: np.ndarray) -> Any:
    """k, its standard error and the dark-light ratios of two arms of one circuit."""
    retained = retained_module()
    spread = [arm_scatter(rows, meshes) for rows in (default, empty)]
    cells = []
    dark: dict[str, Any] = {}
    for m, name in enumerate(meshes):
        arms = [[r for r in rows if r["mesh"] == name] for rows in (default, empty)]
        (y, _), (x, _) = (retained.pooled(rows) for rows in arms)
        sd = np.sqrt(spread[0] ** 2 / len(arms[0]) + spread[1] ** 2 / len(arms[1]))
        for mode, s in zip(MODES_FITTED, sd, strict=True):
            cells.append((m, math.log(y[mode] / x[mode]), float(s), math.log(out[mode])))
        others = [k for k in range(len(y)) if k not in MODES_FITTED]
        dark[name] = {
            label: f"{float(y[modes].sum() / x[modes].sum()):.3f}"
            for label, modes in zip(DARK_GROUPS, ([22, 23], others), strict=True)
        }
    return (*fit(cells), dark)


def calibration() -> dict[str, Any]:
    """The reading on retained pairs of known policy: default against [] (to divide) and default against default."""
    retained = retained_module()
    jobs = [retained.entries(retained.QD / retained.OFFCONE.format(n)) for n in range(3)]
    mesh_name = "500c4fab"
    out = retained.t_out(retained.OFFCONE.format(0))
    record: dict[str, Any] = {}
    for label, first, second in (
        ("default job-00 over [] job-01", 0, 1),
        ("default job-02 over [] job-01", 2, 1),
        ("default job-00 over default job-02", 0, 2),
    ):
        k, error, _ = fit_pair(jobs[first], jobs[second], [mesh_name], out)
        record[label] = {"k": f"{k:.3f}", "standard_error": f"{error:.3f}", "reading": reading(k, error)}
    drift, _, _ = fit_pair(jobs[0], jobs[2], [mesh_name], out)
    k, error, _ = fit_pair(jobs[0] + jobs[2], jobs[1], [mesh_name], out)
    record["both default jobs over [] job-01"] = {
        "k": f"{k:.3f}",
        "standard_error": f"{error:.3f}",
        "drift": f"{drift:.3f}",
        "reading": reading(k, error, drift),
    }
    return record


def dark_prediction(out: np.ndarray) -> dict[str, Any]:
    """Default over [] dark light under a division, from December's served shares, with the error the scatter gives."""
    retained = retained_module()
    run, skip = SCATTER_RUNS[-1]
    rows = retained.entries(run)[skip:]
    record: dict[str, Any] = {}
    for name in retained.MESHES:
        mine = [r for r in rows if r["mesh"] == name]
        served, _ = retained.pooled(mine)
        raw = served * out
        raw = raw / raw.sum()
        others = [k for k in range(len(served)) if k not in MODES_FITTED]
        record[name] = {}
        for label, modes in zip(DARK_GROUPS, ([22, 23], others), strict=True):
            each = retained.each_share(mine)[:, modes].sum(axis=1)
            relative = float(each.std(ddof=1) / each.mean()) * math.sqrt(2 / len(mine))
            ratio = float(served[modes].sum() / raw[modes].sum())
            record[name][label] = {"ratio": f"{ratio:.3f}", "standard_error": f"{ratio * relative:.3f}"}
    return record


def power_record() -> dict[str, Any]:
    """The standard error of k with three settings a mesh and arm, at the t_out of December's plan."""
    retained = retained_module()
    out = retained.t_out(str(SCATTER_RUNS[-1][0].relative_to(retained.QD)))
    error = error_of_k(out)
    return {
        "schema": "belenos-mitigation-pair-power-v1",
        "relative_scatter_per_setting": {str(m): f"{v:.4f}" for m, v in zip(MODES_FITTED, mode_scatter(), strict=True)},
        "t_out": {str(m): f"{out[m]:.2f}" for m in MODES_FITTED},
        "k_standard_error": f"{error:.3f}",
        "k_standard_error_with_two_settings": f"{error_of_k(out, 2):.3f}",
        "k_on_retained_pairs": calibration(),
        "dark_light_default_over_empty_if_divided": dark_prediction(out),
    }


def gate(plan: Path) -> str:
    """Refuse a pair whose t_out of the day cannot separate k of 1 from 0."""
    perfs = json.loads(plan.read_text(encoding="utf-8"))["perfs_at_plan"]
    out = np.array(perfs["Transmission per mode (%)"]["t_out"], dtype=float)
    error = error_of_k(out)
    offcone.require(error <= SUBMIT_ABOVE, f"standard error of k {error:.3f} exceeds {SUBMIT_ABOVE}: do not submit")
    return f"standard error of k {error:.3f}, at most {SUBMIT_ABOVE}: the pair can be read"


def head_of(run: Path) -> dict[str, Any]:
    """Verdict by setting, the first setting judged, the full mesh digests by seed, and what voids the job."""
    import qd_belenos_cone as cone
    import qd_belenos_mesh as mesh

    status = json.loads((run / "results.json").read_text(encoding="utf-8"))["status"]["status"]
    if status != "completed":
        return {"verdicts": [], "first_judged": 0, "mesh_sha256": {}, "void": [f"the job ended {status}"]}
    entries = mesh.raw_result(run)["results_list"]
    void = [str(p) for entry in entries if (p := cone.entry_problems(entry, base.SOURCE_MODE, base.SAMPLES))]
    if len(entries) != len(base.rows("override")):
        void.append(f"{len(entries)} settings served")
    if void:
        return {"verdicts": [], "first_judged": 0, "mesh_sha256": {}, "void": void}
    cells = cone.run_cells(run)
    marks = [base.verdict(c["tvd_cone_from_ideal"], c["mesh_sha256"], c["compilation_seed"]) for c in cells]
    served: dict[str, list[str]] = {}
    for c in cells:
        served[str(c["compilation_seed"])] = sorted({*served.get(str(c["compilation_seed"]), []), c["mesh_sha256"]})
    opening = 2 if marks[0] in ("fail", "intermediate") else 0
    return {"verdicts": marks, "first_judged": opening, "mesh_sha256": served, "void": []}


def read(run: Path, job: str) -> dict[str, Any]:
    import qd_records

    qd_records.read_run(run)
    offcone.require(
        (run / "cases.json").read_bytes() == (offcone.CASES / FAMILY / job / "cases.json").read_bytes(),
        f"{run}: not the {job} job of this case",
    )
    return head_of(run)


def moved(plans: Sequence[np.ndarray]) -> float:
    """Largest relative change of a fitted mode's t_out between plans."""
    table = np.array([plan[list(MODES_FITTED)] for plan in plans])
    return float(((table.max(axis=0) - table.min(axis=0)) / table.min(axis=0)).max())


def problems(heads: Sequence[dict[str, Any]], plans: Sequence[np.ndarray]) -> list[str]:
    """What voids the series, from the jobs that have run."""
    first = max((head["first_judged"] for head in heads), default=0)
    void = [text for head in heads for text in head["void"]]
    if any(mark != "pass" for head in heads for mark in head["verdicts"][first:]):
        void.append("a setting outside the pass band")
    served = [head["mesh_sha256"] for head in heads if not head["void"]]
    if any(meshes != served[0] or any(len(digests) != 1 for digests in meshes.values()) for meshes in served):
        void.append("a mesh served differently")
    if (change := moved(plans)) > T_OUT_MOVED:
        void.append(f"t_out moved by {change:.3f}")
    return void


def judge(
    heads: Sequence[dict[str, Any]], rows: Sequence[list[dict[str, Any]]], plans: Sequence[np.ndarray], names: Any
) -> dict[str, Any]:
    """The reading of the three jobs in the order of JOBS."""
    out: dict[str, Any] = dict(zip(JOBS, heads, strict=True))
    if void := problems(heads, plans):
        return {**out, "reading": "void", "void": void}
    first = max(head["first_judged"] for head in heads)
    before, empty, after = (part[first:] for part in rows)
    drift, _, _ = fit_pair(before, after, names, plans[0])
    k, error, dark = fit_pair(before + after, empty, names, plans[0])
    return {
        **out,
        "k": f"{k:.3f}",
        "standard_error": f"{error:.3f}",
        "drift": f"{drift:.3f}",
        "reading": reading(k, error, drift),
        "dark_light_default_over_empty": dark,
    }


def heads_and_plans(runs: Sequence[Path]) -> tuple[list[dict[str, Any]], list[np.ndarray]]:
    retained = retained_module()
    heads = [read(run, job) for run, job in zip(runs, JOBS, strict=False)]
    return heads, [retained.t_out(str(run.resolve())) for run in runs]


def analyze(runs: Sequence[Path]) -> dict[str, Any]:
    offcone.require(len(runs) == len(JOBS), f"{len(runs)} runs, the case has {len(JOBS)} jobs")
    heads, plans = heads_and_plans(runs)
    rows = [[] if head["void"] else retained_module().entries(run) for head, run in zip(heads, runs, strict=True)]
    return judge(heads, rows, plans, retained_module().MESHES)


def next_job(runs: Sequence[Path], plan: Path) -> str:
    """Refuse the next job when a job that ran voids the series or the plan of the next one moved."""
    out = np.array(json.loads(plan.read_text(encoding="utf-8"))["perfs_at_plan"]["Transmission per mode (%)"]["t_out"])
    heads, plans = heads_and_plans(runs)
    void = problems(heads, [*plans, out.astype(float)])
    offcone.require(not void, f"void: {'; '.join(void)}: send no further job")
    return f"{len(runs)} jobs read, none void: the next job can go"


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--build", action="store_true")
    group.add_argument("--check", action="store_true")
    group.add_argument("--power", action="store_true")
    group.add_argument("--gate", type=Path, metavar="PLAN")
    group.add_argument("--next", nargs="+", type=Path, metavar="PLAN RUN", help="the next plan, then the runs so far")
    group.add_argument("--read", nargs=3, type=Path, metavar=("DEFAULT_1", "EMPTY", "DEFAULT_2"))
    args = parser.parse_args()
    if args.read:
        print(json.dumps(analyze(args.read), indent=1))
        return
    if args.next:
        print(next_job(args.next[1:], args.next[0]))
        return
    if args.gate:
        print(gate(args.gate))
        return
    text = json.dumps(power_record(), indent=1) + "\n"
    if args.build:
        build(check_only=False)
    elif args.power:
        RECORD.write_text(text, encoding="utf-8")
    else:
        build(check_only=True)
        offcone.require(RECORD.read_text(encoding="utf-8") == text, "the power record differs")
    print(f"{FAMILY}: {base.expected_seconds()} s a job, {base.worst_seconds()} s at the slowest retained rate")


if __name__ == "__main__":
    main()
