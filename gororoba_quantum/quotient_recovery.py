"""Exact observation fibers and local Smith profiles for integer CD actions.

The scalar decoder matches ObservationRecovery.lean. The matrix procedure
returns truncated local valuations, not a Smith basis or a global Smith form.
A finite residue alone does not certify rational rank without a bound.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass

from cd_core import left_mult_matrix_exact, sedenion_zero_divisor_corpus
from gram_recovery import recover
from parallel import ordered_map


def minimum_precision(scale: int, target_bits: int, target_scale: int) -> int:
    """Least observation exponent s for 2**scale*x mod 2**s to determine the target."""
    if min(scale, target_bits, target_scale) < 0:
        raise ValueError("exponents must be nonnegative")
    required = max(target_bits - target_scale, 0)
    return scale + required if required else 0


def decode_scaled(residue: int, bits: int, scale: int, target_bits: int, target_scale: int) -> int:
    """Decode a canonical attainable residue; refuse an insufficient observation."""
    if bits < minimum_precision(scale, target_bits, target_scale):
        raise ValueError("insufficient precision")
    if not 0 <= residue < 1 << bits or residue % (1 << min(bits, scale)):
        raise ValueError("residue outside observation image")
    return ((residue // (1 << scale)) << target_scale) % (1 << target_bits)


@dataclass(frozen=True)
class LocalProfile:
    """Count finite Smith valuations 0..bits-1; the rest remain unresolved."""

    columns: int
    counts: tuple[int, ...]

    @property
    def rank_lower_bound(self) -> int:
        return sum(self.counts)

    @property
    def kernel_log2(self) -> int:
        # Each valuation j contributes j bits of kernel; an unresolved
        # domain direction contributes all observed bits.
        bits = len(self.counts)
        return self.columns * bits - sum((bits - j) * count for j, count in enumerate(self.counts))


def local_profile(matrix: Sequence[Sequence[int]], bits: int) -> LocalProfile:
    """Compute truncated 2-adic Smith valuations by unit elimination.

    At each stage row/column swaps and invertible row elimination split
    off a unit diagonal block. Divide the remaining even block and repeat
    at one fewer digit. The input may be rectangular and rank deficient.
    """
    if bits < 1 or not matrix or not matrix[0] or any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("positive precision and a nonempty rectangular matrix required")
    if any(type(value) is not int for row in matrix for value in row):
        raise ValueError("integer entries required")
    columns = len(matrix[0])
    modulus = 1 << bits
    residual = [[value % modulus for value in row] for row in matrix]
    counts = []
    for _ in range(bits):
        units = 0
        while residual and residual[0]:
            pivot = next(((i, j) for i, row in enumerate(residual) for j, value in enumerate(row) if value & 1), None)
            if pivot is None:
                break
            i, j = pivot
            residual[0], residual[i] = residual[i], residual[0]
            for row in residual:
                row[0], row[j] = row[j], row[0]
            first = residual[0]
            inverse = pow(first[0], -1, modulus)
            # After eliminating the pivot column, column operations clear the
            # pivot row without changing this Schur complement.
            residual = [
                [(value - row[0] * inverse * top) % modulus for value, top in zip(row[1:], first[1:], strict=True)]
                for row in residual[1:]
            ]
            units += 1
        counts.append(units)
        modulus //= 2
        residual = [[value // 2 for value in row] for row in residual]
    return LocalProfile(columns, tuple(counts))


def bounded_rank(matrix: Sequence[Sequence[int]]) -> int:
    """Exact rational rank using an explicit bound on all square minors.

    For r=min(rows,cols), B=max(1,abs(entries)), every nonzero minor is
    at most (r B)**r by the determinant expansion. A nonzero maximal
    minor bounds the product, hence each, of the nonzero Smith factors.
    """
    if not matrix or not matrix[0]:
        raise ValueError("nonempty matrix required")
    r = min(len(matrix), len(matrix[0]))
    bound = (r * max(1, max(abs(value) for row in matrix for value in row))) ** r
    return local_profile(matrix, bound.bit_length()).rank_lower_bound


def cd_action(vector: Sequence[int]) -> list[list[int]]:
    """Use the canonical CD source for the exact integer left action."""
    if any(type(value) is not int for value in vector):
        raise ValueError("integer coordinates required")
    return [[int(value) for value in row] for row in left_mult_matrix_exact(len(vector), vector)]


def gram_fiber(
    dim: int, gram: Mapping[tuple[int, int], int], bits: int
) -> tuple[dict[tuple[int, int], int], dict[tuple[int, int], int]]:
    """Both pure symmetric Gram preimages modulo 2**bits, or reject invalid data.

    The known diagonal block is J-I, with odd size dim-1, and the mixed
    blocks are invertible modulo two. The two lifts differ by 2**(bits-1) I.
    The caller may evaluate any desired invariant on both lifts.
    """
    if bits < 1 or dim < 4 or dim & (dim - 1):
        raise ValueError("expected positive precision and power of two dimension at least four")
    modulus = 1 << bits
    if any((i, i) not in gram for i in range(1, dim)):
        raise ValueError("missing diagonal")
    trace = sum(gram[i, i] for i in range(1, dim)) % modulus
    first = recover(dim, gram, bits, trace_residue=trace, coordinates="symmetric-entry")
    second = {p: (x + (modulus // 2 if p[0] == p[1] else 0)) % modulus for p, x in first.items()}
    return first, second


def _binary_rank(dim: int, mask: int) -> int:
    """Rank of unsigned XOR convolution; the sign reduction is in tensor-arithmetic.md."""
    support = [i for i in range(dim) if mask >> i & 1]
    basis: dict[int, int] = {}
    for i in range(dim):
        row = sum(1 << (i ^ j) for j in support)
        while row:
            pivot = row.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = row
                break
            row ^= basis[pivot]
    return len(basis)


def parity_rank_d16(mask: int) -> int:
    """Closed rank classification in F2[y1,y2,y3,y4]/(yi**2).

    Convert the group-basis mask to square-free polynomial coefficients
    via the superset zeta transform. For leading quadratic degree the
    Pfaffian distinguishes the two nonzero alternating form ranks.
    """
    if not 0 <= mask < 1 << 16:
        raise ValueError("expected a sixteen-coordinate binary mask")
    coefficients = [(mask >> i) & 1 for i in range(16)]
    for bit in (1, 2, 4, 8):
        for i in range(16):
            if not i & bit:
                coefficients[i] ^= coefficients[i | bit]
    degree = min((i.bit_count() for i, c in enumerate(coefficients) if c), default=5)
    if degree == 2:
        pfaffian = (
            (coefficients[3] * coefficients[12])
            ^ (coefficients[5] * coefficients[10])
            ^ (coefficients[9] * coefficients[6])
        )
        return 6 if pfaffian else 4
    return (16, 8, 0, 2, 1, 0)[degree]


def _parity_chunk(job: tuple[int, int, int]) -> Counter[int]:
    dim, start, end = job
    counts: Counter[int] = Counter()
    for mask in range(start, end):
        rank = _binary_rank(dim, mask)
        # In F2[G], x*x = augmentation(x)*1. Odd x is its own inverse;
        # even x has square-zero multiplication and rank <= dim/2.
        if (mask.bit_count() & 1 and rank != dim) or (mask.bit_count() & 1 == 0 and rank > dim // 2):
            raise ArithmeticError("group algebra rank control failed")
        if dim == 16 and rank != parity_rank_d16(mask):
            raise ArithmeticError("dimension-sixteen leading-form classification failed")
        counts[rank] += 1
    return counts


def parity_census(dim: int) -> dict[int, int]:
    """All binary coefficients through dimension sixteen, counted as labeled vectors."""
    if dim not in (1, 2, 4, 8, 16):
        raise ValueError("exhaustive census is capped at dimension sixteen")
    end = 1 << dim
    jobs = [(dim, start, min(start + 512, end)) for start in range(0, end, 512)]
    counts: Counter[int] = Counter()
    for result in ordered_map(_parity_chunk, jobs):
        counts.update(result)
    return dict(sorted(counts.items()))


def _profile_case(job: tuple[str, tuple[int, ...], int]) -> dict[str, object]:
    name, vector, bits = job
    matrix = cd_action(vector)
    profile = local_profile(matrix, bits)
    return {
        "name": name,
        "vector": vector,
        "rational_rank": bounded_rank(matrix),
        "local": asdict(profile),
        "kernel_log2": profile.kernel_log2,
    }


def profile_report(bits: int) -> dict[str, object]:
    """Deterministic controls for spurious quotient annihilators and indistinguishable lifts."""
    if bits < 1:
        raise ValueError("positive precision required")
    jobs = []
    for dim in (2, 4, 8, 16, 32):
        for name, support in (("unit", (0,)), ("unit_plus_imaginary", (0, 1)), ("all_ones", tuple(range(dim)))):
            jobs.append((f"d{dim}_{name}", tuple(int(i in support) for i in range(dim)), bits))
    i, j, sign, _, _, _ = sedenion_zero_divisor_corpus()[0]
    zero_divisor = tuple(1 if k == i else sign if k == j else 0 for k in range(16))
    shifted = list(zero_divisor)
    shifted[0] += 1 << bits
    jobs.extend([("d16_zero_divisor", zero_divisor, bits), ("d16_same_residue_regular", tuple(shifted), bits)])
    cases = ordered_map(_profile_case, jobs, min_items=1)
    if cases[-2]["rational_rank"] == 16 or cases[-1]["rational_rank"] != 16 or cases[-2]["local"] != cases[-1]["local"]:
        raise ArithmeticError("rank-changing residue collision failed")
    return {"bits": bits, "cases": cases}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", type=int, default=4)
    args = parser.parse_args()
    report = profile_report(args.bits)
    report["parity_census"] = {dim: parity_census(dim) for dim in (1, 2, 4, 8, 16)}
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
