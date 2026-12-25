"""Points of the hypersurfaces of zero divisors of A_5: the retained record, its verifier and bounded recomputations."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import a5_zero_divisor_cohomology as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/a5-zero-divisor-cohomology/result.json"


def load() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(RECORD.read_text())
    return data


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def test_retained_record_passes_its_verifier() -> None:
    record.verify(load())


def test_self_test_passes() -> None:
    record.self_test()


def test_projective_counts_reduce_to_the_euler_characteristic() -> None:
    """Modulo q - 1 the projective count is its value at q = 1, since -1 is a square at both primes."""
    for q in (101, 197):
        for name in ("Q", "G", "both"):
            require((record.formulas(q)[name] - 1) // (q - 1) % (q - 1) == 14)


@pytest.mark.parametrize(
    ("part", "value"),
    [
        ("schema", "x"),
        ("points", []),
        ("direct_three_elements", {"Q": 0, "G": 0, "both": 0}),
        ("fibers_five_elements", {}),
    ],
)
def test_verifier_rejects_a_changed_part(part: str, value: object) -> None:
    data = load()
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)


@pytest.mark.parametrize("name", ["Q", "G", "both"])
def test_verifier_rejects_a_changed_count(name: str) -> None:
    data = load()
    data["points"][-1][name] += 1
    with pytest.raises(AssertionError, match="numbers of points"):
        record.verify(data)


def even(top: int, **extra: int) -> dict[int, int]:
    """Betti number 1 in the even degrees up to top, with the extra classes d<degree>=count."""
    betti = Counter({k: 1 for k in range(0, top + 1, 2)})
    betti.update({int(name[1:]): count for name, count in extra.items()})
    return dict(betti)


# The table of the README: the projective spaces, each with its unit section.
QUADRIC, QUARTIC = even(26), even(26, d13=1, d24=1)
MEETING, UNION = even(24, d14=1), even(26, d13=1, d15=1, d24=1, d26=1)
UNIT = [
    (QUADRIC, {0: 1, 27: 1}),
    (QUARTIC, {0: 1, 13: 1, 14: 1, 24: 1, 25: 1, 27: 1}),
    (MEETING, {0: 1, 14: 1, 15: 1, 25: 1}),
    (UNION, {0: 1, 13: 1, 14: 1, 15: 1, 16: 1, 24: 1, 25: 1, 26: 1, 27: 2}),
]


def euler(betti: dict[int, int]) -> int:
    return sum(count * (-1) ** degree for degree, count in betti.items())


@pytest.mark.parametrize(("base", "unit"), UNIT)
def test_gysin_sequence_gives_the_unit_section(base: dict[int, int], unit: dict[int, int]) -> None:
    """h has rank 1 between nonzero even degrees and rank 0 on odd ones."""

    def rank(k: int) -> int:
        return int(k % 2 == 0 and k in base and k + 2 in base)

    found = {k: base.get(k, 0) - rank(k - 2) + base.get(k - 1, 0) - rank(k - 1) for k in range(29)}
    require({k: count for k, count in found.items() if count} == unit)
    require(euler(base) == 14 and euler(unit) == 0)


def test_mayer_vietoris_and_the_points_agree_with_the_table() -> None:
    require(euler(QUADRIC) + euler(QUARTIC) - euler(MEETING) == euler(UNION))
    for q in (3, 5, 7, 11, 13):
        e = 1 if q % 4 == 1 else -1
        counts = record.formulas(q)
        require((counts["G"] - 1) // (q - 1) == sum(q**k for k in range(14)) + e * q**12 - e * q**6)
        require((counts["both"] - 1) // (q - 1) == sum(q**k for k in range(13)) + q**7)
