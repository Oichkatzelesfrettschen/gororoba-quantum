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


def exact(
    devices: dict[str, tuple[float, float]], third: float = 0.92, moved: float = 0.78, idle: float = 0.003
) -> dict[str, list[float]]:
    """Shares of ones without shots. devices gives the share a gate that falls and that leaves, by LEAF-tSTATE."""
    read = np.array([0.006, 0.97, third])
    ones = {"zero-as-is": [0.006] * case.COPIES}

    def add(arm: str, law: list[float]) -> None:
        ones[f"{arm}-as-is"] = [float(np.dot(law, read))] * case.COPIES
        ones[f"{arm}-swap01"] = [float(np.dot(law, read[[1, 0, 2]]))] * case.COPIES

    def train(fall: float, leave: float) -> list[float]:
        gone = 1 - (1 - fall - leave) ** case.CYCLES
        return [gone * fall / (fall + leave), 1 - gone, gone * leave / (fall + leave)]

    for arm in ("one", "again"):
        add(arm, [0, 1, 0])
    add("two", [0, 1 - moved, moved])
    for s in case.PAIR:
        add(f"idle-{s}", train(idle, 0))
    for leaf in LEAVES:
        for state, s in itertools.product((0, 1), case.PAIR):
            fall, leave = devices.get(f"{leaf}-t{state}", (0.0, 0.0))
            add(f"{leaf}-t{state}-{s}", train(idle + fall, leave))
        add(f"{leaf}-bare", [0, 1, 0])
        add(f"{leaf}-zero", [1, 0, 0])
        for arm, lost in {"t0-a": 0.05, "t0-b": 0.05, "t1-a": 0.4, "t1-b": 0.4, "zero": 0.1}.items():
            ones |= {f"{leaf}-{arm}-{r}/{leaf}": [lost] * case.COPIES for r in case.READINGS}
        ones |= {f"idle-{s}-{r}/{leaf}": [0.02] * case.COPIES for s in case.PAIR for r in case.READINGS}
    return ones


def test_the_signs_are_complementary_at_every_phase() -> None:
    a, b = case.signs().values()
    powers = np.exp(1j * np.outer(np.linspace(0, 2 * np.pi, 101), np.arange(case.CYCLES)))
    total = np.abs(powers @ a) ** 2 + np.abs(powers @ b) ** 2
    require(np.allclose(total, 2 * case.CYCLES), f"{total}")


def test_the_job_holds_every_arm_twice_with_its_gates() -> None:
    rows = case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])
    body = {c["name"]: c["instructions"] for c in rows}
    names = [c["name"][:-3] for c in rows]
    require(len(body) == 94 and names == names[::-1], "the second block does not mirror the first")
    require(set(names) == {k for k in exact({}) if "/" not in k}, "the job and its reader name other arms")
    for name in set(names):
        steps = body[f"{name}-c0"]
        require(steps == body[f"{name}-c1"], f"{name}: two copies differ")
        gates = sum(s["name"] == "cz" for s in steps)
        waits = sum(s["name"] == "delay" for s in steps)
        still = name.split("-")[0] in ("zero", "one", "again", "two")
        require(gates + waits == (0 if still else case.CYCLES), f"{name}: {gates} gates and {waits} waits")
        require((waits > 0) == name.startswith("idle"), f"{name}: {waits} waits")


@pytest.mark.parametrize("own", [0.0, 0.7, 2.0, 3.1])
def test_the_trains_of_the_job_average_a_leak_that_keeps_its_phase(own: float) -> None:
    """Three levels of QB8 through the pulses of the job itself: the mean of both trains holds the share of a leak
    without phase, while the train without pulses follows the phase of the gate."""
    body = {c["name"]: c["instructions"] for c in case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])}
    angle = 0.05
    gate = np.diag([1, np.exp(1j * own), 1]).astype(complex)
    gate[1:, 1:] = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]) @ gate[1:, 1:]

    def left(name: str) -> float:
        state = np.array([1, 0, 0], dtype=complex)
        for step in body[name]:
            if step["name"] == "cz":
                state = gate @ state
            elif step["name"] == "prx" and step["locus"] == ["QB8"]:
                require(abs(step["args"]["angle"] - np.pi) < 1e-9, f"{name}: no half turn")
                phase = step["args"]["phase"]
                state[:2] = [-1j * np.exp(-1j * phase) * state[1], -1j * np.exp(1j * phase) * state[0]]
        return float(abs(state[2]) ** 2)

    mean = np.mean([left(f"QB13-t1-{s}-as-is-c0") for s in case.PAIR]) / case.CYCLES
    require(abs(mean / np.sin(angle) ** 2 - 1) < 0.06, f"{mean / np.sin(angle) ** 2}")
    if own == 0.0:
        require(left("QB13-bare-as-is-c0") / case.CYCLES > 10 * np.sin(angle) ** 2, "the bare train does not add up")


