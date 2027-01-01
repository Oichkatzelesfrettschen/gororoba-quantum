"""Bounded checks of the A_5 finite-symmetry record, the W8 degree-20 identification and the point counter."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence/a5-exceptional-fibers"
sys.path.insert(0, str(EVIDENCE / "finite-symmetries"))
sys.path.insert(0, str(EVIDENCE / "component-points"))

import count_points  # noqa: E402
import degree20_identification  # noqa: E402
import finite_symmetries  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_finite_symmetries_reproduce_the_record() -> None:
    record = json.loads((EVIDENCE / "finite-symmetries/result.json").read_text(encoding="utf-8"))
    expect(finite_symmetries.build_result(), record)


def test_finite_symmetries_controls() -> None:
    finite_symmetries.self_test()


def test_identification_reproduces_the_record() -> None:
    record = json.loads((EVIDENCE / "component-points/identification.json").read_text(encoding="utf-8"))
    expect(degree20_identification.build_result(), record)


def test_identification_controls() -> None:
    degree20_identification.self_test()


@pytest.mark.parametrize("rank", [1, 2, 3, 4])
def test_segre_sections_meet_their_formula(rank: int) -> None:
    section = count_points.segre_section(rank)
    expect(count_points.projective_points(section, 16, 5), count_points.segre_formula(rank, 5))
    expect(count_points.projective_points(section, 16, 5, reverse=True), count_points.SEGRE[rank])


@pytest.mark.parametrize("prime", [3, 5])
def test_degenerate_section_has_the_count_of_the_component(prime: int) -> None:
    points = count_points.projective_points(count_points.degenerate_section(), 16, prime)
    expect(points, (prime**2 + 1) ** 2 * (prime + 1))


def test_counter_refuses_an_inhomogeneous_generator() -> None:
    with pytest.raises(ValueError, match="homogeneous"):
        count_points.projective_points([{(0,): 1, (): -1}], 2, 5)


def test_parse_reads_signs_powers_and_coefficients() -> None:
    expect(count_points.parse("y(19)^2-y(18)*y(20)+2*y(1)"), {(18, 18): 1, (17, 19): -1, (0,): 2})


def test_validate_rejects_a_changed_count() -> None:
    record = json.loads((EVIDENCE / "component-points/point-counts.json").read_text(encoding="utf-8"))
    count_points.validate(record)
    changed = copy.deepcopy(record)
    row = next(row for row in changed["components"] if row["fiber"] == "W8" and row["prime"] == 13)
    row["points"]["20"] += 1
    with pytest.raises(ValueError, match="404601 points against 404600"):
        count_points.validate(changed)


def test_identification_validate_rejects_a_changed_rank() -> None:
    record = json.loads((EVIDENCE / "component-points/identification.json").read_text(encoding="utf-8"))
    degree20_identification.validate(record)
    for key in ("quadrics_modulo_w", "span_of_section_points", "jacobian_rank_at_singular_point"):
        changed = copy.deepcopy(record)
        changed["identifications"][0][key] += 1
        with pytest.raises(ValueError, match="36 quadrics|step 4|step 5"):
            degree20_identification.validate(changed)


def test_finite_symmetries_validate_rejects_a_changed_orbit() -> None:
    record = json.loads((EVIDENCE / "finite-symmetries/result.json").read_text(encoding="utf-8"))
    finite_symmetries.validate(record)
    changed = copy.deepcopy(record)
    changed["orbit_action"]["eps_4"]["Xp"]["image"] = "Xp"
    with pytest.raises(ValueError, match="eps_4 carries Xp to Xm"):
        finite_symmetries.validate(changed)
