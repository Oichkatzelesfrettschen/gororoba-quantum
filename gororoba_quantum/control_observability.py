"""Exact real coefficient observability under nested Cayley-Dickson automorphisms.

The finite observations span product quadratics on each sector; their
dehomogenized polynomial squares are an exact interpolation representation,
not a claim that arbitrary Gram entries are separately observed.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import isqrt

from parallel import ordered_map

Scalar = int | Fraction
Exponent = tuple[int, ...]
Polynomial = dict[Exponent, Fraction]


@dataclass(frozen=True)
class Sector:
    indices: tuple[int, ...]
    monomials: tuple[Exponent, ...]
    label_bits: int
    imaginary: bool

    @property
    def moment_denominator(self) -> int:
        """Product of d(d+2) for the uniform real sphere factors."""
        return 8**self.label_bits * (63 if self.imaginary else 1)


def _sector(indices: tuple[int, ...], bits: int, imaginary: bool) -> Sector:
    labels = tuple(tuple((j >> k) & 1 for k in range(bits)) for j in range(1 << bits))
    monomials = (
        tuple(label + tuple(int(i == j) for i in range(7)) for label in labels for j in range(7))
        if imaginary
        else labels
    )
    return Sector(indices, monomials, bits, imaginary)


def sectors(dim: int) -> tuple[Sector, ...]:
    """Imaginary octonion tensor, then scalar least-set-bit sectors, then identity."""
    if type(dim) is not int or dim < 8 or dim & (dim - 1):
        raise ValueError("dimension must be a power of two >= 8")
    bits = dim.bit_length() - 4
    imag = _sector(tuple(i for i in range(dim) if i % 8), bits, True)
    scalar = tuple(
        _sector(
            tuple(8 * ((1 << low) + (j << (low + 1))) for j in range(1 << (bits - low - 1))),
            bits - low - 1,
            False,
        )
        for low in range(bits)
    )
    return (imag, *scalar, _sector((0,), 0, False))


def _rational(value: Scalar) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, int | Fraction):
        raise ValueError("exact input must be an integer or Fraction")
    return Fraction(value)


def _exponent_sum(a: Exponent, b: Exponent) -> Exponent:
    return tuple(x + y for x, y in zip(a, b, strict=True))


def _square(items: Mapping[Exponent, Fraction]) -> Polynomial:
    out: Polynomial = {}
    pairs = tuple(items.items())
    for i, (key, val) in enumerate(pairs):
        for j in range(i, len(pairs)):
            other, v = pairs[j]
            exp = _exponent_sum(key, other)
            out[exp] = out.get(exp, Fraction(0)) + (1 if i == j else 2) * val * v
    return {key: val for key, val in out.items() if val}


def sector_square(sector: Sector, vector: Sequence[Scalar]) -> Polynomial:
    if len(vector) != len(sector.indices):
        raise ValueError("sector length mismatch")
    coefficients = tuple(_rational(x) for x in vector)
    return _square({key: x for key, x in zip(sector.monomials, coefficients, strict=True) if x})


def _square_job(job: tuple[Sector, tuple[Fraction, ...]]) -> Polynomial:
    return sector_square(*job)


def signature(vector: Sequence[Scalar]) -> tuple[Polynomial, ...]:
    """Equivalent exact observation coordinates for the nested control family."""
    parts = sectors(len(vector))
    a = tuple(_rational(x) for x in vector)
    jobs = [(part, tuple(a[i] for i in part.indices)) for part in parts]
    return tuple(ordered_map(_square_job, jobs))


def _sqrt_rational(x: Fraction) -> Fraction:
    if x < 0:
        raise ValueError("negative leading square")
    p, q = isqrt(x.numerator), isqrt(x.denominator)
    if p * p != x.numerator or q * q != x.denominator:
        raise ValueError("leading coefficient is not a rational square")
    return Fraction(p, q)


def recover_sector(sector: Sector, square: Mapping[Exponent, Scalar]) -> tuple[Fraction, ...]:
    """Unique rational square root with positive lexicographically leading coefficient.

    Leading terms recover one monomial at a time. Incomplete or inconsistent
    square polynomials are rejected rather than rounded or silently projected.
    """
    valid = set(sector.monomials)
    allowed = {_exponent_sum(a, b) for a in valid for b in valid}
    if any(key not in allowed for key in square):
        raise ValueError("invalid sector polynomial exponent")
    values = {key: _rational(val) for key, val in square.items()}
    target = {key: val for key, val in values.items() if val}
    if not target:
        return (Fraction(0),) * len(sector.indices)
    head = max(target)
    if any(e % 2 for e in head):
        raise ValueError("leading exponent is not a square")
    lead = tuple(e // 2 for e in head)
    if lead not in valid:
        raise ValueError("leading exponent is outside sector")
    root: Polynomial = {lead: _sqrt_rational(target[head])}
    for _ in range(len(valid)):
        partial = _square(root)
        remainder = {
            key: target.get(key, Fraction(0)) - partial.get(key, Fraction(0)) for key in target.keys() | partial.keys()
        }
        remaining = [key for key, val in remainder.items() if val]
        if not remaining:
            return tuple(root.get(key, Fraction(0)) for key in sector.monomials)
        h = max(remaining)
        nxt = tuple(a - b for a, b in zip(h, lead, strict=True))
        if nxt not in valid or nxt in root or nxt >= min(root):
            raise ValueError("polynomial is not a sector square")
        root[nxt] = remainder[h] / (2 * root[lead])
    raise ValueError("polynomial is not a sector square")


def candidates(dim: int, squares: Sequence[Mapping[Exponent, Scalar]]) -> tuple[tuple[Fraction, ...], ...]:
    """All signed rays at the recorded scale, modulo common sign only."""
    parts = sectors(dim)
    if len(squares) != len(parts):
        raise ValueError("sector count mismatch")
    roots = tuple(recover_sector(p, s) for p, s in zip(parts, squares, strict=True))
    active = tuple(j for j, r in enumerate(roots) if any(r))
    if not active:
        return ((Fraction(0),) * dim,)
    out = []
    for signs in product((-1, 1), repeat=len(active) - 1):
        sign = dict(zip(active, (1, *signs), strict=True))
        vector = [Fraction(0)] * dim
        for j, (part, root) in enumerate(zip(parts, roots, strict=True)):
            for i, val in zip(part.indices, root, strict=True):
                vector[i] = sign.get(j, 1) * val
        out.append(tuple(vector))
    return tuple(out)


def observable_dimension(dim: int) -> int:
    """Unnormalized linear dimension of the sector product-quadratic span."""
    return sum(3**part.label_bits * (28 if part.imaginary else 1) for part in sectors(dim))


def concurrence(coefficients: Sequence[Scalar]) -> Fraction:
    """Exact concurrence on the aligned four-real-coefficient A5 family."""
    if len(coefficients) != 4:
        raise ValueError("four coefficients required")
    r, s, t, u = map(_rational, coefficients)
    norm = r * r + s * s + t * t + u * u
    if not norm:
        raise ValueError("zero state has no normalized concurrence")
    return 2 * abs(r * u - s * t) / norm


def relative_sign_margin(a: Scalar, b: Scalar) -> Fraction:
    """Sharp deterministic absolute error threshold for a normalized pair-sum intensity."""
    return abs(_rational(a) * _rational(b))


def rank_decision_margin(gap: Scalar) -> Fraction:
    """Sharp absolute expectation-error threshold for C=1 versus C<=1-gap."""
    gamma = _rational(gap)
    if not 0 < gamma <= 1:
        raise ValueError("gap must lie in (0, 1]")
    return gamma / 2
