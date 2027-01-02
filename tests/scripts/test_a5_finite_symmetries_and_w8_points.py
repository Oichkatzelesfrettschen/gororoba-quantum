"""Bounded checks of the A_5 finite-symmetry record, the W8 degree-20 identification and the point counter."""

from __future__ import annotations

import copy
import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence/a5-exceptional-fibers"
sys.path.insert(0, str(EVIDENCE / "finite-symmetries"))
sys.path.insert(0, str(EVIDENCE / "component-points"))

import component_point_counts  # noqa: E402
import degree20_identification  # noqa: E402
import finite_symmetries  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_one_flipped_sign_breaks_an_automorphism() -> None:
    eps = finite_symmetries.reflection(8)
    expect(finite_symmetries.failed_products(eps), 0)
    flipped = (1, [[(-v[0], 0) if i == j == 9 else v for j, v in enumerate(row)] for i, row in enumerate(eps[1])])
    if finite_symmetries.failed_products(flipped) == 0:
        raise AssertionError("a flipped sign keeps every product")


def test_the_four_maps_generate_a_group_of_order_36() -> None:
    maps = finite_symmetries.generators()
    expect(set(finite_symmetries.relations(maps).values()), {True})
    expect(finite_symmetries.group_order(maps), 36)
    identity = finite_symmetries.compose(maps["eps_4"], maps["eps_4"])
    expect(finite_symmetries.group_order({**maps, "psi_4": identity}), 12)


def test_normalizer_kind_refuses_a_changed_split_sign() -> None:
    eps = finite_symmetries.reflection(16)
    expect(finite_symmetries.normalizer_kind(eps), "antilinear")
    rows = [[(-v[0], 0) if i == j and i in (1, 17) else v for j, v in enumerate(r)] for i, r in enumerate(eps[1])]
    expect(finite_symmetries.normalizer_kind((1, rows)), None)


@pytest.mark.parametrize("root", [1, -1])
def test_phi_embeds_the_hyperplane_of_w(root: int) -> None:
    forms = list(degree20_identification.phi(root).values())
    expect(degree20_identification.rank(forms), 15)
    expect(degree20_identification.rank([*forms, degree20_identification.form_w(root)]), 16)


def test_jacobian_rank_drops_at_a_point_with_zero_matrix() -> None:
    w, equations = degree20_identification.form_w(1), degree20_identification.equations_of_z()
    point = {degree20_identification.L[0, 2]: degree20_identification.ONE}
    expect(degree20_identification.jacobian_rank(equations, w, point), 9)
    smooth = degree20_identification.section_point([1, 1, 0, 0], [0, 0, 1, 1], 1)
    expect(degree20_identification.jacobian_rank(equations, w, smooth), 10)


def test_rank_over_the_gaussian_rationals() -> None:
    one, i = degree20_identification.ONE, (Fraction(0), Fraction(1))
    expect(degree20_identification.rank([{0: one, 1: i}, {0: i, 1: (Fraction(-1), Fraction(0))}]), 1)
    expect(degree20_identification.rank([{0: one, 1: i}, {0: i, 1: one}]), 2)


@pytest.mark.parametrize("rank", [1, 2, 3, 4])
def test_segre_sections_meet_their_formula(rank: int) -> None:
    section = component_point_counts.segre_section(rank)
    expect(component_point_counts.projective_points(section, 16, 5), component_point_counts.segre_formula(rank, 5))
    expect(component_point_counts.projective_points(section, 16, 5, reverse=True), component_point_counts.SEGRE[rank])


@pytest.mark.parametrize("prime", [3, 5])
def test_degenerate_section_has_the_count_of_the_component(prime: int) -> None:
    points = component_point_counts.projective_points(component_point_counts.degenerate_section(), 16, prime)
    expect(points, (prime**2 + 1) ** 2 * (prime + 1))


def test_counter_refuses_an_inhomogeneous_generator() -> None:
    with pytest.raises(ValueError, match="homogeneous"):
        component_point_counts.projective_points([{(0,): 1, (): -1}], 2, 5)


def test_parse_reads_signs_powers_and_coefficients() -> None:
    expect(component_point_counts.parse("y(19)^2-y(18)*y(20)+2*y(1)"), {(18, 18): 1, (17, 19): -1, (0,): 2})


def test_validate_rejects_a_changed_count() -> None:
    record = json.loads((EVIDENCE / "component-points/point-counts.json").read_text(encoding="utf-8"))
    component_point_counts.validate(record)
    changed = copy.deepcopy(record)
    row = next(row for row in changed["components"] if row["fiber"] == "W8" and row["prime"] == 13)
    row["points"]["20"] += 1
    with pytest.raises(ValueError, match="404601 points against 404600"):
        component_point_counts.validate(changed)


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
