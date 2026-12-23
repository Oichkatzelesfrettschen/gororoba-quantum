"""Bounded checks of the Gram-moment levels producer: detectors on known inputs, small exact cases, the L1c rule."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from flint import fmpz_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as gram_record  # noqa: E402
import cd_gram_moment_levels as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_cursor_reads_bytes_below_nine_bits() -> None:
    cursor = record.Cursor([0x1203, 0x0405, 7, 1, 2])
    expect(cursor.support(3, 2), (2, 3))
    expect(cursor.index(3), 4)
    expect(cursor.index(9), 7)
    expect(cursor.dropped_bytes, 1)
    expect(cursor.index(20), (65536 + 2) % (1 << 20))


def test_sign_row_matches_the_sign_table() -> None:
    for n in (3, 5):
        table = gram_record.sign_table(n).astype(np.int64)
        u = np.arange(1 << n)
        for a in range(1 << n):
            expect(record.sign_row(a, u, n).tolist(), table[a].tolist())


def test_brackets_on_known_roots() -> None:
    expect(record.largest_root_floor(fmpz_poly([6, -5, 1]), 2, 9), 3 * record.GRID - 1)
    bracket = record.lanczos_bracket(4, (1, 10))
    expect((bracket["rayleigh_floor"], bracket["lanczos_ceiling"]), (4 * record.GRID - 1, 4 * record.GRID + 1))
    entry = record.lambda_item((5, (3, 12, 20, 27)))
    expect(entry["exact_floor"], 8 * record.GRID - 1)
    expect(entry["rayleigh_floor"] in (entry["exact_floor"] - 1, entry["exact_floor"]), True)
    expect(entry["lanczos_ceiling"], entry["exact_floor"] + 2)


def test_gap_ratio_and_its_skip() -> None:
    expect(record.ratio_mean([0.0, 1.0, 3.0]), 0.5)
    expect(record.ratio_mean([5.0, 6.0]), None)
    entry = record.gap_item((5, (14, 19, 20, 23, 25, 26, 29, 30)))
    expect(entry["fourth_power"], True)
    expect(entry["integer_levels"][-1], 8)


def test_truncation_agrees_with_the_gram_moment_rule() -> None:
    sums = gram_record.power_sums(fmpz_poly([-2, 9, -9, 1]) * fmpz_poly([0, 1]), 40)
    for k in (6, 20, 40):
        expect(
            record.truncation(sums, record.chebyshev(k), 9, 4), gram_record.truncation_degree(sums, k, 9, 4)["degree"]
        )
    expect(abs(record.rho_star(1e-7) / 1e-7 - np.e) < 1e-3, True)


def test_block_route_equals_enumeration_and_a_dropped_letter_differs() -> None:
    support = (14, 19, 20, 23, 25, 26, 29, 30)
    letters = record.letters(5, support)
    q, fixed = record.block_q(5, letters, 2)
    expect(q[0], Fraction(1))
    expect(q[1], record.enumerated_q(5, letters, 1))
    expect(q[2], record.enumerated_q(5, letters, 2))
    expect(fixed, 4)
    expect(record.difference_rank(support), 4)
    if record.block_q(5, letters[:-1], 2)[0][2] == q[2]:
        raise AssertionError("dropping a letter leaves q_2 unchanged")


def synthetic_levels(law: object) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    for n in record.LAMBDA_LEVELS:
        m = 2 * n
        for t in range(record.LAMBDA_SUPPORTS):
            target = law(n) + (0.1 if t % 2 else -0.1)  # type: ignore[operator]
            floor = round(target * m * record.GRID)
            if n <= record.EXACT_LAMBDA_TOP:
                entries.append({"n": n, "exact_floor": floor, "rayleigh_floor": floor, "lanczos_ceiling": floor + 1})
            else:
                entries.append({"n": n, "rayleigh_floor": floor, "lanczos_ceiling": floor + 1})
    return entries


def test_boundedness_rule_takes_each_branch() -> None:
    expect(record.lambda_summary(synthetic_levels(lambda n: -1.4 + 2.4 * np.log(n)))["branch"], "saturation rejected")
    expect(record.lambda_summary(synthetic_levels(lambda n: 6.0 - 19.0 / n))["branch"], "saturation supported")


def unit_identities(n: int, t: int) -> tuple[bool, bool]:
    """L_p^T = -L_p for p > 0, as s(p, u) s(p, p xor u) = -1; L_t anticommutes with L_p for p outside {0, t}."""
    table = gram_record.sign_table(n).astype(np.int64)
    p, u = np.indices(table.shape)
    square = table * table[p, p ^ u]
    signs = np.where((p == 0) | (p == t), 1, -1)
    skew = bool((square == np.where(p == 0, 1, -1)).all())
    return skew, bool((table[t][p ^ u] * table == signs * table[p, t ^ u] * table[t]).all())


def test_unit_left_multiplications_are_skew_and_the_top_unit_anticommutes() -> None:
    # The whole loop is array arithmetic on tables of at most 2^14 signs, under 100 ms: 15 ms measured.
    for n in range(3, 8):
        expect(unit_identities(n, 1 << (n - 1)), (True, True))
    expect(unit_identities(4, 1), (True, False))


def test_m_is_a_level_and_mu_splits_between_two_blocks() -> None:
    for chosen in ((3, 9, 17, 30), (0, 5, 6, 12, 24)):
        gram = gram_record.gram(5, gram_record.units(chosen))
        expect([int(gram[i, 0]) for i in range(32)], [len(chosen)] + [0] * 31)
    support = (14, 19, 20, 23, 25, 26, 29, 30)
    word_letters = record.letters(5, support)
    parts = [record.block_item((5, tuple(word_letters), d, 1))[1] for d in range(32)]
    expect(record.fixed_by_block(parts), {"0": 2, "16": 2, "other": 0})
    expect(record.mixing_letters(5, word_letters), 0)
    expect(record.mixing_letters(5, [(0, 3), (16, 16), (16, 5)]), 2)


def test_the_two_families_need_not_exhaust_the_fixed_space() -> None:
    for n, support, mu in ((2, (1,), 16), (4, (1, 10), 64)):
        word_letters = record.letters(n, support)
        parts = [record.block_item((n, tuple(word_letters), d, 1))[1] for d in range(1 << n)]
        expect(sum(parts), mu)
        rank = record.difference_rank(support) if len(support) > 1 else 0
        expect(sum(parts) > 2 ** (1 + n - rank), True)


def test_the_doubling_rule_gives_the_sign_table() -> None:
    for n in (1, 2, 5):
        lower = gram_record.sign_table(n).astype(np.int64)
        expect(bool((record.doubled(lower) == gram_record.sign_table(n + 1)).all()), True)
    expect(bool((np.block([[lower, lower], [lower, -lower]]) == gram_record.sign_table(6)).all()), False)


def test_letter_counts_and_the_log_factor_range() -> None:
    support = (14, 19, 20, 23, 25, 26, 29, 30)
    expect(record.letter_counts((5, support)), (44, 0))
    entry = record.truncation_item((5, support))
    summary = record.truncation_summary([entry])
    for k, e in entry["degrees"].items():
        ratio = e["norm_ratio_micro"] / 10**6
        expected = abs(1 - ratio) * e["log_norm_micro"] / e["degree"]
        expect(abs(summary["largest_abs_log_factor_over_degree_micro"][k] - expected) < 10, True)
