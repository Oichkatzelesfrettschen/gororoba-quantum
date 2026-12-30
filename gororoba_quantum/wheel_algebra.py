"""The wheel of fractions over Q: total division, with /0 = infinity and 0/0 = bottom.

Source: J. Carlstrom, "Wheels - On Division by Zero", Research Reports in
Mathematics 2001:11, Stockholm University (version of record: Math. Struct.
in Comp. Science 14(1) (2004) 143-184). docs/notes/wheels-carlstrom.md binds
the retained report and its page references; pages below are the report's
printed page numbers.

The wheel of fractions S(.)A of a commutative ring A with respect to a
multiplicative submonoid S (section 1.2, pp. 4-5) is A x A modulo
(x, y) == (x', y') iff (s x, s y) = (s' x', s' y') for some s, s' in S, with

- [x, y] + [x', y'] = [x y' + x' y, y y'];
- [x, y] [x', y'] = [x x', y y'];
- /[x, y] = [y, x], the reciprocal, an involution of the multiplicative
  monoid (Definition 2.1, p. 8).

This module takes A = Q and S = Q minus 0, which gives Q together with /0
and 0/0 (p. 6, example 1, there as Z minus 0 over Z). Every class has one
canonical pair: (q, 1) for a rational q, infinity = (1, 0) = /0, and
bottom = (0, 0) = 0/0 (the names follow p. 3). Division a / b is a * /b, so
a zero divisor yields infinity or bottom instead of raising.

``axioms`` names each law by its label in the report:

- Definition 1.1 (p. 5): (1) <W, 0, +> is a commutative monoid; (2)
  <W, 1, *, /> is a commutative monoid with involution /, which gives
  //x = x and /(xy) = /x /y; (3) (x + y)z + 0z = xz + yz; (4)
  x/y + z + 0y = (x + yz)/y; (5) 0 * 0 = 0; (6) (x + 0y)z = xz + 0y; (7)
  /(x + 0y) = /x + 0y; (8) x + 0/0 = 0/0.
- Proposition 4.3 (p. 24), derived rules: (10) 0x + 0y = 0xy; (11)
  (0/0)x = 0/0; (12) x/x = 1 + 0x/x.

0 * x = 0 fails at x = infinity (0 * infinity = bottom), and x - x = 0
fails at x = infinity (infinity + infinity = bottom); the report's x - x =
0x^2 (p. 5) holds instead.

``solve`` runs Gaussian elimination in natural pivot order over wheel elements
with no zero test inside the loop; the canonical form in ``Wheel.__init__``
holds the only test. Two facts fix its output. The non-finite elements (x, 0)
absorb addition and multiplication, because a sum and a product both take the
second coordinate y y'; and the involution leaves the finite elements only at
0, where /0 = infinity. Let D_1, ..., D_n be the leading principal minors and
D_0 = 1. With pivots indexed from 0, the natural pivot k is D_(k+1) / D_k
while the earlier pivots are nonzero. So, for every square rational matrix and
every right side:

- every component is finite exactly when every leading principal minor is
  nonzero, and the components then equal the unique solution over Q;
- otherwise no component is finite, and the index k of the first zero pivot
  decides the rest.

  - k < n - 1: every component is bottom, whatever the right side. The first
    zero pivot leaves every right side below row k, and every entry there in
    columns k and later, non-finite, so the last component is a non-finite
    total times the reciprocal of a non-finite pivot, (p, 0)(0, q) = (0, 0).
    Bottom then enters every other component through back substitution, by (8)
    and (11) (p. 24: a term that contains 0/0 equals 0/0).
  - k = n - 1: the last component is b'_(n-1) * /0 for the reduced right side
    b'. The earlier pivots are nonzero, so A has rank n - 1 and the system is
    consistent exactly when b'_(n-1) = 0. A consistent system gives bottom in
    every component. An inconsistent one gives infinity last and infinity or
    bottom elsewhere: solve([[1, 0], [0, 0]], [1, 1]) returns
    [bottom, infinity].

So infinity appears exactly when the last pivot is the only zero one and the
system is inconsistent: infinity certifies inconsistency. Bottom certifies
neither consistency nor singularity. The system solve([[0, -1], [0, -1]], [-1,
0]) is inconsistent and returns bottom, and the invertible [[0, 1], [1, 0]],
whose D_1 is 0, returns bottom for every right side. Nonzero leading minors
are stronger than invertibility (D_n = det) and weaker than positive
definiteness: with right side [1, 1], the indefinite [[1, 2], [2, 1]] returns
the finite [1/3, 1/3].

On a symmetric positive semidefinite matrix G (a Gram or normal-equations
matrix) every leading minor is nonzero exactly when G is positive definite
(Sylvester's criterion), that is, when G is invertible. There a non-finite
output does certify a singular G.

The finite or non-finite half needs no infinity. Let c send each finite
element to itself and both infinity and bottom to the single error a of the
common meadow of Q, where 0^-1 = a^-1 = a and a absorbs + and * (Bergstra and
Ponse 2015, arXiv:1406.6878). Then c preserves + and *, since the non-finite
elements absorb both, and it fails for the reciprocal exactly at infinity,
where /infinity = 0 and a^-1 = a. ``solve`` never shows that failure: a pivot
is non-finite only below the first zero pivot, where the entries and right
sides that its reciprocal multiplies are non-finite too. So c(solve(A, b)) is
the same elimination over the common meadow (``meadow_solve``) for every A and
b, and only the split of the non-finite case into infinity and bottom belongs
to the wheel. The condition itself is the classical one for elimination
without row exchanges.

gororoba-math proves these statements in Lean over every field and for every
size, for this loop over its wheel of a field: the finiteness criterion, the
unique solution and the image c (Wheel.isFinite_solve_iff, solve_eq_iff and
toMeadow_solve of WheelElimination.lean) and the split at the first zero pivot
(Wheel.solve_eq_bot_of_lt, solve_eq_bot_of_exists, solve_last_eq_inf and
exists_eq_inf_iff of WheelZeroPivot.lean). docs/notes/wheels-carlstrom.md
binds both files by commit and digest. That the Lean loop is the loop of
``solve`` is read, not proved.

The verdict reads exact rationals, so a column relation that holds only
before rounding is invisible to it. Fraction(0.1) + Fraction(0.2) differs
from Fraction(0.1 + 0.2): the self-test's float columns c3 = c1 + c2 give a
nonsingular exact Gram matrix and a finite solve, as does a copied column
with 1e-12 added, while an exactly copied or exactly zero column gives
bottom. Near-collinearity is a conditioning question, which exact
singularity does not answer.

``--self-test`` checks every axiom over every triple of a pool holding 0, 1,
-1, infinity, bottom and nonzero rationals, plus seeded random triples, as
(law, triple) cases generated in the seeded order and mapped in chunks through
parallel.ordered_map; the non-field facts above; a mutated wheel that maps
bottom to zero, which the axioms must reject; ``solve`` against Fraction
elimination on positive definite Gram systems and its all-bottom result on
singular consistent Gram systems; two inconsistent systems, one bottom and one
infinity; every kind statement above, against exact minors and ranks computed
without the wheel, and ``solve`` against ``meadow_solve`` under c, on every 2
x 2 and every symmetric 3 x 3 matrix with entries in {-1, 0, 1}, every 29th 3
x 3 matrix with those entries, and every distinct Gram matrix of one, each
with every right side in {-1, 0, 1}^n; and the fixtures named above.
``--exhaustive`` checks the kind statements and the comparison on every 3 x 3
matrix over {-1, 0, 1}.
"""

