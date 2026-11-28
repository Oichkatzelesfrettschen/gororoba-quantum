"""Bounded fixtures for the offline application of Perceval's error mitigations to retained Belenos counts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import perceval as pcvl
import pytest
import qd_offline_mitigation as mit

# Values 2 and 3 of docs/evidence/anu_qrng/draw-2026-11-28T081947Z.json.
TEST_SEEDS = (38115, 8531)


EMPTY_BODY = {"payload": {"mitigations": mit.EMPTY_MITIGATIONS}}
ONE_PHOTON = "|" + ",".join("1" if k == 0 else "0" for k in range(mit.MODES)) + ">"
SECOND_MODE = "|" + ",".join("1" if k == 1 else "0" for k in range(mit.MODES)) + ">"


class FakeRecords:
    def __init__(self, files: dict[str, dict[str, Any]]) -> None:
        self.files = files

    def json_of(self, name: str) -> dict[str, Any]:
        return self.files[name]


def fake_run(monkeypatch: pytest.MonkeyPatch, manifest: dict[str, Any], body: dict[str, Any]) -> Path:
    """A two-entry constructed run: one-photon threshold counts on the first two modes."""
    counts = f"{ONE_PHOTON}=60\n{SECOND_MODE}=40\n"
    entries = [{"results": counts, "computed_input": ONE_PHOTON}] * 2
    records = FakeRecords({"cases.json": manifest, "job-body.json": body})
    monkeypatch.setattr(mit.qd_records, "load_run", lambda run: records)
    monkeypatch.setattr(mit.qd_records, "validate_run", lambda loaded: None)
    monkeypatch.setattr(mit.mesh_lib, "raw_result", lambda run: {"results_list": entries})
    return Path("constructed-run")


def test_mitigation_state_reads_the_manifest_field() -> None:
    if mit.mitigation_state({"mitigations": []}) != "none" or mit.mitigation_state({"job": "x"}) != "server_default":
        raise AssertionError("mitigation_state")
    if mit.mitigation_state({"mitigations": ["DetectorBalancing"]}) != "explicit":
        raise AssertionError("an explicit list is neither none nor the server default")


def test_counts_distribution_normalizes_the_retained_count_text() -> None:
    dist = mit.counts_distribution("|1,0>=3\n|0,1>=1\n")
    if abs(dist[pcvl.BasicState([1, 0])] - 0.75) > 1e-12 or abs(sum(dist.values()) - 1.0) > 1e-12:
        raise AssertionError(dist)


def test_balancing_recovers_the_lossless_distribution_from_lossy_number_resolving_detectors() -> None:
    processor = pcvl.Processor("SLOS", pcvl.BS())
    processor.with_input(pcvl.BasicState([1, 1]))
    ideal = processor.probs()["results"]
    lossy = [pcvl.Detector.pnr(), pcvl.Detector.pnr()]
    for detector in lossy:
        detector.efficiency = 0.6
    measured = pcvl.Processor("SLOS", pcvl.BS())
    for mode, detector in enumerate(lossy):
        measured.add(mode, detector)
    measured.with_input(pcvl.BasicState([1, 1]))
    raw = measured.probs()["results"]
    balanced = mit.balance_detectors(raw, 2, lossy)
    distance = 0.5 * sum(abs(balanced.get(state, 0.0) - ideal.get(state, 0.0)) for state in set(balanced) | set(ideal))
    raw_distance = 0.5 * sum(abs(raw.get(state, 0.0) - ideal.get(state, 0.0)) for state in set(raw) | set(ideal))
    if distance > 1e-9 or raw_distance < 0.3:
        raise AssertionError((distance, raw_distance))


def test_balancing_is_the_identity_on_threshold_detectors_at_unit_efficiency_for_any_photon_number() -> None:
    """The path read_run takes: Detector.threshold() on every mode, counts of one, two and three photons."""
    dist = mit.counts_distribution("|1,1,0,0>=50\n|1,0,1,0>=30\n|0,1,1,0>=15\n|1,0,0,0>=5\n|1,1,1,0>=7\n")
    balanced, factor = mit.balance_with_factor(dist, 4, mit.detector_model("threshold", 4))
    if not mit.is_identity(dist, balanced, factor):
        raise AssertionError((factor, dict(dist), dict(balanced)))


def test_balancing_is_not_the_identity_once_a_detector_loses_photons() -> None:
    dist = mit.counts_distribution("|1,1>=50\n|1,0>=30\n|0,1>=20\n")
    lossy = mit.detector_model("pnr", 2)
    for detector in lossy:
        detector.efficiency = 0.6
    balanced, factor = mit.balance_with_factor(dist, 2, lossy)
    if mit.is_identity(dist, balanced, factor):
        raise AssertionError((factor, dict(balanced)))


def test_the_body_sent_decides_the_mitigation_state() -> None:
    empty = {"payload": {"mitigations": mit.EMPTY_MITIGATIONS}}
    if mit.body_state(empty) != "none" or mit.body_state({"payload": {}}) != "server_default":
        raise AssertionError("body_state")
    if mit.body_state({"payload": {"mitigations": "pcvlar 0 1 0 list 1 str 9 Whatever"}}) != "explicit":
        raise AssertionError("an explicit list in the body")


def test_the_self_test_rejects_a_wrong_normalized_distribution() -> None:
    if mit.three_to_one(mit.counts_distribution("|1,0>=1\n|0,1>=1\n")):
        raise AssertionError("the self-test condition accepted a 0.5 distribution")
    if not mit.three_to_one(mit.counts_distribution("|1,0>=3\n|0,1>=1\n")):
        raise AssertionError("the self-test condition rejected the 0.75 distribution")


def test_photon_recycling_reports_a_one_photon_distribution_as_not_applicable() -> None:
    dist = mit.counts_distribution("|1,0>=3\n|0,1>=1\n")
    result = mit.recycle(dist, 1)
    if result["status"] != "not_applicable" or "ideal photon count" not in result["reason"]:
        raise AssertionError(result)


def test_distinguishable_photon_mitigation_needs_sub_computations_that_grow_with_order() -> None:
    low = mit.dpm_overhead([1, 1, 1, 0, 0, 0], 1)
    high = mit.dpm_overhead([1, 1, 1, 0, 0, 0], 2)
    if not 1 <= low <= high:
        raise AssertionError((low, high))


def test_a_seeded_conversion_to_counts_reproduces_and_an_unseeded_one_does_not() -> None:
    dist = mit.counts_distribution("|1,0>=300\n|0,1>=100\n|1,1>=50\n")
    first = mit.seeded_counts(dist, 1000, TEST_SEEDS[0])
    second = mit.seeded_counts(dist, 1000, TEST_SEEDS[0])
    other = mit.seeded_counts(dist, 1000, TEST_SEEDS[1])
    if first != second or first == other:
        raise AssertionError((first, second, other))


def test_a_manifest_that_disagrees_with_the_body_sent_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    run = fake_run(monkeypatch, {"mitigations": []}, {"payload": {}})
    with pytest.raises(mit.MitigationError, match="body sent"):
        mit.read_run(run)


def test_a_run_with_the_server_default_mitigation_is_refused_without_the_opt_in(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    run = fake_run(monkeypatch, {}, {"payload": {}})
    with pytest.raises(mit.MitigationError, match="server"):
        mit.read_run(run, allow_server_default=False)
    record = mit.read_run(run, allow_server_default=True)
    if record["state"] != "server_default" or record["warning"] is None:
        raise AssertionError(record)


def test_an_unmitigated_run_reads_with_balancing_applied_and_the_rest_classified(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    run = fake_run(monkeypatch, {"mitigations": []}, EMPTY_BODY)
    record = mit.read_run(run, allow_server_default=False, only=(0,))
    entry = record["entries"][0]
    if record["state"] != "none" or entry["detector_balancing"]["status"] != "applied":
        raise AssertionError(entry)
    if entry["detector_balancing"]["identity"] is not True:
        raise AssertionError(entry["detector_balancing"])
    if abs(entry["detector_balancing"]["mass_after"] - 1.0) > 1e-9:
        raise AssertionError(entry["detector_balancing"])
    if (
        entry["photon_recycling"]["status"] != "not_applicable"
        or entry["distinguishable_photon"]["status"] != "needs_server"
    ):
        raise AssertionError(entry)
    if len(mit.read_run(run)["entries"]) != 2:
        raise AssertionError("the whole constructed run reads two entries")
    json.dumps(record)
