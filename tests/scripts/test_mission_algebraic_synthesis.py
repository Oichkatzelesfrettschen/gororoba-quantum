from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import cast

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import mission_algebraic_synthesis as mas  # noqa: E402


def check(condition: bool, message: str = "check failed") -> None:
    if not condition:
        raise AssertionError(message)


def test_batched_bootstrap_returns_the_scalar_reference_bits() -> None:
    values = np.array([1.9961, 1.9993, 1.9902, 2.0, 1.9975, 1.9948, 1.9987])
    draws = mas.bootstrap_draws(len(values), mas.BOOTSTRAP_SEED, 2000)
    batched, scalar = mas.bootstrap_means(values, draws), mas.bootstrap_means_scalar(values, draws)
    check(batched.tobytes() == scalar.tobytes(), "batched and scalar bootstrap means differ in their bits")


def test_bootstrap_keeps_the_contrast_scale() -> None:
    values = np.full(21, 1.997448)
    summary = mas.bootstrap_mean_contrast(values, mas.BOOTSTRAP_SEED, 200)
    check(summary["bootstrap_mean"] == 1.997448 and summary["bootstrap_se"] == 0.0, f"{summary}")


def test_refused_reports_yield_unavailable_metrics() -> None:
    refused = {"status": "REFUSED", "verdicts": {"mean_character_contrast": 0.0, "sentinel_leakage_rate": 0.4}}
    check(mas.verdict(refused, "mean_displacing_contrast") is None)
    check(mas.verdict(None, "mean_displacing_contrast") is None)
    check(mas.leakage(refused) == 0.4)
    admitted = {"status": "ADMITTED", "verdicts": {"mean_displacing_contrast": 1.9}}
    check(mas.verdict(admitted, "mean_displacing_contrast") == 1.9)


def test_sedenion_pool_counts_the_character_pairs() -> None:
    summary = mas.evaluate_sedenion_non_alternativity()
    check(summary["total_imaginary_pairs"] == 105, f"{summary['total_imaginary_pairs']}")
    check(summary["character_homomorphism_pairs"] + summary["failed_pairs_count"] == 105)


def collection(**changes: object) -> dict[str, object]:
    record = json.loads(mas.M2_QPU_COLLECTION.read_text())
    record.update(changes)
    return record


def test_the_canceled_two_photon_job_reads_canceled_with_no_samples() -> None:
    check(mas.collection_status(collection(), mas.M2_QPU_JOB) == ("CANCELED", 0))
    check(mas.collection_status(None, mas.M2_QPU_JOB) == ("PENDING_COLLECTION", None))
    check(mas.collection_status(collection(data={"status": "Canceled"}), mas.M2_QPU_JOB) == ("CANCELED", 0))


def test_collection_status_refuses_another_schema_job_or_an_empty_status() -> None:
    for bad in (
        collection(schema="qd-collection-v0"),
        collection(job_id="65755d93-5dd6-4e42-afe9-0c0f184e500c"),
        collection(status={"status": None}),
        collection(status={"status": "   "}),
        collection(status="canceled"),
        collection(samples=True),
        collection(samples=-1),
        collection(samples=None),
        collection(data={"job_id": "65755d93-5dd6-4e42-afe9-0c0f184e500c"}),
        collection(data={"status": "completed"}),
        collection(data=[1, 2]),
        collection(data={"status": 7}),
    ):
        with pytest.raises(RuntimeError):
            mas.collection_status(bad, mas.M2_QPU_JOB)
    with pytest.raises(RuntimeError):
        mas.collection_status(cast("dict[str, object]", [collection()]), mas.M2_QPU_JOB)


def test_an_analysis_report_takes_precedence_over_the_collection() -> None:
    check(mas.qpu_status({"status": "ADMITTED"}, ("CANCELED", 0)) == ("ADMITTED", 0))
    check(mas.qpu_status(None, ("CANCELED", 0)) == ("CANCELED", 0))
    for bad in ({}, {"status": ""}, {"status": 3}):
        with pytest.raises(RuntimeError):
            mas.qpu_status(bad, ("CANCELED", 0))


def test_conclusions_follow_the_computed_values() -> None:
    octonion = {"basis_associator_failures": 168, "flint_exact_transfers": 21, "total_imaginary_pairs": 21}
    sedenion = {"left_alternative_failures_on_basis_pair_sums": 336, "failed_pairs_count": 84}
    classes = mas.evidence_classes(octonion, sedenion, "MISSING", "REFUSED", "CANCELED")
    check(classes["exact"]["walsh_transfer_holds_on_every_octonion_pair"] is True)
    check(classes["exact"]["sedenion_left_alternative_failures_on_basis_pair_sums"] == 336)
    check(classes["exact"]["octonion_basis_associator_failures"] == 168)
    check(classes["exact"]["sedenion_pairs_whose_associator_signs_are_no_character"] == 84)
    moved = mas.evidence_classes(
        dict(octonion, basis_associator_failures=1),
        {"left_alternative_failures_on_basis_pair_sums": 2, "failed_pairs_count": 3},
        "MISSING",
        "REFUSED",
        "CANCELED",
    )["exact"]
    check(moved["octonion_basis_associator_failures"] == 1)
    check(moved["sedenion_left_alternative_failures_on_basis_pair_sums"] == 2)
    check(moved["sedenion_pairs_whose_associator_signs_are_no_character"] == 3)
    check(classes["device"] == {"mission_1_single_photon_analysis": "MISSING", "mission_2_two_photon_job": "CANCELED"})
    check(classes["simulated"]["mission_2_two_photon_twin_analysis"] == "REFUSED")
    partial = dict(octonion, flint_exact_transfers=20)
    check(
        mas.evidence_classes(partial, sedenion, "ADMITTED", "ADMITTED", "CANCELED")["exact"][
            "walsh_transfer_holds_on_every_octonion_pair"
        ]
        is False
    )


def test_octonions_are_alternative_and_sedenions_are_not() -> None:
    check(mas.basis_associator_failures(8) == 168, "7 lines x 6 ordered pairs x 4 off-line units")
    check(mas.left_alternative_failures(8) == 0)
    check(mas.left_alternative_failures(16) == 336)


def test_the_seed_origin_follows_the_seed_spelling() -> None:
    check(mas.seed_origin("default").startswith("ANU"))
    check(mas.seed_origin("qrng:docs/evidence/anu_qrng/draw-2026-10-30T041753Z.json#0").startswith("ANU"))
    check(mas.seed_origin("qrng:docs/evidence/outshift_qrng/draw-2026-01-01T000000Z.json#0").startswith("Outshift"))
    check(mas.seed_origin("qrng:docs/evidence/quandela_qrng/draw-2026-01-01T000000Z.json#0").startswith("Quandela"))
    check(set(mas.SEED_ORIGINS) == set(mas.qrng_seeds.SOURCES))
    check(mas.seed_origin("repro:7") == "caller-supplied reproduction seed")
