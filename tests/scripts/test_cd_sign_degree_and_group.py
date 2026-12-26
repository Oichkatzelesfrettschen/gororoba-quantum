"""Exact small-level checks of the degree, group-order and stable-associator statements of the Cayley-Dickson sign."""

from __future__ import annotations

import itertools

import numpy as np
import pytest
from gororoba_quantum.cd_core import cd_sign


def require(condition: bool, what: str) -> None:
    if not condition:
        raise AssertionError(what)


def exponent(n: int) -> list[list[int]]:
    dim = 1 << n
    return [[(1 - cd_sign(dim, a, b)) // 2 for b in range(dim)] for a in range(dim)]


def monomials(values: list[int]) -> list[int]:
    """The algebraic normal form of a truth table by the Moebius transform over F_2."""
    out = list(values)
    step = 1
    while step < len(out):
        for start in range(0, len(out), 2 * step):
            for k in range(start, start + step):
                out[k + step] ^= out[k]
        step *= 2
    return out


def degree(anf: list[int]) -> int:
    return max(index.bit_count() for index, value in enumerate(anf) if value)


def associator(f: list[list[int]], a: int, b: int, c: int) -> int:
    return f[a][b] ^ f[a ^ b][c] ^ f[b][c] ^ f[a][b ^ c]


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_the_sign_has_degree_n_by_the_named_monomial(n: int) -> None:
    anf = monomials([value for row in exponent(n) for value in row])
    require(degree(anf) == n, "degree")
    require(anf[1 << (2 * n - 1) | ((1 << (n - 1)) - 1)] == 1, "named monomial")


@pytest.mark.parametrize("n", [3, 4, 5])
def test_the_associator_sign_has_degree_n_by_the_named_monomial(n: int) -> None:
    f, size = exponent(n), 1 << n
    anf = monomials([associator(f, a, b, c) for a in range(size) for b in range(size) for c in range(size)])
    require(degree(anf) == n, "degree")
    # u b_0 c_1 ... c_(n-2), with c in the low n bits, b above it and a above both.
    require(anf[1 << (3 * n - 1) | 1 << n | ((1 << (n - 1)) - 2)] == 1, "named monomial")


@pytest.mark.parametrize("n", [3, 4, 5])
def test_the_unit_left_multiplications_generate_the_stated_order(n: int) -> None:
    """The group maps onto the translations; its diagonal part is spanned by the translated relator signs."""
    f, size, half = exponent(n), 1 << n, 1 << (n - 1)
    basis: dict[int, int] = {}
    for a, c in itertools.product(range(size), repeat=2):
        signs = [f[c][b] ^ f[a][b ^ c] ^ f[a ^ c][b] for b in range(size)]
        if a < half and c < half:
            other = [f[c][b] ^ f[a ^ half][b ^ c] ^ f[a ^ half ^ c][b] for b in range(size)]
            pair = [(b % half == 0) ^ (b % half == c) for b in range(size)]
            require([x ^ y for x, y in zip(signs, other, strict=True)] == pair, "pair function")
        for shift in range(size):
            word = sum(signs[b ^ shift] << b for b in range(size))
            while word and word.bit_length() in basis:
                word ^= basis[word.bit_length()]
            if word:
                basis[word.bit_length()] = word
    require(len(basis) == half, "diagonal rank")  # order 2^(2^(n-1) + n)
    # L_1 L_2 L_3 is diagonal and takes opposite values at b and b + 2^(n-1).
    triple = [f[3][b] ^ f[2][3 ^ b] ^ f[1][1 ^ b] for b in range(size)]
    require(all(triple[b] != triple[b ^ half] for b in range(size)), "top bit")


def columns(f: list[list[int]], a: int) -> list[tuple[int, int]]:
    """L_(e_a) as a signed permutation: column b holds the row a xor b and the sign exponent."""
    return [(a ^ b, f[a][b]) for b in range(len(f))]


def product(left: list[tuple[int, int]], right: list[tuple[int, int]]) -> list[tuple[int, int]]:
    return [(left[row][0], left[row][1] ^ sign) for row, sign in right]


def inverse(matrix: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out = [(0, 0)] * len(matrix)
    for column, (row, sign) in enumerate(matrix):
        out[row] = (column, sign)
    return out


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_the_relators_separate_the_basis_vectors_from_level_three_on(n: int) -> None:
    f, size, half = exponent(n), 1 << n, 1 << (n - 1)
    unit = [columns(f, a) for a in range(size)]
    signs, reversed_order_fails = [], False
    for a, c in itertools.product(range(half), range(1, half)):
        low, high = (product(inverse(unit[x ^ c]), product(unit[x], unit[c])) for x in (a, a ^ half))
        require([row for row, _ in low] == list(range(size)), "diagonal relator")
        pair = [(b % half == 0) ^ (b % half == c) for b in range(size)]
        require([x ^ y for (_, x), (_, y) in zip(low, high, strict=True)] == pair, "pair function of the relator")
        signs.append(pair)
        # The control: with the inverse on the right the same sum is another function at some (a, c).
        other = [product(product(unit[x], unit[c]), inverse(unit[x ^ c])) for x in (a, a ^ half)]
        reversed_order_fails |= [x ^ y for (_, x), (_, y) in zip(*other, strict=True)] != pair
    require(len(set(zip(*signs, strict=True))) == (half if n >= 3 else 1), "separation of b mod t")
    require(reversed_order_fails == (n >= 4), "order of the product")


@pytest.mark.parametrize("n", [3, 4])
def test_the_group_has_the_order_and_spans_the_matrix_algebra(n: int) -> None:
    f, size = exponent(n), 1 << n
    units = [tuple(columns(f, a)) for a in range(1, size)]
    group, frontier = set(units), list(units)
    while frontier:
        fresh = {tuple(product(list(g), list(u))) for g in frontier for u in units} - group
        group |= fresh
        frontier = list(fresh)
    require(len(group) == 2 ** ((1 << (n - 1)) + n), "group order")
    rows = np.zeros((len(group), size * size))
    for index, g in enumerate(group):
        for column, (row, sign) in enumerate(g):
            rows[index, size * row + column] = -1 if sign else 1
    # The rank of the integer Gram matrix is the dimension of the span.
    require(int(np.linalg.matrix_rank(rows.T @ rows)) == size * size, "span")


@pytest.mark.parametrize(("n", "k"), [(4, 3), (5, 3), (5, 4)])
def test_the_associator_reads_low_bits_and_one_parity(n: int, k: int) -> None:
    f, low, mask = exponent(n), exponent(k), (1 << k) - 1
    seen = without_parity = 0
    for a, b, c in itertools.product(range(1 << n), repeat=3):
        if not all(x & mask for x in (a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c)):
            continue
        base = associator(low, a & mask, b & mask, c & mask)
        value = associator(f, a, b, c)
        require(value == base ^ (((a ^ c) >> k).bit_count() & 1), "stable form")
        seen, without_parity = seen + 1, without_parity + (value != base)
    # The control: without the parity the statement fails on half of the triples.
    require(seen == 2 * without_parity > 0, "control")


def test_the_stable_form_needs_independent_residues() -> None:
    a, b, c = 0, 0, 8
    require(associator(exponent(4), a, b, c) == 0, "a unit factor associates")
    require(associator(exponent(3), 0, 0, 0) ^ (((a ^ c) >> 3).bit_count() & 1) == 1, "the form without the hypothesis")