from __future__ import annotations

import argparse
import itertools
import random
from collections.abc import Callable, Sequence
from fractions import Fraction

import parallel

SELF_TEST_SEED = 20041027
RANDOM_TRIPLES = 2000
GRAM_TRIALS = 40
# (law, triple) cases per ordered_map item: enough work per item to repay the
# transfer of its Wheel triples.
CASES_PER_CHUNK = 2048

ZERO_Q = Fraction(0)
ONE_Q = Fraction(1)


class Wheel:
    """One element of the wheel of fractions over Q, held as its canonical pair."""

    __slots__ = ("x", "y")

    x: Fraction
    y: Fraction

    def __init__(self, x: Fraction | int, y: Fraction | int = 1) -> None:
        x, y = Fraction(x), Fraction(y)
        if y:
            self.x, self.y = (x / y if y != 1 else x), ONE_Q
        elif x:
            self.x, self.y = ONE_Q, ZERO_Q
        else:
            self.x, self.y = ZERO_Q, ZERO_Q

    def __getstate__(self) -> tuple[Fraction, Fraction]:
        return self.x, self.y

    def __setstate__(self, state: tuple[Fraction, Fraction]) -> None:
        self.x, self.y = state

    def __add__(self, other: Wheel) -> Wheel:
        if self.y == 1 and other.y == 1:
            return Wheel(self.x + other.x)
        return Wheel(self.x * other.y + other.x * self.y, self.y * other.y)

    def __mul__(self, other: Wheel) -> Wheel:
        return Wheel(self.x * other.x, self.y * other.y)

    def __neg__(self) -> Wheel:
        return Wheel(-self.x, self.y)

    def __sub__(self, other: Wheel) -> Wheel:
        return self + (-other)

    def inv(self) -> Wheel:
        """The involution /[x, y] = [y, x]."""
        return Wheel(self.y, self.x)

    def __truediv__(self, other: Wheel) -> Wheel:
        return self * other.inv()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Wheel) and self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __repr__(self) -> str:
        return f"Wheel({self.x}, {self.y})"

    @property
    def finite(self) -> bool:
        return self.y != 0

    @property
    def bottom(self) -> bool:
        return self.y == 0 and self.x == 0

    @property
    def infinite(self) -> bool:
        return self.y == 0 and self.x != 0

    def value(self) -> Fraction:
        if not self.finite:
            raise ValueError(f"{self!r} is not a rational")
        return self.x

    def kind(self) -> str:
        return "bottom" if self.bottom else "infinity" if self.infinite else "finite"


