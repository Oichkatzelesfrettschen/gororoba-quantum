#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The stated redshift error of quasars from repeat spectra; predictions-quasar-errors.md has the rules.

  develop --data D    compare error models on the 297 opened pairs and solve the frozen constants
  select              400 fresh pairs from catalog rows: quasar-pairs-rows.tsv, quasar-pairs-counts.json
  fetch --data D      the fresh `lite` files into D
  scan --data D       the best fit of each class and its misfit for each fresh file: quasar-pairs-fits.tsv
  evaluate            the fresh test: quasar-pairs.json
  ship                the analyzer's calibration.json: unflagged-calibration.json with the quasar error the test chose

develop and evaluate take --out FILE to write their record and --check FILE to compare with a written one. evaluate
reads the retained tables alone. select and fetch refuse unless this file and the predictions are committed and
unchanged.

The model: a spectrum states a quasar redshift error from its own scan. The part that differs between two spectra is
BIRGE_SCALE x (scan error) x sqrt(chi-square per degree of freedom of the best template fit). The part that two spectra
share when one template fits both is the template's offset error and MISMATCH_KMS in quadrature.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree
from scipy.special import erf
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import sky_and_repeats as study  # noqa: E402
import spectra_sdss as first  # noqa: E402

import parallel  # noqa: E402
from spectra import calibration  # noqa: E402
from spectra.record import C_KMS, LOG_STEP, Record, read_sdss, vacuum_record  # noqa: E402
from spectra.redshift import DEGREE, Fit, Template, fit_template, load_templates, scan  # noqa: E402

Row = dict[str, Any]
Key = tuple[int, int, int]

# Frozen constants; `develop` solves them again and stops when they differ.
BIRGE_SCALE = 1.84  # 68.27 percent of the opened pair differences lie within one stated error
MISMATCH_KMS = 97.1  # scatter_kms.QSO of sky-calibration.json: quasar templates against the survey, offsets set
INFLATED_SCALE = 2.48  # comparator: a bigger constant on the scan error alone, solved for the same share
CONSTANT_SCALE = 2.23  # comparator: a constant on the scan error with the same shared part, solved for the same share
MISFIT_SPLIT = 1.335  # median over the opened pairs of the geometric mean misfit of the two spectra

FRESH_PAIRS = 400
ONE_SIGMA_SHARE = 0.6826894921
SAME_PLACE_ARCSEC = 2.0
QSO_DETECT_RECORD = HERE / "unflagged-calibration.json"  # the analyzer's thresholds, offsets and old errors
PREDICTIONS = HERE / "predictions-quasar-errors.md"
ROWS, COUNTS, FITS, RESULT = (
    HERE / n
    for n in ("quasar-pairs-rows.tsv", "quasar-pairs-counts.json", "quasar-pairs-fits.tsv", "quasar-pairs.json")
)


def old_model() -> calibration.Calibration:
    return calibration.parse(json.loads(QSO_DETECT_RECORD.read_text()))


def scan_error(fit: Fit) -> float:
    """The curvature error of the scan peak in km/s."""
    return C_KMS * fit.z_error / (1 + fit.z)


def misfit(record: Record, template: Template, fit: Fit) -> float:
    """Chi-square per degree of freedom of cubic plus template at the peak lag, over the pixels the template covers."""
    record = vacuum_record(record)
    weight = record.weight
    lag = round(float(np.log10(1 + fit.z)) / LOG_STEP)
    rest = np.log10(record.wavelength) - lag * LOG_STEP
    model = np.interp(rest, template.loglam, np.nan_to_num(template.flux), left=0.0, right=0.0)
    use = (model != 0.0) & (weight > 0)
    basis = np.polynomial.legendre.legvander(np.linspace(-1.0, 1.0, len(weight)), DEGREE)[use]
    root = np.sqrt(weight[use])
    data = record.flux[use] * root
    coefficient = np.linalg.lstsq(basis * root[:, None], data, rcond=None)[0]
    residual = data - (basis * root[:, None]) @ coefficient
    # fit.delta is the drop in chi-square that the template adds to the polynomial.
    return float((residual @ residual - fit.delta) / (use.sum() - (DEGREE + 1) - 1))


def stated(fit: Fit, chi_per_dof: float, model: calibration.Calibration) -> calibration.Stated:
    """The redshift with the template's offset off, and the error of the frozen model in its two parts."""
    base = calibration.stated(fit, model)
    random = BIRGE_SCALE * scan_error(fit) * float(np.sqrt(chi_per_dof))
    return calibration.Stated(base.z, random, float(np.hypot(base.common, MISMATCH_KMS)))


