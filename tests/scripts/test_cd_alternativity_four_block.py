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


WITNESS = {1: 1, 10: 1, 18: 1, 25: -1}


def fixture() -> dict[str, Any]:
    """A record whose search part is the exact witness e_1 + e_10 + e_18 - e_25, which reaches every bound, with the
    exact part recomputed."""
    point = [float(WITNESS.get(c, 0)) / 2 for c in fb.COMPLEMENT]
    terms = fb.monomials(fb.DIM)
    search: dict[str, Any] = {"starts": 1}
    for name, bound in fb.BOUNDS.items():
        cert = fb.exact_form(terms, fb.KEEPS[name], point)
        search[name] = {
            "bound": bound,
            "max": cert["value_float"],
            "max_excess": 0.0,
            "above_bound": 0,
            "reach_bound": 1,
            "certificate": cert,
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
    if exact()["associator"]["u_or_v_terms"] != 7 or exact()["associator"]["x_or_z_real_terms"] != 0:
        raise AssertionError(exact()["associator"])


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
        ("Q4_F", ("search", "F", "bound"), 57),
        ("Q4_P", ("search", "P", "max_excess"), float("-inf")),
        ("Q4_P", ("search", "starts"), 0),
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


def test_witness_reaches_every_bound_exactly() -> None:
    record = fixture()
    for name, bound in fb.BOUNDS.items():
        if record["search"][name]["certificate"]["value"] != f"{bound}/1":
            raise AssertionError(name)
    fb.recheck_certificates(record)


@pytest.mark.parametrize(
    ("field", "value"),
    [("value", "57/1"), ("numerators", [0] * 30), ("numerators", [1] * 29), ("value_float", 57.0)],
)
def test_certificate_recheck_rejects_a_changed_certificate(field: str, value: Any) -> None:
    record = fixture()
    record["search"]["F"]["certificate"][field] = value
    if field == "value_float":
        record["search"]["F"]["max"] = 57.0
    with pytest.raises(RuntimeError):
        fb.recheck_certificates(record)


def test_verdicts_read_the_certificate_value() -> None:
    record = fixture()
    record["search"]["F"]["certificate"]["value"] = "57/1"
    if fb.verdicts(record)["Q4_F"]:
        raise AssertionError("a certificate above the bound passed Q4_F")


def test_compare_skips_only_search_certificates() -> None:
    record = fixture()
    other = copy.deepcopy(record)
    other["search"]["F"]["certificate"]["value"] = "1/1"
    other["search"]["F"]["reach_bound"] = 7
    fb.compare(other, record)
    other["search"]["F"]["above_bound"] = 1
    with pytest.raises(RuntimeError):
        fb.compare(other, record)
