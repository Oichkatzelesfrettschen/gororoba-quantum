"""Contracts of the random-element defect record: exact counts, closed forms and the retained record."""

from __future__ import annotations

from fractions import Fraction

import cd_random_defect_spectral as defect
import pytest


def test_self_test_rejects_a_flipped_sign_entry() -> None:
    defect.self_test()


@pytest.mark.parametrize("dim", [8, 16, 32])
def test_counts_equal_closed_forms(dim: int) -> None:
    table = defect.sign_table(dim)
    if defect.sector_sum(table) != (dim - 2) * (dim - 4) * (dim - 8) // 4:
        raise AssertionError(f"S({dim})")
    if defect.nonassociating_count(table) != (dim - 2) * (dim - 4) * (dim + 6) // 2:
        raise AssertionError(f"N({dim})")


def test_closed_forms_at_sixteen() -> None:
    if (defect.closed_alt(16), defect.closed_assoc(16), defect.closed_norm(16)) != (
        Fraction(7, 24),
        Fraction(231, 128),
        Fraction(7, 216),
    ):
        raise AssertionError("closed forms at D = 16 changed")


def test_retained_record_carries_every_dimension() -> None:
    import json

    record = json.loads(defect.RECORD.read_text(encoding="utf-8"))
    if [row["dim"] for row in record["samples"]] != list(defect.DIMS):
        raise AssertionError("record dimensions changed")
    for row in record["samples"]:
        for verdict in row["verdict"].values():
            if abs(verdict["z"]) > defect.Z_LIMIT:
                raise AssertionError(f"retained z outside the limit at {row['dim']}")
