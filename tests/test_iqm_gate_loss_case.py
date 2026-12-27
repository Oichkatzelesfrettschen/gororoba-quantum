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
    devices: dict[str, tuple[float, float, float]], third: float = 0.92, moved: float = 0.78, idle: float = 0.003
) -> dict[str, list[float]]:
    """Shares of ones without shots. devices gives by LEAF-tSTATE the shares that a train sends from QB8 to its level 2,
    to the leaf and to level 0."""
    read = np.array([0.006, 0.97, third])
    ones: dict[str, list[float]] = {}

    def add(arm: str, qubit: str, law: list[float]) -> None:
        ones[f"{arm}-as-is/{qubit}"] = [float(np.dot(law, read))] * case.COPIES
        ones[f"{arm}-swap01/{qubit}"] = [float(np.dot(law, read[[1, 0, 2]]))] * case.COPIES

    relaxed = [idle * case.CYCLES, 1 - idle * case.CYCLES, 0.0]
    for qubit in PATCH:
        ones[f"zero-as-is/{qubit}"] = [0.006] * case.COPIES
        for arm in ("one", "once"):
            add(arm, qubit, [0, 1, 0])
        for arm in ("two", "twice"):
            add(arm, qubit, [0, 1 - moved, moved])
        for s in case.PAIR:
            add(f"idle0-{s}", qubit, relaxed if qubit == "QB8" else [1, 0, 0])
            add(f"idle1-{s}", qubit, relaxed)
    add("alone", "QB8", [0, 1, 0])
    for leaf in LEAVES:
        for state, s in itertools.product((0, 1), case.PAIR):
            leak, given, decay = devices.get(f"{leaf}-t{state}", (0.0, 0.0, 0.0))
            fell = given + decay + relaxed[0]
            add(f"{leaf}-t{state}-{s}", "QB8", [fell, 1 - fell - leak, leak])
            lost = leak + relaxed[0]
            add(f"{leaf}-t{state}-{s}", leaf, [lost, 1 - lost - given, given] if state else [1 - given, given, 0])
    for qubit in ("QB8", "QB13"):
        add("QB13-bare", qubit, [0, 1, 0])
        for s in case.PAIR:
            add(f"QB13-zero-{s}", qubit, [1, 0, 0] if qubit == "QB8" else relaxed)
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
    require(len(body) == 98 and names == names[::-1], "the second block does not mirror the first")
    require(set(names) == {k.split("/")[0] for k in exact({})}, "the job and its reader name other arms")
    for name in set(names):
        steps = body[f"{name}-c0"]
        same = steps == body[f"{name}-c1"]
        pulsed = any(s["name"] in ("cz", "delay") for s in steps) and "-bare-" not in name
        require(same != pulsed, f"{name}: the blocks share the phases of a train, or a start differs")
        gates = sum(s["name"] == "cz" for s in steps)
        waits = sum(s["name"] == "delay" for s in steps)
        still = name.split("-")[0] in ("zero", "one", "once", "alone", "two", "twice")
        require(gates + waits == (0 if still else case.CYCLES), f"{name}: {gates} gates and {waits} waits")
        require((waits > 0) == name.startswith("idle"), f"{name}: {waits} waits")


