"""Exact coefficient magnitudes under the signed CD Gram observation.

The fixed-basis input is a vector a and the observation is Phi(a a^T)
modulo 2**bits, with ordinary symmetric-entry coordinates. This is a
rank-one specialization, not an assumption about the full-rank twist Q^2.
All arithmetic is integral or rational; no floating-point rounding occurs.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction
from math import gcd, isqrt

from quotient_recovery import gram_fiber, local_profile

Pair = tuple[int, int]
Entries = dict[Pair, int]


def relative_energies(diagonal_observation: Sequence[int | Fraction]) -> tuple[Fraction, ...]:
    """Recover a_i^2/sum(a_j^2) from exact y_i=gain*(sum(a_j^2)-a_i^2).

    The common gain may be unknown but must be positive. The input basis
    is fixed. For a general Gram matrix this returns normalized diagonal
    energies, not the individual entries of an unknown Gram factor.
    """
    if len(diagonal_observation) < 2 or any(type(x) not in (int, Fraction) for x in diagonal_observation):
        raise ValueError("at least two exact rational observations required")
    total = sum((Fraction(x) for x in diagonal_observation), Fraction(0))
    if total <= 0:
        raise ValueError("positive total observation required")
    weights = tuple(Fraction(1) - (len(diagonal_observation) - 1) * Fraction(x) / total for x in diagonal_observation)
    if any(x < 0 for x in weights):
        raise ValueError("observation outside the nonnegative-energy image")
    return weights


def low_rank_gram(dim: int, observed: Mapping[Pair, int], bits: int, rank_bound: int) -> Entries:
    """Recover the unique residue consistent with a supplied rational rank bound.

    Requires 2*rank_bound < dim-1 and an integral original H of that rank.
    The local Smith count is a necessary rank test on each candidate. It
    does not certify a claimed positivity or Gram-factorization prior.
    """
    if type(rank_bound) is not int or rank_bound < 0 or 2 * rank_bound >= dim - 1:
        raise ValueError("rank prior must satisfy 0 <= 2*r < dim-1")
    candidates = gram_fiber(dim, observed, bits)
    admitted = []
    for candidate in candidates:
        matrix = [[candidate[min(i, j), max(i, j)] for j in range(1, dim)] for i in range(1, dim)]
        if local_profile(matrix, bits).rank_lower_bound <= rank_bound:
            admitted.append(candidate)
    if len(admitted) != 1:
        raise ValueError("no unique residue compatible with the rank prior")
    return admitted[0]


def magnitude_limit(bits: int, *, primitive: bool = False) -> int:
    """Sharp uniform coefficient-box limit for labeled absolute magnitudes.

    primitive means at least one odd coordinate (not gcd one). The
    invariant is defined for nonzero vectors. The small precisions are
    exceptional for signs but have the stated magnitude bounds.
    """
    if type(bits) is not int or bits < 1:
        raise ValueError("positive integer precision required")
    if primitive:
        return (1 if bits == 1 else 2) if bits <= 2 else 1 << (bits - 2)
    if bits == 1:
        return 1
    first_collision = 1 << (bits // 2) if bits % 2 == 0 else 3 * (1 << ((bits - 3) // 2))
    return first_collision - 1


def minimum_bits(bound: int, *, primitive: bool = False, signed: bool = False) -> int:
    """Sharp uniform bit threshold on the nonzero box, with fixed dimension >=3.

    signed=True requests the entire vector up to a common sign. Otherwise
    the target is its absolute values (also the threshold for labeled
    normalized energies). Precision zero is not sufficient on these boxes.
    """
    if type(bound) is not int or bound < 1:
        raise ValueError("positive integer coefficient bound required")
    if signed:
        return 2 + (bound - 1).bit_length() if primitive else 2 * (bound.bit_length() - 1) + 2
    bits = 1
    while bound > magnitude_limit(bits, primitive=primitive):
        bits += 1
    return bits


def _unit_square_roots(residue: int, bits: int) -> tuple[int, ...]:
    """All odd square roots mod 2**bits, by lifting at most four roots."""
    roots: tuple[int, ...] = (1,)
    for exponent in range(1, bits):
        step = 1 << exponent
        roots = tuple(r for x in roots for r in (x, x + step) if (r * r - residue) % (2 * step) == 0)
    return roots


def _primitive_magnitudes(gram: Mapping[Pair, int], dim: int, bits: int, bound: int) -> tuple[int, ...]:
    modulus = 1 << bits
    pivot = next((i for i in range(1, dim) if gram[i, i] & 1), None)
    if pivot is None:
        raise ValueError("primitive input requires an odd diagonal square")
    candidates: set[tuple[int, ...]] = set()
    for root in _unit_square_roots(gram[pivot, pivot], bits):
        inverse = pow(root, -1, modulus)
        values = tuple(gram[min(i, pivot), max(i, pivot)] * inverse % modulus for i in range(1, dim))
        if any(values[i - 1] * values[j - 1] % modulus != value for (i, j), value in gram.items()):
            continue
        magnitudes = tuple(min(value, modulus - value) for value in values)
        if max(magnitudes) <= bound:
            candidates.add(magnitudes)
    if len(candidates) != 1:
        raise ValueError("observation has no unique primitive coefficient lift in the box")
    return candidates.pop()


def sign_components(gram: Mapping[Pair, int], magnitudes: Sequence[int], bits: int) -> tuple[tuple[int, ...], ...]:
    """Recover componentwise signed directions from known magnitudes and Gram.

    A component vector has the original dimension and zeros elsewhere.
    Independently negating each component gives all signed inputs with
    these magnitudes and residues. Thus c components give 2**(c-1)
    possibilities up to global sign, for nonzero inputs. Coordinates are
    connected exactly when their product and its negative differ mod 2**bits.
    """
    if type(bits) is not int or bits < 1 or any(type(x) is not int or x < 0 for x in magnitudes):
        raise ValueError("positive precision and nonnegative integer magnitudes required")
    size = len(magnitudes)
    if len(gram) != size * (size + 1) // 2 or any(
        (i + 1, j + 1) not in gram for i in range(size) for j in range(i, size)
    ):
        raise ValueError("complete upper triangle required")
    modulus = 1 << bits
    edges: dict[int, list[tuple[int, int]]] = {i: [] for i, value in enumerate(magnitudes) if value}
    for i in range(size):
        if (magnitudes[i] ** 2 - gram[i + 1, i + 1]) % modulus:
            raise ValueError("diagonal square disagrees with the observation")
        for j in range(i + 1, size):
            value = gram[i + 1, j + 1] % modulus
            product = magnitudes[i] * magnitudes[j] % modulus
            if value != product and value != -product % modulus:
                raise ValueError("cross product disagrees with the observation")
            if product != -product % modulus:
                parity = 1 if value == product else -1
                edges[i].append((j, parity))
                edges[j].append((i, parity))
    orientations: dict[int, int] = {}
    components = []
    for start in edges:
        if start in orientations:
            continue
        orientations[start] = 1
        queue = [start]
        component = [0] * size
        while queue:
            i = queue.pop()
            component[i] = orientations[i] * magnitudes[i]
            for j, parity in edges[i]:
                expected = orientations[i] * parity
                if j in orientations:
                    if orientations[j] != expected:
                        raise ValueError("inconsistent relative signs around a cycle")
                else:
                    orientations[j] = expected
                    queue.append(j)
        components.append(tuple(component))
    return tuple(components)


def recover_magnitudes(
    dim: int, observed: Mapping[Pair, int], bits: int, bound: int, *, primitive: bool = False
) -> tuple[int, ...]:
    """Recover exact magnitudes on a certified uniform bounded rank-one domain.

    The function rejects bounds outside the theorem's guaranteed region.
    Larger bounds can be identifiable on particular observations, but this
    API makes no per-fiber uniqueness claim outside its stated domain.
    """
    if type(bound) is not int or bound < 1 or bound > magnitude_limit(bits, primitive=primitive):
        raise ValueError("coefficient bound exceeds the uniform magnitude-recovery limit")
    gram = low_rank_gram(dim, observed, bits, 1)
    if primitive:
        magnitudes = _primitive_magnitudes(gram, dim, bits, bound)
    else:
        modulus = 1 << bits
        values = []
        for i in range(1, dim):
            # In the sharp safe range B^2 < 2M. Square residues need at
            # most one wrap, rather than the stronger B^2 < M condition.
            roots = [isqrt(gram[i, i] + shift) for shift in (0, modulus)]
            allowed = [
                r for r, shift in zip(roots, (0, modulus), strict=True) if r <= bound and r * r == gram[i, i] + shift
            ]
            if len(allowed) != 1:
                raise ValueError("diagonal has no square lift in the coefficient box")
            values.append(allowed[0])
        magnitudes = tuple(values)
    if not any(magnitudes):
        raise ValueError("nonzero input required for relative magnitudes")
    # Pair constraints and cycle consistency certify an actual rank-one
    # input with these magnitudes; the rank count alone does not do this.
    sign_components(gram, magnitudes, bits)
    return magnitudes


def energy_weights(magnitudes: Sequence[int]) -> tuple[Fraction, ...]:
    """Labeled normalized squared magnitudes; no ratio with a zero denominator."""
    if not magnitudes or any(type(x) is not int or x < 0 for x in magnitudes):
        raise ValueError("nonnegative integer magnitudes required")
    norm = sum(x * x for x in magnitudes)
    if not norm:
        raise ValueError("nonzero coefficient vector required")
    return tuple(Fraction(x * x, norm) for x in magnitudes)


def bounded_ratio(residue: int, modulus: int, height: int) -> Fraction:
    """Classical rational reconstruction in the balanced box 2*height**2 < modulus.

    Returns a reduced fraction with |numerator|, denominator <= height
    and denominator coprime to modulus, or rejects a missing lift.
    The Euclidean remainders decrease; no enumeration over height occurs.
    """
    if any(type(x) is not int for x in (residue, modulus, height)) or height < 1 or modulus <= 2 * height * height:
        raise ValueError("rational reconstruction needs modulus > 2*height**2")
    residue %= modulus
    r0, r1, t0, t1 = modulus, residue, 0, 1
    while r1 > height:
        quotient = r0 // r1
        r0, r1, t0, t1 = r1, r0 - quotient * r1, t1, t0 - quotient * t1
    if not t1:
        raise ValueError("no bounded rational lift")
    candidate = Fraction(r1, t1)
    if (
        abs(candidate.numerator) > height
        or candidate.denominator > height
        or gcd(candidate.denominator, modulus) != 1
        or (candidate.numerator - residue * candidate.denominator) % modulus
    ):
        raise ValueError("no bounded rational lift")
    return candidate


def projective_ratios(
    dim: int, observed: Mapping[Pair, int], bits: int, height: int
) -> tuple[int, tuple[Fraction, ...]]:
    """Recover signed ratios to an odd anchor with bounded reduced ratio height.

    This different domain permits a=c*v with unbounded ODD integer c.
    A primitive shape v with max|v_i|<=height satisfies the ratio bound.
    An odd coordinate is required; unknown even scaling consumes digits.
    Returns the 1-based pure coordinate of the anchor and all signed ratios.
    """
    modulus = 1 << bits
    if type(height) is not int or height < 1 or modulus <= 2 * height * height:
        raise ValueError("projective recovery needs 2**bits > 2*height**2")
    gram = low_rank_gram(dim, observed, bits, 1)
    pivot = next((i for i in range(1, dim) if gram[i, i] & 1), None)
    if pivot is None:
        raise ValueError("an odd anchor is required")
    if not _unit_square_roots(gram[pivot, pivot], bits):
        raise ValueError("anchor diagonal is not a square")
    inverse = pow(gram[pivot, pivot], -1, modulus)
    ratios = tuple(
        bounded_ratio(gram[min(i, pivot), max(i, pivot)] * inverse % modulus, modulus, height) for i in range(1, dim)
    )
    residues = [r.numerator * pow(r.denominator, -1, modulus) % modulus for r in ratios]
    if any(
        (residues[i - 1] * residues[j - 1] * gram[pivot, pivot] - value) % modulus for (i, j), value in gram.items()
    ):
        raise ValueError("ratios do not reproduce the rank-one Gram observation")
    return pivot, ratios
