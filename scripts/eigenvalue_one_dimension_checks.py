"""Exact dimensions of the eigenspace of eigenvalue 1 of M_a = L_a^T L_a / |a|^2 in A_5 and A_6.

For six sums a of four basis units of A_5 the script compares the characteristic polynomial of L_a^T L_a with a stated
one; the multiplicity of the root |a|^2 = 4 is dim Eig_1(a). It then applies two published constructions to the six
elements and lists the dimensions they reach in A_6, and it tests one composition of those constructions that fails.
Products come from gororoba_quantum/cd_core.py in integer arithmetic; characteristic polynomials come from python-flint.

Usage:
    "$PYTHON" scripts/eigenvalue_one_dimension_checks.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from flint import fmpz_mat, fmpz_poly

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_multiply_exact  # noqa: E402
from parallel import ordered_map  # noqa: E402

DIM = 32
# The indices of a = e_i + e_j + e_k + e_l and the factors (coefficients from degree 0, power) of the characteristic
# polynomial of L_a^T L_a.
WITNESSES: dict[tuple[int, ...], tuple[tuple[tuple[int, ...], int], ...]] = {
    (1, 2, 12, 25): (((0, 1), 4), ((-4, 1), 4), ((-2, 1), 8), ((56, -16, 1), 4), ((8, -8, 1), 4)),
    (1, 2, 3, 17): (((-4, 1), 8), ((8, -8, 1), 12)),
    (1, 2, 9, 24): (((0, 1), 4), ((-4, 1), 12), ((16, -12, 1), 4), ((4, -8, 1), 4)),
    (1, 2, 3, 9): (((-4, 1), 16), ((8, -8, 1), 8)),
    (1, 2, 3, 28): (((-4, 1), 24), ((4, -8, 1), 4)),
    (1, 2, 3, 4): (((-4, 1), 32),),
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def element(dim: int, terms: dict[int, int]) -> list[int]:
    return [terms.get(k, 0) for k in range(dim)]


def gram(a: list[int]) -> fmpz_mat:
    """L_a^T L_a, whose columns come from the products a e_q."""
    dim = len(a)
    rows = [[int(x) for x in cd_multiply_exact(dim, a, element(dim, {q: 1}))] for q in range(dim)]
    left = fmpz_mat(rows).transpose()
    return left.transpose() * left


def multiplicity(a: list[int], numerator: int, denominator: int = 1) -> int:
    """The dimension of the eigenspace of M_a for the eigenvalue numerator / denominator."""
    norm = sum(x * x for x in a)
    matrix = gram(a)
    for i in range(len(a)):
        matrix[i, i] = matrix[i, i] * denominator
        for j in range(len(a)):
            if i != j:
                matrix[i, j] = matrix[i, j] * denominator
        matrix[i, i] = matrix[i, i] - numerator * norm
    return len(a) - int(matrix.rank())


def expected(factors: tuple[tuple[tuple[int, ...], int], ...]) -> fmpz_poly:
    out = fmpz_poly([1])
    for coefficients, power in factors:
        out *= fmpz_poly(list(coefficients)) ** power
    return out


def witness(item: tuple[tuple[int, ...], tuple[tuple[tuple[int, ...], int], ...]]) -> int:
    """dim Eig_1 of one element of A_5, from the characteristic polynomial and from a rank."""
    indices, factors = item
    a = element(DIM, dict.fromkeys(indices, 1))
    require(gram(a).charpoly() == expected(factors), f"characteristic polynomial of {indices}")
    dimension = dict(factors)[(-4, 1)]
    require(multiplicity(a, 1) == dimension, f"rank of {indices}")
    return dimension


def witnesses() -> dict[str, int]:
    dimensions = ordered_map(witness, list(WITNESSES.items()), min_items=2)
    return {"+".join(f"e{i}" for i in w): d for w, d in zip(WITNESSES, dimensions, strict=True)}


def double(a: list[int], b: list[int]) -> list[int]:
    return [*a, *b]


def doubled(indices: tuple[int, ...]) -> tuple[int, int]:
    """dim Eig_1 of (a, 2a) and (a, i a) in A_6, i = e_16."""
    a = element(DIM, dict.fromkeys(indices, 1))
    dependent = multiplicity(double(a, [2 * x for x in a]), 1)
    require(dependent == 2 * multiplicity(a, 1), f"(a, 2a) from {indices}")
    rotated = multiplicity(double(a, [int(x) for x in cd_multiply_exact(DIM, element(DIM, {16: 1}), a)]), 1)
    require(rotated == 8 + multiplicity(a, 1, 2), f"(a, i a) from {indices}")
    return dependent, rotated


def level_six() -> dict[str, object]:
    """The dimensions of Eig_1 in A_6 that the two constructions reach from the six elements."""
    reached = {d for pair in ordered_map(doubled, list(WITNESSES), min_items=2) for d in pair}
    conjectured = [d for d in range(4, 65, 4) if d not in (52, 60)]
    return {"reached": sorted(reached), "not_reached": [d for d in conjectured if d not in reached]}


def failed_composition() -> dict[str, int]:
    """A zero divisor of A_4 with annihilator dimension 4, moved to eigenvalue 1/2 by adding 2 e_8, then doubled.

    The formula dim Eig_1(b, i b) = 8 + dim Eig_(1/2)(b) needs b orthogonal to span(e_0, e_8), and b is not.
    """
    b = element(16, {1: 1, 2: 1, 12: 1, 13: 1, 8: 2})
    zero_divisor = element(16, {1: 1, 2: 1, 12: 1, 13: 1})
    twofold = double(b, [int(x) for x in cd_multiply_exact(16, element(16, {8: 1}), b)])
    result = {
        "annihilator": multiplicity(zero_divisor, 0),
        "eig_half": multiplicity(b, 1, 2),
        "predicted": 8 + multiplicity(b, 1, 2),
        "eig_one_of_double": multiplicity(twofold, 1),
    }
    require(result == {"annihilator": 4, "eig_half": 4, "predicted": 12, "eig_one_of_double": 8}, str(result))
    return result


def all_checks() -> dict[str, object]:
    return {"witnesses": witnesses(), "level_six": level_six(), "failed_composition": failed_composition()}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    text = json.dumps(all_checks(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
