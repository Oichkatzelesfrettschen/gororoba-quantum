"""The period sets with red noise over the whole band and a least statistic.

    period_sets_full_noise.py RELEASE [--out FILE] [--only PULSAR ...]
    period_sets_full_noise.py --score [--out FILE]

The first form scans the 46 pulsars and writes the record, the second prints the verdicts of a record against
PREDICTIONS-period-sets-full-noise.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import period_sets as ps  # noqa: E402
import period_sets_checks as checks  # noqa: E402
import period_sets_score as scorer  # noqa: E402

import parallel  # noqa: E402
from spectra import timing  # noqa: E402

SEED = 47826
NULLS, TRIALS = 1000, 200


def pulsar(item: tuple[int, str, str, str]) -> dict[str, Any]:
    index, par, tim, noise = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    name = Path(par).name.split("_")[0]
    model, toas = timing.load(Path(par), Path(tim))
    rng = np.random.default_rng([SEED, index])
    strength = timing.Marginal(timing.from_pint(model, toas))  # sets the amplitudes, as in the first test
    if "PLRedNoise" in model.components:
        model.remove_component("PLRedNoise")
    bare = timing.from_pint(model, toas)
    cycles = max(int(np.ceil(np.ptp(bare.days) / checks.SHORTEST)), checks.HARMONICS)
    data = checks.with_red_noise(bare, *checks.chain_red_noise(Path(noise), name), cycles)
    marginal, grid = timing.Marginal(data), timing.frequency_grid(data.days, checks.SHORTEST)
    scan = timing.Scan(marginal, grid, floor=ps.FLOOR)
    drop = ps.calibrated_drop(scan, rng, strength)
    least = float(np.quantile(peaks(scan, rng, drop, 0.0)[0], 0.99))
    out: dict[str, Any] = {
        "pulsar": name,
        "sha256": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (par, tim)},
        "span_years": float(np.ptp(data.days)) / timing.YEAR,
        "drop": drop,
        "least": least,
        "null_named": int(peaks(scan, rng, drop, least)[1].sum()),
        "nulls": NULLS,
    }
    for label, f in {
        "random": rng.uniform(grid[0], grid[-1], TRIALS),
        "300_d": np.full(TRIALS, 1 / ps.PERIOD),
    }.items():
        residuals = data.residual[:, None] + ps.plant(strength, f, rng.uniform(0, 2 * np.pi, TRIALS))
        got = ps.judge(scan, residuals, f, drop, least)
        out[label] = {
            "covered": int(got["covered"].sum()),
            "named": int(got["named"].sum()),
            "named_right": int((got["named"] & got["right"]).sum()),
            "peak_median": float(np.median(got["statistic"])),
            "trials": TRIALS,
        }
    print(json.dumps(out), flush=True)
    return out


def peaks(scan: timing.Scan, rng: np.random.Generator, drop: float, least: float) -> tuple[np.ndarray, np.ndarray]:
    """The highest statistic of NULLS noise draws, and whether each gets a name."""
    found = [(np.nanmax(s, axis=0), timing.named(s, drop, least=least)) for s in checks.in_blocks(scan, rng, NULLS)]
    highest, names = zip(*found, strict=True)
    return np.concatenate(highest), np.concatenate(names)


def score(rows: list[dict[str, Any]]) -> dict[str, Any]:
    share, wrong, verdict = scorer.share, scorer.wrong, scorer.verdict
    kinds = scorer.KINDS
    covered = [share(rows, k, "covered") for k in kinds]
    errors = [wrong(rows, k) for k in kinds]
    right = {k: share(rows, k, "named_right") for k in kinds}
    bad = sorted({r["pulsar"] for r in rows for k in kinds if wrong([r], k)[0] > 0.1})
    false = sum(r["null_named"] for r in rows) / sum(r["nulls"] for r in rows)
    (one,) = ([wrong([r], k)[0] for k in kinds] for r in rows if r["pulsar"] == "J1730-2304")
    return {
        "pulsars": len(rows),
        "Q1": [verdict(min(c[0] for c in covered) >= 0.95), covered],
        "Q2": [verdict(max(e[0] for e in errors) <= 0.05), errors],
        "Q3": [verdict(right["300_d"][0] >= 0.9), right["300_d"]],
        "Q4": [verdict(right["random"][0] >= 0.9), right["random"]],
        "Q5": [verdict(len(bad) <= len(rows) / 10), bad],
        "Q6": [verdict(false <= 0.01), false, max(r["null_named"] / r["nulls"] for r in rows)],
        "Q7": [verdict(max(one) <= 0.1), one],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path, nargs="?")
    parser.add_argument("--score", action="store_true")
    parser.add_argument("--out", type=Path, default=HERE / "period-sets-full-noise.json")
    parser.add_argument("--only", nargs="+")
    a = parser.parse_args()
    if a.score:
        print(json.dumps(score(json.loads(a.out.read_text())["pulsars"]), indent=1))
        return
    if a.release is None:
        parser.error("name the folder of the release, or --score")
    folder, items = a.release / "narrowband", []
    for i, r in enumerate(json.loads((HERE / "period-sets-fresh.json").read_text())["pulsars"]):
        par, tim = (str(next((folder / k).glob(f"{r['pulsar']}_*.nb.{k}"))) for k in ("par", "tim"))
        if not a.only or r["pulsar"] in a.only:
            items.append((i, par, tim, str(folder / "noise")))
    rows = parallel.ordered_map(pulsar, items, min_items=2)
    a.out.write_text(json.dumps({"seed": SEED, "pulsars": rows}, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
