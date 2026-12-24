"""Fit of the gate errors of a star to its framed circuits, and the prediction of the compiled circuit held out of it.

The frames of one circuit show each coherent error with other signs, so their outcome counts determine the errors: an SX
error per qubit, a conditional, a leaf and a center phase per coupler, a CZ loss factor, a T2 factor and, in the larger
model, a leakage per coupler. fit() is damped least squares on the outcome frequencies; predict() carries its covariance
to the reading of the compiled circuits, which the fit never sees.

The main program simulates the whole procedure (exploratory), with the verdict on the reading as measured and on the
reading displaced by a further 0.75 that no frame shows: devices with coherent errors, with leakage, with both, with
neither, and with conditional phases that move during the job, which neither model holds.

Usage: "$PYTHON" scripts/pauli_frame_fit.py [--devices N] [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import pauli_frames as frames  # noqa: E402

from parallel import ordered_map  # noqa: E402

CASE = "a5-complex-kernel-garnet"
OPERAND, NULL = "s124", "s808"
FRAMES, KEPT, COPIES = 16, 7200, 4  # kept shots per circuit at 10,000 sent and 72 percent kept
COHERENT, WITH_LEAKAGE = np.arange(model.PARAMETERS), np.arange(model.PARAMETERS + 3)
PRIOR = np.array([0.03] * 4 + [0.1] * 9 + [1.5] * 2 + [0.05] * 3)
STEP = np.array([0.002] * 4 + [0.004] * 9 + [0.02] * 2 + [0.004] * 3)
CASES = ("coherent", "leakage", "both", "none", "moving")
LIMIT = 1.25  # chi-square per degree of freedom above which the model is called incomplete
LEAKAGE_GAIN = 16.27  # fall of chi-square that three leakages must earn (level 0.001, three degrees of freedom)
AGREE = 3.0  # standard errors within which the prediction meets the held-out reading


def keys_of(operand: str) -> list[model.Key]:
    return [(operand, kind, sign) for kind in ("cplx", "real") for sign in ("minus", "plus")]


def law(device: model.Device, circuit: frames.Instructions, x: model.Array) -> model.Array:
    key = ("circuit", "", "")
    device.circuits[key] = circuit
    return device.law(key, x, "compiler")


def ratio(laws: list[model.Array]) -> float:
    zero = [float(p[: len(p) // 2].sum() / p.sum()) for p in laws]
    c, a = zero[1] - zero[0], zero[3] - zero[2]
    return (c - a) / (c + a)


def reading_error(counts: dict[model.Key, model.Array]) -> float:
    """Standard error of the reading of the compiled circuits from their shots."""
    total = 0.0
    for operand in (OPERAND, NULL):
        zero = [float(counts[k][: len(counts[k]) // 2].sum() / counts[k].sum()) for k in keys_of(operand)]
        shot = [p * (1 - p) / counts[k].sum() for p, k in zip(zero, keys_of(operand), strict=True)]
        c, a = zero[1] - zero[0], zero[3] - zero[2]
        total += 4 * (a**2 * (shot[0] + shot[1]) + c**2 * (shot[2] + shot[3])) / (c + a) ** 4
    return 8 * math.sqrt(total)


def reading(device: model.Device, sources: dict[model.Key, frames.Instructions], x: model.Array) -> float:
    """8 + 8 (r(s124) - r(s808)) of the compiled circuits under the errors x."""
    s124, s808 = (ratio([law(device, sources[k], x) for k in keys_of(o)]) for o in (OPERAND, NULL))
    return 8 + 8 * (s124 - s808)


def fit(
    device: model.Device, circuits: list[frames.Instructions], counts: list[model.Array], free: model.Array
) -> dict[str, Any]:
    """The errors, their covariance and the chi-square per degree of freedom of the counts."""

    def residuals(x: model.Array) -> model.Array:
        parts = []
        for circuit, count in zip(circuits, counts, strict=True):
            p, n = law(device, circuit, x), count.sum()
            parts.append((count / n - p) / np.sqrt(np.maximum(p, 1e-3) / n))
        return np.concatenate([*parts, (x / PRIOR)[free]])

    x = np.zeros(len(PRIOR))
    x[13] = 0.5
    x[model.PARAMETERS :] = 0.005 if len(free) > model.PARAMETERS else 0.0
    r, damping = residuals(x), 1e-3
    normal = np.eye(len(free))
    for _ in range(12):
        jacobian = np.stack([(residuals(x + STEP * (np.arange(len(x)) == n)) - r) / STEP[n] for n in free], 1)
        normal, gain = jacobian.T @ jacobian, 0.0
        for _ in range(6):
            trial = x.copy()
            trial[free] -= np.linalg.solve(normal + damping * np.diag(np.diag(normal)), jacobian.T @ r)
            trial[model.PARAMETERS :] = np.abs(trial[model.PARAMETERS :])
            after = residuals(trial)
            if after @ after < r @ r:
                gain = float(1 - (after @ after) / (r @ r))
                x, r, damping = trial, after, max(damping / 8, 1e-7)
                break
            damping *= 8
        if gain < 1e-3:
            break
    data = r[: -len(free)]
    freedom = len(data) - len(circuits) - len(free)
    return {
        "x": x,
        "covariance": np.linalg.inv(normal),
        "total": float(data @ data),
        "chi": float(data @ data) / freedom,
    }


def predict(
    device: model.Device, sources: dict[model.Key, frames.Instructions], found: dict[str, Any], free: model.Array
) -> tuple[float, float]:
    """The reading of the compiled circuits under the fitted errors, and its standard error."""
    middle = reading(device, sources, found["x"])
    slope = np.array(
        [(reading(device, sources, found["x"] + STEP * (np.arange(len(PRIOR)) == n)) - middle) / STEP[n] for n in free]
    )
    return middle, math.sqrt(float(slope @ found["covariance"] @ slope))


def verdict(measured: float, error: float, coherent: dict[str, Any], leakage: dict[str, Any]) -> dict[str, Any]:
    """The rule of docs/design/pauli-frame-spread.md on the held-out reading, from the summaries of the two fits."""
    leaks = coherent["total"] - leakage["total"] >= LEAKAGE_GAIN
    chosen = leakage if leaks else coherent
    size, spread = abs(measured - 4), math.hypot(error, chosen["se"] * math.sqrt(max(1.0, chosen["chi"])))
    agrees = abs(chosen["predicted"] - measured) < AGREE * spread
    carried = math.copysign(1, measured - 4) * (chosen["predicted"] - 4) >= size / 2
    if size < 3 * error:
        name = "nothing to explain"
    elif agrees and carried:
        name = "explained"
    elif not agrees and not carried:
        name = "not explained"
    else:
        name = "partly explained" if carried else "unresolved"
    return {"verdict": name, "leakage": leaks, "complete": chosen["chi"] < LIMIT}


def simulate(item: tuple[str, int]) -> dict[str, Any]:
    """One simulated run: framed counts, both fits, and the held-out reading of the compiled circuits."""
    case, seed = item
    device, draws = model.Device(CASE), np.random.default_rng([CASES.index(case), seed])
    sources = {k: device.circuits[k] for o in (OPERAND, NULL) for k in keys_of(o)}
    circuits = [frames.frame(sources[k], device.patch, draws) for _ in range(FRAMES) for k in keys_of(OPERAND)]
    size = {"coherent": 0.07, "both": 0.05, "moving": 0.05}.get(case, 0.01)
    x = np.zeros(len(PRIOR))
    x[:4], x[4:13] = 0.3 * size * draws.normal(size=4), size * draws.normal(size=9)
    x[13] = math.log(draws.uniform(1.5, 3.0))
    x[model.PARAMETERS :] = {"leakage": 0.05, "both": 0.03}.get(case, 0.0) * draws.uniform(0.5, 1.5, size=3)
    travel = np.zeros(len(PRIOR))
    travel[4:7] = 0.06 * draws.choice([-1, 1], size=3) if case == "moving" else 0.0
    times = draws.permutation(np.linspace(-1, 1, len(circuits)))
    counts = [
        draws.multinomial(KEPT, p / p.sum()).astype(float)
        for p in (law(device, c, x + t * travel) for c, t in zip(circuits, times, strict=True))
    ]
    compiled = {
        k: draws.multinomial(COPIES * KEPT, p / p.sum()).astype(float)
        for k, p in ((k, law(device, c, x)) for k, c in sources.items())
    }
    measured = 8 + 8 * (ratio([compiled[k] for k in keys_of(OPERAND)]) - ratio([compiled[k] for k in keys_of(NULL)]))
    out: dict[str, Any] = {"true": reading(device, sources, x), "measured": measured, "error": reading_error(compiled)}
    for name, free in (("coherent", COHERENT), ("leakage", WITH_LEAKAGE)):
        found = fit(device, circuits, counts, free)
        value, error = predict(device, sources, found, free)
        out[name] = {
            "chi": found["chi"],
            "total": found["total"],
            "predicted": value,
            "se": error,
            "phase_error": float(np.sqrt(np.mean((found["x"][4:13] - x[4:13]) ** 2))),
            "leakage": [round(float(v), 4) for v in found["x"][model.PARAMETERS :]],
        }
    out["rule"] = verdict(measured, out["error"], out["coherent"], out["leakage"])
    shifted = verdict(measured + 0.75, out["error"], out["coherent"], out["leakage"])
    out["rule_with_shared_cause"] = shifted
    return out


def rms(values: list[float]) -> float:
    return float(np.sqrt(np.mean(np.square(values))))


def summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {"devices": len(rows), "displacement": round(rms([r["true"] - 4 for r in rows]), 2)}
    for rule in ("rule", "rule_with_shared_cause"):
        names = [r[rule]["verdict"] for r in rows]
        out[rule] = {n: round(names.count(n) / len(rows), 2) for n in sorted(set(names))}
    out["leakage_found"] = round(float(np.mean([r["rule"]["leakage"] for r in rows])), 2)
    out["complete"] = round(float(np.mean([r["rule"]["complete"] for r in rows])), 2)
    for name in ("coherent", "leakage"):
        misses = [r[name]["predicted"] - r["true"] for r in rows]
        chi = [r[name]["chi"] for r in rows]
        out[name] = {
            "chi": [round(float(np.quantile(chi, q)), 2) for q in (0, 0.5, 1)],
            "prediction_error": round(rms(misses), 3),
            "stated_error": round(float(np.median([r[name]["se"] for r in rows])), 3),
            "largest_pull": round(max(abs(m) / r[name]["se"] for m, r in zip(misses, rows, strict=True)), 1),
            "phase_error": round(float(np.median([r[name]["phase_error"] for r in rows])), 4),
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--devices", type=int, default=16)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    items = [(case, seed) for case in CASES for seed in range(args.devices)]
    rows = ordered_map(simulate, items, min_items=1)
    table = {c: summary(rows[n * args.devices : (n + 1) * args.devices]) for n, c in enumerate(CASES)}
    text = json.dumps(table, indent=1)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