def stated_by(name: str, fit: Fit, chi_per_dof: float, model: calibration.Calibration) -> calibration.Stated:
    if name == "new":
        return stated(fit, chi_per_dof, model)
    base = calibration.stated(fit, model)
    if name == "old":
        return base
    if name == "inflated":
        return calibration.Stated(base.z, INFLATED_SCALE * scan_error(fit), base.common)
    if name == "constant":
        shared = float(np.hypot(base.common, MISMATCH_KMS))
        return calibration.Stated(base.z, CONSTANT_SCALE * scan_error(fit), shared)
    raise ValueError(f"no error model named {name!r}")


MODELS = ("new", "old", "inflated", "constant")


def difference(a: calibration.Stated, b: calibration.Stated, one_template: bool, z: float) -> tuple[float, float]:
    """Velocity difference of two spectra and its stated error; a shared template cancels the shared part."""
    parts = [a.random, b.random] + ([] if one_template else [a.common, b.common])
    return C_KMS * (a.z - b.z) / (1 + z), float(np.hypot.reduce(parts))


# The likelihood law of sky_and_repeats.fit_errors, a tenth of the pairs five times as wide, fixed for every model.
def half_width_factor() -> float:
    """The 68.27 percent half width of that law in units of its core width."""
    core = study.CORE
    return float(
        brentq(lambda k: core * erf(k / 2**0.5) + (1 - core) * erf(k / 5 / 2**0.5) - ONE_SIGMA_SHARE, 0.5, 2.0)
    )


def mixture(miss: np.ndarray, variance: np.ndarray) -> np.ndarray:
    core = study.CORE

    def normal(width: float) -> np.ndarray:
        return np.asarray(np.exp(-0.5 * miss**2 / (width**2 * variance)) / (width * np.sqrt(2 * np.pi * variance)))

    return np.asarray(np.log(core * normal(1.0) + (1 - core) * normal(5.0) + 1e-300))


def gauss(miss: np.ndarray, variance: np.ndarray) -> np.ndarray:
    return np.asarray(-0.5 * miss**2 / variance - 0.5 * np.log(2 * np.pi * variance))


def shares(ratio: np.ndarray) -> Row:
    out: Row = {"n": len(ratio)}
    if len(ratio):
        out |= {f"within_{k}": int((ratio <= k).sum()) for k in (1, 2)}
        out |= {f"share_within_{k}": round(float(np.mean(ratio <= k)), 3) for k in (1, 2)}
    return out


def pair_misfit(pairs: list[Row]) -> np.ndarray:
    return np.sqrt(np.array([p["misfit"][0] * p["misfit"][1] for p in pairs]))


def differences(name: str, pairs: list[Row], model: calibration.Calibration) -> tuple[np.ndarray, np.ndarray]:
    """Velocity difference and stated error of each pair under one error model."""
    found = []
    for p in pairs:
        one, two = (stated_by(name, f, m, model) for f, m in zip(p["fits"], p["misfit"], strict=True))
        found.append(difference(one, two, p["one"], p["z"]))
    miss, error = np.array(found).T
    return miss, error


def judge(pairs: list[Row], model: calibration.Calibration) -> Row:
    """The four error models on the same pairs; they differ in the stated error alone."""
    out: Row = {}
    two = np.array([not p["one"] for p in pairs])
    low = pair_misfit(pairs) < MISFIT_SPLIT
    for name in MODELS:
        absolute = []
        for p in pairs:
            for f, m, r in zip(p["fits"], p["misfit"], p["rows"], strict=True):
                s = stated_by(name, f, m, model)
                absolute.append(abs(C_KMS * (s.z - r["z"]) / (1 + r["z"])) / s.velocity_error)
        miss, error = differences(name, pairs, model)
        ratio = np.abs(miss) / error
        out[name] = {"all": shares(ratio), "one_template": shares(ratio[~two]), "two_templates": shares(ratio[two])}
        out[name]["one_template_low_misfit"] = shares(ratio[~two & low])
        out[name]["one_template_high_misfit"] = shares(ratio[~two & ~low])
        out[name]["median_error_kms"] = round(float(np.median(error)), 1)
        out[name]["log_likelihood_mixture"] = round(float(mixture(miss, error**2).sum()), 1)
        out[name]["log_likelihood_gauss"] = round(float(gauss(miss, error**2).sum()), 1)
        out[name]["against_the_survey_one_spectrum"] = shares(np.array(absolute))
    return out


