"""Bounded checks of the A_5 finite-symmetry record and of the point counter of the W8 degree-20 record."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence/a5-exceptional-fibers"
sys.path.insert(0, str(EVIDENCE / "finite-symmetries"))
sys.path.insert(0, str(EVIDENCE / "w8-degree20-points"))

import count_points  # noqa: E402
import finite_symmetries  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_finite_symmetries_reproduce_the_record() -> None:
    record = json.loads((EVIDENCE / "finite-symmetries/result.json").read_text(encoding="utf-8"))
    expect(finite_symmetries.build_result(), record)


def test_finite_symmetries_controls() -> None:
    finite_symmetries.self_test()


@pytest.mark.parametrize("rank", [1, 2, 3, 4])
def test_segre_sections_meet_their_formula(rank: int) -> None:
    section = count_points.segre_section(rank)
    expect(count_points.projective_points(section, 16), count_points.segre_formula(rank))
    expect(count_points.projective_points(section, 16, reverse=True), count_points.SEGRE[rank])


def test_degenerate_section_has_the_count_of_the_component() -> None:
    expect(count_points.projective_points(count_points.degenerate_section(), 16), 4056)


def test_parse_reads_signs_powers_and_coefficients() -> None:
    expect(count_points.parse("y(19)^2-y(18)*y(20)+2*y(1)"), {(18, 18): 1, (17, 19): 4, (0,): 2})


def test_validate_rejects_a_changed_count() -> None:
    record = json.loads((EVIDENCE / "w8-degree20-points/result.json").read_text(encoding="utf-8"))
    count_points.validate(record)
    changed = copy.deepcopy(record)
    changed["components"][2]["degree20_points"] = 4961
    with pytest.raises(ValueError, match="4056 points"):
        count_points.validate(changed)
