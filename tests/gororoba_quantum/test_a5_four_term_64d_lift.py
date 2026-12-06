"""Bounded checks of the 64D lift record: one operand, its predicted tables and a mutant."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import a5_four_term_64d_lift as record  # noqa: E402

import pathion_four_term_block as pft  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_c8_lifts_keep_tables_and_double_the_nullity() -> None:
    terms = pft.OPERANDS["C8"]
    for lift in ("O0", "0O"):
        row = record.four_term_blocks(terms, lift)
        expect((row["table_matches_prediction"], row["kernel_reconstructed"]), (True, True))
        expect((row["nullity_32"], row["nullity_64"]), (8, 16))
    expect(record.eight_term_blocks(terms, "OmO")["nullity_64"], 16)
    expect(record.eight_term_blocks(terms, "OpO")["gram_doubled_32d"], True)
    expect(record.fold_parity(terms, "OpO"), {"rank": 16, "log2_index": 8})


def test_a_negated_sign_fails_the_prediction() -> None:
    def mutated(a: int, x: int) -> int:
        return -record.sign32(a, x) if (a, x) == (1, 2) else record.sign32(a, x)

    row = record.four_term_blocks(pft.OPERANDS["B12"], "O0", mutated)
    expect(row["table_matches_prediction"], False)


def test_fold_index() -> None:
    expect(record.build_fold_dets(), {"Z32": 2**16, "Z64": 2**32})