# Development: the opened quasars alone.

SPREAD_WINDOW_KMS = 3000.0  # the velocity window of a quasar line in lines.py
POSTERIOR_TEMPER = 10.0
WIDTH_DROP = 25.0  # five scan errors on a parabolic peak


def features(data: Path, templates: list[Template], offsets: dict[str, float], row: Row) -> Row:
    """What one spectrum's own quasar scan says, for the candidate error models."""
    record = vacuum_record(read_sdss(data / "lite" / first.file_name(row)))
    fits = {t.name: fit_template(record, t) for t in templates}
    best = max(fits.values(), key=lambda f: f.delta)
    kept = row["best"]["QSO"]
    if best.template != kept.template or abs(best.z - kept.z) > 1e-6:
        raise SystemExit(f"{first.file_name(row)}: the scan does not give the retained quasar fit")
    chi = misfit(record, next(t for t in templates if t.name == kept.template), kept)
    zero = {n: (1 + f.z) / (1 + offsets[n] / C_KMS) - 1 for n, f in fits.items()}
    apart = {n: C_KMS * (z - zero[best.template]) / (1 + best.z) for n, z in zero.items()}
    temper = max(chi, 1.0)
    weight = {n: float(np.exp((f.delta - best.delta) / (2 * temper))) for n, f in fits.items()}
    spread = float(np.sqrt(sum(weight[n] * apart[n] ** 2 for n in fits) / sum(weight.values())))
    total = square = 0.0
    width = 0.0
    for t in templates:
        lags, delta = scan(record, t)
        z = 10.0 ** (lags * LOG_STEP) - 1
        v = C_KMS * ((1 + z) / (1 + offsets[t.name] / C_KMS) - 1 - zero[best.template]) / (1 + best.z)
        near = np.abs(v) < SPREAD_WINDOW_KMS
        w = np.exp(np.clip((delta[near] - best.delta) / (2 * POSTERIOR_TEMPER), -700.0, 0.0))
        total, square = total + float(w.sum()), square + float((w * v[near] ** 2).sum())
        if t.name == best.template:
            low = high = int(np.argmax(delta))
            while low > 0 and delta[low - 1] > best.delta - WIDTH_DROP:
                low -= 1
            while high < len(delta) - 1 and delta[high + 1] > best.delta - WIDTH_DROP:
                high += 1
            width = (high - low + 1) / 2 * C_KMS * LOG_STEP * float(np.log(10.0))
    other = {n[-3:]: apart[n] for n in ("spDR2-029", "spDR2-032")}
    return {
        "misfit": chi,
        "spread": spread,
        "posterior": float(np.sqrt(square / total)),
        "width": width,
        "best": kept.template,
        "apart_032_029": other["032"] - other["029"],
    }


# Each candidate: the columns of the random part, each with one fitted factor, a fitted floor, and the shared part
# that enters when the two templates differ. M1 is the merely bigger constant.
CANDIDATES: dict[str, tuple[tuple[str, ...], str]] = {
    "M1_constant": (("scan",), "offset"),
    "M2_constant_mismatch": (("scan",), "mismatch"),
    "M3_peak_width": (("width",), "mismatch"),
    "M4_scan_posterior": (("scan", "posterior"), "mismatch"),
    "M5_misfit": (("birge",), "mismatch"),
    "M6_template_spread_added": (("scan", "spread"), "mismatch"),
    "M7_template_spread_shared": (("scan",), "spread"),
}
GRIDS = {
    "scan": np.arange(0.0, 4.01, 0.05),
    "birge": np.arange(0.0, 4.01, 0.05),
    "width": np.arange(0.0, 1.001, 0.01),
    "posterior": np.arange(0.0, 2.01, 0.05),
    "spread": np.arange(0.0, 3.01, 0.1),
}
FLOOR_GRID = np.arange(0.0, 150.1, 2.5)
SHARED_GRID = np.arange(0.0, 4.01, 0.1)
FOLDS = 5


