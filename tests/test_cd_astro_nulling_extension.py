"""Bounded checks of the six- and eight-term kernel-nuller extension (scripts/cd_astro_nulling_extension.py)."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import cd_astro_nulling_extension as ext  # noqa: E402


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def test_family_sizes() -> None:
    require(len(ext.six_term_sets()) == 27776)
    require(len(ext.coset_sets()) == 620)


def test_cosets_are_affine_and_a_perturbed_set_is_not() -> None:
    require(all(ext.affine(c) for c in ext.coset_sets()))
    require(not ext.affine((0, 1, 2, 3, 4, 5, 6, 8)))


def test_class_weights_total_every_pattern() -> None:
    require(sum(weight for _, weight in ext.classes(6)) == 4**5)
    require(sum(weight for _, weight in ext.classes(8)) == 4**7)


def test_four_term_maximum_reproduced() -> None:
    row = ext.set_item((1, 2, 17, 18))
    require(row["top"] == 6)
    require(sum(row["live"].values()) == 64)
    require(row["rational"] == Fraction(1, 4))
