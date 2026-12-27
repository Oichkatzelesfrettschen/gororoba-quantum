"""What the retained Belenos counts show about the server's default mitigation, without a new job.

Exploratory reads: the dark-mode error of meshes 14a96ca6 and 29dc6ef8 on three dates, in total, by mode and with modes
22 and 23 apart; the mode states a result holds with zero clicks, by sent policy, which a regenerated count can carry;
and the light outside the ideal's lit modes in retained jobs that differ in the mitigations key.

Usage: "$PYTHON" docs/evidence/belenos-mitigation-pair/retained.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum"), str(HERE.parent / "belenos-tuna-next")]

import power  # noqa: E402
import qd_belenos_mesh as mesh  # noqa: E402

RECORD = HERE / "result.json"
QD = ROOT / "results/quandela"
# Each date leaves out the opening settings that the retained record reports as failed or reported only.
DATES = {
    "2026-10-18": (QD / "runs/2026-10-18T193509Z-qpu_belenos-belenos_mesh-job-16", 2),
    "2026-11-28": (QD / "cases/belenos_job16_replay/job-00", 1),
    "2026-12-22": (QD / "runs/2026-12-22T205956Z-qpu_belenos-belenos_input_override-override", 0),
}
MESHES = ("14a96ca6", "29dc6ef8")
LIT = 0.01
NEAR = (22, 23)
SHOWN = 0.001
HELD = 0.005
LOW = (0, 1, 5, 9)
PACKET = 16
QUALIFICATION = "runs/2026-10-21T{}Z-qpu_belenos-bdsc_qualification-{}-e1"
PAIRS = {
    "bdsc tc, 2026-10-21": (QUALIFICATION.format("122531", "tc-def"), QUALIFICATION.format("162332", "tc-none")),
    "bdsc mm, 2026-10-21": (QUALIFICATION.format("162656", "mm-def"), QUALIFICATION.format("165036", "mm-none")),
}
CONTROL = (
    QUALIFICATION.format("122531", "tc-def"),
    "runs/2026-10-22T013357Z-qpu_belenos-bdsc_qualification-tc-def-e2",
)
OFFCONE = "cases/belenos_offcone_mechanisms/job-0{}"


def entries(run: Path) -> list[dict[str, Any]]:
    """One row per setting: mesh, one-click counts by mode, and the ideal one-photon output of the served mesh."""
    raw = mesh.raw_result(run)
    settings = json.loads((run / "cases.json").read_text(encoding="utf-8")).get("settings") or []
    rows = []
    for k, entry in enumerate(raw.get("results_list") or [raw]):
        counts = np.zeros(mesh.MODES)
        states = mesh.bscount(entry["results"])
        for state, n in states.items():
            if sum(state) == 1:
                counts[list(state).index(1)] += n
        source = [int(v) for v in entry["computed_input"].split("|")[1].split(">")[0].split(",")].index(1)
        ideal = np.abs(power.amplitudes(mesh.decode(entry["computed_circuit"]), source)) ** 2
        rows.append(
            {
                "name": settings[k]["name"] if k < len(settings) else str(k),
                "mesh": mesh.mesh_sha(entry["computed_circuit"])[:8],
                "counts": counts,
                "ideal": ideal,
            }
        )
    return rows


def each_share(rows: list[dict[str, Any]]) -> np.ndarray:
    return np.stack([r["counts"] / r["counts"].sum() for r in rows])


def pooled(rows: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray]:
    """Mean one-click shares and their standard errors from the scatter between settings.

    Regenerated counts carry drawn noise beside the shot noise, so the binomial error would be too small."""
    each = each_share(rows)
    return each.mean(axis=0), each.std(axis=0, ddof=1) / math.sqrt(len(rows))


def light(rows: list[dict[str, Any]], modes: list[int]) -> dict[str, str]:
    """The summed share of some modes, with its standard error and its scatter from setting to setting."""
    each = each_share(rows)[:, modes].sum(axis=1)
    sd = float(each.std(ddof=1))
    return {
        "share": f"{float(each.mean()):.4f}",
        "standard_error": f"{sd / math.sqrt(len(rows)):.5f}",
        "setting_scatter": f"{sd:.5f}",
    }


def compare(x: np.ndarray, sx: np.ndarray, y: np.ndarray, sy: np.ndarray) -> dict[str, str]:
    """Later error y against earlier error x: correlation and the slope through the origin with its error."""
    sxx = float(x @ x)
    slope = float(x @ y) / sxx
    error = math.sqrt(float(np.sum(x**2 * sy**2 + (y - 2 * slope * x) ** 2 * sx**2))) / sxx
    out = {"slope": f"{slope:.3f}", "slope_standard_error": f"{error:.3f}"}
    if len(x) > 2:
        out["correlation"] = f"{float(np.corrcoef(x, y)[0, 1]):.4f}"
    return out


def mesh_errors(undo: bool = False) -> dict[str, Any]:
    runs = {date: entries(path)[skip:] for date, (path, skip) in DATES.items()}
    if undo:
        runs = {d: unbalanced(rows, t_out(str(DATES[d][0].relative_to(QD)))) for d, rows in runs.items()}
    dates = list(runs)
    later = ((dates[0], dates[1]), (dates[0], dates[2]), (dates[1], dates[2]))
    out: dict[str, Any] = {}
    errors_by_mesh: dict[str, dict[str, Any]] = {}
    dim_by_mesh: dict[str, list[int]] = {}
    for name in MESHES:
        mine = {d: [r for r in rows if r["mesh"] == name] for d, rows in runs.items()}
        ideal = mine[dates[0]][0]["ideal"]
        dim = sorted(int(k) for k in np.argsort(ideal)[:-2])
        errors = {d: tuple(v[dim] for v in pooled(rows)) for d, rows in mine.items()}
        errors = {d: (share - ideal[dim], error) for d, (share, error) in errors.items()}
        errors_by_mesh[name], dim_by_mesh[name] = errors, dim
        near = [dim.index(k) for k in NEAR]
        rest = [i for i in range(len(dim)) if i not in near]
        groups = {"all_dark_modes": list(range(len(dim))), "modes_22_23": near, "other_dark_modes": rest}
        out[name] = {
            "bright_modes": sorted(set(range(mesh.MODES)) - set(dim)),
            "settings": {d: len(rows) for d, rows in mine.items()},
            "by_mode": {
                str(mode): {d: [f"{errors[d][0][i]:.5f}", f"{errors[d][1][i]:.5f}"] for d in dates}
                for i, mode in enumerate(dim)
                if max(abs(errors[d][0][i]) for d in dates) >= SHOWN
            },
            "rms_error": {d: f"{float(np.sqrt(np.mean(errors[d][0] ** 2))):.5f}" for d in dates},
            "slopes": {
                label: {
                    f"{b} on {a}": compare(errors[a][0][p], errors[a][1][p], errors[b][0][p], errors[b][1][p])
                    for a, b in later
                }
                for label, p in groups.items()
            },
            "light": {
                d: {label: light(rows, [dim[i] for i in p]) for label, p in groups.items()} for d, rows in mine.items()
            },
        }
    first, second = MESHES
    out["between_meshes_correlation"] = (
        {d: f"{float(np.corrcoef(errors_by_mesh[first][d][0], errors_by_mesh[second][d][0])[0, 1]):.4f}" for d in dates}
        if dim_by_mesh[first] == dim_by_mesh[second]
        else "dark modes differ"
    )
    return out


def dark(rows: list[dict[str, Any]]) -> float:
    """The share of one-click samples outside the modes the ideal lights, over the given settings."""
    lost = sum(float(r["counts"][r["ideal"] < LIT].sum()) for r in rows)
    return lost / sum(float(r["counts"].sum()) for r in rows)


def paired(first: str, second: str) -> dict[str, Any]:
    """Dark share of the first job over the second, setting by setting; each job draws its own meshes."""
    a = {r["name"]: r for r in entries(QD / first)}
    b = {r["name"]: r for r in entries(QD / second)}
    if a.keys() != b.keys():
        raise SystemExit(f"retained: {first} and {second} hold different settings")
    logs = [math.log(dark([a[k]]) / dark([b[k]])) for k in sorted(a)]
    mean, error = statistics.fmean(logs), statistics.stdev(logs) / math.sqrt(len(logs))
    return {
        "settings": len(logs),
        "ratio": f"{math.exp(mean):.3f}",
        "two_standard_errors": [f"{math.exp(mean - 2 * error):.3f}", f"{math.exp(mean + 2 * error):.3f}"],
    }


def offcone() -> list[dict[str, Any]]:
    """The 2026-11-28 jobs: default, [] and default on the same two served meshes, routing lost in all three."""
    jobs = [entries(QD / OFFCONE.format(k)) for k in range(3)]
    out = []
    for name in sorted({r["mesh"] for r in jobs[0]}):
        first, empty, last = (dark([r for r in job if r["mesh"] == name]) for job in jobs)
        out.append(
            {
                "mesh": name,
                "dark_share": {"default_1": f"{first:.4f}", "empty": f"{empty:.4f}", "default_2": f"{last:.4f}"},
                "default_over_empty": f"{(first + last) / 2 / empty:.3f}",
                "control_default_1_over_2": f"{first / last:.3f}",
            }
        )
    return out


def weights() -> dict[str, Any]:
    """Each mode's share in the two default off-cone jobs over its share in the [] job, mesh by mesh."""
    jobs = [entries(QD / OFFCONE.format(k)) for k in range(3)]
    out: dict[str, Any] = {}
    for name in sorted({r["mesh"] for r in jobs[0]}):
        first, empty, last = (pooled([r for r in job if r["mesh"] == name]) for job in jobs)
        out[name] = {}
        for mode in range(mesh.MODES):
            share = [float(x[0][mode]) for x in (first, empty, last)]
            if min(share) < HELD:
                continue
            a, b, c = share
            ea, eb, ec = (float(x[1][mode]) for x in (first, empty, last))
            ratio = (a + c) / 2 / b
            error = ratio * math.hypot(math.hypot(ea, ec) / (a + c), eb / b)
            out[name][str(mode)] = {
                "empty_share": f"{b:.4f}",
                "default_over_empty": f"{ratio:.3f}",
                "standard_error": f"{error:.3f}",
                "control_default_1_over_2": f"{a / c:.3f}",
            }
    return out


