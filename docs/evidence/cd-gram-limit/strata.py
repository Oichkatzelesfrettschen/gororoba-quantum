"""Compare two-term nullity with normalized quartic trace on the transition paths."""

import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import sympy as sp
from flint import fmpz_mat

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402


def left(terms: dict[int, int]) -> fmpz_mat:
    matrix = fmpz_mat(32, 32)
    for i, coefficient in terms.items():
        for j in range(32):
            matrix[i ^ j, j] = coefficient * cd_sign(32, i, j)
    return matrix


def pair_nullity(item: tuple[int, int, int]) -> int:
    i, j, sign = item
    matrix = left({i: 1, j: sign})
    nullity = 32 - matrix.rank()
    gram = matrix.transpose() * matrix
    center = gram - 2 * fmpz_mat([[int(i == j) for i in range(32)] for j in range(32)])
    if center**3 != 4 * center or sum(t * t for t in gram.entries()) != 128 + 8 * nullity:
        raise ArithmeticError("two-term spectrum")
    return nullity


def census() -> dict[int, int]:
    items = [(i, j, sign) for i, j in combinations(range(1, 32), 2) for sign in (-1, 1)]
    counts = Counter(parallel.ordered_map(pair_nullity, items))
    if sum(k * n for k, n in counts.items()) != 2 * 30 * 28 * 24 // 8:
        raise ArithmeticError("nullity sum")
    return dict(sorted(counts.items()))


def paths() -> list[str]:
    s = sp.Symbol("s", real=True)
    a = left({1: 1, 10: 1})
    b = left({3: 1, 20: 1})
    lines = [(a, left({9: 1, 26: 1})), (a, b - a), (b, left({12: 1, 27: -1}))]
    result = []
    traces = []
    for (base, slope), cases in zip(lines, [{0: 8, 1: 4}, {0: 8, 1: 12}, {0: 12, -1: 16, 1: 16}], strict=True):
        for t, expected in cases.items():
            if 32 - (base + t * slope).rank() != expected:
                raise ArithmeticError("path nullity")
    for base, slope in lines:
        matrix = sp.Matrix(base.tolist()) + s * sp.Matrix(slope.tolist())
        gram = matrix.T * matrix
        norm = gram.trace() / 32
        trace = sp.factor((gram**2).trace() / norm**2)
        traces.append(trace)
        result.append(str(trace))
        for point in (-2, -1, 0, 1, 2):
            direct = base + point * slope
            square = direct.transpose() * direct
            expected = sum(int(v) ** 2 for v in square.entries())
            if trace.subs(s, point) * int(square[0, 0]) ** 2 != int(expected):
                raise ArithmeticError("quartic interpolation")
    if sp.factor(88 - traces[2] - 32 * (s**2 - 1) ** 2 / (1 + s**2) ** 2) != 0:
        raise ArithmeticError("quartic deficit")
    return result


def pencil_dimensions() -> tuple[int, int, int]:
    """Compress all imaginary generators to the nullity-eight junction."""
    frame = sp.Matrix.hstack(*sp.Matrix(left({1: 1, 10: 1}).tolist()).nullspace())
    project = (frame.T * frame).inv() * frame.T
    generators = [project * sp.Matrix(left({i: 1}).tolist()) * frame for i in range(1, 32)]

    def basis(items: list[sp.Matrix]) -> list[sp.Matrix]:
        pivots = sp.Matrix([list(a) for a in items]).T.rref()[1]
        return [items[i] for i in pivots]

    pencil = basis(generators)
    identity = sp.eye(frame.cols)
    constraints = sp.Matrix.vstack(
        *(sp.kronecker_product(a, identity) - sp.kronecker_product(identity, a.T) for a in pencil)
    )
    metric = frame.T * frame
    imaginary = [v.reshape(8, 8) for v in constraints.nullspace() if v.reshape(8, 8).trace() == 0]
    if len(imaginary) != 3:
        raise ArithmeticError("commutant basis")
    i, j, _ = imaginary
    if i * i != -identity or j * j != -identity or i * j != -j * i or len(basis([identity, i, j, i * j])) != 4:
        raise ArithmeticError("quaternion relations")
    for unit in (i, j, i * j):
        omega = metric * unit
        if omega.T != -omega or omega.det() == 0 or any(a.T * omega + omega * a != sp.zeros(8) for a in pencil):
            raise ArithmeticError("symplectic form")
    if any(a.T * metric + metric * a != sp.zeros(8) for a in pencil):
        raise ArithmeticError("metric skew")
    closure = pencil
    while True:
        expanded = basis(closure + [a * b - b * a for a, b in combinations(closure, 2)])
        if len(expanded) == len(closure):
            return len(pencil), constraints.cols - constraints.rank(), len(closure)
        closure = expanded
