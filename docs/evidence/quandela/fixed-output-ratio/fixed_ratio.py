"""Output shares of modes 16 to 19 in December, corrected by weights measured from October counts or by t_out."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[3] / "results/quandela/runs"
MODES = range(16, 20)
FIT = "2026-10-31T*-qpu_belenos-belenos_mode_swap_interleaved-job-*"
TEST = "2026-12-14T*-qpu_belenos-gauge_*"
LEAST_SHARE = 0.05


def window_power(setting):
    """Ideal probability of the four modes for the photon that enters them."""
    if "blocks" not in setting:
        return np.array([abs(complex(*setting["column"][m])) ** 2 for m in MODES])
    block = next(b for b in setting["blocks"] if b["offset"] == MODES.start)
    (photon,) = block["photons"]
    real, imaginary = (np.array(setting["operator"][part]) for part in ("real", "imaginary"))
    power = (real[:, photon] ** 2 + imaginary[:, photon] ** 2)[MODES.start : MODES.stop]
    algebra = sum(p for p, role in zip(power, block["roles"], strict=True) if role != "dilation")
    if abs(algebra - float(Fraction(block["p_algebra"]))) > 1e-9 or abs(power.sum() - 1) > 1e-9:
        raise ValueError(f"{setting['name']}: the operator does not hold the stated block")
    return power


def load(run):
    """Ideal share, clicks and name of each setting of a run inside the four modes, with the t_out of its plan."""
    manifest, plan, results = (
        json.loads((run / f"{name}.json").read_text(encoding="utf-8")) for name in ("cases", "submission", "results")
    )
    if manifest["mitigations"] != []:
        raise ValueError(f"{run.name}: the server corrected these counts")
    t_out = next(v for k, v in plan["perfs_at_plan"].items() if k.startswith("Transmission per mode"))["t_out"]
    rows = []
    for setting, entry in zip(manifest["settings"], results["iterations"], strict=True):
        if "missing" in entry:  # the job of 06:05 was cut and lost six settings
            continue
        bound, seed = entry["iteration"], setting.get("compilation_seed", 0)  # the service echoes no seed as 0
        if bound["circuit_params"] != setting["circuit_params"] or bound["compilation_seed"] != seed:
            raise ValueError(f"{run.name}: a setting is bound to another iteration")
        power = window_power(setting)
        clicks = np.zeros(len(MODES))
        for outcome, count in entry["counts"].items():
            window = [int(v) for v in outcome.strip("|>").split(",")][MODES.start : MODES.stop]
            if sum(window) == 1:
                clicks[window.index(1)] += count
        rows.append((setting["name"], power / power.sum() if power.sum() > 1e-9 else None, clicks))
    return rows, np.array([t_out[m] for m in MODES])


def usable(rows):
    return [(n, p, c) for n, p, c in rows if p is not None and (p >= LEAST_SHARE).sum() >= 2]


def fit(rows):
    """Maximum-likelihood weights of the four modes, by the fixed point of the likelihood equations."""
    share, clicks = np.array([p for _, p, _ in rows]), np.array([c for _, _, c in rows])
    share = np.where(share < 1e-9, 0.0, share)
    clicks = np.where(share > 0, clicks, 0.0)
    weight = np.ones(len(MODES))
    for _ in range(100000):
        total = clicks.sum(axis=1) / (share @ weight)
        new = clicks.sum(axis=0) / (share * total[:, None]).sum(axis=0)
        new /= math.exp(np.log(new).mean())
        if np.abs(new - weight).max() < 1e-13:
            return new
        weight = new
    raise ValueError("the fit did not settle")


def errors(rows, weight):
    """Corrected share less ideal share of each distinct circuit, settings of one circuit averaged."""
    groups = defaultdict(list)
    for _, share, clicks in rows:
        corrected = clicks / weight
        groups[tuple(np.round(share, 6))].append(corrected / corrected.sum() - share)
    return np.array([np.mean(groups[key], axis=0) for key in sorted(groups)])


def rms(e):
    return float(np.sqrt((e**2).mean()))


def difference(a, b):
    """rms(a) - rms(b) with a jackknife error over the distinct circuits."""
    n = len(a)
    left = np.array([rms(np.delete(a, k, axis=0)) - rms(np.delete(b, k, axis=0)) for k in range(n)])
    error = math.sqrt((n - 1) / n * ((left - left.mean()) ** 2).sum())
    return {"difference": round(rms(a) - rms(b), 4), "error": round(error, 4)}


def reading(d):
    if abs(d["difference"]) < 2 * d["error"]:
        return "undecided"
    return "holds" if d["difference"] < 0 else "refuted"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    october = [row for run in sorted(RUNS.glob(FIT)) for row in usable(load(run)[0])]
    tests = [load(run) for run in sorted(RUNS.glob(TEST))]
    if len(tests) != 2 or not np.array_equal(tests[0][1], tests[1][1]):
        raise ValueError("the test needs two jobs of one t_out reading")
    december = [usable(rows) for rows, _ in tests]
    pooled, t_out = december[0] + december[1], tests[0][1]
    fixed = fit(october)
    kinds = {"none": np.ones(4), "t_out": t_out, "october_weights": fixed}
    found = {name: errors(pooled, weight) for name, weight in kinds.items()}
    p1 = difference(found["october_weights"], found["t_out"])
    p2 = difference(found["october_weights"], found["none"])
    control = [rms(errors(december[1 - k], fit(december[k]))) for k in (0, 1)]
    relative = {name: w / math.exp(np.log(w).mean()) for name, w in {**kinds, "december_counts": fit(pooled)}.items()}
    record = {
        "schema": "belenos-fixed-output-ratio-v1",
        "fit_settings": len(october),
        "test_settings": len(pooled),
        "test_circuits": len(found["none"]),
        "weights_modes_16_to_19": {k: [round(float(x), 3) for x in v] for k, v in relative.items()},
        "rms_error": {k: round(rms(e), 4) for k, e in found.items()},
        "P1_october_less_t_out": {**p1, "reading": reading(p1)},
        "P2_october_less_none": {**p2, "reading": reading(p2)},
        "control_fresh_weights_on_the_other_job": [round(x, 4) for x in control],
    }
    text = json.dumps(record, indent=1) + "\n"
    path = HERE / "result.json"
    if args.check:
        if path.read_text(encoding="utf-8") != text:
            sys.exit("result.json differs from the replay")
        print("result.json: recomputed")
    else:
        path.write_text(text, encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