class Table:
    """The columns of the opened pairs: one row a pair, one column a spectrum."""

    def __init__(self, pairs: list[Row], model: calibration.Calibration) -> None:
        ends = [[calibration.stated(f, model) for f in p["fits"]] for p in pairs]
        self.miss = np.array([difference(a, b, True, p["z"])[0] for (a, b), p in zip(ends, pairs, strict=True)])
        self.two = np.array([not p["one"] for p in pairs])
        self.fold = np.array([int(hashlib.sha256(p["object"].encode()).hexdigest(), 16) % FOLDS for p in pairs])

        def column(pick: Any) -> np.ndarray:
            return np.array([[pick(f, x) for f, x in zip(p["fits"], p["features"], strict=True)] for p in pairs])

        self.x = {
            "scan": column(lambda f, x: scan_error(f)),
            "birge": column(lambda f, x: scan_error(f) * np.sqrt(x["misfit"])),
            "width": column(lambda f, x: x["width"]),
            "posterior": column(lambda f, x: x["posterior"]),
            "spread": column(lambda f, x: x["spread"]),
        }
        self.offset = column(lambda f, x: calibration.stated(f, model).common)

    def shared(self, kind: str, factor: Any, index: np.ndarray, mismatch: float = MISMATCH_KMS) -> Any:
        base = (self.offset[index] ** 2).sum(axis=1)
        if kind == "mismatch":
            return base + 2 * mismatch**2
        if kind == "spread":
            return base + factor**2 * (self.x["spread"][index] ** 2).sum(axis=1)
        return base

    def variance(self, name: str, constants: list[Any], index: np.ndarray, gain: float = 1.0) -> np.ndarray:
        """Squared error of each pair difference; `gain` scales the random part and leaves the shared one."""
        columns, kind = CANDIDATES[name]
        random = 2 * constants[len(columns)] ** 2
        for factor, column in zip(constants, columns, strict=False):
            random = random + factor**2 * (self.x[column][index] ** 2).sum(axis=1)
        shared = self.shared(kind, constants[-1], index)
        return np.asarray(gain**2 * random + np.where(self.two[index], shared, 0.0))

    def fit(self, name: str, index: np.ndarray) -> list[float]:
        """Constants of the largest likelihood under the fixed law, over a grid."""
        columns, kind = CANDIDATES[name]
        grids = [GRIDS[c] for c in columns] + [FLOOR_GRID] + ([SHARED_GRID] if kind == "spread" else [])
        rest = np.meshgrid(*grids[1:], indexing="ij")
        best: tuple[float, list[float]] = (-np.inf, [])
        for head in grids[0]:
            constants = [head, *(r[..., None] for r in rest)]
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                score = mixture(self.miss[index], self.variance(name, constants, index)).sum(axis=-1)
            score = np.where(np.isfinite(score), score, -np.inf)
            at = np.unravel_index(int(np.argmax(score)), score.shape)
            if score[at] > best[0]:
                best = (float(score[at]), [float(head), *(float(r[at]) for r in rest)])
        return best[1]

    def gain(self, name: str, constants: list[float], index: np.ndarray) -> float:
        """The factor on the random part that puts 68.27 percent of these pairs within one stated error."""
        return solve(lambda g: np.abs(self.miss[index]) <= np.sqrt(self.variance(name, constants, index, g)))


def solve(within: Any, low: float = 0.05, high: float = 20.0) -> float:
    """Least factor whose share within one error reaches 68.27 percent; the share grows with the factor."""
    for _ in range(50):
        middle = (low + high) / 2
        if np.mean(within(middle)) < ONE_SIGMA_SHARE:
            low = middle
        else:
            high = middle
    return high


def cross_validate(table: Table, name: str) -> Row:
    """Held-out answers of one candidate in two forms of the stated error.

    `likelihood`: constants of the largest likelihood, stated error the 68.27 percent half width of the law.
    `quantile`: the same constants with the random part scaled until 68.27 percent of the training pairs lie within."""
    n = len(table.miss)
    factor = half_width_factor()
    variance = {form: np.zeros(n) for form in ("likelihood", "quantile")}
    for fold in range(FOLDS):
        train, test = np.flatnonzero(table.fold != fold), np.flatnonzero(table.fold == fold)
        constants = table.fit(name, train)
        variance["likelihood"][test] = table.variance(name, constants, test)
        variance["quantile"][test] = table.variance(name, constants, test, table.gain(name, constants, train))
    every = np.arange(n)
    out: Row = {"constants_on_all": [round(v, 3) for v in table.fit(name, every)]}
    miss = np.abs(table.miss)
    for form, value in variance.items():
        error = np.sqrt(value) * (factor if form == "likelihood" else 1.0)
        ratio = miss / error
        cell: Row = {"all": shares(ratio), "one_template": shares(ratio[~table.two])}
        cell["two_templates"] = shares(ratio[table.two])
        cell["median_error_kms"] = round(float(np.median(error)), 1)
        cell["log_likelihood_mixture"] = round(float(mixture(table.miss, value).sum()), 1)
        cell["log_likelihood_gauss"] = round(float(gauss(table.miss, value).sum()), 1)
        t3 = student.logpdf(table.miss / np.sqrt(value), 3) - 0.5 * np.log(value)
        cell["log_likelihood_student_3"] = round(float(t3.sum()), 1)
        out[form] = cell
    out["held_out_mixture_by_pair"] = mixture(table.miss, variance["likelihood"])
    return out


