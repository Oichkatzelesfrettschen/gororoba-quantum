"""Exact basis certificates and local signed coordinate restrictions for cd_core multiplication."""

from __future__ import annotations

from typing import NamedTuple

from cd_core import cd_sign, triple_sign


class Residues(NamedTuple):
    coefficient: int
    support: int
    oriented: int


def basis_residues(dim: int, i: int, j: int, k: int) -> Residues:
    """Divide over the integers before reducing. The orientation code lies in {0, 2, 6}."""
    left, right = triple_sign(dim, i, j, k)
    a = left - right
    return Residues(a, (a // 2) % 2, a % 8)


def paired_coefficient(dim: int, c: int, d: int, w: int) -> int:
    """Sum the two terms of a nonexceptional Gram coordinate using the associator phase."""
    if any(type(x) is not int for x in (c, d, w)):
        raise ValueError("Gram labels must be integers")
    left, right = triple_sign(dim, c, w, d)
    if not c or not d or c == d or w in (0, c, d, c ^ d):
        raise ValueError("a pair needs distinct pure labels outside the XOR line")
    return cd_sign(dim, c, w) * cd_sign(dim, d, w) * (1 + left * right)


class Coordinate(NamedTuple):
    first: int
    second: int
    output: int
    output_sign: int


def diagonal_label(dim: int, a: int, b: int, label: int) -> Coordinate:
    """Row label of three local maps. Only the output leg carries a sign."""
    if type(a) is not int or type(b) is not int:
        raise ValueError("translations must be integers")
    cd_sign(dim, a, b)
    width = (dim.bit_length() - 1) // 2
    if type(label) is not int or not 0 <= label < 1 << width:
        raise ValueError("label outside the shared diagonal")
    i, j = a ^ label, b ^ (label << width)
    return Coordinate(i, j, i ^ j, cd_sign(dim, i, j))


def wire_label(dim: int, fixed: int, label: int) -> Coordinate:
    """Freeze the first input. The second and output legs share the entire alphabet."""
    if type(fixed) is not int or type(label) is not int:
        raise ValueError("wire labels must be integers")
    sign = cd_sign(dim, fixed, label)
    return Coordinate(fixed, label, fixed ^ label, sign)
