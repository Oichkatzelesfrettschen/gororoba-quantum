"""Exact checks of three statements that carry data of the 16-dimensional algebra A_4 to A_5 and above.

- W8 pairs. A point x of A_5 over a field with i has the coordinates z = x_low + i x_high and z' = x_low - i x_high in
  complexified A_4. The nullity of L_x is the sum of the nullities of two bordered blocks, [[0, -z^T], [z, C_z']] and
  its mirror, and not the sum of the nullities of L_z and L_z'. The check reads every pair of the 84 signed two-term
  zero divisors of A_4 as (z, z'), and their integer Smith forms carry the ranks to every characteristic other than 2.
- Compression pencil. At y = (a, 0) with a a real zero divisor the span of the compressions of L_w to ker L_y, over pure
  w, has dimension 2 D + 1 for D the dimension one level down.
- Null slice. The slice with time axis e_14 and space span(e_1, e_3) of A_4 is the dimension-16 member of the family of
  the record a5-null-slice-boost-algebra. On the sub-slices of the clean slices of A_4 the so(n, 1) relations do not
  imply disjoint stars.

Products come from gororoba_quantum/cd_core.py. Ranks are exact over Z, or over two primes that hold a square root of -1
where the statement needs one. No random draw enters.

Usage:
    "$PYTHON" scripts/a5_level_doubling_checks.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from typing import Any

import a5_null_slice_associator_envelope as envelope
import a5_null_slice_boost_algebra as boost
import numpy as np
from flint import fmpz_mat, nmod_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

PRIMES = (32009, 32029)
TIME, SPACE = 14, (1, 3)
Terms = tuple[tuple[int, int], ...]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def tables(dimension: int) -> list[Any]:
    return envelope.full_tables(dimension)


def nullity_mod(matrix: Any, prime: int) -> int:
    rows = (np.asarray(matrix) % prime).tolist()
    return len(rows[0]) - int(nmod_mat(rows, prime).rank())


def root_of_minus_one(prime: int) -> int:
    return next(r for g in range(2, prime) if (r := pow(g, (prime - 1) // 4, prime)) * r % prime == prime - 1)


def zero_divisors() -> list[Terms]:
    """The signed two-term zero divisors e_i + s e_(8 + j) of A_4."""
    lefts = tables(16)
    found: list[Terms] = [
        ((i, 1), (8 + j, s))
        for i, j, s in product(range(1, 8), range(1, 8), (1, -1))
        if int(fmpz_mat((lefts[i] + s * lefts[8 + j]).tolist()).rank()) == 12
    ]
    require(len(found) == 84, f"{len(found)} two-term zero divisors")
    return found


def operator(lefts: list[Any], terms: Terms) -> Any:
    return sum(value * lefts[index] for index, value in terms)


def pair_item(item: tuple[int, tuple[Terms, ...], Terms]) -> dict[tuple[int, int, int, bool, bool, bool], int]:
    """Counts of (n_32, n_16(z), n_16(z'), z off im C_z', z' off im C_z, block formula) for one z and every z'."""
    prime, partners, z = item
    low, high, root = tables(16), np.stack(tables(32)), root_of_minus_one(prime)
    half, over_i = pow(2, -1, prime), pow(2 * root, -1, prime)

    def outside(matrix: Any, vector: Any) -> int:
        """1 when the vector lies outside the image of the pure block, 0 when it lies inside."""
        block = matrix[1:, 1:]
        return nullity_mod(block, prime) + 1 - nullity_mod(np.column_stack([block, vector[1:]]), prime)

    def coordinates(terms: Terms) -> Any:
        vector: Any = np.zeros(16, dtype=np.int64)
        for index, value in terms:
            vector[index] = value
        return vector

    counts: Counter[tuple[int, int, int, bool, bool, bool]] = Counter()
    a, x = operator(low, z), coordinates(z)
    n_z, rank_z = nullity_mod(a, prime), 15 - nullity_mod(a[1:, 1:], prime)
    for w in partners:
        b, y = operator(low, w), coordinates(w)
        p, q = (x + y) * half % prime, (x - y) * over_i % prime
        n_32 = nullity_mod(np.tensordot(np.concatenate([p, q]), high, axes=1), prime)
        rank_w = 15 - nullity_mod(b[1:, 1:], prime)
        out_z, out_w = outside(b, x), outside(a, y)
        formula = 32 - rank_z - rank_w - 2 * out_z - 2 * out_w
        counts[n_32, n_z, nullity_mod(b, prime), bool(out_z), bool(out_w), n_32 == formula] += 1
    return dict(counts)


def smith_item(item: tuple[tuple[Terms, ...], Terms]) -> list[tuple[int, int]]:
    """Rank and largest invariant factor over Z of C_z, then of [[0, -z^T], [z, C_z']] for every z'.

    A matrix whose invariant factors are powers of 2 has its rational rank over every field of characteristic other
    than 2, so these values decide the nullities and both border flags there.
    """
    partners, z = item
    low = tables(16)

    def form(matrix: Any) -> tuple[int, int]:
        smith = fmpz_mat([[int(v) for v in row] for row in matrix]).snf()
        factors = [abs(int(smith[k, k])) for k in range(len(matrix)) if smith[k, k] != 0]
        return len(factors), factors[-1]

    border: Any = np.zeros((16, 16), dtype=np.int64)
    for index, value in z:
        border[index, 0], border[0, index] = value, -value
    read = [form(operator(low, z)[1:, 1:])]
    for w in partners:
        matrix = border.copy()
        matrix[1:, 1:] = operator(low, w)[1:, 1:]
        read.append(form(matrix))
    return read


def w8_pairs() -> dict[str, Any]:
    points = zero_divisors()
    out: dict[str, Any] = {}
    for prime in PRIMES:
        total: Counter[tuple[int, int, int, bool, bool, bool]] = Counter()
        for part in ordered_map(pair_item, [(prime, tuple(points), z) for z in points], min_items=2):
            total.update(part)
        out[str(prime)] = [
            {
                "n_32": k[0],
                "n_16": [k[1], k[2]],
                "z_outside_im_c_z1": k[3],
                "z1_outside_im_c_z": k[4],
                "block_formula": k[5],
                "pairs": n,
            }
            for k, n in sorted(total.items())
        ]
    forms: Counter[tuple[tuple[int, ...], int]] = Counter()
    read = list(ordered_map(smith_item, [(tuple(points), z) for z in points], min_items=2))
    for i, j in product(range(len(points)), repeat=2):
        four = (read[i][1 + j], read[j][1 + i], read[i][0], read[j][0])
        forms[tuple(rank for rank, _top in four), max(top for _rank, top in four)] += 1
    out["integer_forms"] = [
        {"ranks": list(ranks), "largest_invariant_factor": top, "pairs": n} for (ranks, top), n in sorted(forms.items())
    ]
    witness = pair_item((PRIMES[0], (((1, 1), (10, 1)),), ((1, 1), (10, -1))))
    require(len(witness) == 1, "one reading at the witness")
    n_32, n_z, n_z1, out_z, out_z1, formula = next(iter(witness))
    out["witness"] = {
        "x": "e_1 + i e_26",
        "z": "e_1 - e_10",
        "z1": "e_1 + e_10",
        "n_32": n_32,
        "n_16": [n_z, n_z1],
        "z_outside_im_c_z1": out_z,
        "z1_outside_im_c_z": out_z1,
        "block_formula": formula,
    }
    return out


def pencil_item(item: tuple[int, Terms]) -> tuple[int, int, int]:
    """Level, kernel dimension of L_y and dimension of the span of the compressions K^T L_w K over the pure units w."""
    level, terms = item
    lefts = tables(1 << level)
    basis, dimension = fmpz_mat(operator(lefts, terms).tolist()).nullspace()
    frame: Any = np.array([[int(basis[r, c]) for c in range(int(dimension))] for r in range(1 << level)], dtype=object)
    forms = [(frame.T @ lefts[w].astype(object) @ frame).ravel().tolist() for w in range(1, 1 << level)]
    return level, int(dimension), int(fmpz_mat(forms).rank())


def pencils() -> dict[str, Any]:
    named = ordered_map(pencil_item, [(level, ((1, 1), (10, 1))) for level in (4, 5, 6, 7)], min_items=2)
    jobs = [(level, terms) for level in (4, 5) for terms in zero_divisors()]
    census = Counter(ordered_map(pencil_item, jobs, min_items=2))
    return {
        "e_1 + e_10": [{"level": n, "kernel": k, "pencil": d} for n, k, d in named],
        "two_term_zero_divisors": [
            {"level": n, "kernel": k, "pencil": d, "elements": count} for (n, k, d), count in sorted(census.items())
        ],
    }


def covariance(lefts: list[Any], frame: tuple[int, ...], kinds: tuple[str, ...]) -> int:
    """Dimension of the generators w of so(n, 1) with matrices X, Y such that X L_y + L_y Y = L_(w y) on the slice."""
    size, dimension = len(frame), lefts[0].shape[0]
    chosen = []
    for a, b in combinations(range(size), 2):
        moves_time = b == size - 1
        if ("boost" if moves_time else "rotation") in kinds:
            generator: Any = np.zeros((size, size), dtype=np.int64)
            generator[a, b], generator[b, a] = 1, 1 if moves_time else -1
            chosen.append(generator)
    eye: Any = np.eye(dimension, dtype=np.int64)
    rows = []
    for position, index in enumerate(frame):
        plain = np.hstack([np.kron(eye, lefts[index].T), np.kron(lefts[index], eye)])
        images = [sum(int(g[k, position]) * lefts[frame[k]] for k in range(size)) for g in chosen]
        rows.append(np.hstack([plain, *(-np.asarray(image).reshape(-1, 1) for image in images)]))
    system = np.vstack(rows)
    full = system.shape[1] - int(fmpz_mat(system.tolist()).rank())
    alone = system.shape[1] - len(chosen) - int(fmpz_mat(system[:, : -len(chosen)].tolist()).rank())
    return full - alone


def cone_counts(lefts: list[Any], prime: int) -> dict[str, dict[str, int]]:
    """Nullity, rank of the square and the count of slice points on the three cones over F_prime."""
    out: dict[str, Counter[str]] = {"r^2 = t^2": Counter(), "r^2 + t^2 = 0": Counter(), "r^2 = 0, t = 0": Counter()}
    root = root_of_minus_one(prime)
    for x, y in product(range(6), repeat=2):
        for name, sign in (("r^2 = t^2", 1), ("r^2 + t^2 = 0", -1)):
            t = envelope.square_root(sign * (x * x + y * y), prime)
            if t:
                m = (x * lefts[1] + y * lefts[3] + t * lefts[TIME]) % prime
                out[name][f"nullity {nullity_mod(m, prime)}, rank L^2 {16 - nullity_mod(m @ m % prime, prime)}"] += 1
    for x in range(1, 6):
        for s in (1, -1):
            m = (x * lefts[1] + s * root * x * lefts[3]) % prime
            square = 16 - nullity_mod(m @ m % prime, prime)
            out["r^2 = 0, t = 0"][f"nullity {nullity_mod(m, prime)}, rank L^2 {square}"] += 1
    return {name: dict(sorted(c.items())) for name, c in out.items()}


def generated(generators: list[Any]) -> list[Any]:
    """A basis over Q of the associative algebra that the matrices and the identity generate."""
    basis = [np.eye(generators[0].shape[0], dtype=np.int64)]
    frontier = list(basis)
    while frontier:
        new: list[Any] = []
        for m in frontier:
            for g in generators:
                if envelope.integer_rank([*basis, *new, g @ m]) > len(basis) + len(new):
                    new.append(g @ m)
        basis += new
        frontier = new
    return basis


def solutions(basis: list[Any], relations: list[tuple[Any, int]]) -> list[Any]:
    """The m in the span of the basis with m g + sign g m = 0 for each pair (g, sign)."""
    rows = np.vstack([np.array([(m @ g + sign * (g @ m)).ravel() for m in basis]).T for g, sign in relations])
    kernel, dimension = fmpz_mat(rows.tolist()).nullspace()
    return [sum(int(kernel[i, c]) * m for i, m in enumerate(basis)) for c in range(int(dimension))]


def primitive(matrix: Any) -> Any:
    """The matrix divided by the greatest common divisor of its entries."""
    return matrix // int(np.gcd.reduce(np.abs(matrix), axis=None))


def slice_at_sixteen() -> dict[str, Any]:
    exact = boost.left_tables(16)
    matrices = boost.defects(exact, TIME, SPACE)
    projector = matrices[1] * matrices[1] * matrices[3] * matrices[3]
    support = tuple(k for k in range(16) if projector[k, k] != 0)
    algebra = boost.boost_algebra(exact, TIME, SPACE, support)
    maps = boost.conjugate_maps(exact, TIME, SPACE, support)
    lefts = tables(16)
    spans = []
    for x, y, t in ((1, 0, 1), (1, 0, -1), (3, 4, 5), (5, 12, -13)):
        k = x * matrices[1] + y * matrices[3]
        columns = fmpz_mat([[int(t * (r == m) - k[r, m]) for m in support] for r in range(16)])
        full = x * exact[1] + y * exact[3] + t * exact[TIME]
        spans.append([int(columns.rank()), 16 - int(full.rank()), full * columns == fmpz_mat(16, len(support))])
    dets = [
        int((x * exact[1] + y * exact[3] + exact[TIME]).det()) == (x * x + y * y + 1) ** 4 * (x * x + y * y - 1) ** 4
        for x, y in product(range(-8, 9), repeat=2)
    ]
    generators = [lefts[1], lefts[3], lefts[TIME]]
    algebra_basis = generated(generators)
    commutant = envelope.commutant_basis(generators)
    eta: Any = np.diag([-1 if k in support else 1 for k in range(16)])
    units = [lefts[1], lefts[3], lefts[TIME] @ eta]
    eye: Any = np.eye(16, dtype=np.int64)
    center = solutions(algebra_basis, [(g, -1) for g in generators])
    centers = [primitive(m) for m in center if not np.array_equal(primitive(m) @ primitive(m), eye)]
    more = [primitive(m) for m in solutions(algebra_basis, [(u, 1) for u in units])]
    five = [*units, *(m for m in more if np.array_equal(m @ m, -eye))]
    monomials = []
    for mask in range(1 << len(five)):
        m: Any = eye.copy()
        for bit, unit in enumerate(five):
            m = m @ unit if (mask >> bit) & 1 else m
        monomials.append(m)
    traceless = [c * 16 - int(sum(c[i, i] for i in range(16))) * eye.astype(object) for c in commutant]
    gram = [[int(sum((x @ y)[i, i] for i in range(16))) for y in traceless] for x in traceless]
    return {
        "time": TIME,
        "space": list(SPACE),
        "support": list(support),
        "a5_614": {
            "maps": maps,
            "kernel_spans": spans,
        },
        "so_n_1_relations": algebra["triple_relations"],
        "lie_dimension": algebra["lie_dimension"]["dimension"],
        "common_kernel_dimension": algebra["common_kernel_dimension"],
        "a5_615": {
            "all": covariance(lefts, (*SPACE, TIME), ("rotation", "boost")),
            "rotations": covariance(lefts, (*SPACE, TIME), ("rotation",)),
            "boosts": covariance(lefts, (*SPACE, TIME), ("boost",)),
            "determinant_law_points": [sum(dets), len(dets)],
        },
        "a5_623": {str(p): cone_counts(lefts, p) for p in PRIMES},
        "a5_624": {
            "dimension": len(algebra_basis),
            "closed_under_transpose": envelope.integer_rank([*algebra_basis, *(m.T for m in algebra_basis)])
            == len(algebra_basis),
            "commutant_dimension": len(commutant),
            "commutant_trace_form_signature": list(envelope.signature(gram)),
            "spatial_commutant_dimension": len(envelope.commutant_basis([lefts[1], lefts[3]])),
            "all_imaginary_tables_commutant_dimension": len(envelope.commutant_basis(lefts[1:])),
            "center_dimension": len(center),
            "center_holds_a_root_of_minus_one": len(centers) == 1 and np.array_equal(centers[0] @ centers[0], -eye),
        },
        "a5_625": {
            "units": len(five),
            "units_anticommute": all(np.array_equal(u @ v, -(v @ u)) for u, v in combinations(five, 2)),
            "units_square_to_minus_one": all(np.array_equal(u @ u, -eye) for u in five),
            "monomial_rank": envelope.integer_rank(monomials),
            "monomials_in_algebra": envelope.integer_rank([*algebra_basis, *monomials]) == len(algebra_basis),
        },
    }


def common_support(matrices: dict[int, Any], space: tuple[int, ...], dimension: int) -> int:
    """The number of basis indices on which every defect of the space is nonzero."""
    supports = [{r for r in range(dimension) if any(matrices[a][r, c] != 0 for c in range(dimension))} for a in space]
    return len(set.intersection(*supports))


def adjoint_action(matrices: dict[int, Any], space: tuple[int, ...]) -> bool:
    """The three defects act on R^16 as two copies of the adjoint representation of so(3, 1) and a trivial part.

    With R_1 = [K_2, K_3] and its rotations, the Casimir operators are Q = sum K_a^2 - sum R_a^2 and C = sum K_a R_a.
    On the irreducible (j, k) of the complexified algebra Q is 2 (j (j + 1) + k (k + 1)) and C^2 is
    -(j (j + 1) - k (k + 1))^2, so Q = 4 and C^2 = -4 leave (1, 0) and (0, 1) alone. A real module holds both equally
    often, and one of each is the complexified adjoint representation. The vector representation has Q = 3 and C = 0.
    """
    k = [matrices[a] for a in space]
    rotations = [k[1] * k[2] - k[2] * k[1], k[2] * k[0] - k[0] * k[2], k[0] * k[1] - k[1] * k[0]]
    first = k[0] * k[0] + k[1] * k[1] + k[2] * k[2]
    first -= rotations[0] * rotations[0] + rotations[1] * rotations[1] + rotations[2] * rotations[2]
    second = k[0] * rotations[0] + k[1] * rotations[1] + k[2] * rotations[2]
    return int(first.rank()) == 12 and first * first == 4 * first and second * second == -1 * first


def star_item(
    item: tuple[int, int, tuple[int, ...]],
) -> tuple[dict[tuple[int, bool, bool], int], list[tuple[int, tuple[int, ...], bool, int]]]:
    """The counts and the exceptions of the sub-slices of the clean slice with one time axis."""
    dimension, k, sizes = item
    lefts, half = boost.left_tables(dimension), dimension // 2
    counts: Counter[tuple[int, bool, bool]] = Counter()
    exceptions = []
    clean = boost.tower_item((dimension, k))["clean"]
    for size in sizes:
        for space in combinations(clean, size):
            matrices = boost.defects(lefts, half + k, space)
            key = (boost.triple_failures(matrices, space)[1] == 0, boost.disjoint_stars(matrices, space))
            counts[size, *key] += 1
            if key[0] != key[1]:
                adjoint = dimension == 16 and adjoint_action(matrices, space)
                exceptions.append((half + k, space, adjoint, common_support(matrices, space, dimension)))
    return dict(counts), exceptions


def star_criterion(dimension: int, sizes: tuple[int, ...]) -> dict[str, Any]:
    """The so(n, 1) relations against disjoint stars on the sub-slices of every clean slice, by size of the space."""
    counts: Counter[tuple[int, bool, bool]] = Counter()
    exceptions = []
    for part, found in ordered_map(star_item, [(dimension, k, sizes) for k in range(1, dimension // 2)], min_items=2):
        counts.update(part)
        exceptions.extend(found)
    return {
        "dimension": dimension,
        "slices": [
            {"space": size, "relations": relations, "disjoint_stars": stars, "slices": n}
            for (size, relations, stars), n in sorted(counts.items())
        ],
        "exceptions": len(exceptions),
        "exceptions_with_adjoint_action": sum(adjoint for _time, _space, adjoint, _common in exceptions),
        "exceptions_common_support": sorted({common for _time, _space, _adjoint, common in exceptions}),
        "first_exception": [exceptions[0][0], list(exceptions[0][1])] if exceptions else None,
    }


def all_checks() -> dict[str, Any]:
    return {
        "w8_pairs": w8_pairs(),
        "pencils": pencils(),
        "slice_at_sixteen": slice_at_sixteen(),
        "star_criterion": [star_criterion(16, (2, 3, 4, 5, 6)), star_criterion(32, (3,))],
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, help="recompute and compare with a written record")
    args = parser.parse_args(argv)
    text = json.dumps(all_checks(), indent=1) + "\n"
    if args.check:
        require(args.check.read_text(encoding="utf-8") == text, "the record differs from its recomputation")
        print("record matches its recomputation")
        return 0
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