def paired(gain: np.ndarray) -> Row:
    """A per-pair gain of one model over another: its sum, the spread of the sum and the sum without the extremes."""
    order = np.sort(gain)
    return {
        "sum": round(float(gain.sum()), 3),
        "spread_of_the_sum": round(float(gain.std() * np.sqrt(len(gain))), 3),
        "mean": round(float(gain.mean()), 4),
        "sd": round(float(gain.std()), 4),
        "sum_without_the_five_best": round(float(order[:-5].sum()), 3),
    }


def strata(pairs: list[Row], model: calibration.Calibration) -> Row:
    """One-template pairs within one and two stated errors, by what the two spectra are like."""
    one = np.array([p["one"] for p in pairs])
    cuts = {
        "misfit": (pair_misfit(pairs), (0.0, 1.18, MISFIT_SPLIT, 1.72, np.inf)),
        "lower_sn": (np.array([min(r["sn"] for r in p["rows"]) for p in pairs]), (0.0, 4.0, 8.0, 16.0, np.inf)),
        "redshift": (np.array([p["z"] for p in pairs]), (0.0, 0.8, 1.6, 2.4, np.inf)),
        "lower_gain": (np.array([min(f.delta for f in p["fits"]) for p in pairs]), (0.0, 1500.0, 4000.0, np.inf)),
    }
    out: Row = {}
    for name in MODELS:
        miss, error = differences(name, pairs, model)
        ratio = np.abs(miss) / error
        out[name] = {}
        for label, (value, edges) in cuts.items():
            for low, high in zip(edges[:-1], edges[1:], strict=True):
                take = one & (value >= low) & (value < high)
                cell = shares(ratio[take]) | {"median_miss_kms": round(float(np.median(np.abs(miss[take]))), 1)}
                out[name][f"{label} {low:g} to {high:g}"] = cell
    return out


def opened_pairs(data: Path) -> tuple[list[Row], list[Row], calibration.Calibration]:
    """The opened quasar pairs with their features, and the other opened quasars with theirs."""
    model = old_model()
    rows = study.fitted("calibration") + study.fitted("test")
    quasars = [r for r in rows if r["class"] == "QSO" and r["set"] in STAGES_OF_QUASARS]
    templates = [t for t in load_templates(data / "templates") if t.kind == "QSO"]
    offsets = {t.name: model.offsets.get(t.name, (0.0, 0.0))[0] for t in templates}
    work = partial(features, data, templates, offsets)
    for row, found in zip(quasars, parallel.ordered_map(work, quasars, min_items=2), strict=True):
        row["features"] = found
    pairs = []
    for half in ("pair_calibration", "pair_test"):
        used, _ = study.pairs(quasars, half, "QSO", model)
        for p in used:
            p["object"] = p["rows"][0]["object"]
            p["features"] = [r["features"] for r in p["rows"]]
            p["misfit"] = [x["misfit"] for x in p["features"]]
        pairs += used
    return pairs, quasars, model


STAGES_OF_QUASARS = ("pair_calibration", "pair_test", "offsets", "science")


