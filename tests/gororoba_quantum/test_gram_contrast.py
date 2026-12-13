"""Check scalar decisions, conditional sums, phase alternatives and logical wires."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gororoba_quantum"))
import gram_contrast as contrast  # noqa: E402
import pathion_gram_moment_tower as tower  # noqa: E402
from gram_decoder import WALSH, decode  # noqa: E402


def test_loss_table() -> None:
    words = np.arange(16, dtype=np.uint8)
    cube = np.stack([words, words[::-1], np.zeros_like(words), np.full_like(words, 15)]).reshape(2, 2, 16)
    for n in (1, 2, 4, 8, 16):
        expected = np.zeros((2, 2, 16 // n), dtype=int)
        ties = np.zeros(3, dtype=int)
        for (p, i, j), _ in np.ndenumerate(expected):
            row = cube[p, i, j * n : (j + 1) * n]
            scores = np.array(decode(np.bincount(row, minlength=16).tolist()).scores) * (1 - 2 * p)
            ties += scores == 0
            expected[p, i, j] = sum(1 << k for k, x in enumerate(scores) if x <= 0)
        result = contrast.batches(cube, [True, False], n)
        contrast.require(result["paired"] == np.bincount(expected.ravel(), minlength=8).tolist(), "contrast control")
        contrast.require(
            result["first"] == np.bincount(expected[:, :, 0].ravel(), minlength=8).tolist(), "contrast control"
        )
        contrast.require(result["ties"] == ties.tolist(), "contrast control")
        contrast.require(
            result["by_site"]
            == [[int(np.count_nonzero(expected[:, i, :] & bit)) for bit in (1, 2, 4)] for i in range(2)],
            "contrast control",
        )
    for bad in (0, 3, True):
        with pytest.raises(ValueError, match="width"):
            contrast.batches(cube, [True, False], bad)
    with pytest.raises(ValueError, match="words"):
        contrast.batches(cube + 1, [True, False], 2)


def test_conditional() -> None:
    for x in range(16):
        sign = 1 if (x & 5).bit_count() % 2 == 0 else -1
        contrast.require(
            contrast.parity(np.array([x])) == ([sign, 0] if x >> 2 in (0, 3) else [0, sign]), "contrast control"
        )


def test_panel() -> None:
    short = contrast.panel(2)
    full = contrast.panel(2, (0, 1))
    contrast.require(len(short) == 34 and len(full) == 69, "contrast control")
    for member in tower.pathion_gram_transfer_group().members:
        contrast.require(short[member.name] == full[member.name], "contrast control")
        if not member.name.endswith("_p2"):
            continue
        for i in range(2):
            isolated = full[f"{member.name}_alone_{i}"]
            expected = isolated.copy_empty_like()
            wires = list(range(4 * i, 4 * i + 4))
            expected.compose(member.circuit, wires, wires, inplace=True)
            contrast.require(isolated == expected, "contrast control")
            np.testing.assert_allclose(
                tower.law(isolated),
                np.kron([1] + [0] * 15, member.ideal) if i == 0 else np.kron(member.ideal, [1] + [0] * 15),
                atol=1e-12,
                rtol=0,
            )
    anchor = tower.basis_blocks()[0].name + "_p2"
    for name, x in ((anchor, 0), ("phase_plus", 0.5), ("phase_opposite", 1), ("phase_minus", 0.5)):
        law = (1 + x * np.array(WALSH[12]) + (1 - x) * np.array(WALSH[15])) / 16
        np.testing.assert_allclose(tower.law(full[name]), np.kron(law, law), atol=1e-12, rtol=0)
    for probes in ((1,), (0, 0), (1, 2)):
        with pytest.raises(ValueError, match="panel"):
            contrast.panel(2, probes)


def test_quadrature() -> None:
    contrast.require(contrast.phase_residuals(10, 50, 90, 50) == (0, 0), "contrast control")
    contrast.require(contrast.phase_residuals(10, 55, 90, 45) == (10, 0), "contrast control")
    contrast.require(contrast.phase_residuals(10, 55, 90, 55) == (0, 10), "contrast control")


def test_projection() -> None:
    from fractions import Fraction

    low, high = (0, 40), (80, 0)
    contrast.require(contrast.project(low, high, (40, 20)) == (Fraction(1, 2), 0, 8000), "unequal gains")
    contrast.require(contrast.project(low, high, (41, 22)) == (Fraction(1, 2), 200, 8000), "perpendicular")
    contrast.require(contrast.project(low, high, (160, -40))[0] == 2, "unclipped")
    with pytest.raises(ValueError, match="orientation"):
        contrast.project(low, low, high)


def test_recurrence() -> None:
    def sample(sign: int) -> dict:
        return dict(
            job=str(sign),
            patterns={str(i): dict(aligned=True, common=sign, difference=1, sites=[[sign, 1]]) for i in range(8)},
        )

    rows = contrast.recurrence([sample(2), sample(-1)])["rows"]
    contrast.require(rows[0]["common_dominant"] == rows[0]["equal_sign"] == 8, "common")
    contrast.require(
        rows[1]["common_dominant"] == rows[1]["site_agreement"] == rows[1]["equal_sign"] == 0, "tie and reversal"
    )
