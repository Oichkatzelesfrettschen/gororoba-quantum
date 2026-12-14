"""Compare signed restrictions, associator residues and the original Gram rows over exact rings."""

from collections import Counter
from itertools import product

import pytest
from a5_twist_moments import pairs, phi_row
from flint import fmpz_mat, nmod_mat

from cd_core import cd_sign
from tensor_arithmetic import basis_residues, diagonal_label, paired_coefficient, wire_label


def check(ok: bool) -> None:
    if not ok:
        raise AssertionError("tensor arithmetic mismatch")


@pytest.mark.parametrize(("dim", "each"), [(2, 0), (4, 0), (8, 84), (16, 924), (32, 7980)])
def test_gram(dim: int, each: int) -> None:
    census: Counter[int] = Counter()
    for i, j, k in product(range(dim), repeat=3):
        a, bit, code = basis_residues(dim, i, j, k)
        census[a] += 1
        check(bit == int(a != 0) and {0: 0, 2: 2, 6: -2}[code] == a)
    check(census == Counter({-2: each, 0: dim**3 - 2 * each, 2: each}))
    coords = pairs(dim - 1)
    index = {p: i for i, p in enumerate(coords)}
    blocks: dict[int, list[list[int]]] = {}
    for c, d in coords:
        t = c ^ d
        row = dict(phi_row((dim, c, d, False)))
        if t:
            check(row[index[c, d]] == -1)
            for w in range(1, dim):
                if w in (c, d, t):
                    continue
                a, b = c ^ w, d ^ w
                check(row[index[min(a, b), max(a, b)]] == paired_coefficient(dim, c, d, w))
        else:
            check(row == {index[x, x]: 1 for x in range(1, dim) if x != c})
        check(all(coords[p][0] ^ coords[p][1] == t for p in row))
        blocks.setdefault(t, []).append([row.get(p, 0) for p, (a, b) in enumerate(coords) if a ^ b == t])
    det, binary, expanded, threes, twos = 1, 0, 0, 0, 0
    for t, block in blocks.items():
        det *= int(fmpz_mat(block).det())
        binary += int(nmod_mat(block, 2).rank())
        expanded += int(nmod_mat([[x * (2 if t else 1) for x in row] for row in block], 2).rank())
        threes += int(nmod_mat(block, 3).rank())
        twos += sum(abs(x) == 2 for row in block for x in row)
    check(binary == len(coords) - 1 and expanded == dim - 2)
    check(4 * twos == (dim - 1) * (dim - 2) * (dim - 4) - 2 * each)
    check(det == 0 if dim == 2 else det % 4 == 2)
    if dim == 8:
        check(det == -6 and threes == 27)


def test_mutations() -> None:
    a, bit, code = basis_residues(8, 1, 2, 4)
    erased = 1 * 1 - 1 * 1
    check(a == 2 and a % 2 == erased % 2 and bit != (erased // 2) % 2)
    check(a % 4 == (-a) % 4 and code != (-a) % 8)
    with pytest.raises(ValueError):
        paired_coefficient(8, 1, 2, 3)
    with pytest.raises(ValueError):
        diagonal_label(8, 0, 0, 2)


@pytest.mark.parametrize("dim", [4, 8, 16])
def test_restrictions(dim: int) -> None:
    m = 1 << ((dim.bit_length() - 1) // 2)
    hits: Counter[tuple[int, int, int]] = Counter()
    for a, b in product(range(dim), repeat=2):
        rows = [diagonal_label(dim, a, b, i) for i in range(m)]
        for i, j, k in product(range(m), repeat=3):
            x, y, z = rows[i].first, rows[j].second, rows[k].output
            hits[x, y, z] += 1
            check(cd_sign(dim, x, y) * rows[k].output_sign * (x ^ y == z) == int(i == j == k))
    for x, y, z in product(range(dim), repeat=3):
        check(hits[x, y, z] == (m if x ^ y ^ z < m * m else 0))
        row = wire_label(dim, x, z)
        check(row.first == x and row.second == z)
        check(cd_sign(dim, x, y) * row.output_sign * (x ^ y == row.output) == int(y == z))