def develop(data: Path) -> Row:
    pairs, quasars, model = opened_pairs(data)
    table = Table(pairs, model)
    every = np.arange(len(pairs))
    out: Row = {"pairs": len(pairs), "two_templates": int(table.two.sum())}
    out["half_width_factor_of_the_law"] = round(half_width_factor(), 4)
    checked = parallel.ordered_map(partial(cross_validate, table), list(CANDIDATES), min_items=2)
    out["candidates"] = dict(zip(CANDIDATES, checked, strict=True))
    held = {name: cell.pop("held_out_mixture_by_pair") for name, cell in out["candidates"].items()}
    out["held_out_misfit_over_constant"] = paired(held["M5_misfit"] - held["M1_constant"])
    out["spectra_with_template_spread_under_1_kms"] = round(float(np.mean(table.x["spread"] < 1.0)), 3)
    frozen = {name: differences(name, pairs, model) for name in MODELS}
    over: Row = {}
    for name in MODELS[1:]:
        (miss, error), (other_miss, other_error) = frozen["new"], frozen[name]
        within = (np.abs(miss) <= error).astype(float) - (np.abs(other_miss) <= other_error)
        over[name] = {
            "share_within_one": paired(within),
            "log_likelihood_mixture": paired(mixture(miss, error**2) - mixture(other_miss, other_error**2)),
        }
    out["new_over_each_comparator"] = over
    out["one_template_strata"] = strata(pairs, model)
    out["median_pair_misfit"] = round(float(np.median(pair_misfit(pairs))), 3)

    random = (table.x["birge"] ** 2).sum(axis=1)
    miss = np.abs(table.miss)
    ablation: Row = {}
    for mismatch in (0.0, 50.0, MISMATCH_KMS, 150.0):
        shared = np.where(table.two, table.shared("mismatch", 0.0, every, mismatch), 0.0)
        scale = solve(lambda a, shared=shared: miss <= np.sqrt(a**2 * random + shared))
        ratio = miss / np.sqrt(scale**2 * random + shared)
        ablation[f"{mismatch:g}"] = {"birge_scale": round(scale, 3), "one_template": shares(ratio[~table.two])}
        ablation[f"{mismatch:g}"]["two_templates"] = shares(ratio[table.two])
    out["mismatch_ablation"] = ablation

    scan_only = (table.x["scan"] ** 2).sum(axis=1)
    offsets_only = np.where(table.two, table.shared("offset", 0.0, every), 0.0)
    both = np.where(table.two, table.shared("mismatch", 0.0, every), 0.0)
    out["solved"] = {
        "birge_scale": round(solve(lambda a: miss <= np.sqrt(a**2 * random + both)), 2),
        "inflated_scale": round(solve(lambda a: miss <= np.sqrt(a**2 * scan_only + offsets_only)), 2),
        "constant_scale": round(solve(lambda a: miss <= np.sqrt(a**2 * scan_only + both)), 2),
    }
    out["frozen_on_opened_pairs"] = judge(pairs, model)

    one = [r["features"]["apart_032_029"] for r in quasars if abs(r["features"]["apart_032_029"]) < SPREAD_WINDOW_KMS]
    out["templates_029_and_032_on_one_spectrum"] = {
        "spectra": len(one),
        "median_kms": round(float(np.median(one)), 1),
        "robust_sd_kms": round(float(1.4826 * np.median(np.abs(one - np.median(one)))), 1),
    }
    singles: Row = {}
    for group, signal in (("science", "ordinary"), ("science", "low"), ("offsets", "ordinary")):
        mine = [r for r in quasars if (r["set"], r["signal"]) == (group, signal)]
        cell: Row = {}
        for name in MODELS:
            found = []
            for r in mine:
                fit = max(r["best"].values(), key=lambda f: f.delta)
                if fit.kind != "QSO" or fit.delta < model.detect["QSO"] or np.isnan(fit.z_error):
                    continue
                s = stated_by(name, fit, r["features"]["misfit"], model)
                found.append(abs(C_KMS * (s.z - r["z"]) / (1 + r["z"])) / s.velocity_error)
            cell[name] = shares(np.array(found))
        singles[f"{group} {signal}"] = cell
    out["single_spectra_against_the_survey"] = singles
    return out


def check_solved(record: Row) -> None:
    frozen = {"birge_scale": BIRGE_SCALE, "inflated_scale": INFLATED_SCALE, "constant_scale": CONSTANT_SCALE}
    if record["solved"] != frozen:
        raise SystemExit(f"the opened pairs give {record['solved']}, and the code holds {frozen}")


# The fresh run.


def committed(root: Path, paths: list[Path]) -> None:
    """Stop unless each file is in HEAD of `root` with the bytes it has now."""
    for path in paths:
        name = path.resolve().relative_to(root.resolve()).as_posix()
        head = subprocess.run(["git", "-C", str(root), "cat-file", "blob", f"HEAD:{name}"], capture_output=True)
        if head.returncode != 0:
            raise SystemExit(f"{name} is not committed: commit the prediction before the fresh pairs are read")
        if not path.is_file() or head.stdout != path.read_bytes():
            raise SystemExit(f"{name} differs from HEAD: commit the prediction before the fresh pairs are read")


def gate(*more: Path) -> None:
    committed(ROOT, [PREDICTIONS, Path(__file__), *more])


