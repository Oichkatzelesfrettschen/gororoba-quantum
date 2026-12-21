"""Check the two operator channels, including a mutation invisible to the sum."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import gram_clifford as gram  # noqa: E402


def test_channels():
    a, b = gram.left(16, 1), gram.left(16, 10)
    anti = a @ b + b @ a
    comm = a @ b - b @ a
    if (anti[4, 15], comm[4, 15], anti[2, 9], comm[2, 9]) != (-2, 0, 0, -2):
        raise AssertionError("Tuna-17 basis convention")
    if anti[2, 13] or comm[2, 13] or (2 ^ 13) == (1 ^ 10):
        raise AssertionError("archived fixture has disjoint support")
    if not np.array_equal(anti, b @ a + a @ b) or np.array_equal(comm, b @ a - a @ b):
        raise AssertionError("order reversal must fix the sum and change the difference")


def test_certificate_rejects_lost_orientation(monkeypatch):
    gram.local((1,) * 7)
    gram.block((16, 11))
    original = gram.ab

    def lose(s, t, i, j):
        return original(s, t, i, j)[0], 0

    monkeypatch.setattr(gram, "ab", lose)
    with pytest.raises(ValueError, match="doubling"):
        gram.local((1,) * 7)
    with pytest.raises(ValueError, match="center|copy"):
        gram.block((16, 11))


def test_clifford_subset_and_failure():
    a, b, c = (gram.left(16, i) for i in (1, 8, 10))
    if np.any(a @ b + b @ a) or not np.any(a @ c + c @ a):
        raise AssertionError("restricted Clifford relations")


def test_rejects_cross_block_leak(monkeypatch):
    original = gram.twist.phi_row

    def leak(job):
        return [*original(job), (0, 1)]

    monkeypatch.setattr(gram.twist, "phi_row", leak)
    with pytest.raises(ValueError, match="outside XOR"):
        gram.block((8, 1))


def test_missing_representative():
    with pytest.raises(ValueError, match="partition"):
        gram.check_partition(16, 11, [1, 2, 3, 4, 5, 6], lambda i, j: gram.cd_core.cd_sign(16, i, j))
