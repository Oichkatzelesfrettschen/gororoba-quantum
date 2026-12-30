"""The norm defect of the sedenion product as one quadratic form, and the frame of the 84 two-term zero divisors.

For a = (a_0 + u, a_8 + w) in A_4 with u, w in R^7, and W(a) = u ^ w in the 21 coordinates i < j, the script builds the
integer matrix K with |ab|^2 = |a|^2 |b|^2 + 4 W(a)^T K W(b), and checks K = P^T P - 1 for the matrix P of the cross
product of R^7, its polynomial, its Smith form and the span of the matrices L_a^T L_a. It then reads the annihilator of
each two-term zero divisor as a two-qubit code, sums the 84 projectors, and counts the four-term annihilators of one
component of the zero-product graph. Products come from gororoba_quantum/cd_core.py in integer arithmetic; ranks and
the Smith form come from python-flint.

Usage:
    "$PYTHON" scripts/sedenion_norm_defect_checks.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from flint import Ordering, fmpz_mat, fmpz_mpoly, fmpz_mpoly_ctx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

DIM = 16
SIGN = [[cd_sign(DIM, p, r) for r in range(DIM)] for p in range(DIM)]
PAIRS = list(combinations(range(1, 8), 2))
Terms = dict[int, int]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def times(a: Terms, b: Terms) -> Terms:
    out: Counter[int] = Counter()
    for p, x in a.items():
        for r, y in b.items():
            out[p ^ r] += SIGN[p][r] * x * y
    return {k: v for k, v in out.items() if v}


def norm(a: Terms) -> int:
    return sum(x * x for x in a.values())


def wedge(a: Terms) -> list[int]:
    return [a.get(i, 0) * a.get(8 + j, 0) - a.get(j, 0) * a.get(8 + i, 0) for i, j in PAIRS]


def defect_matrix() -> list[list[int]]:
    """K, read from the products (e_i + e_(8+j)) (e_k + e_(8+l)), whose wedges are single coordinates."""
    rows = []
    for i, j in PAIRS:
        excess = [norm(times({i: 1, 8 + j: 1}, {k: 1, 8 + m: 1})) - 4 for k, m in PAIRS]
        require(all(x % 4 == 0 for x in excess), "a defect of two-term products is no multiple of 4")
        rows.append([x // 4 for x in excess])
    return rows


def cross_matrix() -> list[list[int]]:
    """P with P (u ^ w) = u x w, the imaginary part of the octonion product of imaginary u and w."""
    rows = [[0] * 21 for _ in range(7)]
    for c, (i, j) in enumerate(PAIRS):
        rows[(i ^ j) - 1][c] = cd_sign(8, i, j)
    return rows


def derivation_algebra() -> int:
    """The kernel of P, read as skew 7 x 7 matrices, acts on R^7 by derivations of the cross product."""
    basis, nullity = fmpz_mat(cross_matrix()).nullspace()
    for c in range(nullity):
        skew = [[0] * 7 for _ in range(7)]
        for r, (i, j) in enumerate(PAIRS):
            skew[i - 1][j - 1] = int(basis[r, c])
            skew[j - 1][i - 1] = -int(basis[r, c])
        for x, y in PAIRS:
            image: Counter[int] = Counter({k + 1: cd_sign(8, x, y) * skew[k][(x ^ y) - 1] for k in range(7)})
            for k in range(1, 8):
                if k != y:
                    image[k ^ y] -= skew[k - 1][x - 1] * cd_sign(8, k, y)
                if k != x:
                    image[x ^ k] -= skew[k - 1][y - 1] * cd_sign(8, x, k)
            require(not any(image.values()), f"kernel vector {c} is no derivation at {x}, {y}")
    return int(nullity)


def polarizations() -> list[Terms]:
    """Elements whose squares span the quadratic forms in 16 variables: e_i and e_i + e_j."""
    return [{i: 1} for i in range(DIM)] + [{i: 1, j: 1} for i, j in combinations(range(DIM), 2)]


def defect_form(matrix: list[list[int]]) -> dict[str, object]:
    points = polarizations()
    image = [[sum(row[c] * w[c] for c in range(21)) for row in matrix] for w in map(wedge, points)]
    for a in points:
        left = wedge(a)
        for b, right in zip(points, image, strict=True):
            value = norm(a) * norm(b) + 4 * sum(x * y for x, y in zip(left, right, strict=True))
            require(norm(times(a, b)) == value, f"norm identity at {a}, {b}")
    k = fmpz_mat(matrix)
    one = fmpz_mat([[int(i == j) for j in range(21)] for i in range(21)])
    cross = fmpz_mat(cross_matrix())
    require(k + one == cross.transpose() * cross, "K + 1 is the square of the cross product")
    require(cross * cross.transpose() == fmpz_mat([[3 * int(i == j) for j in range(7)] for i in range(7)]), "P P^T = 3")
    require(k * k == k + 2 * one, "K^2 = K + 2")
    multiplicity = {2: 21 - int((k - 2 * one).rank()), -1: 21 - int((k + one).rank())}
    require(multiplicity == {2: 7, -1: 14}, f"spectrum of K: {multiplicity}")
    smith = k.snf()
    diagonal = Counter(abs(int(smith[i, i])) for i in range(21))
    require(diagonal == {1: 14, 2: 7}, f"Smith form of K: {diagonal}")
    return {"eigenvalues": {str(e): m for e, m in multiplicity.items()}, "smith_diagonal": {"1": 14, "2": 7}}


def gram(a: Terms) -> list[list[int]]:
    """L_a^T L_a."""
    columns = [times(a, {c: 1}) for c in range(DIM)]
    return [[sum(v * y.get(k, 0) for k, v in x.items()) for y in columns] for x in columns]


def gram_span() -> int:
    rows = [[x for row in gram(a) for x in row] for a in polarizations()]
    return int(fmpz_mat(rows).rank())


def zero_divisors() -> list[Terms]:
    """The 84 elements e_i + s e_(8+j) that annihilate a nonzero element, up to sign."""
    found = []
    for i, j, s in product(range(1, 8), range(1, 8), (1, -1)):
        a = {i: 1, 8 + j: s}
        if int(fmpz_mat(gram(a)).rank()) < DIM:
            found.append(a)
    return found


def signed_paulis(matrix: list[list[int]]) -> dict[tuple[int, int], int]:
    """The coefficients c(x, z) of matrix = sum c(x, z) X^x Z^z on four qubits, scaled by 16."""
    out = {}
    for x, z in product(range(DIM), repeat=2):
        total = sum(matrix[r ^ x][r] * (-1) ** (z & r).bit_count() for r in range(DIM))
        if total:
            out[x, z] = total
    return out


def annihilator_codes(elements: list[Terms]) -> int:
    """Each kernel projector is (1 + S_1 + S_2 + S_1 S_2) / 4 with signed Pauli operators."""
    for a in elements:
        g = fmpz_mat(gram(a))
        one = fmpz_mat([[int(i == j) for j in range(DIM)] for i in range(DIM)])
        require(g * (g - 2 * one) * (g - 4 * one) == 0 * one, f"eigenvalues of L^T L at {a}")
        eight = g * g - 6 * g + 8 * one
        paulis = signed_paulis([[int(eight[i, j]) for j in range(DIM)] for i in range(DIM)])
        require(len(paulis) == 4 and {abs(c) for c in paulis.values()} == {32}, f"Pauli terms at {a}: {paulis}")
        require(paulis.get((0, 0)) == 32, f"identity term at {a}")
        labels = list(paulis)
        for (x, z), (u, v) in combinations(labels, 2):
            require((x ^ u, z ^ v) in paulis, f"the labels at {a} are no group")
            require(((x & v).bit_count() + (z & u).bit_count()) % 2 == 0, f"operators at {a} do not commute")
    return len(elements)


def frame_constant(elements: list[Terms]) -> int:
    """c with sum b b^T = c on the 14 coordinates 1 to 7 and 9 to 15, for the unit vectors b = a / sqrt 2."""
    total = [[sum(a.get(i, 0) * a.get(j, 0) for a in elements) for j in range(DIM)] for i in range(DIM)]
    constant = total[1][1]
    for i, j in product(range(DIM), repeat=2):
        require(total[i][j] == (constant if i == j and i % 8 else 0), f"frame sum at {i}, {j}")
    require(constant % 2 == 0, "frame constant")
    return constant // 2


def four_terms(v: Terms) -> list[tuple[tuple[int, int], ...]]:
    """The elements with four coefficients 1 or -1 on imaginary units that v annihilates, as sorted items."""
    return [
        tuple(zip(c, s, strict=True))
        for c in combinations(range(1, DIM), 4)
        for s in product((1, -1), repeat=4)
        if not times(v, dict(zip(c, s, strict=True)))
    ]


def four_term_annihilators(elements: list[Terms]) -> dict[str, object]:
    """The zero-product graph on one component of the 168 signed two-term elements and its four-term annihilators."""
    signed = elements + [{k: -v for k, v in a.items()} for a in elements]
    component = [{6: 1, 13: 1}]
    for a in component:
        component += [b for b in signed if b not in component and not times(a, b)]
    require(len(component) == 24, f"component size {len(component)}")
    found = ordered_map(four_terms, component, min_items=2)
    first = found[0]
    joined = [dict(u) for u in sorted({u for one in found for u in one})]
    nodes = component + joined
    degrees = Counter(sum(not times(a, b) for b in nodes) for a in nodes)
    return {
        "annihilators_of_e6_plus_e13": len(first),
        "annihilators_of_the_component": len(joined),
        "edges": sum(d * m for d, m in degrees.items()) // 2,
        "degrees": {str(d): m for d, m in sorted(degrees.items())},
    }


def subalgebras(elements: list[Terms]) -> int:
    """Each e_i + s e_(8+j) and one of its annihilators lie in the span of eight units, closed under the product.

    Both signs of a plane reach the same span. The product of two units is a unit up to sign with the XOR of the
    indices, so a span closed under XOR is a subalgebra.
    """
    spans: dict[tuple[int, ...], set[frozenset[int]]] = {}
    for a in elements:
        partner = next(b for b in elements if not times(a, b))
        span = {0}
        for unit in (*a, *partner):
            span |= {unit ^ x for x in span}
        require(len(span) == 8, f"span of {a}: {sorted(span)}")
        spans.setdefault(tuple(a), set()).add(frozenset(span))
    require(all(len(s) == 1 for s in spans.values()), "one span for both signs of a plane")
    return len(spans)


def determinant_formula() -> None:
    """With B = L_v^T L_v - |v|^2 and A^2 = |u ^ w|^2: B^3 = 4 A^2 B, tr B = 0 and tr B^2 = 32 A^2 as polynomials.

    They give the eigenvalues of L_v^T L_v, hence det(L_v)^2 = R^2 with R = |v|^8 (|v|^4 - 4 A^2)^2. Polynomials over
    the integers have no zero divisors, so det L_v is R or -R; determinant_control evaluates it at e0, where R = 1.
    """
    ctx = fmpz_mpoly_ctx.get([f"v{i}" for i in range(DIM)], Ordering.degrevlex)
    v, zero = ctx.gens(), ctx.constant(0)
    left = [[SIGN[r ^ c][c] * v[r ^ c] for c in range(DIM)] for r in range(DIM)]

    def dot(rows: list[list[fmpz_mpoly]], columns: list[list[fmpz_mpoly]]) -> list[list[fmpz_mpoly]]:
        turned = list(zip(*columns, strict=True))
        return [[sum((x * y for x, y in zip(r, c, strict=True)), zero) for c in turned] for r in rows]

    rho = sum((x * x for x in v), zero)
    area = sum(((v[i] * v[8 + j] - v[j] * v[8 + i]) ** 2 for i, j in PAIRS), zero)
    b = dot([list(row) for row in zip(*left, strict=True)], left)
    for i in range(DIM):
        b[i][i] = b[i][i] - rho
    square = dot(b, b)
    cube = dot(square, b)
    require(all(cube[i][j] == 4 * area * b[i][j] for i in range(DIM) for j in range(DIM)), "B^3 = 4 A^2 B")
    require(sum((b[i][i] for i in range(DIM)), zero) == zero, "tr B = 0")
    require(sum((square[i][i] for i in range(DIM)), zero) == 32 * area, "tr B^2 = 32 A^2")


def determinant_control() -> dict[str, int]:
    """det L_v = |v|^8 D_2^2 with D_2 = (|v_1|^2 - |v_2|^2)^2 + 4 <v_1, v_2>^2 fails at e0 + e9."""
    out = {}
    for name, v in (("e0", {0: 1}), ("e1+e10", {1: 1, 10: 1}), ("e0+e9", {0: 1, 9: 1})):
        columns = [times(v, {c: 1}) for c in range(DIM)]
        out[name] = int(fmpz_mat([[c.get(r, 0) for c in columns] for r in range(DIM)]).det())
    require(out == {"e0": 1, "e1+e10": 0, "e0+e9": 256}, f"determinants {out}")
    return out


def record() -> dict[str, object]:
    determinant_formula()
    elements = zero_divisors()
    require(len(elements) == 84, f"{len(elements)} two-term zero divisors")
    matrix = defect_matrix()
    span = gram_span()
    require(span == 22, f"span of L_a^T L_a: {span}")
    constant = frame_constant(elements)
    require(constant == 6, f"frame constant {constant}")
    graph = four_term_annihilators(elements)
    expected = {
        "annihilators_of_e6_plus_e13": 24,
        "annihilators_of_the_component": 120,
        "edges": 1344,
        "degrees": {"12": 96, "32": 48},
    }
    require(graph == expected, f"four-term graph {graph}")
    return {
        "norm_defect": defect_form(matrix),
        "derivation_dimension": derivation_algebra(),
        "gram_span": span,
        "annihilator_codes": annihilator_codes(elements),
        "frame_constant": constant,
        "four_term_graph": graph,
        "planes_in_subalgebras": subalgebras(elements),
        "determinants": determinant_control(),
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
