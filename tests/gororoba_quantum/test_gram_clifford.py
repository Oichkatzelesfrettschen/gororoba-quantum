"""Check the two operator channels, including a mutation invisible to the sum."""

import itertools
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
    if not np.array_equal(b @ a + a @ b, anti) or not np.array_equal(b @ a - a @ b, -comm) or not comm.any():
        raise AssertionError("order reversal must fix the sum and negate a nonzero difference")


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
    eye = np.eye(16, dtype=int)
    first = [gram.left(16, i) for i in range(1, 9)]
    for k, a in enumerate(first):
        if not np.array_equal(a @ a, -eye):
            raise AssertionError(("square law", k + 1))
        for m, b in enumerate(first[:k]):
            if np.any(a @ b + b @ a):
                raise AssertionError(("Cl(0,8) anticommutation", m + 1, k + 1))
    a, c = gram.left(16, 1), gram.left(16, 10)
    if not np.any(a @ c + c @ a):
        raise AssertionError("the fifteen generators must fail at (1,10)")


def test_full_sweep_counts_and_d64_block():
    gram.parallel.ordered_map(gram.local, list(itertools.product((-1, 1), repeat=7)))
    for n in (4, 8, 16, 32):
        count = sum(gram.parallel.ordered_map(gram.block, [(n, t) for t in range(1, n)]))
        if count != (n - 2) * (n - 4) * (n - 8) // 8:
            raise AssertionError(("cancellation count", n, count))
    gram.block((64, 33))


def test_spectra_follow_the_recursion(monkeypatch):
    for n in (8, 16, 32, 64):
        a_low, a_high, b_low, b_high = gram.check_spectra(n)
        if not np.allclose((2 * a_low - 1, 2 * a_high - 1), (3 - n / 2, n - 9), rtol=0, atol=1e-7):
            raise AssertionError(("mixed extremes", n))
        if not np.allclose((b_low, b_high), (1 - n / 4, n / 2 - 2), rtol=0, atol=1e-7):
            raise AssertionError(("difference extremes", n))
    integral = {n: all(float(v).is_integer() for t in range(1, n) for v in gram.spectrum(n, t)[1]) for n in (8, 16, 32)}
    if integral != {8: True, 16: True, 32: False}:
        raise AssertionError(("irrational eigenvalues first appear at D = 32", integral))
    if sum(v == 0 for v in gram.spectrum(64, 33)[0]) != 16 or 0 in gram.spectrum(64, 33)[1]:
        raise AssertionError("nullity of A at z = 1 and nonsingular B")
    original = gram.spectrum
    with monkeypatch.context() as patch:
        patch.setattr(gram, "spectrum", lambda n, t: original(n, t)[::-1])
        with pytest.raises(ValueError, match="spectrum"):
            gram.native_ends((16, 9))
    table = gram.signs(16).copy()
    table[2, 9] *= -1
    monkeypatch.setattr(gram, "signs", lambda n: table)
    with pytest.raises(ValueError, match="A (minimum|maximum)|B (minimum|maximum)"):
        gram.extreme_vectors(16)


def test_central_block_rejects_a_wrong_partition_or_sign():
    def sign(i, j):
        return gram.cd_core.cd_sign(16, i, j)

    gram.check_partition(16, 8, list(range(1, 8)), sign)
    for reps in ([1, 2, 3], []):
        with pytest.raises(ValueError, match="partition"):
            gram.check_partition(16, 8, reps, sign)

    def flipped(i, j):
        return -sign(i, j) if (i, j) == (3, 8) else sign(i, j)

    with pytest.raises(ValueError, match="central"):
        gram.check_partition(16, 8, list(range(1, 8)), flipped)


def test_rejects_cross_block_leak(monkeypatch):
    original = gram.twist.phi_row

    def leak(job):
        return [*original(job), (0, 1)]

    monkeypatch.setattr(gram.twist, "phi_row", leak)
    with pytest.raises(ValueError, match="outside XOR"):
        gram.block((8, 1))


def test_rejects_a_flipped_in_block_entry(monkeypatch):
    original = gram.twist.phi_row

    def flip(job):
        row = list(original(job))
        k, v = next((k, v) for k, v in row if v and abs(v) == 2)
        return [(kk, -vv if kk == k else vv) for kk, vv in row]

    gram.block((16, 11))
    monkeypatch.setattr(gram.twist, "phi_row", flip)
    with pytest.raises(ValueError, match=r"\(16, 11, \d+, \d+\)"):
        gram.block((16, 11))


def test_missing_representative():
    with pytest.raises(ValueError, match="partition"):
        gram.check_partition(16, 11, [1, 2, 3, 4, 5, 6], lambda i, j: gram.cd_core.cd_sign(16, i, j))
