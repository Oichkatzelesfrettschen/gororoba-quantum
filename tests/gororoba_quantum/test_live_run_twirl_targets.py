"""live_run's twirl targets: the flag, the record's policy value and the Sampler options they set."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from qiskit_ibm_runtime.fake_provider import FakeFez

import live_run


def _require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


@pytest.mark.parametrize(
    ("flag", "policy", "targets"),
    [
        (None, False, (False, False)),
        ("all", True, (True, True)),
        ("gates", "gates", (True, False)),
        ("measure", "measure", (False, True)),
        (True, True, (True, True)),
        (False, False, (False, False)),
    ],
)
def test_flag_policy_and_targets(flag: bool | str | None, policy: bool | str, targets: tuple[bool, bool]) -> None:
    _require(live_run.twirl_policy(flag) == policy, f"{flag!r} records {live_run.twirl_policy(flag)!r}")
    _require(live_run.twirl_targets(flag) == targets, f"{flag!r} twirls {live_run.twirl_targets(flag)}")
    _require(live_run.twirl_targets(policy) == targets, f"policy {policy!r} twirls {live_run.twirl_targets(policy)}")


def test_unknown_target_is_refused() -> None:
    with pytest.raises(live_run.LiveRunError, match="unknown twirl target"):
        live_run.twirl_policy("readout")


def test_command_line_refuses_an_unknown_target() -> None:
    with pytest.raises(SystemExit) as raised:
        live_run.main(["--twirl", "readout"])
    _require(raised.value.code == 2, f"argparse exit {raised.value.code}")


@pytest.mark.parametrize(
    ("flag", "gates", "measure"), [("all", True, True), ("gates", True, False), ("measure", False, True)]
)
def test_sampler_options_follow_the_target(flag: str, gates: bool, measure: bool) -> None:
    sampler = live_run.configure_sampler(FakeFez(), "static", flag, None, [], shots=2048)
    twirling = sampler.options.twirling
    _require((twirling.enable_gates, twirling.enable_measure) == (gates, measure), f"{flag}: {twirling}")
    _require(twirling.num_randomizations == live_run.TWIRLING_RANDOMIZATIONS, "randomizations")


def test_dynamic_jobs_stay_untwirled() -> None:
    sampler = live_run.configure_sampler(FakeFez(), "dynamic", "gates", None, [], shots=2048)
    twirling = sampler.options.twirling
    _require(not twirling.enable_gates and not twirling.enable_measure, f"dynamic job twirls: {twirling}")


@pytest.mark.parametrize(
    ("approved", "fresh"),
    [(a, f) for a in (False, True, "gates", "measure") for f in (False, True, "gates", "measure")],
)
def test_approval_separates_twirl_targets(tmp_path: Path, approved: bool | str, fresh: bool | str) -> None:
    def plan(twirl: bool | str) -> dict[str, object]:
        return {"state": "planned", "policy": {"dd": "XX", "twirl": twirl}, "groups": [], "execution_pubs": []}

    (tmp_path / "record.json").write_text(json.dumps(plan(approved)), encoding="utf-8")
    (tmp_path / "isa.qpy").write_bytes(b"archive")
    mismatches = live_run.approved_record_mismatches(tmp_path, plan(fresh), hashlib.sha256(b"archive").hexdigest())
    expected = [] if approved == fresh else ["policy differs"]
    _require(mismatches == expected, f"approved {approved!r}, fresh {fresh!r}: {mismatches}")
