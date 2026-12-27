"""Case that counts what a CZ costs QB8 in 1 (scripts/iqm_gate_loss_case.py)."""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_gate_loss_case as case  # noqa: E402

import qrng_seeds  # noqa: E402

PATCH = ("QB13", "QB3", "QB8", "QB9")
LEAVES = ("QB13", "QB3", "QB9")
GOOD = ROOT / "results/iqm/runs/2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b/calibration"
POOR = ROOT / "results/iqm/runs/2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels/calibration"


def require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def exact(fall: float, leave: float, third: float = 0.92, zero: float = 0.0) -> dict[str, list[float]]:
    """Shares of ones without shots. fall and leave act on QB8 in 1, zero lifts level 0 to level 1 at a gate."""
    gate = np.array([[1 - zero, fall, 0], [zero, 1 - fall - leave, 0], [0, leave, 1]])
    read = np.array([0.006, 0.97, third])

    def shares(level: int, gates: int, reading: str) -> list[float]:
        law = np.linalg.matrix_power(gate, gates)[:, level]
        return [float(law @ (read if reading == "as-is" else read[[1, 0, 2]]))] * case.COPIES

    ones = {"start0-as-is": shares(0, 0, "as-is"), "start2-as-is": [third] * case.COPIES}
    for reading in case.READINGS:
        ones[f"start1-{reading}"] = shares(1, 0, reading)
        for leaf, state in itertools.product(LEAVES, (0, 1)):
            ones |= {f"{leaf}-t{state}-n{n}-{reading}": shares(1, n, reading) for n in case.GATES}
            ones[f"{leaf}-t{state}-pulsed-{reading}"] = shares(1, case.SIDE, reading)
            ones[f"{leaf}-t1-zero-{reading}"] = shares(0, case.SIDE, reading)
    return ones


def test_the_job_holds_each_circuit_twice_and_names_every_arm() -> None:
    rows = case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])
    body = {c["name"]: c["instructions"] for c in rows}
    require(len(body) == 100, f"{len(body)} circuits")
    names = {n[:-3] for n in body}
    require(all(body[f"{n}-c0"] == body[f"{n}-c1"] for n in names), "two copies differ")
    require(
        names == set(exact(0, 0)) - {f"{q}-t{s}-pulsed-{r}" for q in LEAVES[1:] for s in (0, 1) for r in case.READINGS},
        "arms",
    )
    for name in names:
        gates = sum(s["name"] == "cz" for s in body[f"{name}-c0"])
        want = 0 if name.startswith("start") else int(name.split("-n")[1].split("-")[0]) if "-n" in name else case.SIDE
        require(gates == want, f"{name}: {gates} gates")


@pytest.mark.parametrize(
    ("fall", "leave", "outcome"),
    [
        (0.0018, 0.0, "leak absent, fall absent"),
        (0.013, 0.0, "leak absent, fall present"),
        (0.0018, 0.011, "leak present, fall absent"),
        (0.007, 0.007, "leak present, fall present"),
    ],
)
def test_the_rule_tells_a_fall_from_a_leak(fall: float, leave: float, outcome: str) -> None:
    found = case.assess(exact(fall, leave), LEAVES, 100_000)
    require(found["outcome"] == {"in 0": outcome, "in 1": outcome}, f"{found}")


def test_a_poor_job_is_void() -> None:
    require("third level" in case.assess(exact(0.01, 0, third=0.6), LEAVES, 2400)["outcome"], "a blind job is read")
    dull = {k: [0.5 + 0.7 * (v - 0.5) for v in row] for k, row in exact(0.01, 0).items()}
    require("readout" in case.assess(dull, LEAVES, 2400)["outcome"], "a dull job is read")


def test_the_side_arms_report_a_loss_from_0() -> None:
    found = case.assess(exact(0.0, 0.0, zero=0.01), LEAVES, 2400)["with_qb8_in_0_per_gate"]
    require(all(0.008 < v < 0.011 for v in found.values()), f"{found}")


def test_a_poor_readout_is_refused() -> None:
    require(case.readout_faults(GOOD, "QB8") == [], "the set of 2026-12-25 is refused")
    require(len(case.readout_faults(POOR, "QB8")) == 2, "the set of 2026-12-27 is admitted")


def test_the_retained_regularity_is_the_one_quoted() -> None:
    row = json.loads((case.CASE_DIR / "prediction.json").read_text(encoding="utf-8"))["seen"]["wrong_share_per_gate"]
    require(row["QB8 in 1, partner in 0"] == [0.0134, 0.0023] and row["both in 1"] == [0.018, 0.0035], f"{row}")
    require(abs(row["both in 0"][0]) < row["both in 0"][1], f"{row}")
