"""Bounded checks of the moment-scaling producer: the second solver, the coefficient laws, J and the greedy rule."""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_moment_levels as levels  # noqa: E402
import cd_gram_moment_scaling as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_the_second_solver_matches_eigvalsh_and_sees_a_dropped_unit() -> None:
    support = (1, 6, 11, 12, 13, 40, 33, 50)
    dense = record.dense_gram(6, tuple((p, 1) for p in support))
    theta, residual = record.lanczos_top(record.gram_operator(6, support), 64, 40)
    expect(abs(theta - float(np.linalg.eigvalsh(dense)[-1])) < 1e-8, True)
    expect(residual < 1e-6, True)
    dropped, _ = record.lanczos_top(record.gram_operator(6, support[:-1]), 64, 40)
    expect(abs(dropped - theta) > 1e-3, True)


def test_coefficient_laws_read_bytes_as_stated() -> None:
    expect(record.coefficient("A", levels.Cursor([0x0100])), (2, 0))
    expect(record.coefficient("B", levels.Cursor([0x0300])), (4, 0))
    expect(record.coefficient("C", levels.Cursor([0xFC04])), (2, 1))
    expect(record.coefficient("C", levels.Cursor([0x0500])), (3, 0))


def test_truncation_on_unit_coefficients_matches_the_levels_rule() -> None:
    support = (3, 12, 20, 27, 5, 9)
    mine = record.truncation_family_item(("G", 5, tuple((p, 1) for p in support)))
    poly = record.gram_record.gram(5, record.gram_record.units(support)).charpoly()
    sums = record.gram_record.power_sums(poly, 112)
    expect(mine["degrees"]["112"]["degree"], levels.truncation(sums, levels.chebyshev(112)[:113], 36, 32))


def test_greedy_growth_adds_the_largest_eigenvalue_index() -> None:
    grown = record.greedy_support((4, 0))
    expect(len(grown), 8)
    expect(len(set(grown)), 8)
    expect(grown[0], 0)


def test_a_short_lanczos_run_fails_the_residual_threshold() -> None:
    support = (1, 6, 11, 12, 13, 40, 33, 50)
    expect(record.lanczos_top(record.gram_operator(6, support), 64, 3)[1] > 1e-6, True)


def test_moment_summary_matches_an_independent_normalization() -> None:
    n, support = 4, (1, 2, 5, 10, 12, 15)
    prep = levels.moment_prep((n, support))
    jmax = max(prep["degrees"].values())
    letters = tuple(tuple(pair) for pair in prep["letters"])
    blocks = [levels.block_item((n, letters, d, jmax)) for d in range(1 << n)]
    floor, group_mu = record.moment_floor((n, support))
    out = record.moment_summary(prep, blocks, floor, group_mu)
    m, count = len(support), len(prep["letters"])
    for k_text, cell in out["cells"].items():
        degree = prep["degrees"][k_text]
        t_k = levels.chebyshev(int(k_text))
        norm = sum(abs(t_k[j]) * Fraction(count, m * m) ** j for j in range(degree + 1))
        expect(abs(cell["log_norm_micro"] - math.log(norm) * 1e6) <= 2, True)
        x = int(k_text) * (floor + 0.5) / (levels.GRID * m * m)
        expect(abs(cell["x_micro"] - x * 1e6) <= 2, True)
        ratio = cell["ceiling_ratio_nano"] / 1e9
        log2_s = math.log2(ratio * out["fixed_dimension"]) + 2 * math.log2(norm) - 2 * n + 2 * math.log2(100)
        expect(abs(cell["log2_samples_micro"] - log2_s * 1e6) <= 2, True)
    expect(out["fixed_dimension"], group_mu)


