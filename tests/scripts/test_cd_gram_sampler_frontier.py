"""Bounded checks of the sampler-frontier producer: the proved bound, block route against enumeration, degrees."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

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
