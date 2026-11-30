"""Bounded checks of the label-swap record script: one exact item each, with its mutant."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_mutation_label_swap as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


@pytest.mark.parametrize(("t", "share"), [(Fraction(1), "1/2"), (Fraction(2), "4/5"), (Fraction(1, 2), "1/5")])
def test_the_shared_scale_share_is_t_squared_over_one_plus_t_squared(t: Fraction, share: str) -> None:
    row = record.norm_item(t)
    expect(set(row["fraction_shared_scale"].values()), {share})
    expect(row["fraction_per_input_normalized"], "1/2")


def test_unequal_scales_move_the_share() -> None:
    norms = record.column_norms(Fraction(2))
    expect(record.heralded_fraction(norms[0], norms[2], Fraction(2), Fraction(2)), Fraction(4, 5))
    expect(record.heralded_fraction(norms[0], norms[2], Fraction(1), Fraction(2)) == Fraction(4, 5), False)


def test_gains_cancel_and_offsets_do_not_except_at_t_one() -> None:
    swap = record.label_swap()
    expect(swap["gain_product_is_t4"], True)
    expect(swap["offset_residual_identically_zero"], False)
    expect(swap["offset_residual_vanishes_at_t1"], True)
    expect(swap["offset_example_product"], "136/9")
    expect(swap["input_attached_offset_product_at_t1_is_one"], False)


def synthetic() -> dict[str, object]:
    schedules = []
    for device, a, b in (("ibm_fez", (136, 117), 149), ("ibm_kingston", (130, 130), 155)):
        members: dict[str, dict[str, Any]] = {}
        for name in record.TWINS["pair A"]:
            members[name] = {"replicas": 7, "cz_values": [a[0] if "pie3" in name else a[1]]}
        for name in record.TWINS["pair B"]:
            members[name] = {"replicas": 7, "cz_values": [b]}
        members["ckmap_e1pie3_minus_isolated"] = {"replicas": 1, "cz_values": [a[0]]}
        twins = {
            pair: {
                "cz": {n: members[n]["cz_values"] for n in names},
                "count_equal": len({tuple(members[n]["cz_values"]) for n in names}) == 1,
                "ordered_skeleton_equal": len({tuple(members[n]["cz_values"]) for n in names}) == 1,
                "replicas_with_one_skeleton": True,
            }
            for pair, names in record.TWINS.items()
        }
        schedules.append({"device": device, "members": members, "twins": twins})
    return {
        "norms": [record.norm_item(t) for t in record.TS],
        "label_swap": record.label_swap(),
        "schedules": schedules,
    }


def test_validate_accepts_the_synthetic_record_and_rejects_its_mutants() -> None:
    good = synthetic()
    record.validate(good)
    for mutate in (
        lambda r: r["schedules"][0]["members"]["ckmap_e1pe3_minus"].update(cz_values=[117, 118]),
        lambda r: r["schedules"][0]["twins"]["pair A"]["cz"].update(ckmap_e1pe3_minus=[136]),
        lambda r: r["norms"][0].update(fraction_per_input_normalized="4/5"),
        lambda r: r["label_swap"].update(offset_residual_vanishes_at_t1=False),
        lambda r: r["schedules"][0]["twins"]["pair A"].update(ordered_skeleton_equal=True),
    ):
        bad = json.loads(json.dumps(good))
        mutate(bad)
        with pytest.raises(RuntimeError):
            record.validate(bad)