ZERO = Wheel(0)
ONE = Wheel(1)
INFINITY = Wheel(1, 0)
BOTTOM = Wheel(0, 0)

Ops = tuple[Callable[[Wheel, Wheel], Wheel], Callable[[Wheel, Wheel], Wheel], Callable[[Wheel], Wheel]]
Triple = tuple[Wheel, Wheel, Wheel]


def collapse(w: Wheel) -> Wheel:
    """The mutation the self-test rejects: bottom mapped to zero."""
    return ZERO if w.bottom else w


def operations(name: str) -> Ops:
    """The wheel operations ("standard") or the bottom-collapsed mutation ("collapsed")."""
    if name == "standard":
        return (lambda a, b: a + b, lambda a, b: a * b, lambda a: a.inv())
    if name == "collapsed":
        return (lambda a, b: collapse(a + b), lambda a, b: collapse(a * b), lambda a: collapse(a.inv()))
    raise ValueError(f"unknown operations {name!r}")


def axioms(ops: Ops) -> dict[str, Callable[[Wheel, Wheel, Wheel], bool]]:
    """Carlstrom's wheel axioms (Definition 1.1) and derived rules (Proposition 4.3), each a predicate on a triple."""
    add, mul, inv = ops
    zero, one = ZERO, ONE

    def div(a: Wheel, b: Wheel) -> Wheel:
        return mul(a, inv(b))

    return {
        "(1) addition is associative": lambda x, y, z: add(add(x, y), z) == add(x, add(y, z)),
        "(1) addition is commutative": lambda x, y, z: add(x, y) == add(y, x),
        "(1) 0 is the additive unit": lambda x, y, z: add(x, zero) == x,
        "(2) multiplication is associative": lambda x, y, z: mul(mul(x, y), z) == mul(x, mul(y, z)),
        "(2) multiplication is commutative": lambda x, y, z: mul(x, y) == mul(y, x),
        "(2) 1 is the multiplicative unit": lambda x, y, z: mul(x, one) == x,
        "(2) involution: //x = x": lambda x, y, z: inv(inv(x)) == x,
        "(2) involution is multiplicative: /(xy) = /x /y": lambda x, y, z: inv(mul(x, y)) == mul(inv(x), inv(y)),
        "(3) distributive: (x + y)z + 0z = xz + yz": lambda x, y, z: (
            add(mul(add(x, y), z), mul(zero, z)) == add(mul(x, z), mul(y, z))
        ),
        "(4) division: x/y + z + 0y = (x + yz)/y": lambda x, y, z: (
            add(add(div(x, y), z), mul(zero, y)) == div(add(x, mul(y, z)), y)
        ),
        "(5) 0 * 0 = 0": lambda x, y, z: mul(zero, zero) == zero,
        "(6) (x + 0y)z = xz + 0y": lambda x, y, z: mul(add(x, mul(zero, y)), z) == add(mul(x, z), mul(zero, y)),
        "(7) /(x + 0y) = /x + 0y": lambda x, y, z: inv(add(x, mul(zero, y))) == add(inv(x), mul(zero, y)),
        "(8) x + 0/0 = 0/0": lambda x, y, z: add(x, div(zero, zero)) == div(zero, zero),
        "(10) 0x + 0y = 0xy": lambda x, y, z: add(mul(zero, x), mul(zero, y)) == mul(zero, mul(x, y)),
        "(11) (0/0)x = 0/0": lambda x, y, z: mul(div(zero, zero), x) == div(zero, zero),
        "(12) x/x = 1 + 0x/x": lambda x, y, z: div(x, x) == add(one, mul(mul(zero, x), inv(x))),
    }