@pytest.mark.parametrize("own", [0.0, 0.7, 2.0, 3.1])
@pytest.mark.parametrize(
    ("arm", "start", "end"),
    [
        ("QB13-t1", (1, 1), (2, 0)),
        ("QB13-t1", (1, 1), (0, 2)),
        ("QB13-t0", (1, 0), (0, 1)),
        ("QB13-t0", (1, 0), (2, 0)),
        ("QB13-zero", (0, 1), (1, 0)),
    ],
)
def test_the_trains_of_the_job_average_every_loss_that_keeps_its_phase(
    arm: str, start: tuple[int, int], end: tuple[int, int], own: float
) -> None:
    """QB8 and QB13 with three levels each, through the pulses of the job itself: the mean of both trains holds the
    share of a loss without phase. The train without pulses follows the phase of the gate."""
    body = {c["name"]: c["instructions"] for c in case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])}
    angle, a, b = 0.05, 3 * start[0] + start[1], 3 * end[0] + end[1]
    gate = np.eye(9, dtype=complex)
    gate[np.ix_([a, b], [a, b])] = [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
    gate = gate @ np.diag([np.exp(1j * own * (n == a)) for n in range(9)])

    def moved(name: str) -> float:
        state = np.zeros((3, 3), dtype=complex)
        state[0, 0] = 1
        for step in body[name]:
            if step["name"] == "cz":
                require(step["locus"] == ["QB8", "QB13"], f"{name}: {step['locus']}")
                state = (gate @ state.reshape(9)).reshape(3, 3)
            elif step["name"] == "prx" and step["locus"][0] in ("QB8", "QB13"):
                require(abs(step["args"]["angle"] - np.pi) < 1e-9, f"{name}: no half turn")
                phase, turn = step["args"]["phase"], np.zeros((3, 3), dtype=complex)
                turn[0, 1], turn[1, 0], turn[2, 2] = -1j * np.exp(-1j * phase), -1j * np.exp(1j * phase), 1
                state = turn @ state if step["locus"] == ["QB8"] else state @ turn.T
        return float(abs(state[end]) ** 2)

    for copy in range(case.COPIES):
        mean = np.mean([moved(f"{arm}-{s}-as-is-c{copy}") for s in case.PAIR]) / case.CYCLES
        require(abs(mean / np.sin(angle) ** 2 - 1) < 0.06, f"{mean / np.sin(angle) ** 2}")
    if own == 0.0 and arm.endswith("t1"):
        require(moved("QB13-bare-as-is-c0") / case.CYCLES > 10 * np.sin(angle) ** 2, "the bare train does not add up")


def test_the_solution_is_exact_for_any_reading_of_level_2() -> None:
    for third, moved in itertools.product((0.8, 0.92, 0.99), (0.6, 0.78, 1.0)):
        ones = exact({"QB13-t1": (0.16, 0.08, 0.04), "QB9-t0": (0.0, 0.12, 0.02)}, third, moved)
        found = case.solved({k: row[0] for k, row in ones.items()}, "QB8", LEAVES)
        want = {
            "QB9 reading of level 2": third,
            "QB8 moved to level 2": moved,
            "QB13 in 1 leak": 0.01,
            "QB13 in 1 given": 0.005,
            "QB13 in 1 decay": 0.0025,
            "QB13 in 1 out": 0.015,
            "QB13 loses its own 1": 0.015,
            "QB9 in 0 leak": 0.0,
            "QB9 in 0 given": 0.0075,
            "QB9 in 0 decay": 0.00125,
            "QB3 in 1 lost": 0.0,
            "QB13 from 0 rise": 0.0,
            "QB13 over QB3": 0.0175,
        }
        for key, value in want.items():
            require(abs(found[key] - value) < 1e-9, f"{key}: {found[key]}, not {value}")


def test_the_stated_error_is_the_scatter_of_the_estimate() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(case.PLAN_SEED)[0])
    ones = exact({"QB13-t1": (0.2, 0.0, 0.0)})
    keys = ("QB13 in 1 leak", "QB13 in 1 out", "QB3 in 0 decay", "QB13 over QB3", "QB13 loses its own 1")
    found: dict[str, list[list[float]]] = {k: [] for k in keys}
    for _ in range(300):
        # An offset that both copies share, of the size the errors grant, and a scatter between the copies.
        made = {
            k: [float(x) for x in np.array(row) + draws.normal(0, case.OFFSET) + draws.normal(0, 0.015, 2)]
            for k, row in ones.items()
        }
        values = case.assess(made, "QB8", LEAVES)["values"]
        for k in keys:
            found[k].append(values[k])
    for k, rows in found.items():
        table = np.array(rows)
        ratio = table[:, 0].std(ddof=1) / table[:, 1].mean()
        require(0.8 < ratio < 1.2, f"{k}: scatter over stated error {ratio:.2f}")


