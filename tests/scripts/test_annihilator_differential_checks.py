"""Contracts of the exact checks of the sedenion annihilator differentials."""

from __future__ import annotations

import annihilator_differential_checks as checks
import sympy as sp


def test_laplacian_spectrum_and_homology() -> None:
    if checks.laplacian() != {"spectrum": {"0": 8, "2": 4, "4": 4}, "homology": 8}:
        raise AssertionError("Laplacian of the annihilator differential")


def test_real_and_complex_families() -> None:
    if not checks.real_family() or not checks.complex_family().startswith("3 +- sqrt(1 + 8"):
        raise AssertionError("dependence of the spectrum on b")


def test_a_direction_outside_the_annihilator_breaks_the_real_family() -> None:
    p = checks.projector()
    outside = p * checks.left({4: 1, 15: 1}) * (sp.eye(16) - p)
    inside = checks.differentials()[0]
    if outside.T * outside == inside.T * inside:
        raise AssertionError("the control direction e4 + e15 passes")


def test_mixed_anticommutator_formula() -> None:
    if checks.mixed_anticommutator() != 784:
        raise AssertionError("cases")


def test_transport_by_g2() -> None:
    if checks.transport()["structures moved"] != 3:
        raise AssertionError("complex structures")


def test_overflow_tables_hold_21_octahedra() -> None:
    if checks.overflow_octahedra() != 21:
        raise AssertionError("octahedra")
