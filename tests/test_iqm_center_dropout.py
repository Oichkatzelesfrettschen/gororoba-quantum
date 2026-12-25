"""The model with a center outside its qubit levels meets the pulse model without it, and the record replays."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_center_dropout as dropout  # noqa: E402

import coupler_probe_analysis as probe  # noqa: E402


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


@pytest.fixture(scope="module")
def data() -> dropout.Data:
    return dropout.load()


def test_without_center_errors_the_shares_are_those_of_the_pulse_model(data: dropout.Data) -> None:
    circuits = [*data.probes[:3], *data.kernel[:2]]
    device = dropout.link.device_of(dropout.RUNS[0])
    device.readout = list(data.errors.readout)
    want = probe.laws_of((device, circuits, np.zeros(probe.model.PARAMETERS)))
    found = dropout.shares(dropout.families(circuits, data.patch), data.errors)
    for name, law in found.items():
        require(bool(np.allclose(law, want[name], atol=1e-10)), f"{name}: {np.abs(law - want[name]).max()}")


def test_an_absent_center_reads_one_and_every_error_keeps_the_sum(data: dropout.Data) -> None:
    rows = dropout.families(data.probes[:2], data.patch)
    gone = data.errors.with_values({"dropout": 1.0})
    ones = dropout.BITS[dropout.CENTER] == 1
    for law in dropout.shares(rows, gone).values():
        require(abs(law[ones].sum() - (1 - data.errors.readout[dropout.CENTER][1])) < 1e-9, f"{law[ones].sum()}")
    every = {name: dropout.BOUNDS[name.partition(":")[0]][0] for name in dropout.MODELS["dropout and leakage"]}
    for law in dropout.shares(rows, data.errors.with_values(every)).values():
        require(abs(law.sum() - 1) < 1e-9 and law.min() > 0, f"sum {law.sum()}, least {law.min()}")


def test_the_record_orders_the_models_as_its_document_states() -> None:
    held = json.loads(dropout.RECORD.read_text(encoding="utf-8"))
    for cell, row in held["cells"].items():
        sums = row["sums"]
        registered = ["couplers", "center pulses", "center dropout"]
        require(min(registered, key=sums.__getitem__) == "center dropout", f"{cell}: {sums}")
