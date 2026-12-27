"""Belenos mitigation pair: does the server's default still divide each mode's count by the calibration's t_out?

The retained [] job of 2026-11-28 shows that the default then did so (docs/evidence/belenos-mitigation-pair). The
server software has changed since. Two jobs repeat belenos_input_override/override (circuit, seeds, named input mode,
settings and samples), one with mitigations [] and one with the key omitted.

Usage: "$PYTHON" scripts/belenos_mitigation_pair.py (--build | --check | --power | --read EMPTY_RUN DEFAULT_RUN)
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
JOBS = ("empty", "default")
# The modes that hold 0.005 or more on meshes 14a96ca6 and 29dc6ef8: the lit pair and the two beside it.
MODES_FITTED = (20, 21, 22, 23)
NOT_READ_ABOVE = 0.25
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
        "standard errors from the difference between the three settings of a mesh, t_out of the default job's plan",
        "prediction": "k is 1",
        "readings": {
            "divides": "k is within 2 standard errors of 1 and more than 2 above 0",
            "does not divide": "k is within 2 standard errors of 0 and more than 2 below 1",
            "another processing": "k is more than 2 standard errors from both 0 and 1",
            "not read": f"neither, or a standard error above {NOT_READ_ABOVE}",
        },
        "void": "any setting outside the pass band of belenos_input_override (distance from ideal above "
        f"{base.PASS_LIMIT}, or another mesh), or a mesh served differently in the two jobs; a setting 0 that fails "
        "alone is left out with setting 1",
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


def reading(k: float, error: float) -> str:
    if error > NOT_READ_ABOVE:
        return "not read"
    near_one, near_zero = abs(k - 1) <= 2 * error, abs(k) <= 2 * error
    if near_one != near_zero:
        return "divides" if near_one else "does not divide"
    return "not read" if near_one else "another processing"


def relative_scatter(arch_rows: Sequence[np.ndarray]) -> np.ndarray:
    """Pooled relative standard deviation of each fitted mode's share between settings of one job and mesh."""
    total = np.zeros(len(MODES_FITTED))
    freedom = 0
    for shares in arch_rows:
        total += (shares.std(axis=0, ddof=1) / shares.mean(axis=0)) ** 2 * (len(shares) - 1)
        freedom += len(shares) - 1
    return np.sqrt(total / freedom)


def power_record() -> dict[str, Any]:
    """The standard error of k with three settings a mesh and arm, at the t_out of December's plan."""
    sys.path.insert(0, str(ROOT / "docs/evidence/belenos-mitigation-pair"))
    import retained

    groups = []
    for run, skip in SCATTER_RUNS:
        rows = retained.entries(run)[skip:]
        for mesh_name in retained.MESHES:
            mine = retained.each_share([r for r in rows if r["mesh"] == mesh_name])
            groups.append(mine[:, list(MODES_FITTED)])
    scatter = relative_scatter(groups)
    out = retained.t_out(str(SCATTER_RUNS[-1][0].relative_to(retained.QD)))
    sd = scatter * math.sqrt(2 / 3)
    cells = [
        (m, 0.0, float(s), math.log(out[mode])) for m in range(2) for mode, s in zip(MODES_FITTED, sd, strict=True)
    ]
    _, error = fit(cells)
    return {
        "schema": "belenos-mitigation-pair-power-v1",
        "relative_scatter_per_setting": {str(m): f"{v:.4f}" for m, v in zip(MODES_FITTED, scatter, strict=True)},
        "t_out": {str(m): f"{out[m]:.2f}" for m in MODES_FITTED},
        "k_standard_error": f"{error:.3f}",
        "k_separation_of_1_from_0_in_standard_errors": f"{1 / error:.1f}",
    }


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
    return {"verdicts": marks, "first_judged": first}, retained.entries(run)


def analyze(empty_run: Path, default_run: Path) -> dict[str, Any]:
    sys.path.insert(0, str(ROOT / "docs/evidence/belenos-mitigation-pair"))
    import retained

    (a, empty), (b, default) = read(empty_run, "empty"), read(default_run, "default")
    first = max(a["first_judged"], b["first_judged"])
    if any(mark != "pass" for mark in a["verdicts"][first:] + b["verdicts"][first:]):
        return {"empty": a, "default": b, "reading": "void"}
    out = retained.t_out(str(default_run.resolve().relative_to(retained.QD.resolve())))
    cells = []
    dark: dict[str, Any] = {}
    for m, name in enumerate(retained.MESHES):
        arms = [[r for r in rows[first:] if r["mesh"] == name] for rows in (default, empty)]
        (y, sy), (x, sx) = (retained.pooled(rows) for rows in arms)
        for mode in MODES_FITTED:
            sd = math.hypot(sy[mode] / y[mode], sx[mode] / x[mode])
            cells.append((m, math.log(y[mode] / x[mode]), sd, math.log(out[mode])))
        others = [k for k in range(len(y)) if k not in MODES_FITTED]
        dark[name] = {
            "modes_22_23": f"{float(y[[22, 23]].sum() / x[[22, 23]].sum()):.3f}",
            "other_dark_modes": f"{float(y[others].sum() / x[others].sum()):.3f}",
        }
    k, error = fit(cells)
    return {
        "empty": a,
        "default": b,
        "k": f"{k:.3f}",
        "standard_error": f"{error:.3f}",
        "reading": reading(k, error),
        "dark_light_default_over_empty": dark,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--build", action="store_true")
    group.add_argument("--check", action="store_true")
    group.add_argument("--power", action="store_true")
    group.add_argument("--read", nargs=2, type=Path, metavar=("EMPTY_RUN", "DEFAULT_RUN"))
    args = parser.parse_args()
    if args.read:
        print(json.dumps(analyze(*args.read), indent=1))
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
