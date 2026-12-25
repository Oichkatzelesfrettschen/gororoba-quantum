"""G_2 nilpotent types, the index along the tower and the triality sum: the retained record and its verifier."""

from __future__ import annotations

import copy
import json
from fractions import Fraction
from pathlib import Path

import cd_g2_spin8_checks as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-g2-spin8-checks/result.json"


def test_retained_record_passes_its_verifier() -> None:
    record.verify(json.loads(RECORD.read_text()))


def test_verifier_rejects_a_repeated_row() -> None:
    data = json.loads(RECORD.read_text())
    data["signed_sums"].append(data["signed_sums"][0])
    with pytest.raises(AssertionError, match="one row"):
        record.verify(data)


def test_self_test_passes() -> None:
    record.self_test()


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("derivations", 2, "orbit"), "short A1"),
        (("derivations", 0, "jordan"), [7]),
        (("derivations", 0, "ranks"), [0]),
        (("derivations", 0, "derivation"), [[1, 1], [3, 1]]),
        (("signed_sums", 0, "count"), 9),
        (("signed_sums", 5, "first"), [[1, 1], [2, 1], [5, 1], [10, -1]]),
        (("index", 1, "index"), 1),
        (("index", 0, "leibniz_failures"), 1),
    ],
)
def test_verifier_rejects_a_changed_entry(path: tuple[str, int, str], value: object) -> None:
    data = copy.deepcopy(json.loads(RECORD.read_text()))
    part, row, key = path
    data[part][row][key] = value
    with pytest.raises(AssertionError):
        record.verify(data)


@pytest.mark.parametrize(("part", "value"), [("schema", "x"), ("derivations", []), ("signed_sums", []), ("index", [])])
def test_verifier_rejects_a_missing_part(part: str, value: object) -> None:
    data = json.loads(RECORD.read_text())
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)


def test_central_charges_leave_a_positive_coset_at_every_level() -> None:
    """c = k dim g / (k + h): so(2^n - 1) at level 1 against g_2 at level m = 2^(n-3)."""

    def charge(dim: int, dual_coxeter: int, level: int) -> Fraction:
        return Fraction(level * dim, level + dual_coxeter)

    for n in range(3, 12):
        size, m = 2**n - 1, 2 ** (n - 3)
        coset = charge(size * (size - 1) // 2, size - 2, 1) - charge(14, 4, m)
        require(coset == Fraction(8 * m * m + 3 * m - 4, 2 * (m + 4)) and coset > 0)
    require(charge(21, 5, 1) - charge(14, 4, 1) == Fraction(7, 10))
    require(charge(14, 4, 1) + charge(52, 9, 1) == charge(248, 30, 1) == 8)
