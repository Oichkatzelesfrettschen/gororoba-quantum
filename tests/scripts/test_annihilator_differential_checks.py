"""Contracts of the exact checks of the sedenion annihilator differentials."""

from __future__ import annotations

import annihilator_differential_checks as checks
import sympy as sp


def test_laplacian_spectrum_and_homology() -> None:
    if checks.laplacian() != {"spectrum": {"0": 8, "2": 4, "4": 4}, "homology": 8}:
        raise AssertionError("Laplacian of the annihilator differential")


def test_real_and_complex_families() -> None:
    if not checks.real_family() or not checks.complex_family().endswith("u = w03 - w12"):
        raise AssertionError("dependence of the spectrum on b")


def test_two_orthogonal_pairs_have_different_spectra() -> None:
    d = checks.differentials()
    m, x = d[0].T * d[0], sp.Symbol("x")
    near = (m + sp.I * d[0].T * d[1]).charpoly(x).as_expr()
    far = (m + sp.I * d[0].T * d[3]).charpoly(x).as_expr()
    if sp.expand(near - x**14 * (x - 6) ** 2) != 0 or sp.expand(far - x**14 * (x - 8) * (x - 4)) != 0:
        raise AssertionError("spectra at t = pi/2 for u = 0 and u = 1")


def test_a_direction_outside_the_annihilator_breaks_the_real_family() -> None:
    p = checks.projector()
    outside = p * checks.left({4: 1, 15: 1}) * (sp.eye(16) - p)
    inside = checks.differentials()[0]
    if outside.T * outside == inside.T * inside:
        raise AssertionError("the control direction e4 + e15 passes")


def test_mixed_anticommutator_formula() -> None:
    if checks.mixed_anticommutator() != 784:
        raise AssertionError("cases")


def test_the_opposite_sign_of_the_first_component_fails() -> None:
    lx, ly = checks.left({1: 1}), checks.left({8 + 2: 1})
    both = lx * ly + ly * lx
    x, y = checks.vector(8, {1: 1}), checks.vector(8, {2: 1})
    failures = 0
    for k in range(8):
        d = checks.vector(8, {k: 1 if k == 0 else -1})
        negated = [-t for t in checks.associator(x, d, y)]
        failures += list(both[:, 8 + k]) != negated + [0] * 8
    if failures == 0:
        raise AssertionError("the stated sign also holds")


def test_transport_by_g2() -> None:
    if checks.transport()["structures moved"] != 3:
        raise AssertionError("complex structures")


def test_overflow_tables_hold_21_octahedra() -> None:
    if checks.overflow_octahedra() != 21:
        raise AssertionError("octahedra")
