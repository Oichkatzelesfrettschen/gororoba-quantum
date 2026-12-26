"""The star model meets the pulse model without its new terms, each term does what it says, and the record holds."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_center_dropout as dropout  # noqa: E402

import coupler_probe_analysis as probe  # noqa: E402

PATCH = ("QB13", "QB3", "QB8", "QB9")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def turn(qubit: str, angle: float, phase: float = 0.0) -> dict:
    return {"name": "prx", "locus": [qubit], "args": {"angle": angle, "phase": phase}}


def circuit(*steps: dict) -> dropout.Family:
    end = {"name": "measure", "locus": list(PATCH), "args": {}}
    return dropout.families([{"name": "one", "instructions": [*steps, end]}], PATCH)[0]


def star(**values: float) -> dropout.Errors:
    """A star without errors beside the values."""
    clean = dropout.Errors([1e3] * 4, [1e3] * 4, [0.0] * 4, dict.fromkeys(dropout.LEAVES, 0.0), [(0.0, 0.0)] * 4, 0, 0)
    return clean.with_values(values)


@pytest.fixture(scope="module")
def data() -> dropout.Data:
    return dropout.load()


def test_without_new_terms_the_shares_are_those_of_the_pulse_model(data: dropout.Data) -> None:
    circuits = [*data.probes[:2], data.kernel[0], *data.compiled[:3]]
    angles = {round(abs(s["args"]["angle"]), 6) for c in circuits for s in c["instructions"] if s["name"] == "prx"}
    require(len(angles) > 1, "every angle is a quarter turn, so the pulse count is untested")
    device = dropout.link.device_of(dropout.RUNS[0])
    device.readout = list(data.errors.readout)
    device.count_pulses = True
    want = probe.laws_of((device, circuits, np.zeros(probe.model.PARAMETERS)))
    for name, law in dropout.shares(dropout.families(circuits, data.patch), data.errors).items():
        require(bool(np.allclose(law, want[name], atol=1e-10)), f"{name}: {np.abs(law - want[name]).max()}")


def test_an_absent_center_ignores_pulses_and_dephases_its_neighbor() -> None:
    cz = {"name": "cz", "locus": ["QB3", "QB8"], "args": {}}
    back = [turn("QB3", math.pi / 2), cz, turn("QB3", -math.pi / 2)]
    leaf = dropout.BITS[1] == 1
    center = dropout.BITS[dropout.CENTER] == 1
    here = dropout.distributions(circuit(*back), star())[0]
    require(here[leaf].sum() < 1e-9, f"a present center in 0 moves the leaf: {here[leaf].sum()}")
    gone = dropout.distributions(circuit(turn("QB8", math.pi), *back), star(dropout=1.0, one=0.7))[0]
    require(abs(gone[leaf].sum() - 0.5) < 1e-9, f"the leaf keeps its phase: {gone[leaf].sum()}")
    require(abs(gone[center].sum() - 0.7) < 1e-9, f"the center reads 1 in {gone[center].sum()}")


def test_scrambled_shots_are_uniform_and_grow_per_cz_where_stated() -> None:
    cz = {"name": "cz", "locus": ["QB3", "QB8"], "args": {}}
    once = dropout.distributions(circuit(turn("QB3", math.pi), cz, cz), star(scrambled=0.16))[0]
    require(abs(once[0] - 0.01) < 1e-9 and abs(once[2] - 0.85) < 1e-9, f"{once[[0, 2]]}")
    each = dropout.distributions(circuit(turn("QB3", math.pi), cz, cz), star(**{"scrambled per CZ": 0.1}))[0]
    require(abs(each[0] - 0.19 / 16) < 1e-9, f"{each[0]}")


def test_a_loss_per_pulse_is_one_of_the_center_alone() -> None:
    published = star()
    published.prx = [0.02] * 4
    half = {q: circuit(turn(q, math.pi)) for q in ("QB3", "QB8")}
    for values, center in (({}, 0.01), ({"pulse": 0.02}, 1 - (1 + 0.98**2) / 2)):
        errors = published.with_values(values)
        for qubit, bit, want in (("QB3", 1, 0.01), ("QB8", dropout.CENTER, center)):
            wrong = dropout.distributions(half[qubit], errors)[0][dropout.BITS[bit] == 0].sum()
            require(abs(wrong - want) < 1e-9, f"{qubit} with {values}: {wrong}, not {want}")


def test_a_leaking_center_leaves_from_one_alone_and_comes_back_to_either_level() -> None:
    cz = {"name": "cz", "locus": ["QB3", "QB8"], "args": {}}
    center = dropout.BITS[dropout.CENTER] == 1
    rest = dropout.distributions(circuit(cz), star(leaves=0.2, one=0.0))[0]
    require(abs(rest[0] - 1) < 1e-9, f"a center in 0 leaves: {rest[0]}")
    once = dropout.distributions(circuit(turn("QB8", math.pi), cz), star(leaves=0.2, one=0.0))[0]
    require(abs(once[center].sum() - 0.8) < 1e-9 and abs(once.sum() - 1) < 1e-9, f"{once[center].sum()}")
    back = dropout.distributions(circuit(cz), star(dropout=1.0, returns=0.4, one=0.0))[0]
    require(abs(back[center].sum() - 0.2) < 1e-9 and abs(back.sum() - 1) < 1e-9, f"{back[center].sum()}")


def test_the_record_carries_the_verdicts_of_its_document() -> None:
    held = json.loads(dropout.RECORD.read_text(encoding="utf-8"))
    for cell, row in held["registered_framed_pearson"].items():
        sums, falls = row["sums"], row["falls"]
        require(min(sums, key=sums.__getitem__) == "center dropout", f"{cell}: {sums}")
        fall, error = falls["center pulses to center dropout"]
        require((fall >= 2 * error) == cell.startswith("s124"), f"{cell}: {fall} +- {error}")
    for cell, row in held["compiled_deviance"].items():
        fall, error = row["falls"][f"beside to {dropout.REVISED}"]
        require((fall >= 2 * error) == cell.startswith("s124"), f"{cell}: {fall} +- {error}")
        fall, error = row["falls"][f"pulse, dropout, scrambled to {dropout.REVISED}"]
        require(abs(fall) >= 2 * error and (fall > 0) == cell.startswith("s124"), f"{cell}: {fall} +- {error}")
    for model, reached in held["deviance_by_start"].items():
        require(set(reached) == {held["models"][model]["probe_deviance"]}, f"{model}: {reached}")
    left = held["models"][dropout.REVISED]["kernel_log_loss_left"]
    require(max(abs(v) for job in left for v in job.values()) <= 0.15, f"{left}")
