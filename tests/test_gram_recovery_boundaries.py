"""Boundary controls for the existing Gram inverse: independent contractions, precision and signed zero rows."""

from collections import Counter
from fractions import Fraction
from functools import cache

import pytest
from a5_twist_moments import pairs, phi_row

from cd_core import cd_multiply_exact, cd_sign, left_mult_matrix_exact, sedenion_zero_divisor_corpus
from gram_recovery import Entries, recover
from parallel import ordered_map
from tensor_arithmetic import basis_residues


def check(ok: bool) -> None:
    if not ok:
        raise AssertionError("Gram recovery boundary mismatch")


def recover_image(dim: int, image: Entries, bits: int) -> Entries:
    modulus = 1 << bits
    return recover(
        dim,
        {p: value % modulus for p, value in image.items()},
        bits,
        trace_residue=sum(image[i, i] for i in range(1, dim)) % (2 * modulus),
        coordinates="symmetric-entry",
    )


def gram_image(dim: int, source: Entries) -> Entries:
    coordinates = pairs(dim - 1)
    return {
        (c, d): sum(value * source[coordinates[index]] for index, value in phi_row((dim, c, d, False)))
        for c, d in coordinates
    }


@cache
def actions(dim: int) -> tuple[tuple[tuple[int, ...], ...], ...]:
    return tuple(
        tuple(tuple(int(value) for value in row[1:]) for row in left_mult_matrix_exact(dim, vector)[1:])
        for vector in (tuple(int(i == c) for i in range(dim)) for c in range(1, dim))
    )


def direct_column(job: tuple[int, int, int]) -> None:
    """Contract one symmetric matrix entry against exact left actions, without using Gram rows."""
    dim, a, b = job
    matrices = actions(dim)
    image = {
        (c, d): sum(
            matrices[c - 1][a - 1][w] * matrices[d - 1][b - 1][w]
            + int(a != b) * matrices[c - 1][b - 1][w] * matrices[d - 1][a - 1][w]
            for w in range(dim - 1)
        )
        for c, d in pairs(dim - 1)
    }
    check(recover_image(dim, image, 7) == {p: int(p == (a, b)) for p in image})


@pytest.mark.parametrize("dim", [4, 8, 16])
def test_direct_left_action_contractions(dim: int) -> None:
    ordered_map(direct_column, [(dim, a, b) for a, b in pairs(dim - 1)], min_items=8)


def precision_case(job: tuple[int, int]) -> None:
    dim, bits = job
    modulus = 1 << bits
    source = {(a, b): (-1 if (a + b) % 2 else 1) * ((a - b) * (a + 2 * b) - 3) for a, b in pairs(dim - 1)}
    image = gram_image(dim, source)
    expected = {p: value % modulus for p, value in source.items()}
    check(recover_image(dim, image, bits) == expected)
    trace = sum(image[i, i] for i in range(1, dim)) % (2 * modulus)
    changed = {(c, d): value + modulus * (c - 2 * d) for (c, d), value in image.items()}
    check(recover(dim, changed, bits, trace_residue=trace, coordinates="symmetric-entry") == expected)
    alternate = recover(dim, changed, bits, trace_residue=trace ^ modulus, coordinates="symmetric-entry")
    check(alternate == {(c, d): (value + int(c == d) * (modulus // 2)) % modulus for (c, d), value in expected.items()})


@pytest.mark.parametrize("dim", [4, 8, 16, 32])
def test_precision_and_trace_ambiguity(dim: int) -> None:
    ordered_map(precision_case, [(dim, bits) for bits in (1, 2, 8, 17)], min_items=2)


def test_even_trace_does_not_establish_integral_solvability() -> None:
    image = dict.fromkeys(pairs(7), 0)
    image[1, 1] = 2
    check(Fraction(sum(image[i, i] for i in range(1, 8)), 6).denominator == 3)
    reconstructed = gram_image(8, recover_image(8, image, 8))
    residuals = [reconstructed[p] - image[p] for p in image]
    check(any(residuals) and all(value % 256 == 0 for value in residuals))


def test_canonical_representative_needs_only_requested_residual_precision() -> None:
    image = dict.fromkeys(pairs(7), 0)
    image[1, 1] = 256
    recovered = recover_image(8, image, 8)
    check(recovered == {p: 128 * int(p[0] == p[1]) for p in image})
    reconstructed = gram_image(8, recovered)
    residuals = [reconstructed[p] - image[p] for p in image]
    check(all(value % 256 == 0 for value in residuals) and any(value % 512 for value in residuals))


def oriented_zero_row(row: tuple[int, int, int, int, int, int]) -> tuple[int, int, int]:
    a, high, first_sign, b, partner, second_sign = row
    strut = a ^ high ^ 8
    check(strut == b ^ partner ^ 8 and 1 <= strut <= 7)
    check(first_sign * second_sign == -cd_sign(16, a, b) * cd_sign(16, high, partner))
    first = tuple(int(i == a) + first_sign * int(i == high) for i in range(16))
    second = tuple(int(i == b) + second_sign * int(i == partner) for i in range(16))
    check(not any(cd_multiply_exact(16, first, second)))
    x, y, z = (tuple(int(i == label) for i in range(16)) for label in (a, high, b))
    left = cd_multiply_exact(16, cd_multiply_exact(16, x, y), z)
    right = cd_multiply_exact(16, x, cd_multiply_exact(16, y, z))
    difference = tuple(int(lvalue - rvalue) for lvalue, rvalue in zip(left, right, strict=True))
    residue = basis_residues(16, a, high, b)
    check(difference == tuple(residue.coefficient if i == a ^ high ^ b else 0 for i in range(16)))
    check(residue.support == 1 and residue.oriented in (2, 6))
    check(residue.coefficient % 4 == (-residue.coefficient) % 4 and residue.oriented != (-residue.coefficient) % 8)
    return strut, residue.coefficient, residue.oriented


def test_signed_zero_product_orientation_slice() -> None:
    corpus = sedenion_zero_divisor_corpus()
    check(len(corpus) == len(set(corpus)) == 336)
    observed = Counter(ordered_map(oriented_zero_row, corpus, min_items=16))
    check(
        observed
        == Counter({(strut, coefficient, code): 24 for strut in range(1, 8) for coefficient, code in ((2, 2), (-2, 6))})
    )