class AxiomCases:
    """The failing laws among one chunk of (law, triple) cases, under the named operations."""

    def __init__(self, ops: str) -> None:
        self.ops = ops

    def __call__(self, chunk: list[tuple[str, Triple]]) -> list[str]:
        laws = axioms(operations(self.ops))
        return [law for law, triple in chunk if not laws[law](*triple)]


def axiom_failures(triples: Sequence[Triple], ops: str = "standard") -> dict[str, int]:
    """Per axiom name, the number of triples on which it fails.

    The cases are generated law by law in the given triple order, then mapped
    in fixed chunks through parallel.ordered_map, so a pooled run counts
    exactly what the serial loop counts.
    """
    names = list(axioms(operations(ops)))
    cases = [(law, triple) for law in names for triple in triples]
    chunks = [cases[start : start + CASES_PER_CHUNK] for start in range(0, len(cases), CASES_PER_CHUNK)]
    failures = dict.fromkeys(names, 0)
    for failed in parallel.ordered_map(AxiomCases(ops), chunks, min_items=2):
        for law in failed:
            failures[law] += 1
    return failures


def solve(matrix: Sequence[Sequence[Fraction | int]], rhs: Sequence[Fraction | int]) -> list[Wheel]:
    """Gaussian elimination in natural pivot order over wheel elements, then back substitution."""
    n = len(rhs)
    m = [[Wheel(v) for v in row] for row in matrix]
    v = [Wheel(value) for value in rhs]
    for c in range(n):
        pivot = m[c][c].inv()
        for i in range(c + 1, n):
            factor = m[i][c] * pivot
            for j in range(c, n):
                m[i][j] = m[i][j] - factor * m[c][j]
            v[i] = v[i] - factor * v[c]
    x = [ZERO] * n
    for i in reversed(range(n)):
        total = v[i]
        for j in range(i + 1, n):
            total = total - m[i][j] * x[j]
        x[i] = total * m[i][i].inv()
    return x


