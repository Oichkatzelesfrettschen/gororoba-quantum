"""Check the inverse against unpaired Gram rows and both basis parenthesizations."""

import pytest
from a5_twist_moments import pairs, phi_row
from box_kite_census import associator_classes, kite_triples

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
    trace = sum(y[i, i] for i in range(1, dim)) % 64
    return recover(dim, {p: v % 32 for p, v in y.items()}, 5, trace_residue=trace, coordinates="symmetric-entry") == {
        p: x[i] % 32 for i, p in enumerate(coords)
    }


def test_perturbations() -> None:
    check(all(ordered_map(perturb, [(d, j) for d in (4, 8, 16) for j in range(-1, len(pairs(d - 1)))])))


def test_dense_a5() -> None:
    check(perturb((32, -1)))


def test_trace_digit() -> None:
    y = dict.fromkeys(pairs(7), 0)
    z = {p: 96 if p[0] == p[1] else 0 for p in y}
    check(all(v % 32 == 0 for v in z.values()))
    check(recover(8, y, 5, trace_residue=0, coordinates="symmetric-entry") == y)
    with pytest.raises(ValueError, match="disagrees"):
        recover(8, y, 5, trace_residue=2, coordinates="symmetric-entry")
    with pytest.raises(ValueError, match="canonical"):
        recover(8, y, 5, trace_residue=64, coordinates="symmetric-entry")
    check(recover(8, y, 5, trace_residue=32, coordinates="symmetric-entry") == {p: v // 6 for p, v in z.items()})
    with pytest.raises(ValueError, match="symmetric-entry"):
        recover(8, y, 5, trace_residue=1, coordinates="expanded")
    y[1, 1] = 1
    with pytest.raises(ValueError, match="odd trace"):
        recover(8, y, 5, trace_residue=1, coordinates="symmetric-entry")
    del y[1, 2]
    with pytest.raises(ValueError, match="complete"):
        recover(8, y, 5, trace_residue=1, coordinates="symmetric-entry")


def doubling(dim: int, i: int, j: int) -> int:
    """Apply (ac-conj(d)b, da+b conj(c)) recursively to one occupied half per factor."""
    if dim == 1:
        return 1
    h = dim // 2
    if i < h:
        return doubling(h, i, j) if j < h else doubling(h, j - h, i)
    if j < h:
        return (1 if j == 0 else -1) * doubling(h, i - h, j)
    return (-1 if j == h else 1) * doubling(h, j - h, i - h)


def kite(strut: int) -> dict[str, dict[int, int]]:
    triples = kite_triples(strut)
    counts = oriented_classes(16, triples)
    if {name: [v[2] + v[6], sum(v.values())] for name, v in counts.items()} != associator_classes(strut):
        raise AssertionError("support")
    for name, i, j, k in triples:
        a = doubling(16, i, j) * doubling(16, i ^ j, k) - doubling(16, j, k) * doubling(16, i, j ^ k)
        code = basis_residues(16, i, j, k).oriented
        if code != a % 8 or oriented_classes(16, [(name, i, j, k)])[name][a % 8] != 1:
            raise AssertionError("orientation")
    return counts


def test_oriented_kites() -> None:
    results = ordered_map(kite, list(range(1, 8)), min_items=2)
    for counts in results:
        check(counts == results[0])
        check([sum(v[code] for v in counts.values()) for code in (0, 2, 6)] == [480, 420, 420])
        check(sum(sum(v.values()) for v in counts.values()) == 12 * 11 * 10)
        check(all(any(v[code] for v in counts.values()) for code in (2, 6)))


def test_doubled_row() -> None:
    p = (1, 2)
    with pytest.raises(ValueError, match="identity modulo two"):
        _solve({p: {p: -2}}, {p: 0}, 5, 3)


@pytest.mark.parametrize(("dim", "bits"), [(2, 5), (6, 5), (8, 0), (8, True)])
def test_bad_precision_or_dimension(dim: int, bits: int) -> None:
    with pytest.raises(ValueError, match="precision|dimension"):
        recover(dim, {}, bits, coordinates="symmetric-entry", trace_residue=0)


def test_bad_triangle() -> None:
    y = dict.fromkeys(pairs(3), 0)
    y[1, 2] = True
    with pytest.raises(ValueError, match="complete"):
        recover(4, y, 3, coordinates="symmetric-entry", trace_residue=0)
    del y[1, 2]
    y[2, 1] = 0
    with pytest.raises(ValueError, match="complete"):
        recover(4, y, 3, coordinates="symmetric-entry", trace_residue=0)


def test_window_tail() -> None:
    triples = (("line", 1, 2, 4) for _ in range(8193))
    check(oriented_classes(8, triples) == {"line": {0: 0, 2: 8193, 6: 0}})
    check(oriented_classes(8, []) == {})