def t_out(run: str) -> np.ndarray:
    """The relative output transmission of each mode that the calibration read at submission states."""
    perfs = json.loads((QD / run / "submission.json").read_text(encoding="utf-8"))["perfs_at_plan"]
    return np.array(perfs["Transmission per mode (%)"]["t_out"], dtype=float)


def exponent(
    first: np.ndarray, sfirst: np.ndarray, empty: np.ndarray, sempty: np.ndarray, out: np.ndarray
) -> dict[str, Any]:
    """Weighted fit of log(default share / [] share) = c - k log(t_out) over the modes that hold HELD or more."""
    modes = [int(m) for m in np.flatnonzero((first >= HELD) & (empty >= HELD))]
    y = np.log(first[modes] / empty[modes])
    sd = np.hypot(sfirst[modes] / first[modes], sempty[modes] / empty[modes])
    design = np.stack([np.ones(len(modes)), -np.log(out[modes])], axis=1) / sd[:, None]
    covariance = np.linalg.inv(design.T @ design)
    fit = covariance @ design.T @ (y / sd)
    flat = y - float(np.sum(y / sd**2) / np.sum(1 / sd**2))
    return {
        "modes": modes,
        "k": f"{float(fit[1]):.3f}",
        "k_standard_error": f"{math.sqrt(float(covariance[1, 1])):.3f}",
        "chi_squared_at_fit": f"{float(np.sum((design @ fit - y / sd) ** 2)):.1f}",
        "chi_squared_without_t_out": f"{float(np.sum((flat / sd) ** 2)):.1f}",
    }


