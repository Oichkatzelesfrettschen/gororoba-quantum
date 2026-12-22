"""Exact checks of the maps d_b = P L_b (I - P) on a sedenion annihilator, for the archive verified-results note.

P is the orthogonal projector on K = ker L(e1 + e10), a space of dimension 4, L_b is left multiplication, and b runs
over K. The checks cover the Laplacian of d_b, its dependence on b, the transport of K by G2, the mixed anticommutator
of left multiplications, and the overflow emanation tables of dimension 32. Products come from
gororoba_quantum/cd_core.py in integer arithmetic; matrices are SymPy rationals.

Usage:
    "$PYTHON" scripts/annihilator_differential_checks.py [--out FILE]
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_multiply_exact  # noqa: E402
from parallel import ordered_map  # noqa: E402

DIM = 16
# An orthogonal basis of K, each vector of squared length 2.
KERNEL = ({4: 1, 15: -1}, {5: 1, 14: 1}, {6: 1, 13: -1}, {7: 1, 12: 1})


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def vector(dim: int, terms: dict[int, int]) -> list[int]:
    return [terms.get(k, 0) for k in range(dim)]


def left(terms: dict[int, int], dim: int = DIM) -> sp.Matrix:
    """The matrix of left multiplication by the element with the given integer coordinates."""
    a = vector(dim, terms)
    return sp.Matrix([cd_multiply_exact(dim, a, vector(dim, {q: 1})) for q in range(dim)]).T


def frame() -> sp.Matrix:
    return sp.Matrix([vector(DIM, k) for k in KERNEL]).T


def projector() -> sp.Matrix:
    k = frame()
    return k * k.T / 2


def differentials() -> list[sp.Matrix]:
    p = projector()
    return [p * left(k) * (sp.eye(DIM) - p) for k in KERNEL]


def laplacian() -> dict[str, object]:
    """d = d_b at the first basis vector: image K, homology of dimension 8 orthogonal to K, harmonic projector."""
    a, p, one = left({1: 1, 10: 1}), projector(), sp.eye(DIM)
    require((a * frame()).is_zero_matrix and a.rank() == 12, "K is not the kernel of L(e1 + e10)")
    d = differentials()[0]
    require((d * d).is_zero_matrix and d.rank() == 4 and p * d == d, "d does not map onto K with square 0")
    lap = d.T * d + d * d.T
    x = sp.Symbol("x")
    require(sp.expand(lap.charpoly(x).as_expr() - x**8 * (x - 2) ** 4 * (x - 4) ** 4) == 0, "Laplacian spectrum")
    harmonic = one - sp.Rational(3, 4) * lap + lap * lap / 8
    require(harmonic * harmonic == harmonic and (lap * harmonic).is_zero_matrix, "harmonic projector")
    require((harmonic * p).is_zero_matrix, "a harmonic vector meets K")
    return {"spectrum": {"0": 8, "2": 4, "4": 4}, "homology": int(harmonic.trace())}


def real_family() -> bool:
    """d_b^T d_b is |b|^2 times one matrix for every real b in K, by the ten coefficient identities of the square."""
    ds = differentials()
    base = ds[0].T * ds[0]
    for i, j in itertools.combinations_with_replacement(range(4), 2):
        cross = ds[i].T * ds[j] + ds[j].T * ds[i]
        require(cross == (2 * base if i == j else sp.zeros(DIM)), f"coefficient {i}, {j}")
    return True


def complex_family() -> str:
    """The eigenvalues of d_b^H d_b beside 12 zeros, for b = (k + exp(i t) k')/sqrt 2 and every orthogonal pair k, k'
    in K of squared length 2: the roots of x^2 - (6 +- 2 u s) x + 8 (1 - s^2), with s = sin t and u = w03 - w12.

    w_ij = a_i a'_j - a_j a'_i for the coordinates a, a' of k, k' in the basis KERNEL. By real_family
    d_b^H d_b = M + i s N(w), with N(w) skew and linear in w. The characteristic polynomial on the support of M is
    reduced modulo |w|^2 = 1 and the Pluecker relation, which are the equations of the orthonormal pairs.
    """
    ds = differentials()
    m = ds[0].T * ds[0]
    support = sp.Matrix.hstack(*ds[0].T.columnspace())
    require(support.cols == 4, "support of M")
    gram = (support.T * support).inv()

    def compress(a: sp.Matrix) -> sp.Matrix:
        small = gram * support.T * a * support
        require((a * support - support * small).is_zero_matrix, "the support of M is not invariant")
        return small

    w = sp.symbols("w01 w02 w03 w12 w13 w23")
    s, x = sp.symbols("s x")
    skew = sp.zeros(4)
    for symbol, (i, j) in zip(w, itertools.combinations(range(4), 2), strict=True):
        n = ds[i].T * ds[j]
        require((n + n.T).is_zero_matrix, "N is not skew")
        skew += symbol * compress(n)
    poly = (x * sp.eye(4) - compress(m) - sp.I * s * skew).det(method="berkowitz")
    w01, w02, w03, w12, w13, w23 = w
    u = w03 - w12
    law = (x**2 - (6 + 2 * u * s) * x + 8 * (1 - s**2)) * (x**2 - (6 - 2 * u * s) * x + 8 * (1 - s**2))
    pairs = sp.groebner([sum(t**2 for t in w) - 1, w01 * w23 - w02 * w13 + w03 * w12], *w, s, x, order="grevlex")
    require(pairs.reduce(sp.expand(poly - law))[1] == 0, "characteristic polynomial")
    return "roots of x^2 - (6 +- 2 u sin t) x + 8 cos(t)^2, u = w03 - w12"


def associator(p: list[int], q: list[int], r: list[int]) -> list[int | Fraction]:
    lhs = cd_multiply_exact(8, cd_multiply_exact(8, p, q), r)
    rhs = cd_multiply_exact(8, p, cd_multiply_exact(8, q, r))
    return [u - v for u, v in zip(lhs, rhs, strict=True)]


def anticommutator_cases(units: tuple[int, int]) -> int:
    """{L_x, L_(y e8)}(c, d) = ([x, conj d, y], [y, conj c, x]) at x = e_i, y = e_j on the 16 basis vectors."""
    i, j = units
    lx, ly = left({i: 1}), left({8 + j: 1})
    both = lx * ly + ly * lx
    x, y, zero = vector(8, {i: 1}), vector(8, {j: 1}), [0] * 8
    for k in range(DIM):
        unit = vector(8, {k % 8: 1 if k % 8 == 0 else -1})
        c, d = (unit, zero) if k < 8 else (zero, unit)
        require(list(both[:, k]) == associator(x, d, y) + associator(y, c, x), f"units {i}, {j} at basis vector {k}")
    return DIM


def mixed_anticommutator() -> int:
    """The number of cases checked, over all pairs of imaginary octonion units; bilinearity gives the general x, y."""
    return sum(ordered_map(anticommutator_cases, list(itertools.product(range(1, 8), repeat=2)), min_items=2))


def derivations() -> list[sp.Matrix]:
    """A basis of g2: the 8 x 8 matrices D with D(xy) = (Dx) y + x (Dy) that kill 1 and preserve the imaginary part."""
    signs = [[int(sum(cd_multiply_exact(8, vector(8, {p: 1}), vector(8, {q: 1})))) for q in range(8)] for p in range(8)]
    rows = []
    for p, q, k in itertools.product(range(1, 8), range(1, 8), range(8)):
        row = [0] * 64
        row[8 * k + (p ^ q)] += signs[p][q]
        row[8 * (k ^ q) + p] -= signs[k ^ q][q]
        row[8 * (k ^ p) + q] -= signs[p][k ^ p]
        rows.append(row)
    rows += [[int(t == 8 * r) for t in range(64)] for r in range(8)] + [
        [int(t == c) for t in range(64)] for c in range(8)
    ]
    return [sp.Matrix(8, 8, list(v)) for v in sp.Matrix(rows).nullspace()]


def transport() -> dict[str, int]:
    """The stabilizer su(2) of e1 and e2 in g2 acts on K; three fixed complex structures do not commute with it, and
    the projection connection on the orbit of K differs from the canonical one."""
    g2 = derivations()
    require(len(g2) == 14, "dimension of g2")

    def combine(kernel: list[sp.Matrix]) -> list[sp.Matrix]:
        return [sum((c * b for c, b in zip(v, g2, strict=True)), sp.zeros(8)) for v in kernel]

    stabilizer = combine(sp.Matrix([[b[r, c] for b in g2] for c in (1, 2) for r in range(8)]).nullspace())
    complement = combine(sp.Matrix([[(s.T * b).trace() for b in g2] for s in stabilizer]).nullspace())
    require((len(stabilizer), len(complement)) == (3, 11), "splitting of g2")
    k = frame()

    def on_kernel(m: sp.Matrix) -> sp.Matrix:
        return k.T * sp.diag(m, m) * k / 2

    for m in stabilizer:
        require((sp.diag(m, m) * k - k * on_kernel(m)).is_zero_matrix, "the stabilizer moves K")
    i0 = sp.Matrix([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]])
    j0 = sp.Matrix([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]])
    structures = (i0, j0, i0 * j0)
    require(all(t * t == -sp.eye(4) for t in structures), "complex structures")
    moved = sum(any(on_kernel(m) * t != t * on_kernel(m) for m in stabilizer) for t in structures)
    require(moved == 3, f"{moved} of 3 structures move")
    vertical = sum(not on_kernel(m).is_zero_matrix for m in complement)
    require(vertical > 0, "the projection connection is the canonical one")
    return {"structures moved": moved}


def filled_cells(s: int) -> int:
    """Ordered pairs of distinct assessor planes of strut constant s in dimension 32 with a zero product."""
    planes = [(a, a ^ (16 + s)) for a in range(1, 16) if a != s]
    return sum(
        any(
            not any(cd_multiply_exact(32, vector(32, {a: 1, b: u}), vector(32, {c: 1, d: v})))
            for u, v in itertools.product((1, -1), repeat=2)
        )
        for (a, b), (c, d) in itertools.permutations(planes, 2)
        if a ^ c == b ^ d
    )


def overflow_octahedra() -> int:
    """The emanation tables of dimension 32 with strut constant 9 to 15 hold 72 cells, that is 3 octahedra, each."""
    cells = ordered_map(filled_cells, list(range(9, 16)), min_items=2)
    require(cells == [72] * 7, f"cells {cells}")
    return sum(cells) // 24


def all_checks() -> dict[str, object]:
    return {
        "laplacian": laplacian(),
        "real_family": real_family(),
        "complex_family": complex_family(),
        "mixed_anticommutator_cases": mixed_anticommutator(),
        "transport": transport(),
        "overflow_octahedra": overflow_octahedra(),
    }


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
