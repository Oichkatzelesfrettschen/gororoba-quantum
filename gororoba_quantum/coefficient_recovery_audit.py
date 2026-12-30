"""Deterministic canonical-Phi audit of bounded coefficient recovery.

Run from the repository root with PYTHONPATH=gororoba_quantum:scripts.
The CLI writes JSON to stdout. Independent populations use parallel.ordered_map;
within a population the fiber table is shared state and is accumulated in order.
This producer does not import the reconstruction implementation it audits.
"""

from __future__ import annotations

import json
import math
from itertools import product
from typing import Literal, TypedDict

from a5_twist_moments import pairs, phi_row
from flint import fmpz_mat

from cd_core import cd_multiply_exact, left_mult_matrix_exact
from parallel import ordered_map

Vector = tuple[int, ...]
Pairs = tuple[tuple[int, int], ...]
Rows = tuple[tuple[tuple[int, int], ...], ...]
Population = Literal["all_nonzero", "dyadic_primitive", "gcd_one"]


class ResidueCensus(TypedDict):
    dim: int
    bits: int
    vectors: int
    observations: int
    dyadic_primitive_vectors: int
    shifted_identity_collisions: int


class BoxCensus(TypedDict):
    dim: int
    bits: int
    bound: int
    population: Population
    vectors: int
    observations: int
    ambiguous_magnitude_fibers: int
    ambiguous_relative_energy_fibers: int
    ambiguous_relative_energy_with_known_norm_fibers: int
    ambiguous_global_sign_fibers: int
    ambiguous_signed_projective_fibers: int
    collision: tuple[Vector, Vector] | None
    fixed_norm_collision: tuple[Vector, Vector] | None


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ArithmeticError(message)


def signature_setup(dim: int) -> tuple[Pairs, Rows]:
    ps = tuple(pairs(dim - 1))
    rows = tuple(tuple(phi_row((dim, *p, False))) for p in ps)
    return ps, rows


def gram(a: Vector, ps: Pairs) -> Vector:
    return tuple(a[i - 1] * a[j - 1] for i, j in ps)


def observe(h: Vector, rows: Rows, modulus: int) -> Vector:
    return tuple(sum(h[j] * c for j, c in row) % modulus for row in rows)


def magnitude(a: Vector) -> Vector:
    return tuple(abs(x) for x in a)