def solve_system(system: tuple[Sequence[Sequence[Fraction | int]], Sequence[Fraction | int]]) -> list[Wheel]:
    """``solve`` on one (matrix, right side) pair, the item form parallel.ordered_map takes."""
    return solve(*system)


def fraction_solve(matrix: Sequence[Sequence[Fraction | int]], rhs: Sequence[Fraction | int]) -> list[Fraction]:
    """Gaussian elimination over Q in natural pivot order; raises ZeroDivisionError on a zero pivot."""
    n = len(rhs)
    m = [[Fraction(v) for v in row] for row in matrix]
    v = [Fraction(value) for value in rhs]
    for c in range(n):
        for i in range(c + 1, n):
            factor = m[i][c] / m[c][c]
            for j in range(c, n):
                m[i][j] -= factor * m[c][j]
            v[i] -= factor * v[c]
    x = [ZERO_Q] * n
    for i in reversed(range(n)):
        x[i] = (v[i] - sum((m[i][j] * x[j] for j in range(i + 1, n)), ZERO_Q)) / m[i][i]
    return x


def meadow_solve(
    matrix: Sequence[Sequence[Fraction | int]], rhs: Sequence[Fraction | int], zero_inverse: Fraction | None = None
) -> list[Fraction | None]:
    """The loop of ``solve`` over the common meadow of Q; None is the error a, and ``zero_inverse`` is 0^-1."""

    def mul(x: Fraction | None, y: Fraction | None) -> Fraction | None:
        return None if x is None or y is None else x * y

    def sub(x: Fraction | None, y: Fraction | None) -> Fraction | None:
        return None if x is None or y is None else x - y

    def inv(x: Fraction | None) -> Fraction | None:
        return None if x is None else 1 / x if x else zero_inverse

    n = len(rhs)
    m: list[list[Fraction | None]] = [[Fraction(v) for v in row] for row in matrix]
    v: list[Fraction | None] = [Fraction(value) for value in rhs]
    for c in range(n):
        pivot = inv(m[c][c])
        for i in range(c + 1, n):
            factor = mul(m[i][c], pivot)
            for j in range(c, n):
                m[i][j] = sub(m[i][j], mul(factor, m[c][j]))
            v[i] = sub(v[i], mul(factor, v[c]))
    x: list[Fraction | None] = [ZERO_Q] * n
    for i in reversed(range(n)):
        total = v[i]
        for j in range(i + 1, n):
            total = sub(total, mul(m[i][j], x[j]))
        x[i] = mul(total, inv(m[i][i]))
    return x


def to_meadow(w: Wheel) -> Fraction | None:
    """The map c of the module docstring: a finite element to its value, infinity and bottom to the error a."""
    return w.value() if w.kind() == "finite" else None


def determinant(matrix: Sequence[Sequence[Fraction | int]]) -> Fraction:
    """Exact determinant over Q by elimination with row exchanges."""
    m = [[Fraction(v) for v in row] for row in matrix]
    n, result = len(m), ONE_Q
    for c in range(n):
        p = next((r for r in range(c, n) if m[r][c]), None)
        if p is None:
            return ZERO_Q
        if p != c:
            m[c], m[p] = m[p], m[c]
            result = -result
        result *= m[c][c]
        for r in range(c + 1, n):
            factor = m[r][c] / m[c][c]
            m[r] = [a - factor * b for a, b in zip(m[r], m[c], strict=True)]
    return result


def rank(matrix: Sequence[Sequence[Fraction | int]]) -> int:
    """Exact rank over Q by reduced row elimination."""
    m = [[Fraction(v) for v in row] for row in matrix]
    r = 0
    for c in range(len(m[0]) if m else 0):
        p = next((i for i in range(r, len(m)) if m[i][c]), None)
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        for i in range(len(m)):
            if i != r and m[i][c]:
                factor = m[i][c] / m[r][c]
                m[i] = [a - factor * b for a, b in zip(m[i], m[r], strict=True)]
        r += 1
    return r


