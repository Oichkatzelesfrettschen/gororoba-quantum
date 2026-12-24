"""Do the served meshes of qpu:belenos share an offset for each phase shifter? One test with a rule fixed beforehand.

Data: the passing one-photon settings from input 20 of the jobs of 2026-11-28 to 2026-12-22, counts pooled by mesh.
Model of the share vector y of a mesh minus its ideal p0, linear in every unknown:

  y = E u + D v + B b + J (delta + own) + counting noise

  E u    one efficiency for each output, the same for all meshes;    D v  the mean effect of independent phase errors;
  B b    a uniform background;    J delta  an offset of each phase shifter that all meshes share;
  J own  phase errors of one mesh alone, which enter as covariance.

Statistic: each mesh is left out in turn. The first three terms are fitted once on the other meshes, for both models;
the shared offsets are fitted on what remains there and predict the mesh left out. The statistic is the correlation of
that prediction with the remainder of the mesh left out, over all meshes and outputs. Both prior widths are constants
below. The critical value comes from synthetic counts without a shared offset.

Usage: python3 docs/evidence/quandela/shared-phase-offset/shared_phase_offset.py
       (--fit PATH | --calibration PATH | --check)
  --fit reads rule.json beside this file and the retained counts, and applies the rule.
  --calibration simulates the null and the power again; it reads no count of a single output.

rule.json is the output of --rule in the version of this script at commit 93af08d76, before the fit; its digest is
pinned here. That version took its seed from a date and drew all runs from one generator. The calibration takes its
seed from the ANU quantum random number generator (docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json, index 540) and
adds coupler errors and error sizes that differ between meshes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "input-switching"))

import input_switching  # noqa: E402

mesh = input_switching.mesh
MODES = mesh.MODES
FIRST_DAY, LAST_DAY, SOURCE, PASS = "2026-11-28", "2026-12-22", 20, 0.4
SHARED_SD = OWN_SD = 0.05 / np.sqrt(2)
EFFICIENCY_SD, DEPHASING_SD, BACKGROUND_SD, FLOOR = 0.3, 2.0, 0.02, 0.003
ALPHA, DRAWS = 0.005, 4000
SEED = 38776
RULE = "0dadbffc2c3cd7753fd67b6b0ce72d19d0f78716518c53fff8a53a328fce0ff8"
SIZES = (0.02, 0.03, 0.05, 0.08, 0.12)
SHARES = (0.1, 0.25, 0.5, 0.75, 1.0)
ERRORS = ((0.03, 0.0), (0.05, 0.0), (0.08, 0.0), (None, 0.0), (0.04, 0.04), (0.03, 0.06), (0.015, 0.06))


def settings() -> tuple[list[Any], np.ndarray, np.ndarray]:
    """The common architecture, the phases of each mesh and its pooled one-click counts, ordered by mesh digest."""
    ideal = input_switching.Ideals()
    counts: dict[str, np.ndarray] = {}
    circuits: dict[str, list[Any]] = {}
    for _, run in input_switching.opening_states.collected():
        day = json.loads((run / "submission.json").read_text(encoding="utf-8"))["submitted_utc"][:10]
        if not FIRST_DAY <= day <= LAST_DAY:
            continue
        inner = mesh.raw_result(run)
        entries = inner.get("results_list") or [inner]
        for row in input_switching.one_photon_settings(run, ideal):
            if row["input"] != SOURCE or row["distance"] >= PASS:
                continue
            entry = entries[row["index"]]
            pooled = counts.setdefault(row["mesh"], np.zeros(MODES))
            for state, n in mesh.bscount(entry["results"]).items():
                if sum(state) == 1:
                    pooled[state.index(1)] += n
            circuits[row["mesh"]] = mesh.decode(entry["computed_circuit"])
    keys = sorted(counts)
    arch = mesh.run_architecture(circuits[keys[0]])
    if any(mesh.run_architecture(circuits[key]) != arch for key in keys):
        raise ValueError("the meshes differ in their couplers")
    phases = np.array([mesh.mesh_phases(arch, circuits[key]) for key in keys])
    return arch, phases, np.array([counts[key] for key in keys])


class HeldOut:
    """The linear maps from the departures of all meshes to the remainder and the prediction of each mesh left out."""

    def __init__(self, arch: list[Any], phases: np.ndarray, totals: np.ndarray) -> None:
        self.arch, self.phases, self.totals = arch, phases, totals
        meshes = len(totals)
        size = meshes * MODES
        self.ideal, slopes = mesh.jacobians(arch, phases, [SOURCE] * meshes)
        p = self.ideal
        efficiency = np.einsum("sm,mk->smk", p, np.eye(MODES)) - np.einsum("sm,sk->smk", p, p)
        dephased = np.array([mesh.channel(arch, list(row), SOURCE, sigma=0.05) for row in phases]) - p
        common = np.concatenate(
            [
                efficiency * EFFICIENCY_SD,
                dephased[:, :, None] * DEPHASING_SD,
                (1 / MODES - p)[:, :, None] * BACKGROUND_SD,
            ],
            axis=2,
        ).reshape(size, -1)
        flat = slopes.reshape(size, -1)
        offsets = flat @ flat.T
        within = offsets * np.kron(np.eye(meshes), np.ones((MODES, MODES)))
        noise = np.diag((p * (1 - p) / totals[:, None]).ravel() + FLOOR**2)
        nuisance = common @ common.T
        shared = SHARED_SD**2 * offsets
        plain = nuisance + (SHARED_SD**2 + OWN_SD**2) * within + noise
        own = OWN_SD**2 * within + noise
        self.remainder, self.prediction = np.eye(size), np.zeros((size, size))
        for s in range(meshes):
            out = np.arange(s * MODES, (s + 1) * MODES)
            rest = np.setdiff1d(np.arange(size), out)
            fit = np.linalg.solve(plain[np.ix_(rest, rest)], nuisance[rest]).T
            self.remainder[np.ix_(out, rest)] -= fit[out]
            trained = np.eye(len(rest)) - fit[rest]
            weights = np.linalg.solve((shared + own)[np.ix_(rest, rest)], shared[np.ix_(rest, out)]).T
            self.prediction[np.ix_(out, rest)] = weights @ trained

    def __call__(self, departures: np.ndarray) -> np.ndarray:
        flat = departures.reshape(len(departures), -1)
        z, x = flat @ self.remainder.T, flat @ self.prediction.T
        r: np.ndarray = (z * x).sum(1) / np.sqrt((z * z).sum(1) * (x * x).sum(1))
        return r

    def draw(
        self, rng: Any, draws: int, size: float | None, share: float, couplers: float = 0.0, fixed: float = 0.0
    ) -> np.ndarray:
        """Synthetic departures; size None gives each mesh its own error size, log-uniform between the ends of SIZES."""
        count = sum(kind == "bs" for kind, _, _ in self.arch)
        shared = rng.normal(0, 1, (draws, self.phases.shape[1])) * np.sqrt(share)
        shared_couplers = rng.normal(0, 1, (draws, count)) * np.sqrt(fixed)
        eta = np.exp(rng.normal(0, 0.1, (draws, MODES)))
        background = rng.uniform(0, 0.01, (draws, 1))
        out = np.empty((draws, len(self.totals), MODES))
        for s, total in enumerate(self.totals):
            each = np.exp(rng.uniform(np.log(SIZES[0]), np.log(SIZES[-1]), (draws, 1))) if size is None else size
            phase = each * (shared + rng.normal(0, 1, shared.shape) * np.sqrt(1 - share))
            angle = couplers * (shared_couplers + rng.normal(0, 1, shared_couplers.shape) * np.sqrt(1 - fixed))
            q = mesh.propagate(self.arch, list(self.phases[s]), SOURCE, dphi=phase, dtheta=angle) * eta
            q = (1 - background) * q / q.sum(1, keepdims=True) + background / MODES
            out[:, s] = rng.multinomial(int(total), q) / total - self.ideal[s]
        return out


def distance(departures: np.ndarray) -> float:
    return float(0.5 * np.abs(departures).sum(-1).mean())


class Draws:
    """The mean distance and the statistics of synthetic runs; the unit that parallel.ordered_map maps.

    A job is (phase error or None for mixed sizes, shared part, coupler error, its fixed part) and its number, which
    gives it a generator of its own.
    """

    def __init__(self, test: HeldOut) -> None:
        self.test = test

    def __call__(self, job: tuple[tuple[float | None, float, float, float], int]) -> tuple[float, np.ndarray]:
        (size, share, couplers, fixed), number = job
        drawn = self.test.draw(np.random.default_rng([SEED, number]), DRAWS, size, share, couplers, fixed)
        return distance(drawn), self.test(drawn)


def calibration(test: HeldOut, critical: float) -> dict[str, Any]:
    """The null and the power again, from another seed than the rule, and with errors that the rule leaves out."""
    nulls = [(size, 0.0, 0.0, 0.0) for size in (*SIZES, None)]
    couplers = [(0.0, 0.0, 0.05, fixed) for fixed in (0.0, 0.5, 1.0)]
    shared = [(size, share, angle, 0.0) for size, angle in ERRORS for share in SHARES]
    jobs = [*nulls, *couplers, *shared]
    drawn = input_switching.parallel.ordered_map(
        Draws(test), list(zip(jobs, range(len(jobs)), strict=True)), min_items=2
    )
    rows = []
    for (size, share, angle, fixed), (mean, r) in zip(jobs, drawn, strict=True):
        low, middle, high = np.quantile(r, [0.025, 0.5, 0.975])
        rows.append(
            {
                "phase_error_rad": "mixed" if size is None else size,
                "shared_part_of_the_phase_variance": share,
                "coupler_error_rad": angle,
                "fixed_part_of_the_coupler_variance": fixed,
                "mean_distance": round(mean, 3),
                "above_the_critical_value": round(float((r > critical).mean()), 3),
                "low": round(float(low), 2),
                "median": round(float(middle), 2),
                "high": round(float(high), 2),
            }
        )
    points = [float(np.quantile(r, 1 - ALPHA)) for _, r in drawn[: len(nulls)]]
    return {
        "schema": "belenos-shared-phase-offset-calibration-v1",
        "written": "after the fit",
        "draws": DRAWS,
        "largest_99.5_percent_point_of_the_nulls": round(max(points), 3),
        "rows": rows,
    }


def fit(test: HeldOut, counts: np.ndarray, fixed: dict[str, Any]) -> dict[str, Any]:
    departures = counts / counts.sum(1, keepdims=True) - test.ideal
    r = float(test(departures[None])[0])
    size = distance(departures)
    sizes = [row["mean_distance"] for row in fixed["null_by_phase_error_rad"].values()]
    if not min(sizes) <= size <= max(sizes):
        verdict = "undecided: the mean distance lies outside the simulated range"
    elif r > fixed["critical"]:
        verdict = "a shared offset predicts meshes left out"
    else:
        verdict = "no shared offset shown"
    fits = {
        error: [share for share, row in shares.items() if row["low"] <= r <= row["high"]]
        for error, shares in fixed["power_by_phase_error_and_shared_part"].items()
    }
    return {
        "schema": "belenos-shared-phase-offset-v1",
        "mean_distance": round(size, 3),
        "correlation": round(r, 3),
        "critical": fixed["critical"],
        "verdict": verdict,
        "shared_parts_that_hold_r_in_their_central_95_percent": fits,
    }


def close(a: Any, b: Any) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(close(a[key], b[key]) for key in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) <= 0.011
    return bool(a == b)


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fit", type=Path)
    mode.add_argument("--calibration", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = (HERE / "rule.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != RULE:
        raise SystemExit("shared_phase_offset: rule.json differs from the rule committed before the fit")
    rule = json.loads(data)
    arch, phases, counts = settings()
    test = HeldOut(arch, phases, counts.sum(1))
    if args.fit:
        args.fit.write_text(json.dumps(fit(test, counts, rule), indent=1) + "\n", encoding="utf-8")
        return
    again = calibration(test, rule["critical"])
    if args.calibration:
        args.calibration.write_text(json.dumps(again, indent=1) + "\n", encoding="utf-8")
        return
    stored = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
    kept = json.loads((HERE / "calibration.json").read_text(encoding="utf-8"))
    if not close(fit(test, counts, rule), stored) or not close(again, kept):
        raise SystemExit("shared_phase_offset: the record differs from the recomputation")


if __name__ == "__main__":
    main()