def minimal_record(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    row = record.truncation_family_item(("G", 4, tuple((p, 1) for p in (0, 3, 5, 9, 12, 14, 1, 7))))
    drawn = {"moment": [], "laws": [], "greedy_starts": [(4, 0)], "values_read": 0, "repeats_skipped": 0}
    drawn |= {"bytes_dropped": 0, "law_bytes_skipped": 0}
    monkeypatch.setattr(record, "drawn_items", lambda: drawn)
    monkeypatch.setattr(record, "solver_supports", lambda: [])
    monkeypatch.setattr(record, "sources", lambda: {})
    monkeypatch.setattr(record, "summary", lambda result: {})
    monkeypatch.setattr(record, "verdicts", lambda result: {})
    keys = ("values_read", "repeats_skipped", "bytes_dropped", "law_bytes_skipped")
    result = {"schema": "cd-gram-moment-scaling-v1", "sources": {}, "draws": {k: 0 for k in keys}}
    return result | {"solver": [], "moment": [], "truncation": [row], "summary": {}, "verdicts": {}}


def test_validate_accepts_a_consistent_minimal_record(monkeypatch: pytest.MonkeyPatch) -> None:
    record.validate(minimal_record(monkeypatch))


def test_validate_rejects_a_doubled_s0(monkeypatch: pytest.MonkeyPatch) -> None:
    result = minimal_record(monkeypatch)
    result["truncation"][0]["s0_micro"] *= 2
    with pytest.raises(RuntimeError):
        record.validate(result)


def test_validate_rejects_a_record_without_greedy_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    result = minimal_record(monkeypatch)
    result["truncation"] = []
    with pytest.raises(RuntimeError):
        record.validate(result)


def test_solver_item_classifies_a_converged_residual() -> None:
    support = (1, 6, 11, 12, 13, 40, 33, 50)
    entry = record.solver_item((8, support))
    top = float(np.linalg.eigvalsh(record.dense_gram(8, tuple((p, 1) for p in support)))[-1])
    expect(entry["residual_class"], "below")
    expect(abs(entry["theta_grid_milli"] - top * levels.GRID * 1000) <= 1, True)


def test_the_degenerate_top_cluster_gives_a_small_residual() -> None:
    n, support = 12, tuple((2654435761 * i + 12345) % 4096 for i in range(1, 25))
    theta, residual = record.lanczos_top(record.gram_operator(n, support), 1 << n, 120)
    expect(residual < 1e-10, True)


def test_law_c_coefficients_set_scale_s0_and_rho() -> None:
    operand = ((3, -2), (12, 3), (20, 1), (27, -1), (5, 2), (9, -3))
    row = record.truncation_family_item(("C", 5, operand))
    expect(row["scale"], 12**2)
    s0 = (row["exact_floor"] + Fraction(1, 2)) / (levels.GRID * row["scale"])
    expect(row["s0_micro"], int(s0 * 10**6 // 1))
    expect(row["rho_ratio_micro"], round(levels.rho_star(float(s0)) / float(s0) * 10**6))


def test_greedy_takes_the_smallest_index_on_ties() -> None:
    grown = record.greedy_support((4, 0))
    support = [0]
    while len(support) < 8:
        tops = {
            c: float(np.linalg.eigvalsh(record.dense_gram(4, tuple((p, 1) for p in [*support, c])))[-1])
            for c in range(16)
            if c not in support
        }
        best = max(tops.values())
        support.append(min(c for c, v in tops.items() if v >= best - 1e-7 * (len(support) + 1) ** 2))
    expect(grown, tuple(support))


RECORD = json.loads((ROOT / "docs/evidence/cd-gram-moment-scaling/result.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("index", range(len(RECORD["moment"])))
def test_recorded_moment_floors_follow_from_their_supports(index: int) -> None:
    row = RECORD["moment"][index]
    support = tuple(row["support"])
    poly = record.gram_record.gram(row["n"], record.gram_record.units(support)).charpoly()
    m = len(support)
    expect(levels.largest_root_floor(levels.radical(poly), m - 1, m * m), row["exact_floor"])


@pytest.mark.parametrize("index", [i for i, t in enumerate(RECORD["truncation"]) if t["family"] == "G" and t["n"] == 7])
def test_recorded_greedy_rows_at_n7_follow_the_rule(index: int) -> None:
    row = RECORD["truncation"][index]
    support = [row["operand"][0][0]]
    while len(support) < 14:
        tops = {
            c: float(np.linalg.eigvalsh(record.dense_gram(7, tuple((p, 1) for p in [*support, c])))[-1])
            for c in range(128)
            if c not in support
        }
        best = max(tops.values())
        support.append(min(c for c, v in tops.items() if v >= best - 1e-7 * (len(support) + 1) ** 2))
    expect([p for p, _ in row["operand"]], support)