def test_a_step_between_the_blocks_is_no_scatter() -> None:
    ones = {k: [row[0], row[1] + 0.04] for k, row in exact({}).items()}
    require(case.assess(ones, "QB8", LEAVES)["scatter_of_a_circuit"]["QB8"] < 1e-9, "a step reads as scatter")


def test_a_poor_job_is_void_and_a_blind_leaf_unread() -> None:
    require("level 2" in case.assess(exact({}, third=0.6), "QB8", LEAVES)["outcome"], "a blind job is read")
    require("level 2" in case.assess(exact({}, moved=0.0), "QB8", LEAVES)["outcome"], "a dead prx_12 is read")
    dull = {k: [0.5 + 0.7 * (x - 0.5) for x in row] for k, row in exact({}).items()}
    require("readout" in case.assess(dull, "QB8", LEAVES)["outcome"], "a dull job is read")
    sound, blind = exact({}), exact({}, moved=0.0)
    first = case.assess({k: blind[k] if k.endswith("/QB13") else row for k, row in sound.items()}, "QB8", LEAVES)
    states = first["predictions"]
    require(states["the_first_leaf_in_1_loses_more_beside_qb8_in_1"] == "unread", f"{states}")
    require(states["the_pair_with_the_first_leaf_leaves_its_levels"] == "unread", f"{states}")
    found = case.assess({k: blind[k] if k.endswith("/QB3") else row for k, row in sound.items()}, "QB8", LEAVES)
    unread = {k for k, state in found["states"].items() if state == "unread"}
    want = {"QB3 in 0 given", "QB3 in 0 decay", "QB3 in 1 given", "QB3 in 1 decay", "QB3 in 1 out"}
    require(found["outcome"] == "read" and unread == want, f"{found['outcome']} {unread}")


def test_a_poor_readout_is_refused() -> None:
    require(case.readout_faults(GOOD, "QB8") == [], "the set of 2026-12-25 is refused")
    require(len(case.readout_faults(POOR, "QB8")) == 2, "the set of 2026-12-27 is admitted")


def test_the_reader_takes_each_qubit_from_its_own_circuits() -> None:
    names = [c["name"] for c in case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])]
    # Shots in which qubit n reads 1 in n + 1 of 10.
    shots = [[[int(k <= n) for n in range(4)] for k in range(10)] for _ in names]
    ones, kept = case.shares_of(names, shots, PATCH)
    require(kept == 10 and set(ones) == set(exact({})), f"{set(ones) ^ set(exact({}))}")
    want = {q: [(n + 1) / 10] * case.COPIES for n, q in enumerate(PATCH)}
    require(all(row == want[k.split("/")[1]] for k, row in ones.items()), "a share comes from another qubit")
    with pytest.raises(case.iqm_records.RecordError):
        case.shares_of(names[1:], shots[1:], PATCH)
    with pytest.raises(case.iqm_records.RecordError):
        case.shares_of(names, [[[0, 1, 2, 0]]] * len(names), PATCH)


def test_the_simulated_predictions_can_fail() -> None:
    rates = json.loads((case.CASE_DIR / "prediction.json").read_text(encoding="utf-8"))["plan"]["rates"]
    for device, least, most in (("2026-12-25", 0.99, 1.0), ("none", 0.0, 0.01)):
        row = next(row for name, row in rates.items() if name.startswith(f"device {device};") and "0.02 fixed" in name)
        found = [v for k, v in row.items() if k.startswith("the_") and k.endswith(": present")]
        require(len(found) == 3 and all(least <= v <= most for v in found), f"{device}: {found}")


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