def used_before() -> tuple[set[Key], set[str], list[tuple[float, float]]]:
    """Every spectrum, object and position of an earlier run, from the retained tables."""
    listed = study.catalog("calibration") + study.catalog("test")
    keys = {study.key(r) for r in listed}
    objects = {r["object"] for r in listed}
    places = []
    for name in ("file-facts.tsv", "fresh-facts.tsv"):
        with (HERE / name).open() as text:
            head = text.readline().rstrip("\n").split("\t")
            for line in text:
                row = dict(zip(head, line.rstrip("\n").split("\t"), strict=True))
                keys.add((int(row["plate"]), int(row["mjd"]), int(row["fiber"])))
                objects.add(row["object"])
                places.append((float(row["ra"]), float(row["dec"])))
    with (HERE / "unflagged-rows.tsv").open() as text:
        next(text)
        for line in text:
            cell = line.split("\t")
            keys.add((int(cell[4]), int(cell[5]), int(cell[6])))
    return keys, objects - {"", "0"}, places


def unit_vectors(places: list[tuple[float, float]]) -> np.ndarray:
    ra, dec = np.radians(np.array(places, dtype=float).reshape(-1, 2)).T
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def ranked_pairs(counts: Row) -> list[list[Row]]:
    """Every quasar pair in the order of the first selection, whose 300 pairs must come back at its head."""
    size = study.PAIRS["QSO"]
    study.PAIRS["QSO"] = 10**9
    try:
        rows = study.select_pairs("QSO", {study.key(r) for r in study.earlier_rows()}, counts)
    finally:
        study.PAIRS["QSO"] = size
    taken = [
        (r["object"], study.key(r))
        for stage in ("calibration", "test")
        for r in study.catalog(stage)
        if r["class"] == "QSO" and r["set"].startswith("pair_")
    ]
    if sorted((r["object"], study.key(r)) for r in rows[: len(taken)]) != sorted(taken):
        raise SystemExit("the catalog does not give the first selection again")
    return [rows[i : i + 2] for i in range(len(taken), len(rows), 2)]


def positions(objects: list[str]) -> dict[str, list[tuple[float, float]]]:
    out: dict[str, list[tuple[float, float]]] = {}
    for start in range(0, len(objects), 100):
        ids = ",".join(objects[start : start + 100])
        for r in study.query(f"select s.bestObjID as object,s.ra,s.dec from specObjAll s where s.bestObjID in ({ids})"):
            out.setdefault(r["object"], []).append((float(r["ra"]), float(r["dec"])))
    return out


def fresh_pairs(counts: Row, size: int = FRESH_PAIRS) -> list[Row]:
    """The next pairs in hash order with no object, spectrum or position of an earlier run."""
    keys, objects, places = used_before()
    tree = cKDTree(unit_vectors(places))
    reach = np.radians(SAME_PLACE_ARCSEC / 3600)
    out: list[Row] = []
    skipped: Counter[str] = Counter()
    candidates = ranked_pairs(counts)
    for start in range(0, len(candidates), 200):
        batch = candidates[start : start + 200]
        where = positions([pair[0]["object"] for pair in batch])
        for pair in batch:
            obj = pair[0]["object"]
            if obj in objects or any(study.key(r) in keys for r in pair):
                skipped["object or spectrum"] += 1
            elif min(tree.query(unit_vectors(where[obj]))[0]) <= reach:
                skipped["position"] += 1
            else:
                out += [row | {"set": "pair_fresh"} for row in pair]
                objects.add(obj)
                keys |= {study.key(r) for r in pair}
                if len(out) == 2 * size:
                    same_plate = sum(a["plate"] == b["plate"] for a, b in zip(out[::2], out[1::2], strict=True))
                    counts["fresh"] = {"taken": size, "on_one_plate": same_plate, "skipped": dict(skipped)}
                    return out
    raise SystemExit(f"{len(out) // 2} fresh pairs of {size}")


