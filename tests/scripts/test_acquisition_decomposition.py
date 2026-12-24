"""Hand-computed fixtures for the estimators of scripts/acquisition_decomposition.py."""

from __future__ import annotations

import acquisition_decomposition as ad
import numpy as np
import pytest


def test_acceptance_and_wilson() -> None:
    rows = [{"requested": 100, "counts": {"0": 20, "1": 30}}]
    ad.require(ad.acceptance(rows)["value"] == 0.5, "fixture")
    with pytest.raises(ValueError, match="not a binomial count"):
        ad.wilson(3, 2)


def test_character_contrast_reads_the_target_and_zero_modes() -> None:
    def row(arm: str, hit: int, zero: int) -> dict[str, object]:
        counts = {ad.state_of(4): hit, ad.state_of(0): zero, ad.state_of(9): 7}
        return {"pair": "1,2", "arm": arm, "omega": 4, "counts": counts}

    rows = [row("octonion", 90, 10), row("clifford_control", 10, 90), row("diagonal_null", 50, 50)]
    got = ad.character_contrast(rows)
    ad.require(got["versus_control"]["mean_contrast"] == 1.6, "fixture")
    ad.require(got["versus_null"]["mean_contrast"] == 0.8, "fixture")


def test_homogeneity_matches_a_two_by_two_table() -> None:
    rows = [{"name": "s", "first": {"a": 60, "b": 40}, "repeat": {"a": 40, "b": 60}}]
    got = ad.homogeneity(rows)
    ad.require((got["chi2"], got["dof"]) == (8.0, 1), "fixture")
    ad.require(got["p"] == pytest.approx(0.004677735, rel=1e-6), "fixture")


def test_selector_terms_and_skips() -> None:
    q4, q11 = "0" * 12 + "1" + "0" * 4, "0" * 5 + "1" + "0" * 11
    rows: list[ad.Row] = [
        {"name": "w", "counts": {q4: 1, q11: 3}, "status": "completed", "ideal_m4": 0.0, "ideal_m11": 0.0},
        {"name": "x", "counts": {}, "status": "failed"},
    ]
    got = ad.selector_terms(rows)
    ad.require(got["w"]["m11_minus_m4"] == 0.5, "fixture")
    ad.require(got["x"] == {"skipped": "failed"}, "fixture")


def test_timing_fits_advancing_polls_and_reports_the_stall() -> None:
    rows = [{"name": "p", "polls": [[30, 0.1], [40, 0.2], [50, 0.3], [500, 0.3]]}]
    got = ad.timing(rows)["p"]
    ad.require(got["seconds_per_unit_progress"] == pytest.approx(100.0), "fixture")
    ad.require(got["seconds_after_last_advance"] == 450, "fixture")


def test_ideal_bit_order_and_unknown_gate() -> None:
    ad.require(ad.ideal("qubit[2] q\nX q[0]\n", True)[0] == "01", "fixture")
    ad.require(ad.ideal("qubit[2] q\nX q[0]\n", False)[0] == "10", "fixture")
    with pytest.raises(ValueError, match="unknown gate"):
        ad.ideal("qubit[1] q\nQ q[0]\n", True)


def test_report_differences_and_unitary_tolerance() -> None:
    ad.require(ad.differences({"a": 1.0}, {"a": 1.0 + 1e-9}) == [], "fixture")
    ad.require(ad.differences({"a": 1.0}, {"a": 1.1}) != [], "fixture")
    identity = [np.eye(2, dtype=complex)]
    ad.require(ad.unitary_distance(identity, identity) <= ad.REPLAY_TOLERANCE, "fixture")
    ad.require(ad.unitary_distance(identity, [identity[0] + 1e-6]) > ad.REPLAY_TOLERANCE, "fixture")


@pytest.mark.parametrize(("name", "rows", "expected"), ad.fixtures(), ids=[c[0] for c in ad.fixtures()])
def test_estimator_matches_its_hand_value(name: str, rows: list[ad.Row], expected: ad.Row) -> None:
    ad.require(ad.holds(expected, ad.ESTIMATORS[name](rows)), "fixture")


@pytest.mark.parametrize(("source", "text"), ad.GATE_FIXTURES)
def test_ideal_applies_every_gate_kind(source: str, text: str) -> None:
    got, _, probability, _ = ad.ideal(source, True)
    ad.require(got == text and probability > 1 - 1e-9, "fixture")


def test_an_unanswered_iteration_keeps_its_position() -> None:
    answered = {"iteration": {"compilation_seed": 7}, "counts": {"|0,1,1>": 3, "|1,0,0>": 2}}
    ad.require(
        ad.quandela_iterations({"iterations": [answered, {"missing": True}]})
        == [
            {"index": 0, "compilation_seed": 7, "counts": {"0,1,1": 3, "1,0,0": 2}},
            {"index": 1, "counts": {}, "missing": True},
        ],
        "fixture",
    )


def test_the_gate_fixtures_use_every_supported_gate() -> None:
    lines = [line for source, _ in ad.GATE_FIXTURES for line in source.splitlines() if not line.startswith("qubit")]
    ad.require({line.split()[0].split("(")[0] for line in lines} == ad.GATES, "a gate without a fixture")