Matrix = tuple[tuple[int, ...], ...]


def kind_theorem_failures(matrix: Matrix) -> list[tuple[tuple[int, ...], str]]:
    """Each right side over {-1, 0, 1} on which ``solve`` breaks a kind statement of the module docstring.

    The expectation reads exact minors and ranks and never the wheel: leading principal minors decide
    finiteness, the first vanishing one gives the first zero pivot, rank([A | b]) = rank(A) decides
    consistency, and every principal minor decides positive semidefiniteness, where a zero leading minor
    must mean a zero determinant. The minors and rank(A) are computed once per matrix.
    """
    n = len(matrix)
    leading = [determinant([row[:k] for row in matrix[:k]]) for k in range(1, n + 1)]
    first_zero = next((k for k, minor in enumerate(leading) if not minor), None)
    symmetric = all(matrix[i][j] == matrix[j][i] for i in range(n) for j in range(n))
    psd = symmetric and all(
        determinant([[matrix[i][j] for j in subset] for i in subset]) >= 0
        for size in range(1, n + 1)
        for subset in itertools.combinations(range(n), size)
    )
    matrix_rank = rank(matrix)
    failures: list[tuple[tuple[int, ...], str]] = []
    if psd and first_zero is not None and leading[-1]:
        failures.append(((), "an invertible positive semidefinite matrix with a zero leading minor"))
    for rhs in itertools.product((-1, 0, 1), repeat=n):
        result = solve(matrix, rhs)
        kinds = [w.kind() for w in result]
        why = None
        if [to_meadow(w) for w in result] != meadow_solve(matrix, rhs):
            why = "a collapsed solution that differs from the common meadow's"
        elif first_zero is None:
            if kinds != ["finite"] * n or [w.value() for w in result] != fraction_solve(matrix, rhs):
                why = "nonzero leading minors without the exact solution"
        elif "finite" in kinds:
            why = "a finite component beside a zero leading minor"
        else:
            consistent = rank([[*row, value] for row, value in zip(matrix, rhs, strict=True)]) == matrix_rank
            if consistent or first_zero < n - 1:
                if kinds != ["bottom"] * n:
                    why = "an early zero pivot or a consistent system that is not all bottom"
            elif kinds[-1] != "infinity":
                why = "an inconsistent last-pivot system without infinity last"
        if why:
            failures.append((rhs, why))
    return failures


def kind_theorem_matrices(stride: int) -> list[Matrix]:
    """Every 2 x 2, symmetric 3 x 3 and ``stride``-th 3 x 3 matrix over {-1, 0, 1}, and each 3 x 3 Gram matrix."""
    entries = (-1, 0, 1)
    matrices: list[Matrix] = [((a, b), (c, d)) for a, b, c, d in itertools.product(entries, repeat=4)]
    for a, b, c, d, e, f in itertools.product(entries, repeat=6):
        matrices.append(((a, b, c), (b, d, e), (c, e, f)))
    grams = set()
    for index, flat in enumerate(itertools.product(entries, repeat=9)):
        rows = (flat[0:3], flat[3:6], flat[6:9])
        if index % stride == 0:
            matrices.append(rows)
        grams.add(tuple(tuple(sum(r[i] * r[j] for r in rows) for j in range(3)) for i in range(3)))
    return list(dict.fromkeys(matrices + sorted(grams)))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def pool() -> list[Wheel]:
    rationals = [Fraction(n, d) for n, d in ((2, 1), (-3, 2), (5, 3), (-1, 4), (7, 5))]
    return [ZERO, ONE, Wheel(-1), INFINITY, BOTTOM, *(Wheel(q) for q in rationals)]


def random_element(rng: random.Random) -> Wheel:
    roll = rng.random()
    if roll < 0.1:
        return INFINITY
    if roll < 0.2:
        return BOTTOM
    if roll < 0.3:
        return ZERO
    return Wheel(Fraction(rng.randint(-9, 9), rng.randint(1, 9)))


