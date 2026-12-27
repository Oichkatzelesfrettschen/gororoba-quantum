"""Persistence of a 1 between consecutive circuits of one shot on ibm_kingston.

inventory.json names, per PUB and physical qubit, the first read after the reset and
the final read. For a pair of PUBs (i, i+1) the predecessor bit x is a final read
and the successor bit z a first read of the same shot. The excess is the aligned mean
of x z minus its mean at shot offsets of at least 2 ms, which removes every drift
slower than that. A class slope is the sum of shots times excess over the sum of
shots times mean(x) (1 - mean(x)): every qubit enters and none is selected. Class P
(a driven predecessor) reads the survival of a 1 nearly directly; class G (a ground
predecessor) reads it times an attenuation at most 1.

Controls: kind S (one PUB, consecutive shots), kind W (last PUB to first PUB of the
next shot), kind X (predecessor of another qubit), kind H (successor shots in a
SHA-256 order). Intervals are delete-one jackknives over 32 contiguous shot blocks,
taken across all jobs; they carry shot noise only.

    python analyze.py --out result.json | --check result.json
    python analyze.py --synthetic --out synthetic.json | --check synthetic.json
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

BLOCKS = 32
LAG_US = 2000.0
FRESH = "2026-11-28"
BANDS = ((0, 34, "31"), (34, 60, "47"), (60, 130, "99"), (130, 300, "261"), (300, 1e9, "long"))
T_GRID = np.geomspace(5.0, 3000.0, 1200)
Cells = dict[tuple[str, int, int], np.ndarray]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def band(gap: int) -> str:
    return next(name for low, high, name in BANDS if low <= gap < high)


def offsets(slot_us: float, aligned: int) -> list[int]:
    m = max(1, int(np.ceil(LAG_US / slot_us)))
    return [aligned + m, aligned + m + 1, aligned - m - 1, aligned - m - 2]


def add_denominators(cell: np.ndarray, xf: np.ndarray, starts: np.ndarray) -> None:
    ones = np.add.reduceat(xf, starts)
    left = ones.sum() - ones
    shots = xf.size - np.diff(np.append(starts, xf.size))
    cell[1] += ones * (1.0 - xf.mean())
    cell[3] += left * (1.0 - left / shots)


def accumulate_naive(cells: Cells, key: Any, x: np.ndarray, z: np.ndarray) -> None:
    """The same sums with the plain covariance of x and z as numerator, which slow drift enters."""
    starts = (np.arange(BLOCKS) * x.size) // BLOCKS
    cell = cells.setdefault(key, np.zeros((4, BLOCKS)))
    cell[0] += np.add.reduceat(x * (z - z.mean()), starts)
    both, left_x, left_z = (s.sum() - s for s in (np.add.reduceat(c.astype(float), starts) for c in (x * z, x, z)))
    cell[2] += both - left_x * left_z / (x.size - np.diff(np.append(starts, x.size)))
    add_denominators(cell, x.astype(np.float64), starts)


def replicates(total: np.ndarray) -> np.ndarray:
    """The pooled slope with each block left out in turn."""
    return np.asarray(total[2] / total[3], dtype=np.float64)


def accumulate(
    cells: Cells, key: tuple[str, int, int], x: np.ndarray, z: np.ndarray, aligned: int, slot: float
) -> None:
    """Add one predecessor and successor column: the numerator and denominator of each block, then both sums with that
    block left out, the predecessor mean taken over the shots that remain. All four add up over columns."""
    n = x.size
    starts = (np.arange(BLOCKS) * n) // BLOCKS
    xf = x.astype(np.float64)

    def product(offset: int) -> np.ndarray:
        return np.add.reduceat(xf * np.roll(z, -offset), starts)

    base = sum(product(m) for m in offsets(slot, aligned)) / 4.0
    numerator = product(aligned) - base
    cell = cells.setdefault(key, np.zeros((4, BLOCKS)))
    cell[0] += numerator
    cell[2] += numerator.sum() - numerator
    add_denominators(cell, xf, starts)


def shuffled(n: int, label: str) -> np.ndarray:
    """A permutation of range(n) fixed by the label."""
    words = np.frombuffer(hashlib.shake_256(label.encode()).digest(8 * n), dtype=np.uint64)
    return np.argsort(words, kind="stable")


def load_columns(run: str, job: str, pub: dict[str, Any]) -> dict[str, np.ndarray]:
    payload = (ROOT / "results/live" / run / "raw" / job / pub["file"]).read_bytes()
    require(hashlib.sha256(payload).hexdigest() == pub["sha256"], f"{run} {pub['file']}: digest differs")
    out = {}
    for name, entry in json.loads(payload)["registers"].items():
        text = np.frombuffer("".join(entry["bitstrings"]).encode(), dtype=np.uint8)
        out[name] = (text.reshape(entry["num_shots"], entry["num_bits"])[:, ::-1] - 48).astype(np.uint8)
    return out


def bit(columns: dict[str, np.ndarray], where: list[Any]) -> np.ndarray:
    return columns[where[0]][:, where[1]]


def job_cells(job: dict[str, Any]) -> dict[str, Any]:
    pubs = job["pubs"]
    data = [load_columns(job["run"], job["job"], p) for p in pubs]
    slot, rep = job["slot_us"], job["rep_delay_us"]
    cells: Cells = {}
    gap_sum: dict[tuple[str, int, int], list[float]] = collections.defaultdict(lambda: [0.0, 0.0])

    def add(kind: str, qubit: int, gap: float, x: np.ndarray, z: np.ndarray, aligned: int) -> None:
        key = (kind, qubit, round(gap))
        accumulate(cells, key, x, z, aligned, slot)

    for i, pub in enumerate(pubs):
        if i + 1 < len(pubs):
            later, lag, wrap = pubs[i + 1], 0, ""
            succ = data[i + 1]
        else:
            later, lag, wrap = pubs[0], 1, "W"
            succ = data[0]
        if not later["layered"] and len(pubs) > 1:
            gap = rep + later["circuit_us"]
            usable = sorted((int(q), r) for q, r in pub["final"].items() if q in later["first"])
            for position, (qubit, read) in enumerate(usable):
                kind = read[2].upper() + wrap
                x = bit(data[i], read)
                z = bit(succ, later["first"][str(qubit)])
                add(kind, qubit, gap, x, z, lag)
                if wrap:
                    continue
                order = shuffled(z.size, f"{job['job']} {pub['file']} {qubit}")
                add("H" + kind, qubit, gap, x, z[order], lag)
                if len(usable) > 1:
                    other = usable[(position + 1) % len(usable)][0]
                    add("X" + kind, qubit, gap, x, bit(succ, later["first"][str(other)]), lag)
        for q, read in pub["final"].items():
            if read[2] == "g" and pub["first"].get(q) == read[:2]:
                column = bit(data[i], read)
                add("S", int(q), slot, column, column, 1)
    return {"cells": cells, "run": job["run"], "gap_sum": dict(gap_sum)}


def arm_cells(job: dict[str, Any]) -> dict[str, Any]:
    """The state-preparation job: prep0 and remeasure arms, per qubit, consecutive shots."""
    cells: Cells = {}
    for pub in job["pubs"]:
        columns = load_columns(job["run"], job["job"], pub)
        for q, first in pub["first"].items():
            final = pub["final"].get(q)
            x = bit(columns, first)
            if final is not None and final[:2] == first:
                accumulate(cells, ("prep0", int(q), 0), x, x, 1, job["slot_us"])
            else:
                accumulate(cells, ("remeasure_first_to_next_shot", int(q), 0), x, x, 1, job["slot_us"])
                if final is not None:
                    second = bit(columns, final)
                    accumulate(cells, ("remeasure_within_shot", int(q), 0), x, second, 0, job["slot_us"])
    return {"cells": cells, "run": job["run"]}


def slope(total: np.ndarray) -> dict[str, Any]:
    """Ratio of summed (numerator, denominator) over blocks with its jackknife standard error."""
    num, den = total[0], total[1]
    value = num.sum() / den.sum()
    leave = replicates(total)
    error = float(np.sqrt((BLOCKS - 1) * np.mean((leave - leave.mean()) ** 2)))
    return {"slope": round(float(value), 6), "se": round(error, 6), "den": round(float(den.sum()), 1)}


def pooled(rows: list[tuple[tuple[str, str, int, int], np.ndarray]], key: Any) -> dict[Any, np.ndarray]:
    out: dict[Any, np.ndarray] = {}
    for row, cell in rows:
        name = key(row)
        if name is not None:
            out[name] = out.get(name, 0) + cell
    return out


def decay_fit(gaps: np.ndarray, totals: np.ndarray) -> dict[str, Any]:
    """Weighted least squares of slope(gap) = a exp(-gap / T) with jackknife errors.

    totals has shape (gaps, 4, BLOCKS). Weights come from the full-data errors.
    """
    num, den = totals[:, 0], totals[:, 1]
    full = num.sum(1) / den.sum(1)
    leave = np.array([replicates(total) for total in totals])
    variance = (BLOCKS - 1) * np.mean((leave - leave.mean(1, keepdims=True)) ** 2, axis=1)
    weight = 1.0 / np.maximum(variance, 1e-12)
    curve = np.exp(-gaps[None, :] / T_GRID[:, None])

    def solve(y: np.ndarray) -> tuple[float, float, float]:
        norm = (curve**2 * weight).sum(1)
        a = (curve * weight * y).sum(1) / norm
        chi = (weight * (y - a[:, None] * curve) ** 2).sum(1)
        k = int(np.argmin(chi))
        return float(a[k]), float(T_GRID[k]), float(chi[k])

    a, t, chi = solve(full)
    reps = np.array([solve(leave[:, b])[:2] for b in range(BLOCKS)])
    error = np.sqrt((BLOCKS - 1) * np.mean((reps - reps.mean(0)) ** 2, axis=0))
    return {
        "a": round(a, 5),
        "a_se": round(float(error[0]), 5),
        "T_us": round(t, 2),
        "T_se_us": round(float(error[1]), 2),
        "chi2": round(chi, 2),
        "dof": int(gaps.size - 2),
        "gaps_us": [int(g) for g in gaps],
        "T_at_grid_edge": bool(t <= T_GRID[0] or t >= T_GRID[-1]),
    }


def fit_class(rows: list[Any], kind: str, keep: Any = None) -> dict[str, Any] | None:
    by_gap = pooled(rows, lambda r: r[3] if r[1] == kind and (keep is None or keep(r)) else None)
    gaps = np.array(sorted(g for g, c in by_gap.items() if np.all(c[3] > 0)), float)
    if gaps.size < 2:
        return None
    return decay_fit(gaps, np.array([by_gap[int(g)] for g in gaps]))


# --- real data ----------------------------------------------------------------------------


def calibration_t1(run: str) -> tuple[str, list[float], float]:
    """(file, T1 per qubit in us, median readout factor) of the history snapshot nearest the run."""
    when = datetime.strptime(run[:17], "%Y-%m-%dT%H%M%S")  # noqa: DTZ007 (UTC run name)
    best: tuple[float, Path] | None = None
    for path in sorted((ROOT / "docs/evidence/calibration/history/ibm_kingston").glob("2026*.json")):
        stamp = json.loads(path.read_text())["calibration"]
        offset = datetime.fromisoformat(stamp)
        utc = (offset - offset.utcoffset()).replace(tzinfo=None)  # type: ignore[operator]
        distance = abs((utc - when).total_seconds())
        if best is None or distance < best[0]:
            best = (distance, path)
    if best is None:
        raise ValueError("no calibration history")
    qubits = json.loads(best[1].read_text())["qubits"]
    factor = float(np.median([1 - q["e01"] - q["e10"] for q in qubits if q.get("e01") is not None]))
    return best[1].name, [np.nan if not q.get("t1") else q["t1"] * 1e6 for q in qubits], factor


def spearman(a: list[float], b: list[float]) -> dict[str, Any] | None:
    from scipy.stats import spearmanr

    if len(a) < 8:
        return None
    result = spearmanr(a, b)
    return {"n": len(a), "rho": round(float(result.statistic), 4), "p": float(f"{result.pvalue:.3g}")}


def per_qubit(rows: list[Any], kind: str) -> dict[int, dict[str, Any]]:
    """Slope per qubit at adjacent gaps below 34 us, for every qubit with a nonzero denominator."""
    by = pooled(rows, lambda r: r[2] if r[1] == kind and r[3] < 34 else None)
    return {q: slope(c) for q, c in sorted(by.items()) if np.all(c[3] > 0)}


def strata_rows(job: dict[str, Any]) -> list[tuple[str, float, str, int, np.ndarray]]:
    """Adjacent pairs below 34 us, one row each: class, share of ones of the predecessor, run, qubit, cell."""
    pubs = job["pubs"]
    data = [load_columns(job["run"], job["job"], p) for p in pubs]
    out = []
    for i, later in enumerate(pubs[1:]):
        gap = job["rep_delay_us"] + later["circuit_us"]
        if later["layered"] or gap >= 34:
            continue
        for q, read in pubs[i]["final"].items():
            if q in later["first"]:
                cells: Cells = {}
                x = bit(data[i], read)
                accumulate(cells, ("", 0, 0), x, bit(data[i + 1], later["first"][q]), 0, job["slot_us"])
                out.append((read[2].upper(), float(x.mean()), job["run"], int(q), cells[("", 0, 0)]))
    return out


def strata(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    """Exploratory, added after a review: class P by its share of ones, and the qubits that carry class G."""
    rows = [row for part in ordered_map(strata_rows, jobs, min_items=2) for row in part]
    weight: dict[tuple[str, int], float] = collections.defaultdict(float)
    for kind, _, run, q, cell in rows:
        if kind == "G":
            weight[run, q] += float(cell[1].sum())
    top = sorted(weight, key=lambda k: -weight[k])[:5]
    groups = {
        "P_ones_below_0.2": [r for r in rows if r[0] == "P" and r[1] < 0.2],
        "P_ones_0.2_to_0.8": [r for r in rows if r[0] == "P" and 0.2 <= r[1] <= 0.8],
        "P_ones_above_0.8": [r for r in rows if r[0] == "P" and r[1] > 0.8],
        "G": [r for r in rows if r[0] == "G"],
        "G_without_top_5_qubit_runs": [r for r in rows if r[0] == "G" and (r[2], r[3]) not in top],
    }
    out: dict[str, Any] = {}
    for name, chosen in groups.items():
        total = sum((r[4] for r in chosen), np.zeros((4, BLOCKS)))
        out[name] = {"pairs": len(chosen), "numerator": round(float(total[0].sum()), 1), **slope(total)}
    out["G_share_of_top_5_qubit_runs"] = round(sum(weight[k] for k in top) / sum(weight.values()), 4)
    return out


def lines(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    """Exploratory: on the job that weighs most in class G, whether a 29.7 or 60 Hz line can carry the excess.

    A line of the rate enters the adjacent estimate and the same-circuit estimate with the gains below; a persistence
    that ends within one slot enters the first alone.
    """
    (job,) = [j for j in jobs if j["run"].startswith("2026-12-15T074739")]
    slot = job["slot_us"]

    def gain(hertz: float, aligned: int) -> float:
        waves = [math.cos(2 * math.pi * hertz * k * slot * 1e-6) for k in (aligned, *offsets(slot, aligned))]
        return waves[0] - sum(waves[1:]) / 4

    totals: dict[tuple[str, int], np.ndarray] = {}
    for (kind, q, gap), cell in job_cells(job)["cells"].items():
        if kind == "S" or (kind == "G" and gap < 34):
            totals[kind, q] = totals.get((kind, q), 0) + cell
    heavy = sorted((q for k, q in totals if k == "G"), key=lambda q: -totals["G", q][1].sum())[:6]
    return {
        "run": job["run"],
        "slot_us": slot,
        "gains": {
            f"{f}_Hz": {"adjacent": round(gain(f, 0), 4), "same_circuit": round(gain(f, 1), 4)} for f in (29.7, 60.0)
        },
        "qubits": {str(q): {"adjacent": slope(totals["G", q]), "same_circuit": slope(totals["S", q])} for q in heavy},
    }


def wrap_matched(rows: list[Any], kind: str) -> dict[str, Any] | None:
    """Exploratory, added after the outcomes: wrap pairs against adjacent pairs on the same qubit and run."""
    wrap = kind + "W"
    both = {(r[0], r[2]) for r, c in rows if r[1] == wrap and c[1].sum() > 0} & {
        (r[0], r[2]) for r, c in rows if r[1] == kind and r[3] < 34 and c[1].sum() > 0
    }
    if not both:
        return None
    subset = [(r, c) for r, c in rows if (r[0], r[2]) in both and r[1] in (kind, wrap) and r[3] < 34]
    totals = pooled(subset, lambda r: r[1])
    a, w = totals[kind], totals[wrap]
    delta = replicates(w) - replicates(a)
    return {
        "qubit_runs": len(both),
        "adjacent": slope(a),
        "wrap": slope(w),
        "wrap_minus_adjacent": round(float(w[0].sum() / w[1].sum() - a[0].sum() / a[1].sum()), 6),
        "se": round(float(np.sqrt((BLOCKS - 1) * np.mean((delta - delta.mean()) ** 2))), 6),
    }


def controls(classes: dict[str, Any]) -> dict[str, bool]:
    """The recorded control rules at 31 us on the full set; True is a pass."""
    value = {k: v["slope"] for k, v in classes.items()}
    error = {k: v["se"] for k, v in classes.items()}
    out = {"same_pub_below_quarter_of_G": abs(value["S@1ms"]) < value["G@31"] / 4}
    for kind in ("G", "P"):
        here = f"{kind}@31"
        wrap = f"{kind}W@31"
        out[f"wrap_agrees_{kind}"] = abs(value[wrap] - value[here]) <= 3 * float(np.hypot(error[wrap], error[here]))
        out[f"other_qubit_below_quarter_{kind}"] = abs(value["X" + here]) < value[here] / 4
        out[f"shuffle_reads_zero_{kind}"] = abs(value["H" + here]) <= 3 * error["H" + here]
    return {k: bool(v) for k, v in out.items()}


def build_result() -> dict[str, Any]:
    inventory = json.loads((HERE / "inventory.json").read_text())
    jobs = inventory["jobs"]
    done = ordered_map(job_cells, jobs, min_items=2)
    rows = [((d["run"], *key), cell) for d in done for key, cell in d["cells"].items()]
    classes: dict[str, Any] = {}
    for scope, since in (("all", ""), ("fresh", FRESH)):
        subset = [r for r in rows if r[0][0] >= since]
        by = pooled(subset, lambda r: (r[1], band(r[3]) if r[1] != "S" else "slot"))
        classes[scope] = {f"{k}@{g}": slope(c) for (k, g), c in sorted(by.items())}
        # The recorded control reads slots of at least 1 ms.
        long_slots = pooled(subset, lambda r: "S" if r[1] == "S" and r[3] >= 1000 else None)
        classes[scope]["S@1ms"] = slope(long_slots["S"])
    fits = {
        "P_all": fit_class(rows, "P"),
        "P_fresh": fit_class(rows, "P", lambda r: r[0] >= FRESH),
        "G_all": fit_class(rows, "G"),
    }
    # Matched comparison: the same qubit of the same run in both classes, gap below 34 us.
    have = {k: {(r[0], r[2]) for r, c in rows if r[1] == k and r[3] < 34 and c[1].sum() > 0} for k in ("G", "P")}
    both = have["G"] & have["P"]
    matched = pooled(rows, lambda r: r[1] if r[1] in have and r[3] < 34 and (r[0], r[2]) in both else None)
    difference = None
    if both:
        g, p = matched["G"], matched["P"]
        delta = replicates(g) - replicates(p)
        difference = {
            "qubit_runs": len(both),
            "G": slope(g),
            "P": slope(p),
            "G_minus_P": round(float(g[0].sum() / g[1].sum() - p[0].sum() / p[1].sum()), 6),
            "se": round(float(np.sqrt((BLOCKS - 1) * np.mean((delta - delta.mean()) ** 2))), 6),
        }
    # Per qubit against T1, and retests between runs.
    t1 = {run: calibration_t1(run) for run in sorted({j["run"] for j in jobs})}
    qubit_rows = []
    relation: dict[str, Any] = {}
    # Serial: the estimates and the comparisons of all 52 runs take 67 to 75 ms (6,230 cells, one thread).
    by_run: dict[str, list[Any]] = {run: [] for run in t1}
    for row in rows:
        by_run[row[0][0]].append(row)
    estimates = {(kind, run): per_qubit(by_run[run], kind) for kind in ("P", "G") for run in t1}
    for kind in ("P", "G"):
        betas, predicted = [], []
        for run in t1:
            for q, s in estimates[kind, run].items():
                if np.isfinite(t1[run][1][q]):
                    qubit_rows.append([kind, run, q, s["slope"], s["se"], s["den"], round(t1[run][1][q], 1)])
        by_qubit = per_qubit(rows, kind)
        for q, s in by_qubit.items():
            values = [t1[run][1][q] for run in t1 if np.isfinite(t1[run][1][q])]
            if values and s["den"] >= 200:
                betas.append(s["slope"])
                predicted.append(float(np.median(values)))
        relation[kind] = {"slope_vs_median_T1": spearman(betas, predicted), "qubits": len(by_qubit)}
    retest = []
    runs = list(t1)
    for i, first in enumerate(runs):
        for second in runs[i + 1 :]:
            for kind in ("P", "G"):
                a, b = estimates[kind, first], estimates[kind, second]
                shared = [q for q in a if q in b and a[q]["den"] >= 200 and b[q]["den"] >= 200]
                if len(shared) >= 30:
                    rho = spearman([a[q]["slope"] for q in shared], [b[q]["slope"] for q in shared])
                    retest.append({"class": kind, "runs": [first[:17], second[:17]], **(rho or {})})
    arms = []
    for job in jobs:
        if job["run"].startswith("2026-10-27T204605"):
            out = arm_cells(job)
            name, values, _ = t1[job["run"]]
            for (arm, q, _), cell in sorted(out["cells"].items()):
                entry = slope(cell) if np.all(cell[3] > 0) else {"slope": None}
                arms.append({"arm": arm, "qubit": q, "slot_us": job["slot_us"], "t1_us": round(values[q], 1), **entry})
    return {
        "inventory_sha256": hashlib.sha256((HERE / "inventory.json").read_bytes()).hexdigest(),
        "classes": classes,
        "controls": controls(classes["all"]),
        "exploratory_lines": lines(jobs),
        "exploratory_strata": strata(jobs),
        "exploratory_wrap_matched": {k: wrap_matched(rows, k) for k in ("G", "P")},
        "fits": fits,
        "matched_G_P": difference,
        "t1_relation": relation,
        "calibration": {
            run[:17]: {"file": n, "readout_factor": round(f, 4), "median_t1_us": round(float(np.nanmedian(v)), 1)}
            for run, (n, v, f) in t1.items()
        },
        "retest": retest,
        "arms": arms,
        "qubit_columns": ["class", "run", "qubit", "slope", "se", "den", "t1_us"],
        "qubits": qubit_rows,
    }


# --- synthetic study ----------------------------------------------------------------------


def uniform(label: str, n: int) -> np.ndarray:
    """n values in [0, 1) from the SHAKE-256 stream of the label; no random seed enters."""
    return np.frombuffer(hashlib.shake_256(label.encode()).digest(2 * n), dtype=np.uint16) / 65536.0


def synthetic_job(item: tuple[dict[str, Any], str, float, float, float]) -> dict[str, Any]:
    """Planted pairs on the real adjacent-pair design: survival s exp(-gap/T), optional drift."""
    job, case, s, t_us, drift = item
    pubs, n = job["pubs"], job["shots"]
    cells: Cells = {}
    naive: Cells = {}
    wave = 1.0 + drift * np.sin(2 * np.pi * 3 * np.arange(n) / n)
    for i in range(len(pubs) - 1):
        later = pubs[i + 1]
        if later["layered"]:
            continue
        gap = job["rep_delay_us"] + later["circuit_us"]
        survive = s * np.exp(-gap / t_us)
        for q, read in pubs[i]["final"].items():
            if q not in later["first"]:
                continue
            u = uniform(f"{case} {job['job']} {i} {q}", 5 * n).reshape(5, n)
            kind = read[2].upper()
            excited = (0.1 if drift else 0.01) * wave
            state = u[0] < (0.5 if kind == "P" else excited)
            following = (state & (u[1] < survive)) | (u[2] < excited)
            x = (state ^ (u[3] < 0.01)).astype(np.uint8)
            z = (following ^ (u[4] < 0.01)).astype(np.uint8)
            key = (kind, int(q), round(gap))
            accumulate(cells, key, x, z, 0, job["slot_us"])
            accumulate_naive(naive, key, x, z)
    return {"cells": cells, "naive": naive, "run": job["run"]}


def arm_covariance(keep1: float, keep2: float, up2: float, flip: bool) -> float:
    """Exact cov(y_n, y_n+1) of a stationary chain read once per slot, optionally with an x after the read.

    Levels 1 and 2 read 1 and keep the fractions keep1 and keep2 per slot, reset included;
    level 0 rises to them with probabilities 0.02 and up2, level 1 leaks to level 2 with up2. The x swaps 0 and 1 only.
    """
    up1 = 0.02
    decay = np.array([[1 - up1 - up2, up1, up2], [1 - keep1 - up2, keep1, up2], [1 - keep2, 0.0, keep2]])
    swap = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]) if flip else np.eye(3)
    step = swap @ decay
    pi = np.ones(3) / 3
    for _ in range(4000):
        pi = pi @ step
    y = np.array([0.0, 1.0, 1.0])
    return float((pi * y) @ step @ y - (pi @ y) ** 2)


def synthetic_result() -> dict[str, Any]:
    jobs = json.loads((HERE / "inventory.json").read_text())["jobs"]
    cases = (
        ("s0.8_T250", 0.8, 250.0, 0.0),
        ("s0.8_T95", 0.8, 95.0, 0.0),
        ("s0.5_T250", 0.5, 250.0, 0.0),
        ("drift_only", 0.0, 250.0, 0.8),
    )
    out: dict[str, Any] = {}
    for case, s, t_us, drift in cases:
        done = ordered_map(synthetic_job, [(j, case, s, t_us, drift) for j in jobs], min_items=2)
        rows = [((d["run"], *k), c) for d in done for k, c in d["cells"].items()]
        naive = [((d["run"], *k), c) for d in done for k, c in d["naive"].items()]
        by = pooled(rows, lambda r: (r[1], band(r[3])))
        out[case] = {
            "planted": {"s": s, "T_us": t_us, "drift": drift, "readout_error": 0.01},
            "slopes": {f"{k}@{g}": slope(c) for (k, g), c in sorted(by.items())},
            "naive_slopes": {f"{k}": slope(c) for k, c in sorted(pooled(naive, lambda r: r[1]).items())},
            "P_fit": fit_class(rows, "P"),
            "P_fit_gaps_below_34us": fit_class(rows, "P", lambda r: r[3] < 34),
        }
    chains = {
        "level_1_survives": (0.7, 0.7, 0.0),
        "reset_clears_level_1_level_2_survives": (0.02, 0.7, 0.01),
    }
    out["arm_covariance"] = {
        f"{name}_{'x_history' if f else 'prep0'}": round(arm_covariance(k1, k2, u2, f), 6)
        for name, (k1, k2, u2) in chains.items()
        for f in (False, True)
    }
    return out


def encode(result: dict[str, Any]) -> str:
    return json.dumps(result, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--synthetic", action="store_true")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = encode(synthetic_result() if args.synthetic else build_result())
    if args.out:
        args.out.write_text(text)
        return 0
    return 0 if args.check.read_text() == text else 1


if __name__ == "__main__":
    raise SystemExit(main())
