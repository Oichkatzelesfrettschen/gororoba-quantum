"""Record of the zero divisors whose compressions L_w always have a repeated root in s.

Claim. docs/evidence/cd-repeated-roots/predictions.md states R1 to R5 with their falsifiers, committed before this
producer. For a zero divisor y of A_n with kernel K of dimension k, the compression C_w of L_w to K has characteristic
polynomial s(x^2)^2, and D_y(w) is the discriminant of s. README.md of that directory proves that D_y vanishes
identically at no zero divisor of A_5, and that at nullity 8 of any level it does so exactly when the complex space M(y)
of the compressions is 0, or is a line spanned by a multiple of a unitary matrix. The record evaluates the inputs of the
first proof at one point of each of the twelve orbits of nullity at least 8, and replays the second statement and the
doubling rule on four-term points of A_5, A_6 and A_7.

Arithmetic. Python integers and python-flint fmpz_mat, fmpq_mat, fmpq_poly and fmpz_mpoly: every rank, characteristic
polynomial, leading form and factorization is exact. Bilinear forms of the units are summed in numpy int64 under a
bound that excludes overflow. A rank or a gcd modulo one prime serves as a one-sided test only. Points that differ by a
sign character, an automorphism, are read once with the size of their class. No random draw enters.

    "$PYTHON" -B -W error scripts/cd_repeated_roots.py --out PATH
    "$PYTHON" -B -W error scripts/cd_repeated_roots.py --check PATH
    "$PYTHON" -B -W error scripts/cd_repeated_roots.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import math
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpq, fmpq_mat, fmpq_poly, fmpz_mat, nmod_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "a5-strata-regularity"))

import a5_kernel_branching as branching  # noqa: E402
import strata_regularity as strata  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

Operand = branching.Operand
Vector = tuple[int, ...]
require = branching.require

ORBITS = tuple(strata.DIMS)
ORDERS = {name: 2 for name in ("W8", "Ehat", "Xp", "Xm")} | {name: 3 for name in ("Iso", "B9", "V", "VB", "Vap", "Vam")}
ORDERS |= {name: 4 for name in ("Np", "Nm")}
"""R1: the order of vanishing of Q G at the representative of each orbit."""
SPLIT_DIRECTIONS: tuple[tuple[Vector, Vector], ...] = (
    (tuple(range(1, 16)), (0,) * 15),
    (tuple(j * j - 7 for j in range(1, 16)), tuple(3 - j for j in range(1, 16))),
    ((2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47), (1, -1, 2, 0, 3, 1, -2, 5, 0, 1, 4, -3, 2, 1, 6)),
    ((0, 1, 0, 0, 2, 0, 1, 1, 0, 3, 0, 0, 1, 0, 0), (1, 0, 0, 2, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 5)),
    ((3, -1, 4, 1, -5, 9, 2, -6, 5, 3, -5, 8, 9, -7, 9), (2, 7, -1, 8, 2, -8, 1, 8, -2, 8, 4, 5, -9, 0, 4)),
    ((1, 4, -1, 4, 2, 1, -3, 5, 6, 2, 3, -7, 3, 0, 9), (5, 0, 4, 8, -8, 0, 1, 6, 8, -8, 7, 2, 4, 2, -9)),
    ((-6, 1, 8, 0, 3, -3, 9, 8, -8, 7, 4, 9, 8, 9, 4), (8, -4, 8, 2, 0, 4, -5, 8, 6, 8, -3, 4, 3, 6, 5)),
)
"""R2: the directions a + i b in split coordinates, as pairs (a, b)."""
A7_BOXES = {"k11_box": branching.A7_B, "k14_box": branching.A7_WIDE_B}
PRIME = 2147483629
"""A prime below 2^31 for the one-sided shortcuts: a rank modulo PRIME bounds the rank over Q from below."""
SOURCES = (
    "docs/evidence/a5-rank-strata-equations/rederive_strata_equations.py",
    "docs/evidence/a5-strata-regularity/strata_regularity.py",
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/a5_kernel_branching.py",
    "scripts/cd_repeated_roots.py",
)


@functools.lru_cache(maxsize=4)
def signs(n: int) -> np.ndarray:
    """The table of cd_sign(2^n, p, q) as int64, row p, column q."""
    dim = 1 << n
    return np.array([[cd_core.cd_sign(dim, p, q) for q in range(dim)] for p in range(dim)], dtype=np.int64)


def operator(n: int, operand: Operand) -> np.ndarray:
    """The integer matrix of L_y, row r, column q: (L_y)_(p xor q, q) += c_p sign(p, q)."""
    dim = 1 << n
    index = np.arange(dim)
    matrix = np.zeros((dim, dim), dtype=np.int64)
    for p, c in operand:
        matrix[p ^ index, index] += c * signs(n)[p]
    return matrix


def nullity_at_least_eight(n: int, operand: Operand) -> bool:
    """Whether dim ker L_y >= 8. A nullity below 8 modulo PRIME settles it, since reduction only lowers the rank."""
    matrix = operator(n, operand)
    if (1 << n) - int(nmod_mat(fmpz_mat(matrix.tolist()), PRIME).rank()) < 8:
        return False
    return (1 << n) - int(fmpz_mat(matrix.tolist()).rank()) >= 8


def primitive_kernel(matrix: np.ndarray) -> np.ndarray:
    """An integer basis of the kernel, one primitive vector per column."""
    space, nullity = fmpz_mat(matrix.tolist()).nullspace()
    columns = []
    for j in range(nullity):
        column = [int(space[i, j]) for i in range(matrix.shape[0])]
        divisor = math.gcd(*column)
        columns.append([entry // divisor for entry in column])
    frame = np.array(columns, dtype=np.int64).reshape(nullity, matrix.shape[0]).T
    require(nullity == 0 or int(np.abs(frame).max()) < 1 << 20, "the kernel basis stays below 2^20")
    return frame


def unit_forms(n: int, frame: np.ndarray) -> np.ndarray:
    """The forms F^T L_(e_u) F for u = 0 to 2^n - 1; the entries stay below 2^7 2^40, inside int64."""
    dim = 1 << n
    index = np.arange(dim)
    return np.stack([frame[index ^ u].T @ (signs(n)[u][:, None] * frame) for u in range(dim)])


class Pencil:
    """The kernel of L_y with the compressions of all units, in one integer basis of the kernel."""

    def __init__(self, n: int, operand: Operand) -> None:
        self.n = n
        self.frame = primitive_kernel(operator(n, operand))
        self.k = self.frame.shape[1]
        self.forms = unit_forms(n, self.frame)
        self.gram = fmpz_mat((self.frame.T @ self.frame).tolist())

    @functools.cached_property
    def gram_inverse(self) -> fmpq_mat:
        return fmpq_mat(self.gram).inv()

    def form(self, w: dict[int, int]) -> fmpz_mat:
        """F^T L_w F for the kernel basis F."""
        total = np.zeros((self.k, self.k), dtype=object)
        for u, c in w.items():
            total = total + c * self.forms[u].astype(object)
        return fmpz_mat(total.tolist())

    def compression(self, w: dict[int, int]) -> fmpq_mat:
        return self.gram_inverse * fmpq_mat(self.form(w))

    def root(self, w: dict[int, int]) -> fmpq_poly:
        """s with charpoly C_w = s(x^2)^2."""
        s = branching.square_root_form(self.compression(w).charpoly())
        if s is None or s.degree() != self.k // 4:
            raise RuntimeError("charpoly C_w = s(x^2)^2 with deg s = k/4")
        return s

    def space_dimension(self) -> int:
        """dim_C M(y): half the real rank of the compressions of the units other than e_0 and e_h."""
        h = 1 << (self.n - 1)
        rows = [self.forms[u].reshape(-1).tolist() for u in range(1, 1 << self.n) if u != h]
        rank = int(fmpz_mat(rows).rank())
        require(rank % 2 == 0, "the real rank of the compressions is even")
        return rank // 2

    def conformal(self) -> bool:
        """Whether C_u^2 is scalar for the first unit u outside {0, h} with C_u != 0."""
        h = 1 << (self.n - 1)
        for u in range(1, 1 << self.n):
            if u != h and self.forms[u].any():
                square = self.compression({u: 1}) ** 2
                identity = fmpq_mat(self.k, self.k, [int(i == j) for i in range(self.k) for j in range(self.k)])
                return bool(square == square[0, 0] * identity)
        return False

    def criterion(self) -> bool:
        """At k = 8: M(y) = 0, or a line whose members have scalar squares."""
        dimension = self.space_dimension()
        return dimension == 0 or (dimension == 1 and self.conformal())

    def central_multiplicity(self) -> int:
        """The multiplicity of -w_h^2 as a root of s at w1: a quarter of the real nullity of C_(w1 - w_h e_h)."""
        w = dict(branching.operand_w(self.n, "w1"))
        del w[1 << (self.n - 1)]
        nullity = self.k - int(self.compression(w).rank())
        require(nullity % 4 == 0, "the nullity of the compression is a multiple of 4")
        return nullity // 4

    def complex_basis(self) -> list[int]:
        """Units u < h whose compressions form a complex basis of M(y); e_(h + u) gives the multiple by i."""
        h = 1 << (self.n - 1)
        basis: list[int] = []
        rows: list[list[int]] = []
        for u in range(1, h):
            trial = [*rows, *(self.forms[v].reshape(-1).tolist() for v in (u, h + u))]
            if int(fmpz_mat(trial).rank()) == len(trial):
                basis, rows = [*basis, u], trial
        require(len(basis) == self.space_dimension(), "the chosen units span M(y)")
        return basis

    def rank_certificate(self, rank: int) -> tuple[bool, int]:
        """Whether every member of M(y) has complex rank at most the given even rank, with the number of points read.

        The Pfaffian minors of order rank + 2 are homogeneous of degree d = rank/2 + 1 in the coordinates of a complex
        basis, and such a polynomial is 0 once it vanishes at the non-negative integer points of coordinate sum d."""
        degree = rank // 2 + 1
        points = list(itertools.combinations_with_replacement(self.complex_basis(), degree))
        forms = self.forms.astype(object)
        holds = all(int(fmpz_mat(sum(forms[u] for u in point).tolist()).rank()) <= 2 * rank for point in points)
        return holds, len(points)

    def repeated_root_is_central(self) -> bool:
        """Whether -w_h^2 is the only repeated root of s for both w1 and w2: gcd(s, s') is a power of t + w_h^2."""
        for kind in ("w1", "w2"):
            w = dict(branching.operand_w(self.n, kind))
            s = self.root(w)
            common = s.gcd(s.derivative())
            degree = int(common.degree())
            if degree < 1 or common != fmpq_poly([w[1 << (self.n - 1)] ** 2, 1]) ** degree:
                return False
        return True

    def repeated(self) -> bool:
        """Whether s has a repeated root for both w1 and w2."""
        kinds = (dict(branching.operand_w(self.n, kind)) for kind in ("w1", "w2"))
        return all(not self.squarefree_modulo_prime(w) and not branching.squarefree(self.root(w)) for w in kinds)

    def squarefree_modulo_prime(self, w: dict[int, int]) -> bool:
        """A sufficient test: charpoly C_w = s(x^2)^2 has k/2 distinct roots modulo PRIME. Distinct roots modulo PRIME
        lift to distinct roots over Q, and k/2 = 2 deg s of them make s squarefree."""
        gram = nmod_mat(self.gram, PRIME)
        if int(gram.rank()) < self.k:
            return False
        poly = (gram.inv() * nmod_mat(self.form(w), PRIME)).charpoly()
        return bool(self.k - poly.gcd(poly.derivative()).degree() == self.k // 2)


# ---------------------------------------------------------------------------------------------------------------
# The twelve orbits of nullity at least 8 in A_5


def real_vector(split: Vector) -> list[Fraction]:
    """The element y of A_5 with split coordinates z', a rational vector."""
    return [Fraction(x) for x in strata.eq.y_from_split([Fraction(x) for x in split])]


def direction(a: Vector, b: Vector) -> list[Fraction]:
    """The element with split coordinates a + i b: multiplication by i carries (p, q) to (-q, p)."""
    first, second = real_vector(a), real_vector(b)
    turned = [-x for x in second[16:]] + second[:16]
    return [x + y for x, y in zip(first, turned, strict=True)]


def as_operand(vector: list[Fraction]) -> tuple[Operand, int]:
    """The vector scaled to integers, with the scale."""
    scale = math.lcm(*(x.denominator for x in vector))
    return tuple((u, int(x * scale)) for u, x in enumerate(vector) if x), scale


def lowest_form(poly: Any, point: Vector) -> Any:
    """The nonzero homogeneous part of least degree of poly(point + x)."""
    context = poly.context()
    shifted = poly.compose(*(x + c for x, c in zip(context.gens(), point, strict=True)))
    order = min(sum(exponent) for exponent in shifted.to_dict())
    return context.from_dict({e: c for e, c in shifted.to_dict().items() if sum(e) == order})


def value_at(form: Any, a: Vector, b: Vector) -> tuple[int, int]:
    """The value of an integer form at a + i b, as a pair of integers."""
    real, imaginary = 0, 0
    for exponent, coefficient in form.to_dict().items():
        x, y = int(coefficient), 0
        for power, p, q in zip(exponent, a, b, strict=True):
            for _ in range(int(power)):
                x, y = x * p - y * q, x * q + y * p
        real, imaginary = real + x, imaginary + y
    return real, imaginary


def squarefree_form(form: Any) -> bool:
    """Whether an integer form has no repeated irreducible factor, over Q and so over C."""
    _content, factors = form.factor()
    return all(int(exponent) == 1 for _factor, exponent in factors)


def orbit_item(name: str) -> dict[str, Any]:
    """R1 and R2 at the representative of one orbit."""
    point = tuple(strata.REPS[name])
    ideals = strata.closure_ideals()
    leading = [lowest_form(ideals[key][0], point) for key in ("VQ", "VG")]
    form = leading[0] * leading[1]
    _content, factors = form.factor()
    operand, _scale = as_operand(real_vector(point))
    pencil = Pencil(5, operand)
    ratios = set()
    constant_terms = []
    form_zeros = []
    squarefree = []
    for a, b in SPLIT_DIRECTIONS:
        w, scale = as_operand(direction(a, b))
        require(all(u not in (0, 16) for u, _c in w), "the direction is orthogonal to e_0 and e_16")
        s = pencil.root(dict(w))
        constant = fmpq(s[0]) / fmpq(scale) ** (2 * s.degree())
        constant_terms.append(constant)
        squarefree.append(branching.squarefree(s))
        x, y = value_at(form, a, b)
        form_zeros.append(x == y == 0)
        if x or y:
            ratios.add(constant / fmpq(x * x + y * y))
    return {
        "nullity": pencil.k,
        "orders": [int(f.total_degree()) for f in leading],
        "order": int(form.total_degree()),
        "factor_degrees": sorted([int(f.total_degree()), int(e)] for f, e in factors),
        "leading_form_squarefree": squarefree_form(form),
        "space_dimension": pencil.space_dimension(),
        "constant_terms_zero": [c == 0 for c in constant_terms],
        "leading_form_zero": form_zeros,
        "ratios": sorted(str(r) for r in ratios),
        "squarefree": squarefree,
    }


# ---------------------------------------------------------------------------------------------------------------
# Four-term points


def quadric_values(operand: Operand) -> tuple[bool, bool]:
    """Whether Q and G vanish at y = (p, q): z = p + i q, u = z_1..z_7, mu = z_8, v = z_9..z_15,
    Q = u.u + mu^2 + v.v and G = Q^2 - 4 (u.u v.v - (u.v)^2)."""
    entries = dict(operand)
    z = [(entries.get(j, 0), entries.get(16 + j, 0)) for j in range(16)]

    def dot(x: list[tuple[int, int]], y: list[tuple[int, int]]) -> tuple[int, int]:
        pairs = list(zip(x, y, strict=True))
        return sum(a * c - b * d for (a, b), (c, d) in pairs), sum(a * d + b * c for (a, b), (c, d) in pairs)

    def times(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
        return dot([x], [y])

    u, mu, v = z[1:8], z[8:9], z[9:16]
    uu, vv, uv, mm = dot(u, u), dot(v, v), dot(u, v), dot(mu, mu)
    q = (uu[0] + vv[0] + mm[0], uu[1] + vv[1] + mm[1])
    qq, product, square = times(q, q), times(uu, vv), times(uv, uv)
    g = tuple(qq[i] - 4 * (product[i] - square[i]) for i in (0, 1))
    return q == (0, 0), g == (0, 0)


def sign_classes(a: int, b: int, c: int) -> list[tuple[Operand, int]]:
    """One point e_1 +- e_a +- e_b +- e_c per class of the sign characters, with the size of its class.

    For a character chi of the index group, e_p -> chi(p) e_p is an automorphism of A_n, and y and -y have one kernel,
    so the points with signs (s, t, r) and (s chi(1 ^ a), t chi(1 ^ b), r chi(1 ^ c)) agree in the nullity, in dim M(y)
    and in whether D_y vanishes identically. The indices 1 ^ a, 1 ^ b, 1 ^ c are distinct and nonzero, so they are
    independent, with one class of 8, unless their sum 1 ^ a ^ b ^ c is 0, with two classes of 4 told apart by s t r."""
    if 1 ^ a ^ b ^ c:
        return [(((1, 1), (a, 1), (b, 1), (c, 1)), 8)]
    return [(((1, 1), (a, s), (b, 1), (c, 1)), 4) for s in (1, -1)]


def four_term_classes(n: int, second: int) -> list[tuple[Operand, int]]:
    """The classes of the points e_1 +- e_second +- e_b +- e_c with second < b < c < 2^n."""
    pairs = itertools.combinations(range(second + 1, 1 << n), 2)
    return [item for b, c in pairs for item in sign_classes(second, b, c)]


def nullity_four_item(second: int) -> dict[str, Any]:
    """R3 and R5 for n = 5: the nullity-4 points e_1 +- e_second +- e_b +- e_c of A_5 and their doubles in A_6."""
    points: Counter[str] = Counter()
    doubles: Counter[str] = Counter()
    for point, weight in four_term_classes(5, second):
        if branching.nullity(5, point) != 4:
            continue
        dimension = Pencil(5, point).space_dimension()
        q_zero, g_zero = quadric_values(point)
        points[f"dim {dimension}, Q {'=' if q_zero else '!='} 0, G {'=' if g_zero else '!='} 0"] += weight
        doubles[double_key(6, point, dimension)] += weight
    return {"points": dict(points), "doubles": dict(doubles)}


def double_key(n: int, point: Operand, below: int) -> str:
    """The reading of one double (a, 0) in A_n: k, dim M(a), dim M, the criterion and the repeated root."""
    pencil = Pencil(n, point)
    return (
        f"k {pencil.k}, dim M(a) {below}, dim M {pencil.space_dimension()}, "
        f"criterion {pencil.criterion()}, repeated {pencil.repeated()}"
    )


def a6_double_item(b: int) -> dict[str, int]:
    """R5 for n = 6: the nullity-4 points e_1 +- e_2 +- e_b +- e_c of A_6 and their doubles in A_7."""
    tally: Counter[str] = Counter()
    for c in range(b + 1, 64):
        for point, weight in sign_classes(2, b, c):
            if branching.nullity(6, point) == 4:
                tally[double_key(7, point, Pencil(6, point).space_dimension())] += weight
    return dict(tally)


def root_key(n: int, point: Operand) -> str:
    """The reading of one zero divisor of nullity k >= 8: the criterion at k = 8, the rank certificate above it."""
    pencil = Pencil(n, point)
    repeated = pencil.repeated()
    if pencil.k == 8:
        return f"k 8, dim M {pencil.space_dimension()}, criterion {pencil.criterion()}, repeated {repeated}"
    if not repeated:
        return f"k {pencil.k}, repeated False"
    multiplicity = pencil.central_multiplicity()
    if multiplicity < 2:
        # Rank at most k/2 - 2 leaves -w_h^2 a simple root or none, so the bound says nothing about a repeated root.
        return f"k {pencil.k}, dim M {pencil.space_dimension()}, repeated True, no certificate"
    require(pencil.repeated_root_is_central(), "R6, R7: no repeated root but -w_h^2 at a certified point")
    rank = pencil.k // 2 - 2 * multiplicity
    holds, count = pencil.rank_certificate(rank)
    return (
        f"k {pencil.k}, dim M {pencil.space_dimension()}, repeated True, central multiplicity {multiplicity}, "
        f"rank at most {rank} {holds} on {count} points"
    )


def a6_item(second: int) -> dict[str, int]:
    """R6: every four-term point e_1 +- e_second +- e_b +- e_c of A_6 with nullity at least 8."""
    tally: Counter[str] = Counter()
    for point, weight in four_term_classes(6, second):
        if nullity_at_least_eight(6, point):
            tally[root_key(6, point)] += weight
    return dict(tally)


def a7_item(b: int) -> dict[str, int]:
    """R4 and R7: the points e_1 +- e_2 +- e_b +- e_c of A_7 with 64 < c < 128 and nullity at least 8."""
    tally: Counter[str] = Counter()
    for c in range(65, 128):
        for point, weight in sign_classes(2, b, c):
            if nullity_at_least_eight(7, point):
                tally[root_key(7, point)] += weight
    return dict(tally)


def merged(chunks: list[dict[str, int]]) -> dict[str, int]:
    total: Counter[str] = Counter()
    for chunk in chunks:
        total.update(chunk)
    return dict(total)


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def build_result() -> dict[str, Any]:
    orbits = parallel.ordered_map(orbit_item, list(ORBITS), 1)
    a5 = parallel.ordered_map(nullity_four_item, list(range(2, 30)), 1)
    a6 = parallel.ordered_map(a6_double_item, list(range(3, 63)), 1)
    boxes = {name: merged(parallel.ordered_map(a7_item, list(values), 1)) for name, values in A7_BOXES.items()}
    return {
        "a5_nullity_four": merged([chunk["points"] for chunk in a5]),
        "a6_four_term": merged(parallel.ordered_map(a6_item, list(range(2, 62)), 1)),
        "a7_boxes": boxes,
        "doubles_a5_in_a6": merged([chunk["doubles"] for chunk in a5]),
        "doubles_a6_in_a7": merged(a6),
        "orbits": dict(zip(ORBITS, orbits, strict=True)),
        "sources": sources(),
    }


ORBIT_ROWS: dict[str, tuple[list[int], list[list[int]], int, list[str]]] = {
    "W8": ([0, 2], [[2, 1]], 3, ["1/64"]),
    "Ehat": ([1, 1], [[1, 1], [1, 1]], 4, ["1/192000"]),
    "Xp": ([1, 1], [[1, 1], [1, 1]], 4, ["1/512"]),
    "Xm": ([1, 1], [[1, 1], [1, 1]], 4, ["1/512"]),
    "Iso": ([1, 2], [[1, 1], [1, 1], [1, 1]], 3, ["0"]),
    "B9": ([1, 2], [[1, 1], [1, 1], [1, 1]], 6, ["3/6316544"]),
    "VB": ([1, 2], [[1, 1], [1, 1], [1, 1]], 4, ["1/64"]),
    "V": ([1, 2], [[1, 1], [2, 1]], 7, ["1/1000000"]),
    "Vap": ([1, 2], [[1, 1], [2, 1]], 7, ["1/64"]),
    "Vam": ([1, 2], [[1, 1], [2, 1]], 7, ["1/64"]),
    "Np": ([1, 3], [[1, 1], [3, 1]], 9, ["1/128"]),
    "Nm": ([1, 3], [[1, 1], [3, 1]], 9, ["1/128"]),
}
"""(orders of Q and G, degrees and exponents of the factors of the leading form, dim M, ratio) by orbit."""
FORM_ZEROS = {"B9": (0, 3), "Iso": (0,), "Np": (0, 3), "VB": (0, 3), "Vap": (3,), "Xp": (0, 2)}
"""The directions of SPLIT_DIRECTIONS at which the leading form is 0, for the orbits that have one."""
A5_NULLITY_FOUR = {"dim 0, Q = 0, G = 0": 1344, "dim 1, Q != 0, G = 0": 2016, "dim 1, Q = 0, G != 0": 5208}
A6_NULLITY_EIGHT = {
    "k 8, dim M 0, criterion True, repeated True": 2688,
    "k 8, dim M 1, criterion True, repeated True": 1344,
    "k 8, dim M 1, criterion False, repeated False": 4032,
    "k 8, dim M 2, criterion False, repeated False": 9264,
    "k 8, dim M 3, criterion False, repeated False": 42888,
    "k 8, dim M 4, criterion False, repeated False": 1680,
}
A6_CERTIFIED = {(12, 3, 2, 2, 6): 1344, (12, 4, 2, 2, 10): 384, (12, 5, 2, 2, 15): 960, (16, 7, 3, 2, 28): 864}
A6_CERTIFIED |= {(20, 9, 2, 6, 495): 864}
"""(k, dim M, multiplicity of -w_h^2, rank bound, lattice points): the points of A_6 with a rank certificate."""
A7_CERTIFIED = {
    "k11_box": {(16, 0, 4, 0, 0): 64, (16, 3, 2, 4, 10): 64},
    "k14_box": {(16, 1, 3, 2, 1): 64},
}
A7_NULLITY_EIGHT = {
    "k11_box": {
        "k 8, dim M 2, criterion False, repeated False": 96,
        "k 8, dim M 3, criterion False, repeated False": 96,
    },
    "k14_box": {"k 8, dim M 3, criterion False, repeated False": 448},
}
DOUBLE_ZERO = "k 8, dim M(a) 0, dim M 1, criterion True, repeated True"
DOUBLE_LINE = "k 8, dim M(a) 1, dim M 3, criterion False, repeated False"


def certified_key(row: tuple[int, int, int, int, int]) -> str:
    k, dimension, multiplicity, rank, count = row
    return (
        f"k {k}, dim M {dimension}, repeated True, central multiplicity {multiplicity}, "
        f"rank at most {rank} True on {count} points"
    )


def nullity_totals(tally: dict[str, int]) -> dict[int, int]:
    """The points of a tally by nullity, the number after the leading k."""
    totals: Counter[int] = Counter()
    for key, count in tally.items():
        totals[int(key.split(",")[0].removeprefix("k "))] += count
    return dict(totals)


def check_tally(
    tally: dict[str, int], eight: dict[str, int], certified: dict[Any, int], expected: dict[int, int]
) -> None:
    """Every point of nullity 8 is under its criterion, every repeated root above it under a certificate, and the points
    by nullity agree with the census of the kernel-branching record."""
    require({key: n for key, n in tally.items() if key.startswith("k 8,")} == eight, "R4, R6: the nullity-8 points")
    repeated = {key: n for key, n in tally.items() if "repeated True" in key and not key.startswith("k 8,")}
    require(repeated == {certified_key(row): n for row, n in certified.items()}, "R6, R7: the certified points")
    others = [key for key in tally if not key.startswith("k 8,") and "repeated True" not in key]
    unread = [key for key in others if not re.fullmatch(r"k \d+, repeated False", key)]
    require(not unread, "R6, R7: the other points")
    require(nullity_totals(tally) == {k: n for k, n in expected.items() if k >= 8}, "the census by nullity")


def validate(result: dict[str, Any]) -> None:
    orbits = result["orbits"]
    require(set(orbits) == set(ORBITS) and len(orbits) == 12, "twelve orbits")
    for name, row in orbits.items():
        require(row["nullity"] == strata.NULLITY.get(name, 16), f"the nullity at {name}")
        require(row["order"] == sum(row["orders"]) == ORDERS[name], f"R1: the order of Q G at {name}")
        read = (row["orders"], row["factor_degrees"], row["space_dimension"], row["ratios"])
        require(read == ORBIT_ROWS[name], f"the row of the table of Theorem 3 at {name}")
        directions = {len(row[key]) for key in ("constant_terms_zero", "leading_form_zero", "squarefree")}
        require(directions == {len(SPLIT_DIRECTIONS)}, f"one reading for each direction at {name}")
        zeros = tuple(i for i, zero in enumerate(row["leading_form_zero"]) if zero)
        require(zeros == FORM_ZEROS.get(name, ()), f"R2: the directions at which F = 0 at {name}")
        require(row["leading_form_squarefree"], f"R1: a squarefree leading form at {name}")
        require(all(row["squarefree"]), f"s is squarefree in every direction at {name}")
        if name == "Iso":
            require(row["space_dimension"] == 3 and all(row["constant_terms_zero"]), "R2: s_w(0) = 0 at Iso")
            continue
        require(row["order"] == row["nullity"] // 4, f"R1: the order k/4 at {name}")
        require(len(row["ratios"]) == 1 and row["ratios"] != ["0"], f"R2: one nonzero ratio at {name}")
        require(row["leading_form_zero"] == row["constant_terms_zero"], f"R2: s_w(0) = 0 exactly where F = 0 at {name}")
        require(row["constant_terms_zero"].count(False) >= 3, f"R2: at least three informative directions at {name}")
    require(result["a5_nullity_four"] == A5_NULLITY_FOUR, "R3: M(y) = 0 exactly where Q = G = 0")
    check_tally(result["a6_four_term"], A6_NULLITY_EIGHT, A6_CERTIFIED, branching.A6_TALLY)
    nonzero = sum(count for k, count in branching.A6_TALLY.items() if k)
    eight = sum(count for key, count in A6_NULLITY_EIGHT.items() if key.endswith("repeated True"))
    above = sum(A6_CERTIFIED.values())
    require((nonzero, eight, above, eight + above) == (179712, 4032, 4416, 8448), "the counts of statement 5")
    boxes = {"k11_box": branching.A7_TALLY, "k14_box": branching.A7_WIDE_TALLY}
    for name, expected in boxes.items():
        check_tally(result["a7_boxes"][name], A7_NULLITY_EIGHT[name], A7_CERTIFIED[name], expected)
    require(result["doubles_a5_in_a6"] == {DOUBLE_ZERO: 1344, DOUBLE_LINE: 7224}, "R5: doubles of A_5 points")
    require(result["doubles_a6_in_a7"] == {DOUBLE_ZERO: 32, DOUBLE_LINE: 1912}, "R5: doubles of A_6 points")
    require(result["sources"] == sources(), "source digests")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def self_test() -> None:
    """Each control pairs a property of the true input with a mutant on which it fails."""
    row = orbit_item("W8")
    require(row["leading_form_squarefree"] and row["ratios"] == ["1/64"], "W8: a squarefree leading form, one ratio")
    ideals = strata.closure_ideals()
    linear = lowest_form(ideals["VQ"][0], tuple(strata.REPS["Ehat"]))
    require(squarefree_form(linear) and not squarefree_form(linear * linear), "a squared linear form is reported")
    point = tuple(strata.REPS["Xp"])
    pencil = Pencil(5, as_operand(real_vector(point))[0])
    ratios = []
    for name in ("Xp", "Xm"):
        other = tuple(strata.REPS[name])
        form = lowest_form(ideals["VQ"][0], other) * lowest_form(ideals["VG"][0], other)
        values = set()
        for a, b in SPLIT_DIRECTIONS:
            w, scale = as_operand(direction(a, b))
            x, y = value_at(form, a, b)
            if x or y:
                constant = fmpq(pencil.root(dict(w))[0]) / fmpq(scale) ** 4
                values.add(str(constant / fmpq(x * x + y * y)))
        ratios.append(values)
    require(len(ratios[0]) == 1 and len(ratios[1]) > 1, "the leading form of another orbit gives no constant ratio")
    scalar = Pencil(6, branching.REPEATED_ROOT["scalar"])
    zero = Pencil(6, branching.REPEATED_ROOT["zero"])
    require(scalar.criterion() and scalar.space_dimension() == 1 and scalar.repeated(), "a line of scalar squares")
    require(zero.criterion() and zero.space_dimension() == 0 and zero.repeated(), "M(y) = 0")
    require(not Pencil(5, ((1, 1), (10, 1))).criterion(), "e_1 + e_10 fails the criterion")
    line = next(
        candidate
        for candidate in (Pencil(6, p) for p, _n in four_term_classes(6, 2) if branching.nullity(6, p) == 8)
        if candidate.space_dimension() == 1 and not candidate.conformal()
    )
    require(not line.criterion() and not line.repeated(), "a line without scalar squares has no repeated root")
    deep = Pencil(6, ((1, 1), (2, 1), (36, 1), (41, 1)))
    require(deep.k == 12 and deep.central_multiplicity() == 2, "nullity 12 with -w_h^2 a double root")
    require(deep.rank_certificate(2) == (True, 6), "rank at most 2 on the six lattice points")
    require(not deep.rank_certificate(0)[0], "the bound 0 fails there")
    generic = Pencil(5, ((3, 1), (20, 1)))
    require(generic.k == 12 and not generic.rank_certificate(2)[0], "e_3 + e_20 in A_5 has members of rank above 2")
    require(not generic.repeated(), "and its s is squarefree")
    sums = Pencil(5, ((1, 1), (10, 1), (25, 1), (27, 1)))
    single = [int(fmpz_mat(sums.forms[u].astype(object).tolist()).rank()) for u in sums.complex_basis()]
    require(single == [4] * 4, "each member of a complex basis has complex rank 2 at e_1 + e_10 + e_25 + e_27")
    require(
        sums.rank_certificate(2) == (False, 10), "a sum of two of them has larger rank, so the basis decides nothing"
    )
    twice = root_key(7, ((1, 1), (10, 1), (23, 1), (24, 1)))
    require(twice == "k 16, dim M 3, repeated True, no certificate", "a double of a double has no rank certificate")
    require(nullity_at_least_eight(5, ((1, 1), (10, 1))), "e_1 + e_10 has nullity 8")
    require(not nullity_at_least_eight(5, ((1, 1), (10, 1), (23, 1), (24, 1))), "its companion has nullity 4")
    require(quadric_values(((1, 1), (10, 1))) == (False, True), "Q = 2 and G = 0 at e_1 + e_10")
    require(quadric_values(((1, 1), (18, 1))) == (True, True), "Q = G = 0 at e_1 + e_18")
    require(quadric_values(((1, 1),)) == (False, False), "Q = G = 1 at e_1")
    spread = {}
    for triple in ((2, 9, 26), (2, 9, 10)):
        direct: Counter[int] = Counter()
        for pattern in itertools.product((1, -1), repeat=3):
            direct[branching.nullity(5, ((1, 1), *zip(triple, pattern, strict=True)))] += 1
        classes: Counter[int] = Counter()
        for candidate, weight in sign_classes(*triple):
            classes[branching.nullity(5, candidate)] += weight
        require(direct == classes, "the sign classes reproduce the nullities of the eight sign patterns")
        spread[triple] = len(direct)
    require(spread[2, 9, 26] == len(sign_classes(2, 9, 26)) == 1, "one class at a nonzero index sum")
    require(not Pencil(7, ((1, 1), (10, 1), (23, 1), (24, 1))).repeated_root_is_central(), "the double of a double")
    require(spread[2, 9, 10] == len(sign_classes(2, 9, 10)) == 2, "two classes of different nullity at index sum 0")
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text = serialize(result)
    if arguments.out is not None:
        arguments.out.write_text(text, encoding="utf-8")
        return
    require(arguments.check.read_text(encoding="utf-8") == text, "the recomputed record differs from the file")
    print("record reproduced")


if __name__ == "__main__":
    main()