def test_the_solution_is_exact_for_any_reading_of_level_2() -> None:
    def share(rate: float, total: float) -> float:
        return rate / total * (1 - (1 - total) ** case.CYCLES) / case.CYCLES

    for third, moved in itertools.product((0.8, 0.92, 0.99), (0.6, 0.78, 1.0)):
        ones = exact({"QB13-t1": (0.0, 0.01), "QB9-t0": (0.01, 0.0)}, third, moved)
        found = case.solved({k: row[0] for k, row in ones.items()}, LEAVES)
        want = {
            "third": third,
            "moved": moved,
            "QB13 in 1 leak": share(0.01, 0.013),
            "QB9 in 0 fall": share(0.013, 0.013) - share(0.003, 0.003),
            "QB3 in 1 lost": 0.0,
            "QB9 in 0 leak": 0.0,
            "QB9 loses its own 1": 0.3 / case.CYCLES,
            "QB9 gains a 1": 0.03 / case.CYCLES,
            "QB3 from 0 rise": 0.0,
        }
        for key, value in want.items():
            require(abs(found[key] - value) < 1e-9, f"{key}: {found[key]}, not {value}")


def test_the_stated_error_is_the_scatter_of_the_estimate() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(case.PLAN_SEED)[0])
    ones = exact({"QB13-t1": (0.0, 0.02)})
    keys = ("QB13 in 1 leak", "QB3 in 0 fall", "QB13 over QB3", "QB9 loses its own 1", "third")
    found: dict[str, list[list[float]]] = {k: [] for k in keys}
    for _ in range(200):
        made = {k: [float(x) for x in np.array(row) + draws.normal(0, 0.015, 2)] for k, row in ones.items()}
        values = case.assess(made, LEAVES)["values"]
        for k in keys:
            found[k].append(values[k])
    for k, rows in found.items():
        table = np.array(rows)
        ratio = table[:, 0].std(ddof=1) / table[:, 1].mean()
        require(0.8 < ratio < 1.25, f"{k}: scatter over stated error {ratio:.2f}")


def test_a_step_between_the_blocks_is_no_scatter() -> None:
    ones = {k: [row[0], row[1] + 0.04] for k, row in exact({}).items()}
    require(case.assess(ones, LEAVES)["scatter_of_a_circuit"]["QB8"] < 1e-9, "a step reads as scatter")


def test_a_poor_job_is_void() -> None:
    require("level 2" in case.assess(exact({}, third=0.6), LEAVES)["outcome"], "a blind job is read")
    require("level 2" in case.assess(exact({}, moved=0.1), LEAVES)["outcome"], "a dead prx_12 is read")
    dull = {k: [0.5 + 0.7 * (x - 0.5) for x in row] for k, row in exact({}).items()}
    require("readout" in case.assess(dull, LEAVES)["outcome"], "a dull job is read")


def test_a_poor_readout_is_refused() -> None:
    require(case.readout_faults(GOOD, "QB8") == [], "the set of 2026-12-25 is refused")
    require(len(case.readout_faults(POOR, "QB8")) == 2, "the set of 2026-12-27 is admitted")


def test_the_retained_regularities_are_the_ones_quoted() -> None:
    seen = json.loads((case.CASE_DIR / "prediction.json").read_text(encoding="utf-8"))["seen"]
    shares = [
        seen["QB8"][k]["share_of_the_variance"] for k in ("leaves alike", "by leaf", "by leaf, blind to the bits")
    ]
    require(shares == [0.81, 0.93, 0.86], f"{shares}")
    for leaf, row in seen["leaves"].items():
        rate, error = row["wrong_share_per_unit"][f"QB8 in 1, {leaf} in 1"]
        require(rate > 2 * error and rate > 0.02, f"{leaf}: {rate} {error}")
        rate, error = row["wrong_share_per_unit"][f"QB8 in 1, {leaf} in 0"]
        require(rate < 2 * error, f"{leaf} gains what QB8 loses: {rate} {error}")
