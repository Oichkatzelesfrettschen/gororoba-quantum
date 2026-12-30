"""Independent forward maps, boundary collisions and sign-sensitive CD controls."""

from fractions import Fraction
from itertools import product

import pytest
from a5_twist_moments import pairs, phi_row

from coefficient_recovery import (
    bounded_ratio,
    energy_weights,
    low_rank_gram,
    magnitude_limit,
    minimum_bits,
    projective_ratios,
    recover_magnitudes,
    relative_energies,
    sign_components,
)
from parallel import ordered_map
from quotient_recovery import bounded_rank, cd_action


def check(condition: bool) -> None:
    if not condition:
        raise AssertionError("coefficient recovery claim failed")


def forward(dim: int, gram: dict[tuple[int, int], int], bits: int) -> dict[tuple[int, int], int]:
    coords = pairs(dim - 1)
    values = [gram[p] for p in coords]
    return {p: sum(values[j] * c for j, c in phi_row((dim, *p, False))) % (1 << bits) for p in coords}


def vector_observation(a: tuple[int, ...], bits: int) -> dict[tuple[int, int], int]:
    dim = len(a) + 1
    return forward(dim, {(i, j): a[i - 1] * a[j - 1] for i, j in pairs(dim - 1)}, bits)


def box_job(job: tuple[int, int, bool]) -> bool:
    bits, bound, primitive = job
    for a in product(range(-bound, bound + 1), repeat=3):
        if not any(a) or (primitive and not any(x & 1 for x in a)):
            continue
        result = recover_magnitudes(4, vector_observation(a, bits), bits, bound, primitive=primitive)
        if result != tuple(abs(x) for x in a):
            return False
    return True


def test_exhaustive_safe_boxes() -> None:
    jobs = [
        (bits, min(4, magnitude_limit(bits, primitive=primitive)), primitive)
        for bits in range(1, 6)
        for primitive in (False, True)
    ]
    check(all(ordered_map(box_job, jobs)))


@pytest.mark.parametrize("dim", [4, 8, 16, 32])
def test_low_rank_prior_without_primitivity(dim: int) -> None:
    a = tuple(4 * (i - 3) for i in range(1, dim))
    bits = 8
    gram = low_rank_gram(dim, vector_observation(a, bits), bits, 1)
    check(gram == {(i, j): a[i - 1] * a[j - 1] % (1 << bits) for i, j in pairs(dim - 1)})


def test_scalar_gain_and_exact_diagonal() -> None:
    a = (2, -3, 6)
    norm = sum(x * x for x in a)
    gain = Fraction(19, 7)
    observed = [gain * (norm - x * x) for x in a]
    check(relative_energies(observed) == energy_weights(tuple(abs(x) for x in a)))
    with pytest.raises(ValueError, match="positive total"):
        relative_energies([0, 0, 0])
    with pytest.raises(ValueError, match="outside"):
        relative_energies([10, 1, 1])


@pytest.mark.parametrize("bits", list(range(1, 11)))
def test_sharp_magnitude_bound_failure(bits: int) -> None:
    bound = magnitude_limit(bits) + 1
    modulus = 1 << bits
    low = next(r for r in range(bound) if (bound * bound - r * r) % modulus == 0)
    a, b = (low, bound, 0), (bound, low, 0)
    check(vector_observation(a, bits) == vector_observation(b, bits))
    check(energy_weights(a) != energy_weights(b))
    with pytest.raises(ValueError, match="exceeds"):
        recover_magnitudes(4, vector_observation(a, bits), bits, bound)


@pytest.mark.parametrize("bits", [3, 4, 7, 10])
def test_sharp_primitive_bound_failure(bits: int) -> None:
    half_bound = 1 << (bits - 2)
    a, b = (half_bound - 1, half_bound + 1, 0), (half_bound + 1, half_bound - 1, 0)
    check(vector_observation(a, bits) == vector_observation(b, bits))
    check(sum(x * x for x in a) == sum(x * x for x in b))
    check(energy_weights(a) != energy_weights(b))


def test_primitive_decoding_beyond_square_unwrapping() -> None:
    a = (7, -8, 1)
    check(recover_magnitudes(4, vector_observation(a, 5), 5, 8, primitive=True) == (7, 8, 1))
    check(minimum_bits(8, primitive=True) == 5)
    check(minimum_bits(8) == 7)
    check(minimum_bits(8, signed=True) == 8)


