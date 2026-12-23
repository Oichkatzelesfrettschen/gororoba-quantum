"""The span of the matrices L_a^T L_a over all a in the Cayley-Dickson algebra A_n, class by class.

For distinct imaginary units the matrix L_i^T L_j + L_j^T L_i sends e_k to a multiple of e_(k xor m), m = i xor j, so
the span is the line of the identity plus one summand for each m. The script computes the rank of each summand by exact
integer arithmetic, compares it with the closed form 2^(t-1) - 1 for the top bit 2^t of m, and checks each step of the
induction that proves the closed form for every n: the rows of one doubling, the block form of the matrix of a class and
its nonzero determinant. Signs come from gororoba_quantum/cd_core.py; ranks and determinants from python-flint.

Usage:
    "$PYTHON" scripts/left_square_span.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import cache
from pathlib import Path

from flint import fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

RANK_LEVELS = range(3, 8)
PROOF_LEVELS = range(3, 7)
Table = list[list[int]]
Pair = tuple[int, int]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def sign_table(dim: int) -> Table:
    return [[cd_sign(dim, i, j) for j in range(dim)] for i in range(dim)]


def entry(s: Table, i: int, j: int, k: int, sign: int) -> int:
    """The coefficient of e_(i^j^k) in (L_i L_j + sign L_j L_i) e_k."""
    return s[j][k] * s[i][j ^ k] + sign * s[i][k] * s[j][i ^ k]


def row(s: Table, i: int, j: int) -> list[int]:
    return [entry(s, i, j, k, 1) for k in range(len(s))]


def oriented_pairs(s: Table, m: int) -> list[Pair]:
    """The pairs of imaginary units with e_i e_j = e_m, one for each {i, j}."""
    return [(i, i ^ m) if s[i][i ^ m] == 1 else (i ^ m, i) for i in range(1, len(s)) if i < i ^ m]


def predicted_rank(m: int) -> int:
    """2^(t-1) - 1 for the top bit 2^t of m when t >= 3 and m is no power of two, otherwise 0."""
    top = m.bit_length() - 1
    return 0 if top < 3 or m == 1 << top else (1 << (top - 1)) - 1


@cache
def shared_table(dim: int) -> Table:
    """The table that the classes of one process read; none of them writes it."""
    return sign_table(dim)


def class_rank(item: Pair) -> int:
    dim, m = item
    s = shared_table(dim)
    return int(fmpz_mat([row(s, i, j) for i, j in oriented_pairs(s, m)]).rank())


def span_dimension(n: int) -> int:
    dim = 1 << n
    ranks = ordered_map(class_rank, [(dim, m) for m in range(1, dim)])
    require(ranks == [predicted_rank(m) for m in range(1, dim)], f"class ranks at dimension {dim}")
    total = 1 + sum(ranks)
    require(6 * (total - n) == dim * dim - 9 * dim - 4, f"span dimension at {dim}")
    return total


def bordered(corner: Table, other: Table) -> Table:
    """The matrix [[corner, other, -1], [other, corner, -1], [-1, -1, 1]]."""
    upper = [[*a, *b, -1] for a, b in zip(corner, other, strict=True)]
    lower = [[*b, *a, -1] for a, b in zip(corner, other, strict=True)]
    return [*upper, *lower, [-1] * (2 * len(corner)) + [1]]


def block_form(half: Table, m: int) -> tuple[list[Pair], Table]:
    """Ordered pairs of class m in the double of the algebra with table half, and the predicted matrix of the class."""
    h = len(half)
    if m == h:
        return [(h + i, i) for i in range(1, h)], [[2 * (i == j) - 1 for j in range(1, h)] for i in range(1, h)]
    low = oriented_pairs(half, m % h)
    if m < h:
        block = [[entry(half, i, j, k, -1) // 2 for k, _ in low] for i, j in low]
        order = [*low, *((h + j, h + i) for i, j in low), (h, h + m)]
    else:
        block = [[1 if (i, j) == p else entry(half, i, j, p[0], 1) // 2 for p in low] for i, j in low]
        order = [*((h + j, i) for i, j in low), *((j, h + i) for i, j in low), (m - h, h)]
    return order, bordered(block, [[-x for x in line] for line in block])


def check_class(half: Table, s: Table, double: Table, m: int) -> None:
    """One class m of the algebra of dimension G with table s, and the classes m and G + m of its double."""
    g = len(s)
    order, predicted = block_form(half, m)
    where = f"class {m} at dimension {g}"
    require(sorted(map(sorted, order)) == sorted(map(sorted, oriented_pairs(s, m))), f"pairs of {where}")
    require(all(s[i][j] == 1 for i, j in order), f"orientation of {where}")
    matrix = [[entry(s, i, j, k, -1) // 2 for k, _ in order] for i, j in order]
    require(matrix == predicted, f"block form of {where}")
    minus = [[x - (a == b) for b, x in enumerate(line)] for a, line in enumerate(matrix)]
    require(int(fmpz_mat(minus).det()) != 0, f"determinant of {where}")
    for i, j in order:
        low = row(s, i, j)
        require(row(double, i, j) == low + low == row(double, g + i, g + j), f"stable rows of {where}")
        cross = [0 if k in (0, i, j, m) else entry(s, i, j, k, -1) for k in range(g)]
        require(row(double, i, g + j) == cross + [-x for x in cross], f"cross row of {where}")
        require(row(double, j, g + i) == [-x for x in row(double, i, g + j)], f"swapped row of {where}")
    for i, j in ((g, g + m), (m, g), (m, g + m)):
        require(not any(row(double, i, j)), f"zero row {i}, {j} of {where}")


def check_step(item: Pair) -> int:
    dim, m = item
    check_class(shared_table(dim // 2), shared_table(dim), shared_table(2 * dim), m)
    return 1


def proof_steps(n: int) -> int:
    """Check the induction from A_n to A_(n+1) on every class of A_n, and return the number of classes."""
    dim = 1 << n
    return sum(ordered_map(check_step, [(dim, m) for m in range(1, dim)]))


def record() -> dict[str, object]:
    return {
        "span_dimension": {str(1 << n): span_dimension(n) for n in RANK_LEVELS},
        "classes_checked_against_the_proof": {str(1 << n): proof_steps(n) for n in PROOF_LEVELS},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(record(), indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
