"""Tests of scripts/cd_alternativity_four_block.py: the exact block form recomputed from the multiplication table, and
the verdicts on constructed records. The retained record replays in gate core-cd-alternativity-four-block."""

from __future__ import annotations

import copy
import sys
from functools import cache
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_alternativity_four_block as fb  # noqa: E402


@cache
def exact() -> dict[str, Any]:
    out: dict[str, Any] = fb.exact_part()
    return out


def fixture() -> dict[str, Any]:
    """A record whose search part sits exactly at each bound, with the exact part recomputed."""
    search: dict[str, Any] = {"starts": 1}
    for name, bound in fb.BOUNDS.items():
        search[name] = {
            "bound": bound,
            "max": float(bound),
            "max_excess": 0.0,
            "above_bound": 0,
            "reach_bound": 1,
            "certificate": {"numerators": [], "value": f"{bound}/1", "value_float": float(bound)},
            "certificate_above_bound": False,
        }
    record: dict[str, Any] = {"dim": fb.DIM, "exact": copy.deepcopy(exact()), "search": search}
    record["verdicts"] = fb.verdicts(record)
    return record


def test_self_test() -> None:
    fb.self_test()


def test_exact_part_decides_the_predictions() -> None:
    verdicts = fixture()["verdicts"]
    expected = {"Q1": True, "Q2": True, "Q3": False, "E1_invariant_identity": True, "E2_reduced_bound": True}
    if {k: verdicts[k] for k in expected} != expected:
        raise AssertionError(verdicts)
    if exact()["monomials"] != 735 or exact()["four_block_monomials"] != 308:
        raise AssertionError(exact())


def test_invariant_form_rejects_a_changed_coefficient() -> None:
    form = fb.invariant_form()
    restricted = {k: c for k, c in fb.monomials(fb.DIM).items() if 0 not in k and 16 not in k}
    changed = fb.poly_add(*((1, p) for p in form.values()), (1, fb.poly_mul(fb.dot(0, 2), fb.dot(1, 3))))
    if changed == restricted:
        raise AssertionError("an added <x,z><y,w> term went unnoticed")


@pytest.mark.parametrize(
    ("verdict", "path", "value"),
    [
        ("Q1", ("exact", "monomials_with_c5"), 1),
        ("Q2", ("exact", "monomials_on_three_blocks"), 2),
        ("E1_invariant_identity", ("exact", "invariant_identity"), False),
        ("E2_reduced_bound", ("exact", "reduced", "sup_sigma_grid"), 6.01),
        ("E2_reduced_bound", ("exact", "reduced", "off_block_entries"), 1),
        ("Q4_F", ("search", "F", "max_excess"), 1e-8),
        ("Q4_P", ("search", "P", "above_bound"), 1),
        ("Q4_G", ("search", "G", "certificate_above_bound"), True),
        ("Q4_G", ("search", "G", "reach_bound"), 0),
    ],
)
def test_verdicts_reject_a_failing_record(verdict: str, path: tuple[str, ...], value: Any) -> None:
    record = fixture()
    node: Any = record
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    if fb.verdicts(record)[verdict]:
        raise AssertionError(f"{verdict} stood after {path} = {value!r}")


def test_compare_skips_only_search_certificates() -> None:
    record = fixture()
    other = copy.deepcopy(record)
    other["search"]["F"]["certificate"]["value"] = "1/1"
    fb.compare(other, record)
    other["search"]["F"]["above_bound"] = 1
    with pytest.raises(RuntimeError):
        fb.compare(other, record)
