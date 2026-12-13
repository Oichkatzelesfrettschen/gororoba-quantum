"""Check independent endpoints, a quarter turn and discrete sign-test boundaries."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gororoba_quantum"))
import gram_controls as controls  # noqa: E402
import pathion_gram_moment_tower as tower  # noqa: E402


def test_phase() -> None:
    for b in tower.basis_blocks():
        base = tower.law(tower.moment_circuit(b, 2))
        actual = tower.law(controls.phase_circuit(b, 0.0))
        np.testing.assert_allclose(actual, base, rtol=0, atol=1e-12)
        middle = tower.law(controls.phase_circuit(b, np.pi / 4))
        opposite = tower.law(controls.phase_circuit(b, np.pi / 2))
        np.testing.assert_allclose(middle, (base + opposite) / 2, rtol=0, atol=1e-12)
        controls.require(tower.selectors_zero(middle) == pytest.approx(0.375), "control mismatch")
        controls.require(controls.phase_check(b) == 15, "control mismatch")
    with pytest.raises(ValueError):
        controls.phase_circuit(b, float("nan"))


def test_sign() -> None:
    model = controls.sign_model
    controls.require(model(1, 5, 2000)["upper_ppb"] == 0, "control mismatch")
    controls.require(model(1, 6, 2000)["upper_ppb"] == model(1, 6, -2000)["upper_ppb"] == 10**9, "control mismatch")
    # Six nonzero scores can reject only when all signs agree.
    controls.require(
        model(1, 6, 0)["lower_ppb"] <= 2 * ((256 - 70) / 512) ** 6 * 10**9 <= model(1, 6, 0)["upper_ppb"],
        "control mismatch",
    )
    controls.require(model(512, 120, 0)["upper_ppb"] <= 50_000_000, "control mismatch")
    controls.require(model(512, 120, 15)["upper_ppb"] == model(512, 120, -15)["upper_ppb"], "control mismatch")
    with pytest.raises(ValueError):
        model(0, 120, 0)


def test_batch_boundaries() -> None:
    blocks = tower.basis_blocks()
    words = {}
    for block in blocks:
        data = np.zeros((2, 1024), dtype=np.uint8)
        # Word 1 carries a positive vote. Word 5 carries a negative vote.
        data[:] = 1 if tower.aligned(block) else 5
        words[block.name + "_p2"] = data
    key = blocks[0].name + "_p2"
    words[key + "_isolated"] = words[key][:1].copy()
    words[key][0, 512:] = 1 if not tower.aligned(blocks[0]) else 5
    words[key][1, :512] = words[key][0, 512:]
    a = controls.Archive("test", "fixture", 1024, [[0, 1, 2, 3], [4, 5, 6, 7]], {}, words, key + "_isolated", False)
    row = controls.summarize(a, [1])
    controls.require(row["prefix_wrong_tied"] == {k: [0, 0] for k in controls.RULES}, "prefix spill")
    controls.require([f[1:4] for f in row["batch_failures"]] == [[0, 1, k] for k in controls.RULES], "bad offset")
    with pytest.raises(ValueError):
        controls.summarize(a, [0])
