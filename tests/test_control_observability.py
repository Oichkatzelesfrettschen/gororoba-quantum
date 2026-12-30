"""Exact control-fiber, spectrum and mutation tests (no QPU or random input)."""

from fractions import Fraction
from itertools import combinations, product

import pytest

from cd_core import cd_multiply_exact, cd_sign, left_mult_determinant_exact, left_mult_matrix_exact
from control_observability import (
    candidates,
    concurrence,
    observable_dimension,
    rank_decision_margin,
    recover_sector,
    relative_sign_margin,
    sector_square,
    sectors,
    signature,
)
from parallel import ordered_map


def check(condition: bool) -> None:
    if not condition:
        raise AssertionError("control observability certificate failed")


def vec(*indices: int) -> tuple[int, ...]:
    return tuple(int(i in indices) for i in range(32))


def flip(a: tuple[int, ...], indices: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(-x if i in indices else x for i, x in enumerate(a))


def test_sector_partition_and_dimensions() -> None:
    for d, count in ((8, 29), (16, 86), (32, 257), (64, 770)):
        parts = sectors(d)
        check(sorted(i for p in parts for i in p.indices) == list(range(d)))
        check(observable_dimension(d) == count)
    check(tuple(p.indices for p in sectors(32)[1:]) == ((8, 24), (16,), (0,)))


def decode_job(a: tuple[int, ...]) -> bool:
    sig = signature(a)
    lifts = candidates(len(a), sig)
    return (a in lifts or tuple(-x for x in a) in lifts) and all(signature(b) == sig for b in lifts)


def test_exact_decoder() -> None:
    jobs = []
    for d in (8, 16, 32, 64):
        for t in range(5):
            jobs.append(tuple(((i * i + 3 * t * i + t + 1) % 11) - 5 for i in range(d)))
        jobs.append((0,) * d)
    check(all(ordered_map(decode_job, jobs)))
    a = tuple(Fraction(i - 16, i + 1) for i in range(32))
    lifts = candidates(32, signature(a))
    check(a in lifts or tuple(-x for x in a) in lifts)
    check(len(lifts) == 4)  # e16 sector is zero
    all_active = tuple(Fraction(i + 1, i + 2) for i in range(32))
    check(len(candidates(32, signature(all_active))) == 8)


def test_malformed_polynomial_rejected() -> None:
    p = sectors(8)[0]
    x = (1, 2, 3, 4, 5, 6, 7)
    data = sector_square(p, x)
    altered = data.copy()
    altered[(2, 0, 0, 0, 0, 0, 0)] += 1
    with pytest.raises(ValueError, match="square"):
        recover_sector(p, altered)
    bad: dict[tuple[int, ...], Fraction] = {(0,) * 7: Fraction(1)}
    with pytest.raises(ValueError, match="exponent"):
        recover_sector(p, bad)


# Exact Q(sqrt(3)) vectors multiplied with denominators removed.
RootPair = tuple[int, int]
RootVector = dict[int, RootPair]


def _scaled_rotation(i: int, half: int) -> RootVector:
    block, pos = divmod(i, half * 2)
    base = block * half * 2
    low = pos % half
    if low == 0:
        return {i: (2, 0)}
    if pos < half:
        return {base + low: (-1, 0), base + half + low: (0, -1)}
    return {base + low: (0, 1), base + half + low: (-1, 0)}


def _rotation_product(a: RootVector, b: RootVector) -> RootVector:
    out: RootVector = {}
    for i, (r, s) in a.items():
        for j, (t, u) in b.items():
            sign = cd_sign(32, i, j)
            key = i ^ j
            x, y = out.get(key, (0, 0))
            out[key] = (x + sign * (r * t + 3 * s * u), y + sign * (r * u + s * t))
    return {k: v for k, v in out.items() if v != (0, 0)}


def _rotation_row(job: tuple[int, int]) -> bool:
    half, i = job
    x = _scaled_rotation(i, half)
    for j in range(32):
        expected = {
            k: (2 * cd_sign(32, i, j) * r, 2 * cd_sign(32, i, j) * s)
            for k, (r, s) in _scaled_rotation(i ^ j, half).items()
        }
        if _rotation_product(x, _scaled_rotation(j, half)) != expected:
            return False
    return True


def test_brown_rotations_in_canonical_convention() -> None:
    check(all(ordered_map(_rotation_row, list(product((8, 16), range(32))))))


def _gram_moment4(x: tuple[int, ...]) -> Fraction:
    m = left_mult_matrix_exact(32, x)
    gram = tuple(
        tuple(sum(a * b for a, b in zip(col, other, strict=True)) for other in zip(*m, strict=True))
        for col in zip(*m, strict=True)
    )
    g2 = tuple(
        tuple(sum((a * b for a, b in zip(row, col, strict=True)), Fraction(0)) for col in zip(*gram, strict=True))
        for row in gram
    )
    return sum((x * x for row in g2 for x in row), Fraction(0))


def test_full_control_spectrum_and_annihilator_falsifiers() -> None:
    a = vec(1, 2, 8, 11, 17, 28)
    b = flip(a, (8, 24))
    check(signature(a) == signature(b))
    check(_gram_moment4(a) == 253568)
    check(_gram_moment4(b) == 255616)
    check(left_mult_determinant_exact(32, a) != 0)
    check(left_mult_determinant_exact(32, b) != 0)
    c = vec(8, 17)
    d = flip(c, (8, 24))
    v = vec(11, 18)
    check(signature(c) == signature(d))
    check(not any(cd_multiply_exact(32, c, v)))
    check(cd_multiply_exact(32, d, v) == tuple(-2 if i in (3, 26) else 0 for i in range(32)))


def test_connected_collision_broken_by_full_controls() -> None:
    a = vec(1, 9, 17, 25)
    b = flip(a, (25,))
    check(signature(a) != signature(b))
    check(concurrence((1, 1, 1, 1)) == 0)
    check(concurrence((1, 1, 1, -1)) == 1)
    check(concurrence((1, 1, 1, 2)) == Fraction(2, 7))
    check(rank_decision_margin(Fraction(1, 10)) == Fraction(1, 20))
    check(relative_sign_margin(Fraction(1, 3), Fraction(-2, 5)) == Fraction(2, 15))


# Coefficient-level integer certificate: all six mixed terms of L^T L,
# not just selected numerical spectra. G2 transitivity extends basis
# choices to arbitrary unit imaginary octonions.
IntMatrix = tuple[tuple[int, ...], ...]


def _matmul(a: IntMatrix, b: IntMatrix) -> IntMatrix:
    return tuple(tuple(sum(x * y for x, y in zip(row, col, strict=True)) for col in zip(*b, strict=True)) for row in a)


def _transpose(a: IntMatrix) -> IntMatrix:
    return tuple(zip(*a, strict=True))


def _basis_matrix(i: int) -> IntMatrix:
    return tuple(tuple(cd_sign(32, i, col) if i ^ col == row else 0 for col in range(32)) for row in range(32))


def _mixed_gram(a: IntMatrix, b: IntMatrix) -> IntMatrix:
    z = _matmul(_transpose(a), b)
    return tuple(tuple(x + y for x, y in zip(row, col, strict=True)) for row, col in zip(z, _transpose(z), strict=True))


def _aligned_certificate(q: int) -> bool:
    matrices = tuple(_basis_matrix(q + 8 * j) for j in range(4))
    identity = tuple(tuple(int(i == j) for j in range(32)) for i in range(32))
    mixed = {(i, j): _mixed_gram(matrices[i], matrices[j]) for i, j in combinations(range(4), 2)}
    if any(_matmul(_transpose(a), a) != identity for a in matrices):
        return False
    if any(x for pair in ((0, 1), (0, 2), (1, 3), (2, 3)) for row in mixed[pair] for x in row):
        return False
    if any(x % 2 for row in mixed[0, 3] for x in row):
        return False
    k = tuple(tuple(x // 2 for x in row) for row in mixed[0, 3])
    if mixed[1, 2] != tuple(tuple(-2 * x for x in row) for row in k) or k != _transpose(k):
        return False
    k2 = _matmul(k, k)
    return _matmul(k2, k) == k and sum(k[i][i] for i in range(32)) == 0 and sum(k2[i][i] for i in range(32)) == 24


def test_aligned_gram_symbolic_coefficients() -> None:
    check(all(ordered_map(_aligned_certificate, list(range(1, 8)))))