def gram_system(rng: random.Random, rows: int, cols: int, dependent: int | None) -> tuple[list[list[int]], list[int]]:
    """A^T A and A^T b for an integer A; column `dependent` (>= 1) repeats the sum of the columns before it."""
    a = [[rng.randint(-5, 5) for _ in range(cols)] for _ in range(rows)]
    if dependent is not None:
        for row in a:
            row[dependent] = sum(row[:dependent])
    b = [rng.randint(-5, 5) for _ in range(rows)]
    gram = [[sum(r[i] * r[j] for r in a) for j in range(cols)] for i in range(cols)]
    return gram, [sum(r[i] * bi for r, bi in zip(a, b, strict=True)) for i in range(cols)]


def check_kind_statements(stride: int) -> None:
    """Require every kind statement and the meadow comparison on ``kind_theorem_matrices(stride)``."""
    matrices = kind_theorem_matrices(stride)
    broken = [(m, f) for m, f in zip(matrices, parallel.ordered_map(kind_theorem_failures, matrices), strict=True) if f]
    require(not broken, f"kind statements fail: {broken[:3]}")
    systems = sum(3 ** len(m) for m in matrices)
    print(f"kind statements hold on {systems} systems: {len(matrices)} matrices, every right side over {{-1, 0, 1}}")


