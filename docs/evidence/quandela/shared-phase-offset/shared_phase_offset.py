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
       (--rule PATH | --fit PATH | --sensitivity PATH | --check)
  --rule simulates and writes the critical value and the power; it reads no count of a single output.
  --fit reads rule.json beside this file and the retained counts, and applies the rule.

The simulation is vectorized over the draws and runs in series over the 29 meshes: all meshes draw from one generator,
so another order would change the critical value that was fixed before the fit. --sensitivity was added after the fit:
it repeats the intervals with independent coupler errors beside the phase errors, and with another size in each mesh.
"""

from __future__ import annotations

import argparse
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
ALPHA, NULL_DRAWS, POWER_DRAWS, SEED = 0.005, 4000, 1000, 20261224
SIZES = (0.02, 0.03, 0.05, 0.08, 0.12)
SHARES = (0.1, 0.25, 0.5, 0.75, 1.0)
PHASE_AND_COUPLER = ((0.04, 0.04), (0.03, 0.06), (None, 0.0))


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


def rule(test: HeldOut) -> dict[str, Any]:
    rng = np.random.default_rng(SEED)
    null = {}
    for size in (*SIZES, None):
        drawn = test.draw(rng, NULL_DRAWS, size, 0.0)
        null[str(size or "mixed")] = {
            "mean_distance": round(distance(drawn), 3),
            "critical": round(float(np.quantile(test(drawn), 1 - ALPHA)), 3),
        }
    critical = max(row["critical"] for row in null.values())

    def fires(size: float, share: float, **couplers: float) -> dict[str, float]:
        r = test(test.draw(rng, POWER_DRAWS, size, share, **couplers))
        low, middle, high = np.quantile(r, [0.025, 0.5, 0.975])
        return {
            "fires": round(float((r > critical).mean()), 2),
            "low": round(float(low), 2),
            "median": round(float(middle), 2),
            "high": round(float(high), 2),
        }

    return {
        "schema": "belenos-shared-phase-offset-rule-v1",
        "meshes": len(test.totals),
        "phase_shifters": test.phases.shape[1],
        "clicks": [int(test.totals.min()), int(test.totals.max())],
        "alpha": ALPHA,
        "critical": critical,
        "null_by_phase_error_rad": null,
        "fresh_null_fires": fires(0.05, 0.0)["fires"],
        "power_by_phase_error_and_shared_part": {
            str(size): {str(share): fires(size, share) for share in SHARES} for size in SIZES[1:4]
        },
        "coupler_errors_alone_0.05_rad_by_fixed_part": {
            str(fixed): fires(0.0, 0.0, couplers=0.05, fixed=fixed) for fixed in (0.0, 0.5, 1.0)
        },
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


class Interval:
    """The central 95 percent of r for one (phase error, None for mixed sizes; coupler error; shared part; seed)."""

    def __init__(self, test: HeldOut) -> None:
        self.test = test

    def __call__(self, job: tuple[float | None, float, float, int]) -> dict[str, Any]:
        phase, couplers, share, index = job
        drawn = self.test.draw(np.random.default_rng([SEED, index]), NULL_DRAWS, phase, share, couplers=couplers)
        r = self.test(drawn)
        low, middle, high = np.quantile(r, [0.025, 0.5, 0.975])
        return {
            "phase_error_rad": phase or "mixed",
            "coupler_error_rad": couplers,
            "shared_part_of_the_phase_variance": share,
            "mean_distance": round(distance(drawn), 3),
            "low": round(float(low), 2),
            "median": round(float(middle), 2),
            "high": round(float(high), 2),
        }


def sensitivity(test: HeldOut) -> dict[str, Any]:
    jobs = [(phase, angle, share) for phase, angle in PHASE_AND_COUPLER for share in SHARES[1:]]
    rows = input_switching.parallel.ordered_map(Interval(test), [(*job, k) for k, job in enumerate(jobs)], min_items=2)
    return {"schema": "belenos-shared-phase-offset-sensitivity-v1", "written": "after the fit", "rows": rows}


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
    mode.add_argument("--rule", type=Path)
    mode.add_argument("--fit", type=Path)
    mode.add_argument("--sensitivity", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    arch, phases, counts = settings()
    test = HeldOut(arch, phases, counts.sum(1))
    if args.rule:
        args.rule.write_text(json.dumps(rule(test), indent=1) + "\n", encoding="utf-8")
        return
    if args.sensitivity:
        args.sensitivity.write_text(json.dumps(sensitivity(test), indent=1) + "\n", encoding="utf-8")
        return
    fixed = json.loads((HERE / "rule.json").read_text(encoding="utf-8"))
    if args.fit:
        args.fit.write_text(json.dumps(fit(test, counts, fixed), indent=1) + "\n", encoding="utf-8")
        return
    stored = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
    varied = json.loads((HERE / "sensitivity.json").read_text(encoding="utf-8"))
    same = close(rule(test), fixed) and close(fit(test, counts, fixed), stored) and close(sensitivity(test), varied)
    if not same:
        raise SystemExit("shared_phase_offset: the record differs from the recomputation")


if __name__ == "__main__":
    main()
