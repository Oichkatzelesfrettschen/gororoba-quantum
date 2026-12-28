"""Belenos mitigation pair: does the server's default still divide each mode's count by the calibration's t_out?

The retained [] job of 2026-11-28 shows that the default then did so (docs/evidence/belenos-mitigation-pair). The
server software has changed since. Three jobs repeat belenos_input_override/override (circuit, seeds, named input mode,
settings and samples): the key omitted, mitigations [], the key omitted. The two outer jobs measure the drift.

Usage: "$PYTHON" scripts/belenos_mitigation_pair.py (--build | --check | --power | --gate PLAN | --read RUN RUN RUN)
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
NOT_READ_ABOVE = 0.25
# Half-width of the two bands of k. The retained pairs of known policy read 0.81, 0.89 and -0.08, so the model misses by
# up to 0.19 where the standard error is 0.05: the bands are set on that calibration, not on the standard error alone.
BAND = 0.3
# A pair whose plan gives k a larger standard error than this is not submitted.
SUBMIT_ABOVE = 0.2
# k of the first default job over the last. A drift that runs one way moves the reading by at most half of it.
DRIFT_ABOVE = 0.5
# Largest relative change of a fitted mode's t_out between the plans of the three jobs.
T_OUT_MOVED = 0.01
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
        "the default share from both outer jobs together, standard errors from the pooled scatter of the retained "
        "default runs, t_out of the plan",
        "prediction": "k is 1",
        "readings": {
            "divides": f"k within {BAND} of 1",
            "does not divide": f"k within {BAND} of 0",
            "another processing": "any other k",
            "not read": f"a standard error above {NOT_READ_ABOVE}, or k of the first default job over the last beyond "
            f"{DRIFT_ABOVE} in size",
        },
        "void": "any setting outside the pass band of belenos_input_override (distance from ideal above "
        f"{base.PASS_LIMIT}, or another mesh), a mesh whose full digest differs between the jobs, or a t_out of "
        f"modes 20 to 23 that moves by more than {T_OUT_MOVED} of itself between the plans of the three jobs; "
        "a setting 0 that fails alone is left out with setting 1",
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
    if error > NOT_READ_ABOVE or abs(drift) > DRIFT_ABOVE:
        return "not read"
    if abs(k - 1) <= BAND:
        return "divides"
    return "does not divide" if abs(k) <= BAND else "another processing"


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


def fit_pair(default: list[dict[str, Any]], empty: list[dict[str, Any]], meshes: Sequence[str], out: np.ndarray) -> Any:
    """k, its standard error and the dark-light ratios of two arms of one circuit."""
    retained = retained_module()
    scatter = mode_scatter()
    cells = []
    dark: dict[str, Any] = {}
    for m, name in enumerate(meshes):
        arms = [[r for r in rows if r["mesh"] == name] for rows in (default, empty)]
        (y, _), (x, _) = (retained.pooled(rows) for rows in arms)
        size = math.sqrt(1 / len(arms[0]) + 1 / len(arms[1]))
        for mode, s in zip(MODES_FITTED, scatter, strict=True):
            cells.append((m, math.log(y[mode] / x[mode]), float(s) * size, math.log(out[mode])))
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


def read(run: Path, job: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    import qd_belenos_cone as cone
    import qd_belenos_mesh as mesh

    import qd_records

    sys.path.insert(0, str(ROOT / "docs/evidence/belenos-mitigation-pair"))
    import retained

    qd_records.read_run(run)
    offcone.require(
        (run / "cases.json").read_bytes() == (offcone.CASES / FAMILY / job / "cases.json").read_bytes(),
        f"{run}: not the {job} job of this case",
    )
    for entry in mesh.raw_result(run)["results_list"]:
        problems = cone.entry_problems(entry, base.SOURCE_MODE, base.SAMPLES)
        offcone.require(not problems, f"{run}: {problems}")
    cells = cone.run_cells(run)
    marks = [base.verdict(c["tvd_cone_from_ideal"], c["mesh_sha256"], c["compilation_seed"]) for c in cells]
    first = 0 if marks[0] == "pass" else 2
    served = {str(c["compilation_seed"]): c["mesh_sha256"] for c in cells}
    return {"verdicts": marks, "first_judged": first, "mesh_sha256": served}, retained.entries(run)


def moved(plans: Sequence[np.ndarray]) -> float:
    """Largest relative change of a fitted mode's t_out between plans."""
    table = np.array([plan[list(MODES_FITTED)] for plan in plans])
    return float(((table.max(axis=0) - table.min(axis=0)) / table.min(axis=0)).max())


def judge(
    heads: Sequence[dict[str, Any]], rows: Sequence[list[dict[str, Any]]], plans: Sequence[np.ndarray], names: Any
) -> dict[str, Any]:
    """The reading of the three jobs in the order of JOBS."""
    out: dict[str, Any] = dict(zip(JOBS, heads, strict=True))
    first = max(head["first_judged"] for head in heads)
    void = []
    if any(mark != "pass" for head in heads for mark in head["verdicts"][first:]):
        void.append("a setting outside the pass band")
    if any(head["mesh_sha256"] != heads[0]["mesh_sha256"] for head in heads):
        void.append("a mesh served differently")
    if (change := moved(plans)) > T_OUT_MOVED:
        void.append(f"t_out moved by {change:.3f}")
    if void:
        return {**out, "reading": "void", "void": void}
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


def analyze(runs: Sequence[Path]) -> dict[str, Any]:
    retained = retained_module()
    parts = [read(run, job) for run, job in zip(runs, JOBS, strict=True)]
    plans = [retained.t_out(str(run.resolve().relative_to(retained.QD.resolve()))) for run in runs]
    return judge([head for head, _ in parts], [rows for _, rows in parts], plans, retained.MESHES)


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--build", action="store_true")
    group.add_argument("--check", action="store_true")
    group.add_argument("--power", action="store_true")
    group.add_argument("--gate", type=Path, metavar="PLAN")
    group.add_argument("--read", nargs=3, type=Path, metavar=("DEFAULT_1", "EMPTY", "DEFAULT_2"))
    args = parser.parse_args()
    if args.read:
        print(json.dumps(analyze(args.read), indent=1))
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
