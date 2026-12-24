"""Bounded checks of the fixed-space producer: known values, both routes on small supports, kinds and mutants."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_fixed_space as record  # noqa: E402
import cd_gram_moment_levels as levels  # noqa: E402
import numpy as np  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_known_values_by_both_routes() -> None:
    for n, support, mu in ((2, (1,), 16), (4, (1, 10), 64), (5, (0, 1, 15, 17), 96)):
        group = record.group_route(n, support)
        expect(sum(group["blocks"]), mu)
        expect(record.block_route(n, support), group["blocks"])


def test_equality_support_reaches_the_bound() -> None:
    entry = record.support_item((4, (1, 4, 9, 10)))
    expect((entry["mu"], entry["bound"], entry["kind"]), (entry["bound"], 1 << (5 - entry["rho"]), "equal"))
    expect((entry["f1"], entry["f2"], entry["f3"], entry["f4"]), (True, True, True, True))


def test_rank_deficit_keeps_the_excess_in_the_two_blocks() -> None:
    entry = record.support_item((4, (0, 1, 4, 9, 10)))
    expect(entry["kind"], "rank_only")
    expect(entry["mu"] > entry["bound"], True)
    expect(entry["fixed_outside_0_and_top"], 0)
    expect(entry["mutant_rho_wrong"], True)


def test_large_classes_put_fixed_vectors_outside() -> None:
    entry = record.support_item((4, (0,)))
    expect(entry["kind"], "classes_only")
    expect(entry["fixed_outside_0_and_top"] > 0, True)
    expect(entry["mutant_rank_only_wrong"], True)


def test_a_flipped_sign_changes_the_group_route() -> None:
    support = (14, 19, 20, 23, 25, 26, 29, 30)
    expect(sum(record.group_route(5, support)["blocks"]), 4)
    expect(sum(record.group_route(5, support, flip=True)["blocks"]) != 4, True)


def test_kinds_cover_the_four_cases() -> None:
    expect(
        [record.kind(a, b) for a, b in ((True, True), (False, True), (True, False), (False, False))], list(record.KINDS)
    )


def test_the_commutant_route_reads_the_signs_from_cd_core() -> None:
    expect(record.commutant_dimension(4, (1, 4, 9, 10)), 4)
    expect(record.commutant_dimension(4, (1, 10)), 64)


def test_a_wrong_block_route_fails_f1(monkeypatch: pytest.MonkeyPatch) -> None:
    right = record.block_route

    def shifted(n: int, support: tuple[int, ...]) -> list[int]:
        return [b + (d == 1) for d, b in enumerate(right(n, support))]

    monkeypatch.setattr(record, "block_route", shifted)
    expect(record.support_item((4, (1, 4, 9, 10)))["f1"], False)


def test_a_bypassed_block_route_is_seen(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(record, "block_route", lambda n, support: [0] * (1 << n))
    entry = record.support_item((4, (1, 4, 9, 10)))
    expect((entry["f1"], entry["f2"]), (False, False))


def test_a_wrong_group_route_fails_f1(monkeypatch: pytest.MonkeyPatch) -> None:
    right = record.group_route

    def shifted(n: int, support: tuple[int, ...], flip: bool = False) -> dict[str, object]:
        out = right(n, support, flip)
        out["blocks"] = [b + (d == 1) for d, b in enumerate(out["blocks"])]
        return out

    monkeypatch.setattr(record, "group_route", shifted)
    expect(record.support_item((4, (1, 4, 9, 10)))["f1"], False)


def test_the_letter_map_tie_has_distinct_pairs_at_every_level() -> None:
    for n in (5, 6, 7, 8):
        indices = record.tie_indices(n)
        expect(len(set(indices)), 6)
        expect(len({p ^ q for p in indices for q in indices if p != q}) >= 10, True)


def test_the_letter_map_tie_rejects_a_sign_twist(monkeypatch: pytest.MonkeyPatch) -> None:
    right = levels.letter_map

    def twisted(n: int, p: int, q: int) -> tuple[np.ndarray, np.ndarray]:
        w, sign = right(n, p, q)
        u = np.arange(1 << n)
        chi = 1 - 2 * ((u if p < q else u ^ p ^ q) & 1)
        return w, sign * chi

    record.letter_map_tie(6)
    monkeypatch.setattr(levels, "letter_map", twisted)
    with pytest.raises(RuntimeError):
        record.letter_map_tie(6)
