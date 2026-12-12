"""Check the exceptional sectors against a dense character average and test the right nucleus witnesses."""

import sys
from itertools import product
from pathlib import Path

import cd_zero_tensors as z
import pytest
from flint import fmpz_mat

from cd_core import cd_multiply_exact, cd_sign


@pytest.mark.parametrize(("d", "t", "rank"), [(16, 0, 12), (16, 1, 11), (16, 8, 12), (32, 0, 29)])
def test_character_projection(d: int, t: int, rank: int) -> None:
    s = z.signs(d)
    rows = []
    h = d // 2
    vertices = [i for i in range(d) if i not in (0, h) and i ^ t not in (0, h)]
    pairs = z.diagonal(s, True) if t in (0, h) else z.tree(s, t, vertices)
    for x, y in pairs:
        if t == h:
            y = {i ^ h: value if i < h else -value for i, value in y.items()}
        a, b = ([v.get(i, 0) for i in range(d)] for v in (x, y))
        if any(cd_multiply_exact(d, a, b)):
            raise AssertionError("rotation")
        row = [0] * (d * d)
        for mask in range(d):
            for i, j in product(x, y):
                row[d * i + j] += (
                    (-1) ** ((mask & i).bit_count() + (mask & j).bit_count() + (mask & t).bit_count()) * x[i] * y[j]
                )
        if any(row[d * i + j] != (d * a[i] * b[j] if i ^ j == t else 0) for i, j in product(range(d), repeat=2)):
            raise AssertionError("character average")
        if d == 16 and t in (0, 8) and any(sum(row[d * i + (i ^ t)] for i in range(k, k + 8)) for k in (0, 8)):
            raise AssertionError("separate half sums")
        rows.append(row)
    if fmpz_mat(rows).rank() != rank:
        raise AssertionError("projected rank")


def test_ranks_and_omissions() -> None:
    z.self_test()
    ranks = z.ranks(16)
    if sum(ranks) != 178 or ranks[0] != 12 or ranks[8] != 12:
        raise AssertionError("sedenion exception")
    record = {"16": ranks, "32": [27] * 32, "64": [59] * 64}
    for d in (32, 64):
        record[str(d)][0] = record[str(d)][d // 2] = d - 3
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


def test_products_and_separate_equations() -> None:
    from cd_core import sedenion_zero_divisor_corpus

    def verify(d: int, x: z.Vector, y: z.Vector) -> None:
        a, b = ([v.get(i, 0) for i in range(d)] for v in (x, y))
        if any(cd_multiply_exact(d, a, b)):
            raise AssertionError("wrong witness")
        if d == 16:
            for shift in (0, 8):
                for offset in (0, 8):
                    if sum(a[i] * b[i ^ shift] for i in range(offset, offset + 8)):
                        raise AssertionError("separate equations")

    corpus = sedenion_zero_divisor_corpus()
    if not corpus:
        raise AssertionError("empty corpus")
    for i, j, sign, k, ell, other in corpus:
        verify(16, {i: 1, j: sign}, {k: 1, ell: other})
    for d in (16, 32, 64):
        s = z.signs(d)
        h = d // 2
        for x, y in z.diagonal(s, True):
            verify(d, x, y)
            verify(d, x, {i ^ h: a if i < h else -a for i, a in y.items()})
        for t in (2, h + 1):
            indices = [i for i in range(d) if i not in (0, h) and i ^ t not in (0, h)]
            for x, y in z.tree(s, t, indices):
                verify(d, x, y)
        x, y = next(z.tree(s, 1, [i for i in range(2, d) if i not in (h, h + 1)]))
        verify(d, x, y)
        for axis in (0, h):
            with pytest.raises(ValueError, match="outside pure halves"):
                z.check_pair(s, x | {axis: 1}, y)
        s[next(iter(x))][next(iter(y))] *= -1
        with pytest.raises(ValueError, match="nonzero product"):
            z.check_pair(s, x, y)
    s = z.signs(64)
    for t in (0, 32):
        if z.block(s, t, False) != 60:
            raise AssertionError("bridge omission")


@pytest.mark.parametrize("mode", ["--out", "--check"])
def test_dispatch_dimensions(mode: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def intercept(count: int) -> None:
        if count != 2:
            raise AssertionError("worker count")
        raise RuntimeError("pool selected")

    monkeypatch.setattr(z.parallel, "workers", lambda: 2)
    monkeypatch.setattr(z.parallel, "_executor", intercept)
    monkeypatch.setattr(sys, "argv", ["cd_zero_tensors", mode, str(tmp_path / "ranks.json")])
    with pytest.raises(RuntimeError, match="pool selected"):
        z.main()