def self_test() -> int:
    elements = pool()
    triples: list[Triple] = [(x, y, z) for x, y, z in itertools.product(elements, repeat=3)]
    rng = random.Random(SELF_TEST_SEED)
    triples += [(random_element(rng), random_element(rng), random_element(rng)) for _ in range(RANDOM_TRIPLES)]
    failures = axiom_failures(triples)
    require(not any(failures.values()), f"wheel axioms fail: {[k for k, v in failures.items() if v]}")
    print(f"{len(failures)} wheel axioms hold on {len(triples)} triples")

    require(INFINITY == ONE / ZERO and BOTTOM == ZERO / ZERO, "/0 or 0/0 is not canonical")
    require(ZERO * INFINITY == BOTTOM, "0 * infinity is not bottom")
    require(INFINITY - INFINITY == BOTTOM, "infinity - infinity is not bottom")
    for x in elements:
        require(x - x == ZERO * x * x, f"x - x differs from 0x^2 at {x!r}")
    require(-INFINITY == INFINITY, "infinity is not its own negative")
    require(Wheel(Fraction(1, 3)) + Wheel(Fraction(1, 6)) == Wheel(Fraction(1, 2)), "finite addition differs from Q")

    broken_failures = axiom_failures(triples, "collapsed")
    rejected = sorted(name for name, count in broken_failures.items() if count)
    require(bool(rejected), "the axioms accept a wheel with bottom collapsed to zero")
    print(f"bottom collapsed to zero breaks {len(rejected)} axioms: {rejected}")

    plans = []
    for trial in range(GRAM_TRIALS):
        cols = 2 + trial % 4
        plans.append((cols, None if trial % 2 == 0 else 1 + (trial // 2) % (cols - 1)))
    # Every system is drawn from the shared generator in trial order before any is solved.
    systems = [gram_system(rng, 6, cols, dependent) for cols, dependent in plans]
    solved = parallel.ordered_map(solve_system, systems)
    for (_cols, dependent), (gram, rhs), wheel in zip(plans, systems, solved, strict=True):
        if dependent is not None:
            require(all(w.bottom for w in wheel), f"singular Gram system {gram}: {wheel}")
        else:
            exact = fraction_solve(gram, rhs)
            require(all(w.finite and w.value() == q for w, q in zip(wheel, exact, strict=True)), f"Gram {gram}")
    print(f"{GRAM_TRIALS} Gram systems: positive definite equals Q, singular gives bottom in every component")

    # Both systems are inconsistent: an early zero pivot returns bottom, which certifies nothing, and a zero
    # last pivot returns infinity.
    limitation = solve([[0, -1], [0, -1]], [-1, 0])
    require([w.kind() for w in limitation] == ["bottom", "bottom"], f"nonsymmetric example: {limitation}")
    other = solve([[1, 1], [1, 1]], [1, 2])
    require([w.kind() for w in other] == ["infinity", "infinity"], f"singular example: {other}")
    try:
        fraction_solve([[1, 1, 0], [1, 1, 0], [0, 0, 1]], [2, 2, 1])
    except ZeroDivisionError:
        pass
    else:
        raise SystemExit("Fraction elimination accepted a zero pivot")
    print("two inconsistent systems return bottom and infinity")

    def kinds_of(matrix: Sequence[Sequence[Fraction | int]], rhs: Sequence[Fraction | int]) -> list[str]:
        return [w.kind() for w in solve(matrix, rhs)]

    indefinite = solve([[1, 2], [2, 1]], [1, 1])
    require(indefinite == [Wheel(Fraction(1, 3))] * 2, f"indefinite example: {indefinite}")
    require(kinds_of([[0, 1], [1, 0]], [1, 1]) == ["bottom", "bottom"], "invertible zero-pivot example")
    require(kinds_of([[1, 0], [0, 0]], [1, 1]) == ["bottom", "infinity"], "inconsistent last-pivot example")
    check_kind_statements(29)
    sample = [Wheel(-2), -ONE, ZERO, ONE, Wheel(3), INFINITY, BOTTOM]
    for x, y in itertools.product(sample, repeat=2):
        p, q = to_meadow(x), to_meadow(y)
        total, product = (None, None) if p is None or q is None else (p + q, p * q)
        require(to_meadow(x + y) == total, f"the map to the common meadow breaks {x!r} + {y!r}")
        require(to_meadow(x * y) == product, f"the map to the common meadow breaks {x!r} * {y!r}")
    images = [(x, to_meadow(x)) for x in sample]
    split = [x for x, p in images if to_meadow(x.inv()) != (1 / p if p else None)]
    require(split == [INFINITY], f"the map to the common meadow breaks the reciprocal at {split!r}")
    require(meadow_solve([[0]], [1]) == [None] and meadow_solve([[0]], [1], ZERO_Q) == [ZERO_Q], "0^-1 = 0 control")

    def gram_kinds(columns: list[list[float]]) -> list[str]:
        exact = [[Fraction(v) for v in column] for column in columns]
        gram = [[sum(a * b for a, b in zip(ci, cj, strict=True)) for cj in exact] for ci in exact]
        y = [Fraction(1), Fraction(-2), Fraction(1, 2)]
        return kinds_of(gram, [sum(a * b for a, b in zip(ci, y, strict=True)) for ci in exact])

    c1, c2 = [0.1, 0.7, 1.3], [0.2, 0.11, 2.9]
    c3 = [a + b for a, b in zip(c1, c2, strict=True)]
    require(any(Fraction(a) + Fraction(b) != Fraction(c) for a, b, c in zip(c1, c2, c3, strict=True)), "no rounding")
    require(gram_kinds([c1, c2, c3]) == ["finite"] * 3, "a rounded column relation reads singular")
    require(gram_kinds([c1, [v + 1e-12 for v in c1]]) == ["finite"] * 2, "a perturbed copy reads singular")
    require(gram_kinds([c1, c1]) == ["bottom"] * 2 and gram_kinds([c1, [0.0] * 3]) == ["bottom"] * 2, "exact copy")
    print("exact rationals: a rounded relation or a perturbed copy reads finite, an exact copy or zero column bottom")
    print("self-test passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--exhaustive", action="store_true", help="kind statements on every 3 x 3 matrix over {-1, 0, 1}"
    )
    args = parser.parse_args()
    require(args.self_test or args.exhaustive, "nothing to do: pass --self-test or --exhaustive")
    if args.exhaustive:
        check_kind_statements(1)
    return self_test() if args.self_test else 0


if __name__ == "__main__":
    raise SystemExit(main())