def select() -> None:
    gate()
    counts: Row = {}
    study.write_table(ROWS, study.COLUMNS, fresh_pairs(counts))
    COUNTS.write_text(json.dumps(counts, indent=1, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(counts, indent=1))


def fresh_rows() -> list[Row]:
    head, *lines = ROWS.read_text().splitlines()
    rows: list[Row] = [dict(zip(head.split("\t"), line.split("\t"), strict=True)) for line in lines]
    for row in rows:
        row.update({k: int(row[k]) for k in ("plate", "mjd", "fiber")})
        row.update({k: float(row[k]) for k in ("z", "z_err", "sn")})
    return rows


def fetch(data: Path) -> None:
    gate(ROWS)
    (data / "lite").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:  # transfers, not computation
        list(pool.map(partial(study.fetch_one, data), fresh_rows()))


def scan_one(data: Path, templates: list[Template], row: Row) -> Row:
    out = study.scan_one(data, templates, row)
    fit = study.best_of(out)["QSO"]
    template = next(t for t in templates if t.name == fit.template)
    record = read_sdss(data / "lite" / first.file_name(row))
    return out | {"QSO_misfit": f"{misfit(record, template, fit):.4f}"}


def scan_all(data: Path) -> None:
    work = partial(scan_one, data, load_templates(data / "templates"))
    rows = parallel.ordered_map(work, fresh_rows(), min_items=2)
    study.write_table(FITS, tuple(rows[0]), rows)


def evaluate() -> Row:
    head, *lines = FITS.read_text().splitlines()
    table = [dict(zip(head.split("\t"), line.split("\t"), strict=True)) for line in lines]
    found = {(int(r["plate"]), int(r["mjd"]), int(r["fiber"])): r for r in table}
    rows = fresh_rows()
    for row in rows:
        line = found[study.key(row)]
        row["best"], row["misfit"] = study.best_of(line), float(line["QSO_misfit"])
    model = old_model()
    used, fate = study.pairs(rows, "pair_fresh", "QSO", model)
    for pair in used:
        pair["misfit"] = [r["misfit"] for r in pair["rows"]]
    return {"pairs": fate, "models": judge(used, model)}


def choice(models: Row) -> str:
    """The error model that the rule of the prediction file takes: items V, X, AA, AD and AF for `new`, V and X for
    `constant`, else the present one. The rule was written before the pairs were read, this function after."""

    def share(name: str, group: str) -> float:
        cell = models[name][group]
        return float(cell["within_1"] / cell["n"])

    def windows(name: str) -> bool:
        return 0.61 <= share(name, "all") <= 0.76 and 0.62 <= share(name, "one_template") <= 0.78

    gains = share("new", "all") - share("old", "all") >= 0.05
    ahead = models["new"]["log_likelihood_mixture"] > models["constant"]["log_likelihood_mixture"]
    even = 0.52 <= share("new", "one_template_low_misfit") <= 0.76
    if windows("new") and gains and ahead and even:
        return "new"
    return "constant" if windows("constant") else "old"


def adopted(record: Row, models: Row) -> Row:
    """The calibration record with the quasar error that the fresh pairs chose."""
    chosen = choice(models)
    if chosen == "new":
        raise SystemExit("the analyzer has no misfit term")
    if chosen == "old":
        return record
    # Item Y: with 30 pairs or more of two templates and both shares outside 0.40 to 0.80, 97.1 km/s is not measured.
    two = [models[name]["two_templates"] for name in ("new", "constant")]
    if all(c["n"] >= 30 and not 0.40 <= c["within_1"] / c["n"] <= 0.80 for c in two):
        raise SystemExit("item Y fails: the error of two templates stays open, and no tested model leaves it out")
    scale, floor = record["scale"] | {"QSO": CONSTANT_SCALE}, record["floor_kms"] | {"QSO": 0.0}
    cell = models["constant"]["all"]
    pairs = record["pairs"] | {"QSO": {"source": RESULT.name, **cell}}
    return record | {
        "scale": scale,
        "floor_kms": floor,
        "pairs": pairs,
        "mismatch_kms": {"QSO": MISMATCH_KMS},
    }


def ship() -> None:
    if evaluate() != json.loads(RESULT.read_text()):
        raise SystemExit("the retained evaluation is not what the retained fits give")
    record = adopted(json.loads(QSO_DETECT_RECORD.read_text()), json.loads(RESULT.read_text())["models"])
    calibration.PATH.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")


def emit(record: Row, out: Path | None, check: Path | None) -> None:
    text = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
    if check is not None:
        if check.read_text() != text:
            raise SystemExit(f"{check.name} is not what this run gives")
        print(f"{check.name} matches")
        return
    if out is not None:
        out.write_text(text)
    print(text, end="")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("develop", "select", "fetch", "scan", "evaluate", "ship"))
    parser.add_argument("--data", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.action in ("develop", "fetch", "scan") and args.data is None:
        parser.error(f"{args.action} needs --data")
    if args.action == "develop":
        record = develop(args.data)
        emit(record, args.out, args.check)
        check_solved(record)
    elif args.action == "select":
        select()
    elif args.action == "fetch":
        fetch(args.data)
    elif args.action == "scan":
        scan_all(args.data)
    elif args.action == "ship":
        ship()
    else:
        emit(evaluate(), args.out or (None if args.check else RESULT), args.check)


if __name__ == "__main__":
    main()