def exponents() -> dict[str, Any]:
    out: dict[str, Any] = {}
    jobs = [entries(QD / OFFCONE.format(k)) for k in range(3)]
    transmission = t_out(OFFCONE.format(0))
    for name in sorted({r["mesh"] for r in jobs[0]}):
        first, empty, last = (pooled([r for r in job if r["mesh"] == name]) for job in jobs)
        out[f"off-cone 2026-11-28, mesh {name}"] = exponent(
            (first[0] + last[0]) / 2, np.hypot(first[1], last[1]) / 2, empty[0], empty[1], transmission
        )
    for label, (first_run, second_run) in PAIRS.items():
        a, b = pooled(entries(QD / first_run)), pooled(entries(QD / second_run))
        out[label] = exponent(a[0], a[1], b[0], b[1], t_out(first_run))
    return out


def unbalanced(rows: list[dict[str, Any]], out: np.ndarray) -> list[dict[str, Any]]:
    """The counts with the division by t_out taken back out."""
    return [{**r, "counts": r["counts"] * out} for r in rows]


def packets() -> dict[str, Any]:
    """The counts on the low-transmission modes of October's job-16, taken back to clicks before the division."""
    path, _ = DATES["2026-10-18"]
    out = t_out(str(path.relative_to(QD)))
    clicks = []
    balanced = []
    for row in entries(path):
        total = float(row["counts"].sum())
        scale = total / float(row["counts"] @ out)
        for mode in LOW:
            if row["counts"][mode] >= PACKET:
                balanced.append(int(row["counts"][mode]))
                clicks.append(float(row["counts"][mode] * out[mode] * scale))
    whole = [c for c in clicks if max(1, round(c)) * 0.6 <= c <= max(1, round(c)) * 1.4]
    return {
        "packets": len(clicks),
        "balanced_counts_min_median_max": [min(balanced), statistics.median(balanced), max(balanced)],
        "clicks_min_median_max": [f"{v:.2f}" for v in (min(clicks), statistics.median(clicks), max(clicks))],
        "within_a_window": len(whole),
        "one_click": sum(1 for c in clicks if 0.6 <= c <= 1.4),
    }


