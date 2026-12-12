"""Check the exceptional sectors against a dense character average and test the right nucleus witnesses."""

from itertools import product

import cd_zero_tensors as z
import pytest
from flint import fmpz_mat

from cd_core import cd_multiply_exact, cd_sign


def test_character_projection() -> None:
    d = 16
    s = z.signs(d)
    rows = []
    for x, y in z.diagonal(s, False):
        a, b = ([v.get(i, 0) for i in range(d)] for v in (x, y))
        if any(cd_multiply_exact(d, a, b)):
            raise AssertionError("rotation")
        row = [0] * (d * d)
        for mask in range(d):
            for i, j in product(x, y):
                row[d * i + j] += (-1) ** ((mask & i).bit_count() + (mask & j).bit_count()) * x[i] * y[j]
        if any(row[d * i + j] != (d * a[i] * b[j] if i == j else 0) for i, j in product(range(d), repeat=2)):
            raise AssertionError("character average")
        rows.append(row)
    if fmpz_mat(rows).rank() != 12:
        raise AssertionError("two independent half sums")


def test_ranks_and_omissions() -> None:
    z.self_test()
    ranks = z.ranks(16)
    if sum(ranks) != 178 or ranks[0] != 12 or ranks[8] != 12:
        raise AssertionError("sedenion exception")
    record = {str(d): z.ranks(d) for d in (16, 32, 64)}
    z.validate(record)
    record["64"][32] -= 1
    with pytest.raises(ValueError, match="block rank"):
        z.validate(record)


def coefficient(d: int, i: int, j: int, m: int) -> int:
    return cd_sign(d, i, j) * cd_sign(d, i ^ j, m) - cd_sign(d, j, m) * cd_sign(d, i, j ^ m)


def test_right_nucleus() -> None:
    if any(coefficient(4, *triple) for triple in product(range(4), repeat=3)):
        raise AssertionError("quaternion control")
    for level in range(3, 11):
        d = 1 << level
        h = d // 2
        for m in range(1, d):
            if m < h:
                i, j = (2 if m == 1 else 1), h
            else:
                i = (m - h) or 1
                j = 2 if i == 1 else 1
            if abs(coefficient(d, i, j, m)) != 2:
                raise AssertionError((d, i, j, m))
