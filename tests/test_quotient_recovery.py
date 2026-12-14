"""Independent finite fibers and exact quotient controls."""

from itertools import product

import pytest
from a5_twist_moments import pairs, phi_row

from quotient_recovery import (
    bounded_rank,
    cd_action,
    decode_scaled,
    gram_fiber,
    local_profile,
    minimum_precision,
    parity_census,
    parity_rank_d16,
    profile_report,
)


def check(condition: bool) -> None:
    if not condition:
        raise AssertionError("quotient recovery invariant failed")


def test_scalar_decoding_and_minimality() -> None:
    # Compare all actual fibers rather than copying the precision formula.
    for scale, target_bits, target_scale, bits in product(range(4), repeat=4):
        fibers: dict[int, set[int]] = {}
        cases = range(-(1 << max(target_bits, bits)), 1 << max(target_bits, bits))
        for x in cases:
            obs = (x << scale) % (1 << bits)
            target = (x << target_scale) % (1 << target_bits)
            fibers.setdefault(obs, set()).add(target)
        sufficient = all(len(values) == 1 for values in fibers.values())
        check(sufficient == (bits >= minimum_precision(scale, target_bits, target_scale)))
        for obs, values in fibers.items():
            if sufficient:
                check(values == {decode_scaled(obs, bits, scale, target_bits, target_scale)})
            else:
                with pytest.raises(ValueError, match="insufficient"):
                    decode_scaled(obs, bits, scale, target_bits, target_scale)


def test_decoder_rejects_unattainable_residue() -> None:
    with pytest.raises(ValueError, match="outside"):
        decode_scaled(1, 4, 2, 2, 0)


@pytest.mark.parametrize(
    "matrix", [((2, 4), (6, 8)), ((1, 2), (3, 6)), ((0, 0, 0), (2, 4, 6)), ((0,), (0,)), ((3, 7),)]
)
def test_local_kernel_count_against_enumeration(matrix: tuple[tuple[int, ...], ...]) -> None:
    for bits in range(1, 4):
        modulus = 1 << bits
        count = sum(
            all(sum(x * a for x, a in zip(vector, row, strict=True)) % modulus == 0 for row in matrix)
            for vector in product(range(modulus), repeat=len(matrix[0]))
        )
        check(count == 1 << local_profile(matrix, bits).kernel_log2)


def test_rank_bound_and_unresolved_digits() -> None:
    check(bounded_rank([[2, 4], [6, 8]]) == 2)
    check(bounded_rank([[2, 4], [3, 6]]) == 1)
    check(bounded_rank([[0, 0], [0, 0]]) == 0)
    check(local_profile([[1, 0], [0, 8]], 3).counts == (1, 0, 0))
    check(local_profile([[1, 0], [0, 8]], 4).counts == (1, 0, 0, 1))


def test_group_algebra_and_spurious_annihilator() -> None:
    check(parity_census(1) == {0: 1, 1: 1})
    check(parity_census(4) == {0: 1, 1: 1, 2: 6, 4: 8})
    a = cd_action([1, 1, 0, 0])
    check(bounded_rank(a) == 4)
    check(local_profile(a, 1).rank_lower_bound == 2)


def test_signed_cd_residue_collision() -> None:
    report = profile_report(3)
    cases = report["cases"]
    if not isinstance(cases, list):
        raise AssertionError("profile report cases are not a list")
    singular, regular = cases[-2:]
    check(singular["rational_rank"] == 12)
    check(regular["rational_rank"] == 16)
    check(singular["local"] == regular["local"])
    check(regular["kernel_log2"] == singular["kernel_log2"])


@pytest.mark.parametrize("dim", [4, 8, 16, 32])
def test_gram_fiber_exactly_two_lifts(dim: int) -> None:
    coords = pairs(dim - 1)
    rows = {p: phi_row((dim, *p, False)) for p in coords}
    for bits in (1, 2, 5):
        modulus = 1 << bits
        x = [((j + 13) * (j - 7)) % modulus for j in range(len(coords))]
        gram = {p: sum(x[k] * v for k, v in row) % modulus for p, row in rows.items()}
        first, second = gram_fiber(dim, gram, bits)
        check(dict(zip(coords, x, strict=True)) in (first, second))
        check(first != second)
        for lift in (first, second):
            check(all(sum(lift[coords[k]] * v for k, v in row) % modulus == gram[p] for p, row in rows.items()))
        check(all(first[p] == second[p] for p in coords if p[0] != p[1]))
        check((first[1, 1] - first[2, 2]) % modulus == (second[1, 1] - second[2, 2]) % modulus)
        check(
            (sum(first[i, i] for i in range(1, dim)) - sum(second[i, i] for i in range(1, dim))) % modulus
            == modulus // 2
        )


def test_binary_monomials() -> None:
    # Independent signed matrix realization of the support of prod(1+g_i).
    for n in range(1, 5):
        dim = 1 << n
        for r in range(n + 1):
            vector = [int(i < 1 << r) for i in range(dim)]
            check(local_profile(cd_action(vector), 1).rank_lower_bound == 1 << (n - r))


def test_d16_rank_classification() -> None:
    # The two quadratic normal forms in square-free coordinates.
    # y1*y2 = 1+g1+g2+g12; y3*y4 analogous.
    q12 = sum(1 << i for i in (0, 1, 2, 3))
    q34 = sum(1 << i for i in (0, 4, 8, 12))
    check(parity_rank_d16(q12) == 4)
    check(parity_rank_d16(q12 ^ q34) == 6)
    check(parity_census(16) == {0: 1, 1: 1, 2: 30, 4: 1120, 6: 896, 8: 30720, 16: 32768})
