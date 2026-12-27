"""Case that counts what a CZ costs QB8 in 1 (scripts/iqm_gate_loss_case.py)."""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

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

    def shares(level: int, cycles: int, fall: float, leave: float, reading: str) -> list[float]:
        step = np.array([[1, fall, 0], [0, 1 - fall - leave, 0], [0, leave, 1]])
        law = np.linalg.matrix_power(step, cycles)[:, level]
        return [float(law @ (read if reading == "as-is" else read[[1, 0, 2]]))] * case.COPIES

    ones = {"zero-as-is": shares(0, 0, 0, 0, "as-is")}
    for reading in case.READINGS:
        ones |= {f"{name}-{reading}": shares(1, 0, 0, 0, reading) for name in ("one", "again")}
        ones[f"two-{reading}"] = [(1 - moved) * ones[f"one-{reading}"][0] + moved * third] * case.COPIES
        ones |= {f"idle-n{n}-{reading}": shares(1, n, idle, 0, reading) for n in case.DEPTHS}
        for leaf in LEAVES:
            for state, n in itertools.product((0, 1), case.DEPTHS):
                fall, leave = devices.get(f"{leaf}-t{state}", (0.0, 0.0))
                ones[f"{leaf}-t{state}-n{n}-{reading}"] = shares(1, n, idle + fall, leave, reading)
            ones[f"{leaf}-bare-{reading}"] = shares(1, case.LONG, 0, 0, reading)
            ones[f"{leaf}-zero-{reading}"] = shares(0, case.LONG, 0, 0, reading)
            ones[f"{leaf}-t1-n{case.LONG}-{reading}/leaf"] = [0.4] * case.COPIES
            ones[f"{leaf}-zero-{reading}/leaf"] = [0.1] * case.COPIES
    return ones


def test_the_job_holds_every_arm_twice_with_its_gates() -> None:
    rows = case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])
    body = {c["name"]: c["instructions"] for c in rows}
    names = [c["name"][:-3] for c in rows]
    require(len(body) == 94 and names == names[::-1], "the second block does not mirror the first")
    require(set(names) == {k for k in exact({}) if "/" not in k}, "the job and its reader name other arms")
    for name in set(names):
        steps = body[f"{name}-c0"]
        gates = sum(s["name"] == "cz" for s in steps)
        waits = sum(s["name"] == "delay" for s in steps)
        cycles = (
            int(name.split("-n")[1].split("-")[0])
            if "-n" in name
            else case.LONG * ("zero-" in name[1:] or "bare" in name)
        )
        require(gates + waits == cycles, f"{name}: {gates} gates and {waits} waits")
        require((waits > 0) == name.startswith("idle"), f"{name}: {waits} waits")
    framed = f"QB13-t1-n{case.LONG}-as-is"
    require(body[f"{framed}-c0"] != body[f"{framed}-c1"], "both copies draw the same phases")


def slope(rate: float, total: float) -> float:
    """Rate that the job reports for one way out of level 1, out of all."""
    ends = [rate / total * (1 - (1 - total) ** n) for n in case.DEPTHS]
    return float(np.dot(case.DEPTHS, ends) / np.square(case.DEPTHS).sum())


def test_the_solution_is_exact_for_any_reading_of_level_2() -> None:
    for third, moved in itertools.product((0.8, 0.92, 0.99), (0.6, 0.78, 1.0)):
        ones = exact({"QB13-t1": (0.0, 0.01), "QB9-t0": (0.01, 0.0)}, third, moved)
        found = case.solved({k: row[0] for k, row in ones.items()}, LEAVES)
        require(abs(found["third"] - third) < 1e-9 and abs(found["moved"] - moved) < 1e-9, f"{found}")
        require(abs(found["QB13 in 1 leak"] - slope(0.01, 0.013)) < 1e-9, f"{found['QB13 in 1 leak']}")
        want = slope(0.013, 0.013) - slope(0.003, 0.003)
        require(abs(found["QB9 in 0 fall"] - want) < 1e-9, f"{found['QB9 in 0 fall']} {want}")
        require(abs(found["QB3 in 1 lost"]) < 1e-9 and abs(found["QB9 in 0 leak"]) < 1e-9, f"{found}")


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
