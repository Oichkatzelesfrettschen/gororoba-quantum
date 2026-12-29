"""Fetch the SDSS lists of the layered analyzer and run its acceptance items A, B, C and E on them.

  fetch --data DIR --split development|held_out   templates and `lite` files over HTTPS
  develop --data DIR                              per-spectrum fits and the noise threshold, development only
  evaluate --data DIR --out FILE                  items A, B, C, E on the held-out set

Downloads stay in DIR, outside git. The seeds are fixed development seeds from a retained ANU draw.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from functools import partial
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import parallel  # noqa: E402
from spectra.classify import UNDECIDED, best_by_class, decide  # noqa: E402
from spectra.record import LOG_STEP, Record, doppler, make_record, read_sdss  # noqa: E402
from spectra.redshift import Fit, Template, fit_template, load_templates  # noqa: E402

SELECTION = ROOT / "docs" / "evidence" / "spectra-layers" / "selection.json"
TEMPLATE_URL = "https://classic.sdss.org/dr2/algorithms/spectemplates/spDR2-{index:03d}.fit"
SPECTRUM_URL = "https://data.sdss.org/sas/dr17/sdss/spectro/redux/26/spectra/lite/{plate:04d}/{name}"
# docs/evidence/anu_qrng/draw-2026-11-06T113431Z.json, indices 0 and 1.
CALIBRATION_SEED = 55884
DECISION_SEED = 52009
# The first study's threshold and mask, kept so that its records replay: 5 of 1000 development noise spectra are
# classified at 24 (calibration.json). The analyzer's own thresholds come from empty sky (spectra/calibration.json).
FIRST_DETECT = 24.0
FIRST_MASK = "any"
CALIBRATION_DRAWS = 1000
NOISE_DRAWS = 200
SHIFTS_KMS = np.linspace(-500.0, 500.0, 11)


def rows(split: str) -> list[dict]:
    return [row for row in json.loads(SELECTION.read_text(encoding="utf-8"))["spectra"] if row["split"] == split]


def file_name(row: dict) -> str:
    return f"spec-{row['plate']:04d}-{row['mjd']}-{row['fiber']:04d}.fits"


def fetch(data: Path, split: str) -> None:
    wanted = [(TEMPLATE_URL.format(index=i), data / "templates" / f"spDR2-{i:03d}.fit") for i in range(33)]
    wanted += [
        (SPECTRUM_URL.format(plate=row["plate"], name=file_name(row)), data / "lite" / file_name(row))
        for row in rows(split)
    ]
    for url, path in wanted:
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        partial_path = path.with_suffix(".part")
        command = ["curl", "-sSfL", "-A", "generic-client", "--connect-timeout", "20", "--max-time", "300"]
        command += ["--retry", "8", "--retry-all-errors", "-o", str(partial_path), url]
        subprocess.run(command, check=True)
        partial_path.rename(path)


def read(data: Path, row: dict) -> Record:
    return read_sdss(data / "lite" / file_name(row), mask=FIRST_MASK)


def plain(fit: Fit) -> dict:
    """The fields of a fit; a missing error is null, since JSON has no NaN."""
    return {k: None if isinstance(v, float) and np.isnan(v) else v for k, v in vars(fit).items()}


def analyze(data: Path, templates: list[Template], row: dict) -> dict:
    best = best_by_class(read(data, row), templates)
    return {**row, "best": {kind: plain(fit) for kind, fit in best.items()}, "verdict": verdict_of(best)}


def verdict_of(best: dict, detect: float = FIRST_DETECT) -> dict:
    verdict = decide(best, detect=detect)
    fit = verdict.best
    return {
        "label": verdict.label,
        "z": None if fit is None else fit.z,
        "z_error": None if fit is None else plain(fit)["z_error"],
        "template": None if fit is None else fit.template,
        "margin": verdict.margin,
    }


def noise_record(record: Record, seed: int, draw: int) -> Record:
    weight = record.weight
    generator = np.random.default_rng([seed, draw])
    noise = generator.standard_normal(len(weight)) / np.sqrt(np.where(weight > 0, weight, np.inf))
    return make_record(np.log10(record.wavelength), noise, weight)


def noise_best(data: Path, templates: list[Template], seed: int, sources: list[dict], draw: int) -> dict:
    record = noise_record(read(data, sources[draw % len(sources)]), seed, draw)
    return best_by_class(record, templates)


def noise(data: Path, templates: list[Template], seed: int, split: str, draws: int) -> list[dict]:
    work = partial(noise_best, data, templates, seed, rows(split))
    return parallel.ordered_map(work, range(draws), min_items=2)


def inject(data: Path, templates: list[Template], row: dict) -> list[dict]:
    """Shift one star and measure shifted minus unshifted velocity with the unshifted best template."""
    record = read(data, row)
    stars = [t for t in templates if t.kind == "STAR"]
    base = max((fit_template(record, t) for t in stars), key=lambda fit: fit.delta)
    template = next(t for t in stars if t.name == base.template)
    return [
        {"plate": row["plate"], "fiber": row["fiber"], "injected": float(v), "recovered": float(moved - base.velocity)}
        for v in SHIFTS_KMS
        for moved in [fit_template(doppler(record, float(v)), template).velocity]
    ]


def threshold_from(sample: list[dict]) -> float:
    """Smallest threshold, rounded up, leaving at most 0.5 percent of the sample classified."""
    verdicts = [decide(best, detect=0.0) for best in sample]
    values = sorted(v.best.delta for v in verdicts if v.label != UNDECIDED and v.best is not None)
    allowed = int(0.005 * len(sample))
    return float(np.ceil(values[-allowed - 1])) if len(values) > allowed else 0.0


def summarize(results: list[dict]) -> dict:
    count = len(results)
    right_class = sum(r["verdict"]["label"] == r["class"] for r in results)
    right_z = sum(
        r["verdict"]["z"] is not None and abs(r["verdict"]["z"] - r["z"]) < 0.003 * (1 + r["z"]) for r in results
    )
    by_class = {
        kind: {
            "n": sum(r["class"] == kind for r in results),
            "class_right": sum(r["class"] == kind and r["verdict"]["label"] == kind for r in results),
            "undecided": sum(r["class"] == kind and r["verdict"]["label"] == UNDECIDED for r in results),
        }
        for kind in ("STAR", "GALAXY", "QSO")
    }
    return {"n": count, "A_class_right": right_class, "B_redshift_right": right_z, "by_class": by_class}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("fetch", "develop", "evaluate"))
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--split", choices=("development", "held_out"), default="development")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--noise-draws", type=int, default=CALIBRATION_DRAWS)
    args = parser.parse_args()
    if args.action == "fetch":
        fetch(args.data, args.split)
        return
    templates = load_templates(args.data / "templates")
    split = "development" if args.action == "develop" else "held_out"
    results = parallel.ordered_map(partial(analyze, args.data, templates), rows(split), min_items=2)
    record: dict = {"split": split, "T_detect": FIRST_DETECT, **summarize(results), "spectra": results}
    stars = [row for row in rows(split) if row["class"] == "STAR"]
    record["E_injections"] = [
        item
        for part in parallel.ordered_map(partial(inject, args.data, templates), stars, min_items=2)
        for item in part
    ]
    errors = [abs(i["recovered"] - i["injected"]) for i in record["E_injections"]]
    record["E_median_abs_error_kms"] = float(np.median(errors))
    record["E_wrong_sign"] = sum(
        abs(i["injected"]) >= 100 and i["recovered"] * i["injected"] <= 0 for i in record["E_injections"]
    )
    if args.action == "develop":
        sample = noise(args.data, templates, CALIBRATION_SEED, split, args.noise_draws)
        record["calibrated_T_detect"] = threshold_from(sample)
        record["noise_classified_at_T_detect"] = sum(decide(b, detect=FIRST_DETECT).label != UNDECIDED for b in sample)
        record["noise_draws"] = len(sample)
        if record["calibrated_T_detect"] != FIRST_DETECT:
            raise SystemExit(f"the calibration gives {record['calibrated_T_detect']}, and the code uses {FIRST_DETECT}")
    else:
        sample = noise(args.data, templates, DECISION_SEED, split, NOISE_DRAWS)
        record["C_noise_draws"] = len(sample)
        record["C_noise_classified"] = sum(decide(b, detect=FIRST_DETECT).label != UNDECIDED for b in sample)
    record["seeds"] = "fixed development seeds 55884 (calibration) and 52009 (item C), ANU draw indices 0 and 1"
    record["log_step"] = LOG_STEP
    if args.out:
        args.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k not in ("spectra", "E_injections")}, indent=1))
    for r in results:
        v = r["verdict"]
        print(r["class"], f"{r['z']:.5f}", v["label"], v["z"], v["template"], f"{v['margin']:.0f}")


if __name__ == "__main__":
    main()