def test_one_wrap_square_lift() -> None:
    # 23^2=529 exceeds 512, but squaring remains injective on 0..23.
    a = (23, 8, -3)
    check(recover_magnitudes(4, vector_observation(a, 9), 9, 23) == (23, 8, 3))


def test_norm_positivity_support_and_primitivity_do_not_suffice() -> None:
    modulus = 16
    a, b = (1, modulus, 8 * modulus), (1, 4 * modulus, 7 * modulus)
    check(vector_observation(a, 4) == vector_observation(b, 4))
    check(sum(x * x for x in a) == sum(x * x for x in b))
    check(energy_weights(a) != energy_weights(b))


def test_sign_components_and_annihilator_counterexample() -> None:
    z = tuple(2 if i in (1, 2, 9) else -2 if i == 10 else 0 for i in range(1, 16))
    regular = tuple(abs(x) for x in z)
    observed = vector_observation(z, 3)
    check(observed == vector_observation(regular, 3))
    magnitudes = recover_magnitudes(16, observed, 3, 2)
    check(magnitudes == regular)
    check(len(sign_components(low_rank_gram(16, observed, 3, 1), magnitudes, 3)) == 4)
    check(bounded_rank(cd_action((0, *z))) == 12)
    check(bounded_rank(cd_action((0, *regular))) == 16)
    check(vector_observation(z, 4) != vector_observation(regular, 4))
    check(len(sign_components(low_rank_gram(16, vector_observation(z, 4), 4, 1), magnitudes, 4)) == 1)


def test_psd_and_definite_twist_collision() -> None:
    first = {(i, j): (2, 4, 6)[i - 1] ** 2 if i == j else 0 for i, j in pairs(3)}
    second = {(i, j): (4, 2, 8)[i - 1] ** 2 if i == j else 0 for i, j in pairs(3)}
    check(forward(4, first, 3) == forward(4, second, 3))
    check(energy_weights((2, 4, 6)) != energy_weights((4, 2, 8)))
    with pytest.raises(ValueError, match="rank prior"):
        low_rank_gram(4, forward(4, first, 3), 3, 2)


def test_diagonal_only_modular_observation_is_weaker() -> None:
    first, second = vector_observation((2, 0, 0), 3), vector_observation((0, 2, 2), 3)
    check(all(first[i, i] == second[i, i] for i in range(1, 4)))
    check(first != second)


def test_reject_inconsistent_rank_one_data() -> None:
    # Matrices of local rank one need not be squares of integer vectors.
    gram = {(i, j): 3 if i == j == 1 else 0 for i, j in pairs(3)}
    with pytest.raises(ValueError, match="no unique primitive"):
        recover_magnitudes(4, forward(4, gram, 4), 4, 4, primitive=True)
    with pytest.raises(ValueError, match="no square lift"):
        recover_magnitudes(4, forward(4, gram, 4), 4, 3)
    with pytest.raises(ValueError, match="complete upper triangle"):
        sign_components({(1, 1): 1, (2, 1): 1, (2, 2): 1}, (1, 1), 2)


def test_projective_shape_with_unbounded_odd_scale() -> None:
    shape = (3, -5, 2)
    factor = 10**40 + 7
    scaled = tuple(factor * x for x in shape)
    anchor, ratios = projective_ratios(4, vector_observation(scaled, 6), 6, 5)
    check(anchor == 1)
    check(ratios == (Fraction(1), Fraction(-5, 3), Fraction(2, 3)))
    with pytest.raises(ValueError, match="height"):
        projective_ratios(4, vector_observation(scaled, 5), 5, 5)


@pytest.mark.parametrize("height", [1, 2, 3, 8, 15])
def test_rational_reconstruction_against_all_bounded_fractions(height: int) -> None:
    modulus = 1 << (2 * height * height).bit_length()
    for denominator in range(1, height + 1, 2):
        for numerator in range(-height, height + 1):
            residue = numerator * pow(denominator, -1, modulus) % modulus
            check(bounded_ratio(residue, modulus, height) == Fraction(numerator, denominator))