def energy(a: Vector) -> Vector | None:
    """Integer projective encoding of the normalized coordinate-square weights."""
    q = tuple(x * x for x in a)
    g = math.gcd(*q)
    return tuple(v // g for v in q) if g else None


def oriented(a: Vector, *, projective: bool = False) -> Vector:
    g = math.gcd(*a) if projective else 1
    sign = 1 if next(x for x in a if x) > 0 else -1
    return tuple(sign * x // g for x in a)


def full_residue_census(job: tuple[int, int]) -> ResidueCensus:
    dim, bits = job
    ps, rows = signature_setup(dim)
    modulus = 1 << bits
    seen: dict[Vector, tuple[Vector, Vector]] = {}
    vectors = 0
    primitive_vectors = 0
    for a in product(range(modulus), repeat=dim - 1):
        h = gram(a, ps)
        observation = observe(h, rows, modulus)
        h = tuple(v % modulus for v in h)
        old_h, b = seen.setdefault(observation, (h, a))
        check(old_h == h, f"rank-one shifted-identity collision: {dim=}, {bits=}, {a=}, {b=}")
        if any(x & 1 for x in a):
            primitive_vectors += 1
            i = next(i for i, x in enumerate(a) if x & 1)
            u = b[i] * pow(a[i], -1, modulus) % modulus
            check(
                u * u % modulus == 1 and all((u * x - y) % modulus == 0 for x, y in zip(a, b, strict=True)),
                "primitive Gram fiber is not a square-one-unit orbit",
            )
        vectors += 1
    return {
        "dim": dim,
        "bits": bits,
        "vectors": vectors,
        "observations": len(seen),
        "dyadic_primitive_vectors": primitive_vectors,
        "shifted_identity_collisions": 0,
    }


def first_square_collision(bits: int) -> tuple[int, int]:
    modulus = 1 << bits
    seen: dict[int, int] = {}
    for s in range(modulus + 1):
        residue = s * s % modulus
        if residue in seen:
            return seen[residue], s
        seen[residue] = s
    raise ArithmeticError("pigeonhole control did not find a square collision")


def predicted_first_collision(bits: int) -> int:
    if bits == 1:
        return 2
    if bits % 2 == 0:
        return 1 << (bits // 2)
    return 3 * (1 << ((bits - 3) // 2))


def square_threshold(bits: int) -> dict[str, object]:
    first, second = first_square_collision(bits)
    check(second == predicted_first_collision(bits), "square threshold prediction failed")
    return {"bits": bits, "first_collision": (first, second), "largest_unique_bound": second - 1}


def boxed_census(job: tuple[int, int, Population]) -> BoxCensus:
    bits, bound, population = job
    ps, rows = signature_setup(4)
    modulus = 1 << bits
    seen: dict[Vector, Vector] = {}
    norm_seen: dict[tuple[Vector, int], Vector] = {}
    vectors = 0
    abs_ambiguous: set[Vector] = set()
    energy_ambiguous: set[Vector] = set()
    signed_ambiguous: set[Vector] = set()
    projective_signed_ambiguous: set[Vector] = set()
    norm_energy_ambiguous: set[tuple[Vector, int]] = set()
    witness = None
    norm_witness = None
    for a in product(range(-bound, bound + 1), repeat=3):
        if not any(a):
            continue
        if population == "dyadic_primitive" and not any(x & 1 for x in a):
            continue
        if population == "gcd_one" and math.gcd(*a) != 1:
            continue
        vectors += 1
        observation = observe(gram(a, ps), rows, modulus)
        old = seen.setdefault(observation, a)
        if magnitude(a) != magnitude(old):
            abs_ambiguous.add(observation)
        if oriented(a) != oriented(old):
            signed_ambiguous.add(observation)
        if oriented(a, projective=True) != oriented(old, projective=True):
            projective_signed_ambiguous.add(observation)
        if energy(a) != energy(old):
            energy_ambiguous.add(observation)
            if witness is None:
                witness = (old, a)
        norm = sum(x * x for x in a)
        old_n = norm_seen.setdefault((observation, norm), a)
        if energy(a) != energy(old_n):
            norm_energy_ambiguous.add((observation, norm))
            if norm_witness is None:
                norm_witness = (old_n, a)
    if population == "all_nonzero":
        sufficient = bound < predicted_first_collision(bits)
        signed_minimum = 2 * (bound.bit_length() - 1) + 2
    else:
        sufficient = bound <= (1 if bits == 1 else 2 if bits == 2 else (1 << (bits - 2)))
        signed_minimum = 2 + (bound - 1).bit_length()
    check(sufficient == (not energy_ambiguous), f"relative-energy threshold failed: {job=}")
    check(sufficient == (not abs_ambiguous), f"magnitude threshold failed: {job=}")
    check((bits >= signed_minimum) == (not signed_ambiguous), f"global-sign threshold failed: {job=}")
    check((bits >= signed_minimum) == (not projective_signed_ambiguous), f"signed-direction threshold failed: {job=}")
    return {
        "dim": 4,
        "bits": bits,
        "bound": bound,
        "population": population,
        "vectors": vectors,
        "observations": len(seen),
        "ambiguous_magnitude_fibers": len(abs_ambiguous),
        "ambiguous_relative_energy_fibers": len(energy_ambiguous),
        "ambiguous_relative_energy_with_known_norm_fibers": len(norm_energy_ambiguous),
        "ambiguous_global_sign_fibers": len(signed_ambiguous),
        "ambiguous_signed_projective_fibers": len(projective_signed_ambiguous),
        "collision": witness,
        "fixed_norm_collision": norm_witness,
    }


def collision_record(name: str, bits: int, a: Vector, b: Vector) -> dict[str, object]:
    ps, rows = signature_setup(4)
    modulus = 1 << bits
    check(observe(gram(a, ps), rows, modulus) == observe(gram(b, ps), rows, modulus), "witness observations differ")
    check(energy(a) != energy(b), "witness normalized energies agree")
    norm = sum(x * x for x in a)
    check(norm == sum(x * x for x in b), "witness norms differ")
    return {"name": name, "bits": bits, "bound": max(*magnitude(a), *magnitude(b)), "a": a, "b": b, "known_norm": norm}


def specified_examples(bits: int) -> list[dict[str, object]]:
    modulus = 1 << bits
    first, second = first_square_collision(bits)
    records = [
        collision_record("sharp_unrestricted_box_boundary", bits, (first, second, 0), (second, first, 0)),
    ]
    if bits >= 3:
        quarter = modulus // 4
        a, b = (quarter - 1, quarter + 1, 0), (quarter + 1, quarter - 1, 0)
        check(math.gcd(*a) == math.gcd(*b) == 1, "primitive boundary witness is not primitive")
        records.append(collision_record("sharp_primitive_box_boundary", bits, a, b))
    a, b = (1, modulus, 8 * modulus), (1, 4 * modulus, 7 * modulus)
    check(sorted(magnitude(a)) != sorted(magnitude(b)), "full-support witness merely permutes magnitudes")
    records.append(collision_record("positive_primitive_fixed_norm_same_support", bits, a, b))
    return records


def sign_collision(job: tuple[int, Vector, Vector]) -> dict[str, object]:
    bits, a, b = job
    ps, rows = signature_setup(4)
    check(observe(gram(a, ps), rows, 1 << bits) == observe(gram(b, ps), rows, 1 << bits), "sign observations differ")
    check(magnitude(a) == magnitude(b) and oriented(a) != oriented(b), "sign witness fails its intended contrast")
    return {"bits": bits, "a": a, "b": b}


def cd_sign_case(sign: int) -> dict[str, object]:
    vector = tuple(1 if j in (1, 2, 9) else sign if j == 10 else 0 for j in range(16))
    matrix = [[int(x) for x in row] for row in left_mult_matrix_exact(16, vector)]
    rank = int(fmpz_mat(matrix).rank())
    witness = tuple(-1 if j == 7 else 1 if j == 12 else 0 for j in range(16))
    image = tuple(int(x) for x in cd_multiply_exact(16, vector, witness))
    expected = tuple(-2 if j in (6, 13) else 0 for j in range(16)) if sign == 1 else (0,) * 16
    check(rank == (16 if sign == 1 else 12), "signed sedenion rank contrast failed")
    check(image == expected, "signed sedenion product contrast failed")
    return {
        "vector": vector,
        "rank": rank,
        "annihilator_dimension": 16 - rank,
        "right_operand": witness,
        "product": image,
    }


def positive_twist_collision() -> dict[str, object]:
    ps, rows = signature_setup(4)
    first, second = (2, 4, 6), (4, 2, 8)
    h = tuple(first[i - 1] ** 2 if i == j else 0 for i, j in ps)
    other = tuple(second[i - 1] ** 2 if i == j else 0 for i, j in ps)
    check(observe(h, rows, 8) == observe(other, rows, 8), "definite-twist observation contrast failed")
    check(energy(first) != energy(second), "definite-twist relative magnitudes agree")
    return {"bits": 3, "positive_diagonal_Q": first, "positive_diagonal_Q_other": second}


def report() -> dict[str, object]:
    residues = ordered_map(full_residue_census, [(4, k) for k in range(1, 7)] + [(8, k) for k in (1, 2)], min_items=1)
    populations: tuple[Population, ...] = ("all_nonzero", "dyadic_primitive", "gcd_one")
    jobs = [(k, b, population) for k in range(1, 7) for b in range(1, 7) for population in populations]
    boxes = ordered_map(boxed_census, jobs, min_items=1)
    return {
        "full_residue_census": residues,
        "square_thresholds": ordered_map(square_threshold, list(range(1, 17))),
        "bounded_signed_census": boxes,
        "boxed_population_count": len(boxes),
        "boxed_vectors_total_with_repeated_population_members": sum(row["vectors"] for row in boxes),
        "explicit_collisions": [
            record for group in ordered_map(specified_examples, list(range(1, 9))) for record in group
        ],
        "relative_sign_collisions": ordered_map(
            sign_collision, [(1, (1, 1, 0), (1, -1, 0)), (2, (1, 2, 0), (1, -2, 0))]
        ),
        "sedenion_same_magnitude_different_annihilators": ordered_map(cd_sign_case, [1, -1], min_items=2),
        "positive_definite_twist_collision": positive_twist_collision(),
    }


def main() -> None:
    print(json.dumps(report(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
