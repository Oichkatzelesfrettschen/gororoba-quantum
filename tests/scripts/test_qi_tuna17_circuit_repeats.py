"""Bounded fixtures for the repeat scatter, the contrast sign and the power of the Tuna-17 bracketed design.

The expectations come from routes the script does not use: a covariance matrix for the variance of a batch contrast, a
numerical integral over the chi distribution for the power, and hand-written readings for the repeat.
"""

from __future__ import annotations

import datetime
import importlib.util
import math
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest
from scipy import integrate, stats

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "docs/evidence/qi-tuna17-interleaved-rounds/circuit_repeats.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("circuit_repeats", SCRIPT)
    if spec is None or spec.loader is None:
        raise ImportError(str(SCRIPT))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


repeats = load()


def same(found: object, wanted: object) -> None:
    if not found == wanted:
        raise AssertionError(f"found {found!r}, wanted {wanted!r}")


def batch(run: str, second: int, readings: dict[str, list[float]], unit: str = "x90-128") -> dict[str, Any]:
    begin = datetime.datetime(2026, 11, 20, 0, 0, tzinfo=datetime.UTC)
    names = list(readings)
    return {
        "run": run,
        "meta": {"unit": unit},
        "rows": dict.fromkeys(names),
        "started": {n: (begin + datetime.timedelta(seconds=second + 8 * i)).isoformat() for i, n in enumerate(names)},
        "p1": readings,
        "shots": 8192,
        "nqubits": 2,
    }


def test_the_contrast_is_class_minus_all_in_raw_p1() -> None:
    held = [batch("a", 0, {"xt-x90-128-A.cq": [0.7, 0.2], "xt-x90-128-all.cq": [0.4, 0.5]})]
    rows = [{"unit": "x90-128", "context": "A", "qubit": q} for q in (0, 1)]
    same([repeats.raw_contrast(held, r) for r in rows], pytest.approx([0.3, -0.3]))


def test_the_repeat_removes_the_binomial_part(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(repeats, "ROOT", tmp_path)
    for run in ("a", "b"):
        folder = tmp_path / repeats.RUNS / run
        folder.mkdir(parents=True)
        (folder / repeats.LADDER).write_bytes(b"same circuit")
    pair = [batch("b", 78, {repeats.LADDER: [0.6, 0.5]}), batch("a", 0, {repeats.LADDER: [0.4, 0.5]})]
    found = repeats.ladder_repeat(pair, {0: 0.004, 1: 0.004})
    same(found["runs"], ["a", "b"])
    same(found["seconds_apart"], 78.0)
    same(found["above_flag_z"], 1)
    same(found["rms_difference"], pytest.approx(math.sqrt(0.04 / 2), abs=1e-6))
    binomial = (0.4 * 0.6 + 0.6 * 0.4 + 0.25 + 0.25) / 8192
    same(found["scatter_variance"], pytest.approx((0.04 - binomial) / 2, abs=1e-6))
    (tmp_path / repeats.RUNS / "b" / repeats.LADDER).write_bytes(b"another circuit")
    with pytest.raises(SystemExit, match="differ"):
        repeats.ladder_repeat(pair, {0: 0.004, 1: 0.004})


def test_a_flag_is_inside_the_repeat_only_when_smaller() -> None:
    held = [batch("a", 0, {"xt-x90-128-A.cq": [0.70, 0.35], "xt-x90-128-all.cq": [0.40, 0.40]})]
    analysis = {
        "rows": [{"unit": "x90-128", "context": "A", "qubit": q, "flagged": True} for q in (0, 1)],
        "pair": [{"qubit": 1, "alone": 0.5, "all_driven": 0.4, "flagged": False}],
    }
    repeat = {"rows": [{"qubit": 0, "difference": -0.1}, {"qubit": 1, "difference": -0.1}]}
    found = repeats.flags_against_repeat(held, analysis, repeat)
    same([(r["qubit"], r["contrast"], r["inside_repeat"]) for r in found], [(0, 0.3, False), (1, -0.05, True)])


def test_a_reordered_batch_is_counted() -> None:
    kept = batch("a", 0, {"one": [0.0, 0.0], "two": [0.0, 0.0]})
    turned = batch("b", 0, {"one": [0.0, 0.0], "two": [0.0, 0.0]})
    turned["started"] = {"one": turned["started"]["two"], "two": turned["started"]["one"]}
    same(repeats.out_of_order([kept, turned]), 1)


def test_the_batch_deviations_match_a_covariance_matrix() -> None:
    scatter, seconds = 0.02, 80.0
    step = scatter * repeats.JOB_SPACING_SECONDS / seconds
    walk = step * np.minimum.outer(np.arange(1, 4), np.arange(1, 4))
    offsets = scatter / 2 * np.eye(3)
    shot = 0.25 / repeats.SHOTS * np.eye(3)
    bracketed, adjacent = np.array([-0.5, 1.0, -0.5]), np.array([-1.0, 1.0, 0.0])
    found = repeats.batch_deviations(scatter, seconds)
    for name, covariance in (("random_walk", walk + shot), ("independent_offsets", offsets + shot)):
        wanted = np.mean([w @ covariance @ w for w in (bracketed, adjacent)])
        same(found[name] ** 2, pytest.approx(wanted, rel=1e-12))


@pytest.mark.parametrize("effect", [0.0, 0.05, 0.12])
def test_the_power_matches_an_integral_over_the_chi_distribution(effect: float) -> None:
    sd, nu = 0.041, repeats.FREEDOM
    critical = float(stats.t.isf(0.05 / 27, nu))
    shift = effect * math.sqrt(repeats.BATCHES) / sd

    def density(x: float) -> float:
        return float(stats.norm.sf(critical * x / math.sqrt(nu) - shift) * stats.chi.pdf(x, nu))

    wanted, _ = integrate.quad(density, 0, 20, epsabs=1e-12, limit=200)
    same(repeats.power(effect, sd, critical), pytest.approx(wanted, abs=1e-8))
    if effect == 0.0:
        same(wanted, pytest.approx(0.05 / 27, abs=1e-8))
    same(repeats.flag_power((-effect, {"m": sd}, critical)), {"power_m": round(wanted, 4)})


def test_the_expected_q_is_one_without_scatter_and_grows_with_it() -> None:
    rows = [{"qubit": 0, "first": 0.5, "second": 0.5}]
    assumed = 2 * 0.25 / repeats.SHOTS + 2 * 0.004**2
    still = repeats.expected_q({"rows": rows, "scatter_variance": 0.0}, {0: 0.004}, 0.0)
    same(set(still.values()), {1.0})
    moved = repeats.expected_q({"rows": rows, "scatter_variance": 10 * assumed}, {0: 0.004}, 2 * assumed)
    same(moved, {"no_scatter": 1.0, "random_walk": 4.0, "independent_offsets": 11.0})
