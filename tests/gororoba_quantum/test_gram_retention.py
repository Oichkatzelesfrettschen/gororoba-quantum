"""Known vectors, phase loss, assignment collapse and integer decision boundaries."""

import math

import numpy as np
import pytest

import gram_retention as r
from gram_decoder import require


def fixture() -> dict[str, np.ndarray]:
    group = r.group()
    samples = {}
    for m in group.members:
        counts = np.rint(m.ideal * r.SHOTS).astype(int)
        words = np.repeat(np.arange(16, dtype=np.uint8), counts)
        samples[m.name] = np.tile(words, (r.WIDTH, 1))
    _, isolated = r.names()
    samples[isolated] = samples[group.members[0].name][:1].copy()
    return samples


def test_phase_controls() -> None:
    samples = fixture()
    report = r.evaluate(samples)
    require(report["status"] == "support" and report["packed_minus_isolated"] == 0, "ideal")
    require(report["delta_totals"] == [0, 0], "gauge")
    _, isolated = r.names()
    require(report["sites"][0]["mixed_parity_min"] == r.SHOTS, "deterministic response")
    samples[r.preparation(3)][0] ^= 1
    altered = r.evaluate(samples)["sites"][0]
    require(altered["healthy"] and altered["mixed_parity_min"] == -r.SHOTS, "hidden mixed-word error")
    samples[isolated] ^= 1
    require(r.evaluate(samples)["context_resolved"], "context")
    samples[isolated.removesuffix("_isolated")] ^= 1
    require(r.evaluate(samples)["status"] == "refuted", "sign inversion")
    samples["gram_readout_1"][0] = 0
    require(r.evaluate(samples)["status"] == "void", "assignment")
    del samples[isolated]
    with pytest.raises(ValueError, match="membership"):
        r.evaluate(samples)


def test_binary_oracle() -> None:
    x = np.zeros(16, dtype=np.int64)
    x[0] = r.SHOTS
    require(not r.decision(x, x[::-1], r.SHOTS, r.SHOTS)["separates"], "classical leakage")
    for diff in (0, 2):
        value = r.SHOTS // 8 + diff
        require(r.decision(x, x, value, value)["separates"] == bool(diff), "strict boundary")


def test_simultaneous_budget() -> None:
    # At most 16 products, 16 controls, 16 common counts and 24 preparation means per site.
    cells = r.WIDTH * 72 + 1
    risk = 2 * cells * math.exp(-2 * r.SHOTS * (1 / 40) ** 2)
    risk += 2 * r.WIDTH * 16 * 2**16 * math.exp(-2 * r.SHOTS * (3 / 80) ** 2)
    require(risk < 0.05, "family risk")


def test_factorial_roster() -> None:
    blocks = r.tower.basis_blocks()
    expected = {(z, d, a) for z in (1, -1, 1j, -1j) for d in (1, -1) for a in (True, False)}
    require(len(blocks) == 16 and {r.coordinates(b) for b in blocks} == expected, "factorial")
    for block in blocks:
        a, b, c, d = r.tower.block_matrix(block).ravel()
        require(a in (1, -1) and d in (1, -1), "diagonal")
        require(r.coordinates(block) == (b / a, d / a, a * d == b * c), "exact coordinates")
    arms = [arm for _, arm in r.design()]
    require((arms.count("rot"), arms.count("comp"), arms.count("null")) == (16, 16, 8), "arms")
    require(len(r.names()[0]) == 57, "exposure")
