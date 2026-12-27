"""Case that flips QB13 beside QB8 (scripts/iqm_neighbor_state_case.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_neighbor_state_case as case  # noqa: E402

import qrng_seeds  # noqa: E402

PATCH = ("QB13", "QB3", "QB8", "QB9")
GOOD = ROOT / "results/iqm/runs/2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b/calibration"
POOR = ROOT / "results/iqm/runs/2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels/calibration"


def require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_the_circuits_of_a_pair_differ_on_the_neighbor_alone() -> None:
    rows = {c["name"]: c["instructions"] for c in case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])}
    require(len(rows) == 96, f"{len(rows)} circuits")
    pairs = [n for n in rows if "-n0-" in n]
    require(len(pairs) == 32, f"{len(pairs)} pairs")
    for name in pairs:
        one, other = rows[name], rows[name.replace("-n0-", "-n1-")]
        require(len(one) == len(other), f"{name}: the two circuits differ in length")
        changed = {q for a, b in zip(one, other, strict=True) if a != b for q in a["locus"]}
        require(changed == {"QB13"}, f"{name}: the two circuits differ on {sorted(changed)}")


def test_copies_are_equal_and_each_block_holds_every_circuit() -> None:
    rows = case.circuits(PATCH, qrng_seeds.resolve(case.SEED)[0])
    first, second = rows[:48], rows[48:]
    require({c["name"][-2:] for c in first} == {"c0"}, "the first block mixes copies")
    require([c["name"][:-3] for c in first] != [c["name"][:-3] for c in second], "both blocks have one order")
    body = {c["name"][:-3]: c["instructions"] for c in first}
    require(all(body[c["name"][:-3]] == c["instructions"] for c in second), "two copies differ")


def test_a_poor_readout_is_refused() -> None:
    require(case.readout_faults(GOOD, PATCH) == [], "the set of 2026-12-25 is refused")
    faults = case.readout_faults(POOR, PATCH)
    require(len(faults) == 2 and all(f.startswith("QB8") for f in faults), f"{faults}")


@pytest.mark.parametrize(
    ("trains", "read", "outcome"),
    [
        (0.05, 0.0, "in the gates"),
        (0.05, 0.05, "in the readout at least"),
        (0.0, 0.0, "no effect of this size"),
        (-0.05, 0.0, "undecided"),
    ],
)
def test_the_rule_names_the_place(trains: float, read: float, outcome: str) -> None:
    wobble = 0.002 * np.array([1.0, -1.0] * 8)[:, None, None]
    made = 0.2 + np.array([0.0, trains])[None, :, None] * (1 + wobble) + wobble + np.zeros((16, 2, 2))
    seen = 0.03 + np.array([0.0, read])[None, :, None] * (1 + wobble[:8]) + np.zeros((8, 2, 2))
    require(case.assess(made, seen, 0.0)["outcome"] == outcome, f"{case.assess(made, seen, 0.0)}")


def test_a_step_between_the_blocks_is_no_scatter() -> None:
    made = 0.2 + np.zeros((16, 2, 2))
    made[..., 1] += 0.05
    found = case.assess(made, 0.03 + np.zeros((8, 2, 2)), 0.0)
    require(found["scatter_between_copies_beyond_the_shots"] == 0, f"{found}")


def test_the_retained_effect_is_the_one_quoted() -> None:
    effects = json.loads((case.CASE_DIR / "prediction.json").read_text(encoding="utf-8"))["seen"]["effects"]
    row = effects["QB8 with QB13"]
    require((row["pairs"], row["above_0"], round(row["mean"], 3)) == (12, 11, 0.054), f"{row}")
    require(max(effects.values(), key=lambda r: abs(r["mean"])) == row, "another effect is larger")
