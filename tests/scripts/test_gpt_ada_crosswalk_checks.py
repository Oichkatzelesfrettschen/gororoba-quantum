"""Contracts of the exact checks behind the GPT-Ada preprint crosswalk."""

from __future__ import annotations

import gpt_ada_crosswalk_checks as checks


def test_hurwitz_radon_numbers() -> None:
    if [checks.hurwitz_radon(2**k) for k in range(2, 8)] != [4, 8, 9, 10, 12, 16]:
        raise AssertionError("rho(2^k)")


def test_basis_spans_attain_rho_through_a5_and_fall_short_at_a6() -> None:
    rows = checks.hurwitz_radon_table(6)
    spans = {row["level"]: row["max_span"] for row in rows}
    if spans != {2: 4, 3: 8, 4: 9, 5: 10, 6: 11}:
        raise AssertionError(f"basis spans {spans}")
    if {row["level"]: row["anticommuting_pairs"] for row in rows}[4] != 63:
        raise AssertionError("sedenion anticommuting pairs")


def test_non_anticommuting_pairs_are_the_zero_divisor_pairs() -> None:
    if checks.sedenion_pair_coincidence()["equal_to_zero_divisor_pairs"] is not True:
        raise AssertionError("pair sets differ")


def test_craig_register_saturates_rho_64() -> None:
    if checks.craig_register()["generators"] != 11:
        raise AssertionError("eleven generators")


def test_dst_window_and_exponents() -> None:
    result = checks.dst_balances()
    if result["window"] != "1/4 < AC/B^2 < 49/192" or result["casimir"] != "-21":
        raise AssertionError(f"balances {result}")


def test_stasheff_relation_excludes_octonions() -> None:
    if checks.stasheff_octonion()["a_infinity_with_m1_zero"] is not False:
        raise AssertionError("octonion m_2 associates")


def test_foldmerge_invariant() -> None:
    if checks.foldmerge_two_state()["limit"] != "11/8":
        raise AssertionError("two-state limit")
