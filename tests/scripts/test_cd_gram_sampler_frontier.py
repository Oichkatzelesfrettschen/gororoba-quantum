"""Bounded checks of the sampler-frontier producer: the proved bound, block route against enumeration, degrees."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as gram_record  # noqa: E402
import cd_gram_fixed_space as fixed_space  # noqa: E402
import cd_gram_moment_levels as levels  # noqa: E402
import cd_gram_sampler_frontier as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def small_case() -> tuple[dict[str, Any], list[tuple[list[int], int]]]:
    prep = record.prep_item((4, (1, 2, 5, 10, 12, 15)))
    jmax = max(prep["degrees"].values())
    letters = tuple(tuple(pair) for pair in prep["letters"])
    return prep, [levels.block_item((4, letters, d, jmax)) for d in range(16)]


def test_the_second_moment_stays_below_the_proved_bound() -> None:
    prep, blocks = small_case()
    for k_text in prep["degrees"]:
        expect(record.moment(prep, blocks, k_text) <= 1, True)


def test_the_block_route_matches_word_enumeration() -> None:
    prep, _ = small_case()
    letters = [tuple(pair) for pair in prep["letters"]]
    q, _ = levels.block_q(4, letters, 2)
    expect(q[1], levels.enumerated_q(4, letters, 1))
    expect(q[2], levels.enumerated_q(4, letters, 2))


def test_a_dropped_letter_changes_the_moment() -> None:
    prep, blocks = small_case()
    dropped = dict(prep, letters=prep["letters"][:-1])
    jmax = max(prep["degrees"].values())
    short = [levels.block_item((4, tuple(tuple(p) for p in dropped["letters"]), d, jmax)) for d in range(16)]
    expect(record.moment(dropped, short, "8") != record.moment(prep, blocks, "8"), True)


def test_degrees_and_supports_follow_the_predictions() -> None:
    expect(record.degrees_for(6, 24), (8, 16, 32))
    expect(record.degrees_for(6, 12), (8, 16))
    items = record.supports()
    expect(len(items), 16)
    expect(sorted({n for n, _ in items}), [5, 6, 7, 8])


def test_moment_matches_word_enumeration() -> None:
    prep = record.prep_item((4, (1, 2, 10)))
    letters = tuple(tuple(pair) for pair in prep["letters"])
    blocks = [levels.block_item((4, letters, d, prep["degrees"]["8"])) for d in range(16)]
    expect(record.moment(prep, blocks, "8"), record.enumerated_moment(prep, "8"))


def test_letters_are_the_pairs_with_a_nonzero_defect() -> None:
    support = (1, 2, 5, 10, 12, 15)
    left = {p: gram_record.left_matrix(4, ((p, 1),)) for p in support}
    direct = {(p, p) for p in support} | {
        (p, q)
        for p in support
        for q in support
        if p != q and (left[p].transpose() * left[q] + left[q].transpose() * left[p]).tolist() != [[0] * 16] * 16
    }
    expect({tuple(pair) for pair in record.prep_item((4, support))["letters"]}, direct)


def test_degrees_match_the_gram_moment_rule() -> None:
    support = (1, 2, 5, 10, 12, 15)
    prep = record.prep_item((4, support))
    poly = gram_record.gram(4, gram_record.units(support)).charpoly()
    sums = gram_record.power_sums(poly, 16)
    for k in (8, 16):
        expect(prep["degrees"][str(k)], gram_record.truncation_degree(sums, k, 36, 16)["degree"])


def minimal_record(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    prep, blocks = small_case()
    row = record.summary_item(prep, blocks)
    monkeypatch.setattr(record, "supports", lambda: [(4, (1, 2, 5, 10, 12, 15))])
    monkeypatch.setattr(record, "degrees_for", lambda n, m: (8, 16))
    monkeypatch.setattr(record, "sources", lambda: {})
    result: dict[str, Any] = {"schema": "cd-gram-sampler-frontier-v1", "sources": {}, "rows": [row]}
    result["verdicts"] = record.verdicts(result)
    return result


def test_validate_accepts_a_consistent_record(monkeypatch: pytest.MonkeyPatch) -> None:
    record.validate(minimal_record(monkeypatch))


@pytest.mark.parametrize(
    "field, value",
    [
        ("log2_samples_micro", 0),
        ("ratio_bracket_nano", [10**12, 10**12]),
        ("moment_bracket_nano", [0, 1]),
        ("degree", 9999),
    ],
)
def test_validate_rejects_a_tampered_cell(monkeypatch: pytest.MonkeyPatch, field: str, value: object) -> None:
    result = minimal_record(monkeypatch)
    result["rows"][0]["cells"]["8"][field] = value
    with pytest.raises(RuntimeError):
        record.validate(result)


def test_validate_rejects_a_wrong_mu(monkeypatch: pytest.MonkeyPatch) -> None:
    result = minimal_record(monkeypatch)
    result["rows"][0]["mu"] = 999999
    with pytest.raises(RuntimeError):
        record.validate(result)


def test_a_summary_row_matches_independent_values() -> None:
    support = (1, 2, 5, 10, 12, 15)
    prep, blocks = small_case()
    row = record.summary_item(prep, blocks)
    top = float(np.linalg.eigvalsh(np.array(gram_record.gram(4, gram_record.units(support)).tolist(), dtype=float))[-1])
    expect(row["exact_floor"], int(top * levels.GRID - 1e-9))
    expect(row["mu"], sum(fixed_space.group_route(4, support)["blocks"]))
    count, m = len(prep["letters"]), len(support)
    for k_text, cell in row["cells"].items():
        t_k = levels.chebyshev(int(k_text))
        norm = sum(abs(t_k[j]) * (count / (m * m)) ** j for j in range(cell["degree"] + 1))
        expect(abs(cell["log_norm_micro"] - np.log(norm) * 1e6) <= 2, True)


def test_build_result_assembles_every_block(monkeypatch: pytest.MonkeyPatch) -> None:
    support = (1, 2, 10)
    monkeypatch.setattr(record, "supports", lambda: [(4, support)])
    monkeypatch.setattr(record, "degrees_for", lambda n, m: (8,))
    monkeypatch.setattr(record, "sources", lambda: {})
    row = record.build_result()["rows"][0]
    prep = record.prep_item((4, support))
    expect(row["mu"], sum(fixed_space.group_route(4, support)["blocks"]))
    second = record.enumerated_moment(prep, "8")
    expect(row["cells"]["8"]["moment_bracket_nano"][0], int(second * 10**9 // 1))