def zero_states() -> dict[str, Any]:
    """Results of qpu:belenos by sent policy: settings, and settings that hold a state with zero clicks."""
    tally = {"omitted": [0, 0], "empty": [0, 0]}
    skipped = []
    for body in sorted(QD.glob("**/job-body.json")):
        run = body.parent
        if not (run / "submission.json").is_file():
            continue
        if json.loads((run / "submission.json").read_text(encoding="utf-8"))["platform"] != "qpu:belenos":
            continue
        key = "empty" if "mitigations" in json.loads(body.read_text(encoding="utf-8"))["payload"] else "omitted"
        try:
            raw = mesh.raw_result(run)
            results = [mesh.bscount(e["results"]) for e in raw.get("results_list") or [raw]]
        except FileNotFoundError, KeyError, TypeError:
            skipped.append(str(run.relative_to(QD)))
            continue
        tally[key][0] += len(results)
        tally[key][1] += sum(1 for states in results if 0 in states.values())
    return {
        "policy": {k: {"settings": v[0], "with_a_zero_state": v[1]} for k, v in tally.items()},
        "not_read": skipped,
    }


def lit_modes() -> dict[str, Any]:
    """Share of mode 20 over mode 21 by date, as served, with the division undone and in the served mesh's ideal."""
    low, high = 20, 21
    out: dict[str, Any] = {}
    for name in MESHES:
        rows_of, served = {}, {}
        for date, (path, skip) in DATES.items():
            mine = [r for r in entries(path)[skip:] if r["mesh"] == name]
            transmission = t_out(str(path.relative_to(QD)))
            each = np.array([r["counts"][low] / r["counts"][high] for r in mine])
            served[date] = (float(each.mean()), float(each.std(ddof=1)) / math.sqrt(len(each)))
            rows_of[date] = {
                "served": f"{served[date][0]:.4f}",
                "standard_error": f"{served[date][1]:.4f}",
                "undone": f"{served[date][0] * transmission[low] / transmission[high]:.4f}",
                "ideal": f"{float(mine[0]['ideal'][low] / mine[0]['ideal'][high]):.4f}",
                "predicted_factor_of_t_out": f"{float(transmission[high] / transmission[low]):.4f}",
            }
        dates = list(DATES)
        for a, b in zip(dates, dates[1:], strict=False):
            ratio = served[b][0] / served[a][0]
            error = ratio * math.hypot(served[a][1] / served[a][0], served[b][1] / served[b][0])
            rows_of[f"served {b} over {a}"] = {"ratio": f"{ratio:.4f}", "standard_error": f"{error:.4f}"}
        out[name] = rows_of
    return out


def record() -> dict[str, Any]:
    return {
        "schema": "belenos-mitigation-retained-v1",
        "evidence": "exploratory",
        "lit_share": LIT,
        "mesh_errors": mesh_errors(),
        "zero_states": zero_states(),
        "policy_pairs": {name: paired(*runs) for name, runs in PAIRS.items()},
        "same_policy_control": paired(*CONTROL),
        "offcone_2026_11_28": offcone(),
        "october_packets": packets(),
        "lit_mode_ratio": lit_modes(),
        "offcone_mode_weights": weights(),
        "default_weight_exponent": exponents(),
        "mesh_errors_with_t_out_undone": mesh_errors(undo=True),
        "t_out_of_modes_19_to_23": {
            d: [f"{v:.2f}" for v in t_out(str(path.relative_to(QD)))[19:]] for d, (path, _) in DATES.items()
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    elif text != RECORD.read_text(encoding="utf-8"):
        raise SystemExit("retained: the record differs from the recomputation")


if __name__ == "__main__":
    main()
