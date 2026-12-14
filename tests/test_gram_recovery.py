"""Check the inverse against unpaired Gram rows and both basis parenthesizations."""

import pytest
from a5_twist_moments import pairs, phi_row
from box_kite_census import associator_classes, kite_triples

from cd_core import cd_sign
from gram_recovery import _solve, oriented_classes, recover
from parallel import ordered_map
from tensor_arithmetic import basis_residues


def check(ok: bool) -> None:
    if not ok:
        raise AssertionError("Gram recovery or census mismatch")


def perturb(job: tuple[int, int]) -> bool:
    dim, j = job
    coords = pairs(dim - 1)
    x = [int(k == j) if j >= 0 else 7 * k - 61 for k in range(len(coords))]
    y = {(c, d): sum(x[k] * v for k, v in phi_row((dim, c, d, False))) % (64 if c == d else 32) for c, d in coords}
    return recover(dim, y, 5, coordinates="symmetric-entry") == {p: x[i] % 32 for i, p in enumerate(coords)}


def test_perturbations() -> None:
    check(all(ordered_map(perturb, [(d, j) for d in (4, 8, 16) for j in range(-1, len(pairs(d - 1)))])))


def test_trace_digit() -> None:
    y = dict.fromkeys(pairs(7), 0)
    z = {p: 96 if p[0] == p[1] else 0 for p in y}
    check(all(v % 32 == 0 for v in z.values()))
    check(recover(8, z, 5, coordinates="symmetric-entry") == {p: v // 6 for p, v in z.items()})
    with pytest.raises(ValueError, match="symmetric-entry"):
        recover(8, y, 5, coordinates="expanded")
    y[1, 1] = 1
    with pytest.raises(ValueError, match="odd trace"):
        recover(8, y, 5, coordinates="symmetric-entry")
    del y[1, 2]
    with pytest.raises(ValueError, match="complete"):
        recover(8, y, 5, coordinates="symmetric-entry")


def kite(strut: int) -> dict[str, dict[int, int]]:
    triples = kite_triples(strut)
    counts = oriented_classes(16, triples)
    if {name: [v[2] + v[6], sum(v.values())] for name, v in counts.items()} != associator_classes(strut):
        raise AssertionError("support")
    for _, i, j, k in triples:
        a = cd_sign(16, i, j) * cd_sign(16, i ^ j, k) - cd_sign(16, j, k) * cd_sign(16, i, j ^ k)
        code = basis_residues(16, i, j, k).oriented
        if code != a % 8 or (a and code == (-a) % 8):
            raise AssertionError("orientation")
    return counts


def test_oriented_kites() -> None:
    results = ordered_map(kite, list(range(1, 8)))
    for counts in results:
        check(counts == results[0])
        check([sum(v[code] for v in counts.values()) for code in (0, 2, 6)] == [480, 420, 420])
        check(sum(sum(v.values()) for v in counts.values()) == 12 * 11 * 10)
        check(all(any(v[code] for v in counts.values()) for code in (2, 6)))


def test_doubled_row() -> None:
    p = (1, 2)
    with pytest.raises(ValueError, match="identity modulo two"):
        _solve({p: {p: -2}}, {p: 0}, 5, 3)
