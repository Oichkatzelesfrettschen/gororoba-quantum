"""Record of kernel branching in the Cayley-Dickson tower: sign width, bond dimension, compression spectra, census.

Claim. docs/evidence/a5-kernel-branching/predictions.md states K1 to K8 with their falsifiers, committed before this
producer. The sign function phi_n of cd_core has bounded layered width on interleaved bit pairs (K1), a mutant with a
crossed pairing term does not (K2); left multiplications of basis units and of named operands have bounded
operator-Schmidt rank across bit cuts (K3); the compression of a fixed operand L_w to a kernel ker L_y has a
characteristic polynomial s(x^2)^2, so every eigenvalue has even multiplicity (K4), which three controls lack (K5) and
which neither a common anticommuting operator nor the commutant explains (K6); the four-term censuses of A_5 and A_6
give the counts of K7 and K8. predictions-revision.md adds K9, the doubling-unit mechanism, and K10 to K13: the
doubling rule and the basis identities at levels 2 to 11, the mechanism in A_7, squarefreeness at every nullity-12 and
nullity-16 point of A_5 and the doubling-unit compression (x^2 + 1)^(k/2); K14 reads the mechanism in a second A_7
box, where nullity 28 occurs; K15 shifts the e_h coefficient of w and reads the roots of s move together; K16, K17 and
K19 compare the nullity of p + e_(2h) q, p in A_m, h = 2^m and q a unit of A_(m+1), with the value that makes it
divisible by 8 when |p| != 1; K18 certifies two A_6 points where s has a repeated root for every w.

Arithmetic. Python integers and python-flint fmpz_mat, fmpq_mat and fmpq_poly: every rank, kernel, characteristic
polynomial and factorization is exact. The layered widths count distinct rows of uint8 sign tables with numpy, an exact
comparison of 0-1 bytes. No random draw enters. Independent items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_kernel_branching.py --out PATH
    "$PYTHON" -B -W error scripts/a5_kernel_branching.py --check PATH
    "$PYTHON" -B -W error scripts/a5_kernel_branching.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpq_mat, fmpq_poly, fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

WIDTH_LEVELS = tuple(range(2, 12))
MUTANT_WIDTH_LEVELS = tuple(range(4, 11))
UNIT_BOND_LEVELS = tuple(range(2, 9))
POINT_BOND_LEVELS = tuple(range(4, 10))
Operand = tuple[tuple[int, int], ...]
"""An operand as sorted (index, coefficient) pairs with integer coefficients; a halved operand is scaled by 2."""

NAMED: dict[str, Operand] = {
    "e1+e10": ((1, 1), (10, 1)),
    "e1+e10+e3+e20": ((1, 1), (3, 1), (10, 1), (20, 1)),
    "e1+e10+2(e20+e31)": ((1, 1), (10, 1), (20, 2), (31, 2)),
    "2(e1+e10)+e9+e26": ((1, 2), (9, 1), (10, 2), (26, 1)),
    "e3+e20": ((3, 1), (20, 1)),
    "e3+e20-e12+e27": ((3, 1), (12, -1), (20, 1), (27, 1)),
    "e3+e20+e12-e27": ((3, 1), (12, 1), (20, 1), (27, -1)),
}
"""Points of the nullity-transitions record: three W8 types (H, R, C), gamma_1(1/2) scaled by 2, VB and both ends of
gamma_3. Scaling an operand leaves its kernel unchanged."""
NAMED_NULLITY: dict[str, int] = {name: k for name, k in zip(NAMED, (8, 8, 8, 4, 12, 16, 16), strict=True)}
NAMED_COMMUTANT: dict[str, int] = {name: c for name, c in zip(NAMED, (4, 1, 2, 4, 1, 1, 1), strict=True)}
NAMED_ANTICOMMUTANT_30: dict[str, int] = {name: a for name, a in zip(NAMED, (4, 1, 2, 4, 1, 1, 1), strict=True)}
NAMED_BOND: dict[str, int] = {name: b for name, b in zip(NAMED, (5, 8, 11, 6, 5, 6, 6), strict=True)}
MUTANT_WIDTHS = (26, 64, 144, 406, 619, 1622, 2475)
A7_B = tuple(range(3, 32))
"""The A_7 scan of K11: e_1 +- e_2 +- e_b +- e_c with b in A7_B and 64 <= c < 128."""
A7_NAMED_NULLITY = {"e1+e10": 32, "e3+e20": 48}
A7_TALLY = {0: 9784, 8: 192, 16: 2784, 24: 320, 32: 1056, 48: 480}
A7_WIDE_B = tuple(range(33, 41))
"""The A_7 box of K14: e_1 +- e_2 +- e_b +- e_c with b in A7_WIDE_B and 64 <= c < 128; it reaches nullity 28."""
A7_WIDE_TALLY = {0: 1696, 8: 448, 16: 400, 24: 448, 28: 144, 32: 192, 40: 176, 48: 240, 56: 288}
A7_FIRST = {
    8: "+1e1 +1e2 +1e25 +1e81",
    16: "+1e1 +1e2 +1e9 +1e66",
    24: "+1e1 +1e2 +1e17 +1e66",
    32: "+1e1 +1e2 +1e11 +1e68",
    48: "+1e1 +1e2 +1e19 +1e68",
}
A7_WIDE_FIRST = {
    8: "+1e1 +1e2 +1e35 +1e83",
    16: "+1e1 +1e2 +1e33 +1e73",
    24: "+1e1 +1e2 +1e33 +1e81",
    28: "+1e1 +1e2 +1e33 +1e66",
    32: "+1e1 +1e2 +1e35 +1e81",
    40: "+1e1 +1e2 +1e35 +1e73",
    48: "+1e1 +1e2 +1e35 +1e116",
    56: "+1e1 +1e2 +1e35 +1e68",
}
A8_B = (6, 9, 23, 40, 58)
A8_KERNEL_B = (33, 41, 50)
"""K17 (b) reads p = e_5 +- e_b +- 2 e_17 in A_6 for b in A8_B, and K19 p = e_1 + e_2 +- e_b for b in A8_KERNEL_B,
against every unit q of A_7."""
UNIT_PAIR_POINTS = {
    "a7_k11_box": 7308,
    "a6_two_term": 6510,
    "a8_three_term": 2540,
    "a8_kernels": 762,
    "a6_unit_norm": 465,
}
"""Points per box; the K11 box carries e_c with coefficient +1, since e_c -> -e_c preserves the nullity."""
UNIT_NORM_TALLY = {0: 15, 4: 126, 12: 84, 20: 84, 28: 156}
"""K17 (c): the nullities of (e_a, e_s) in A_6, a < 16 and 0 < s < 32."""
REPEATED_ROOT: dict[str, Operand] = {
    "scalar": ((1, 1), (10, 1), (23, 1), (24, 1)),
    "zero": ((1, 1), (12, -1), (24, 1), (43, 1)),
    "control": ((1, 1), (10, 1)),
}
"""K18 in A_6: every anticommutator of the C_u scalar, every C_u zero, and the control with neither."""
W_H_SHIFTS = (0, 1, 7)
"""The e_h coefficients of K15 besides the coefficient of w itself; 0 comes first and gives s_0."""
BASIS_IDENTITIES = ("doubling_rule", "unit_skew", "conjugation_reverses", "doubling_unit_anticommutes")
A5_TALLY = {0: 15976, 4: 8568, 8: 3648, 12: 1016, 16: 24}
SIGN_CENSUS = "docs/evidence/a5-nullity-transitions/sign-census.json"
UNIT_BOND_VALUES = {2: {1}, 3: {2}}
"""Bond values of the units per level; from n = 4 on both 2 and 3 occur."""
A6_TALLY = {0: 122848, 4: 51448, 8: 61896, 12: 25136, 16: 26872, 20: 6144, 24: 6184, 28: 1856, 32: 72, 36: 72, 40: 32}
SOURCES = ("gororoba_quantum/cd_core.py", "gororoba_quantum/parallel.py", "scripts/a5_kernel_branching.py", SIGN_CENSUS)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def primes(count: int) -> list[int]:
    found: list[int] = []
    candidate = 2
    while len(found) < count:
        if all(candidate % p for p in found if p * p <= candidate):
            found.append(candidate)
        candidate += 1
    return found


def operand_w(n: int, kind: str) -> Operand:
    """w1: the u-th prime on e_u; w2: u^2 on e_u; u runs over the imaginary units of A_n."""
    units = range(1, 1 << n)
    if kind == "w1":
        return tuple(zip(units, primes((1 << n) - 1), strict=True))
    require(kind == "w2", "operand kinds are w1 and w2")
    return tuple((u, u * u) for u in units)


@functools.lru_cache(maxsize=16)
def sign_row(n: int, a: int, mutant: bool) -> tuple[int, ...]:
    """phi_n(a, b) for every b, or the mutant phi_n(a, b) + sum a_i b_(n-1-i)."""
    dim = 1 << n
    row = []
    for b in range(dim):
        bit = 1 if cd_core.cd_sign(dim, a, b) < 0 else 0
        if mutant:
            bit ^= sum((a >> i & 1) & (b >> (n - 1 - i) & 1) for i in range(n)) & 1
        row.append(bit)
    return tuple(row)


def sign_rows_item(item: tuple[int, int, int, bool]) -> bytes:
    n, start, stop, mutant = item
    return bytes(bit for a in range(start, stop) for bit in sign_row(n, a, mutant))


@functools.lru_cache(maxsize=8)
def sign_table(n: int, mutant: bool = False) -> bytes:
    """The 2^n x 2^n table of phi_n, row a, column b, as bytes; rows fan out over the pool."""
    dim = 1 << n
    step = max(1, dim // 64)
    items = [(n, start, min(dim, start + step), mutant) for start in range(0, dim, step)]
    return b"".join(parallel.ordered_map(sign_rows_item, items, 1))


def layered_widths(table: np.ndarray, n: int, top_down: bool) -> list[int]:
    """Distinct subfunctions after each prefix of the interleaved pair order; table[a, b] with C-order bit axes."""
    tensor = table.reshape([2] * (2 * n))
    bits = range(n) if top_down else reversed(range(n))
    order = [axis for i in bits for axis in (i, n + i)]
    flat = np.ascontiguousarray(tensor.transpose(order)).reshape(-1)
    return [int(len(np.unique(flat.reshape(1 << k, -1), axis=0))) for k in range(2 * n + 1)]


def width_item(item: tuple[int, bool]) -> dict[str, Any]:
    n, mutant = item
    dim = 1 << n
    table = np.frombuffer(sign_table(n, mutant), dtype=np.uint8).reshape(dim, dim)
    top = layered_widths(table, n, True)
    if mutant:
        return {"max_top_down": max(top)}
    bottom = layered_widths(table, n, False)
    signs = (1 - 2 * table.astype(np.int8)).astype(np.int8)
    return {
        "max_top_down": max(top),
        "max_bottom_up": max(bottom),
        "max_bottom_up_at_pair_boundaries": max(bottom[0::2]),
        "doubling_rule": bool(np.array_equal(signs, doubling_table(n))),
        **basis_identities(signs),
    }


def doubling_table(n: int, conjugate: bool = True) -> np.ndarray:
    """Signs of e_p e_q from the rule (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)) alone, with no call to cd_core:
    S_n = [[S, S^T], [S G, -S^T G]], G = diag(1, -1, ..., -1); conjugate=False drops G, a control."""
    table = np.ones((1, 1), dtype=np.int8)
    for _ in range(n):
        g = np.full(table.shape[0], -1, dtype=np.int8)
        g[0] = 1
        if not conjugate:
            g[:] = 1
        table = np.block([[table, table.T], [table * g[None, :], -(table.T * g[None, :])]])
    return table


def basis_identities(signs: np.ndarray) -> dict[str, bool]:
    """On a +-1 table signs[p, q] of e_p e_q: L_(e_u) is skew for u != 0 (signs[u, u xor x] = -signs[u, x]), conjugation
    reverses unit products, and J = L_(e_h) anticommutes with L_(e_u) for u not in {0, h}; by linearity these are the
    operator identities at that level."""
    dim = signs.shape[0]
    h = dim >> 1
    index = np.arange(dim)
    xor = index[:, None] ^ index[None, :]
    conj = np.where(index == 0, 1, -1).astype(np.int8)
    partner = np.take_along_axis(signs, xor, axis=1)
    top = signs[h]
    commutator = signs * top[xor] + top[None, :] * signs[:, index ^ h]
    others = (index != 0) & (index != h)
    return {
        "unit_skew": bool(np.all(signs[1:] == -partner[1:])),
        "conjugation_reverses": bool(np.all(conj[xor] * signs == conj[:, None] * conj[None, :] * signs.T)),
        "doubling_unit_anticommutes": bool(np.all(commutator[others] == 0)),
    }


def left_matrix(n: int, operand: Operand, mutant: bool = False) -> list[list[int]]:
    """Integer matrix of L_y, row r, column q: (L_y)_(p xor q, q) += c_p (-1)^phi(p, q)."""
    dim = 1 << n
    rows = [[0] * dim for _ in range(dim)]
    for p, c in operand:
        signs = sign_row(n, p, mutant)
        for q in range(dim):
            rows[p ^ q][q] += -c if signs[q] else c
    return rows


def bond_dimensions(rows: list[list[int]], n: int) -> list[int]:
    """Exact rank of the operator across each cut between bit pairs, read from the top bit down."""
    tensor = np.array(rows, dtype=np.int64).reshape([2] * (2 * n))
    order = [axis for i in range(n) for axis in (i, n + i)]
    flat = np.ascontiguousarray(tensor.transpose(order))
    ranks = []
    for t in range(1, n):
        block = flat.reshape(4**t, -1)
        ranks.append(int(fmpz_mat(block.tolist()).rank()))
    return ranks


def unit_bond_item(item: tuple[int, int]) -> int:
    n, p = item
    return max(bond_dimensions(left_matrix(n, ((p, 1),)), n))


def point_bond_item(item: tuple[str, int]) -> int:
    name, n = item
    return max(bond_dimensions(left_matrix(n, NAMED[name]), n))


def kernel_frame(rows: list[list[int]]) -> fmpz_mat:
    space, nullity = fmpz_mat(rows).nullspace()
    return fmpz_mat([[int(space[i, j]) for j in range(nullity)] for i in range(space.nrows())])


def compression(frame: fmpz_mat, rows: list[list[int]]) -> fmpq_mat:
    """(K^T K)^(-1) K^T A K, the operator A compressed to the column span of K in that basis."""
    require(frame.rank() == frame.ncols(), "the frame has full column rank")
    gram = fmpq_mat(frame.transpose() * frame)
    return gram.inv() * fmpq_mat(frame.transpose() * fmpz_mat(rows) * frame)


def square_root_form(poly: fmpq_poly) -> fmpq_poly | None:
    """The rational s with poly = s(x^2)^2, or None when poly has no such form."""
    content, factors = poly.factor()
    numerator, denominator = int(content.p), int(content.q)
    if numerator <= 0 or math.isqrt(numerator) ** 2 != numerator or math.isqrt(denominator) ** 2 != denominator:
        return None
    if any(exponent % 2 for _factor, exponent in factors):
        return None
    root = fmpq_poly([math.isqrt(numerator)]) / math.isqrt(denominator)
    for factor, exponent in factors:
        root *= factor ** (exponent // 2)
    coefficients = root.coeffs()
    if any(coefficients[i] != 0 for i in range(1, len(coefficients), 2)):
        return None
    return fmpq_poly(coefficients[0::2])


def squarefree(s: fmpq_poly) -> bool:
    return bool(s.gcd(s.derivative()).degree() == 0)


def square_form(poly: fmpq_poly) -> dict[str, Any]:
    """Whether poly = s(x^2)^2 for a rational s, with the degree of s and whether s is squarefree."""
    s = square_root_form(poly)
    if s is None:
        return {"square": False}
    return {"square": True, "degree": s.degree(), "squarefree": squarefree(s)}


def shift_check(n: int, frame: fmpz_mat, w: Operand, unit: int) -> dict[str, bool]:
    """For w_t = w' + t e_unit, with w' the part of w off e_unit and t in W_H_SHIFTS or the e_unit coefficient of w:
    whether s_t(u) = s_0(u + t^2) for every t and whether s_t is squarefree for all t or for none."""
    rest = tuple(term for term in w if term[0] != unit)
    roots: list[tuple[int, fmpq_poly | None]] = []
    for t in (*W_H_SHIFTS, dict(w)[unit]):
        terms = tuple(sorted((*rest, (unit, t)))) if t else rest
        roots.append((t, square_root_form(compression(frame, left_matrix(n, terms)).charpoly())))
    base = roots[0][1]
    shifted = base is not None and all(s is not None and s == base(fmpq_poly([t * t, 1])) for t, s in roots)
    flags = {squarefree(s) for _t, s in roots if s is not None}
    return {"shift": shifted, "squarefree_constant": len(flags) == 1}


def shift_item(item: tuple[int, Operand]) -> dict[str, dict[str, bool]]:
    """K15: shift_check on the doubling unit e_h for w1 and w2."""
    n, operand = item
    frame = kernel_frame(left_matrix(n, operand))
    return {kind: shift_check(n, frame, operand_w(n, kind), 1 << (n - 1)) for kind in ("w1", "w2")}


def spectrum_item(item: tuple[int, Operand]) -> dict[str, Any]:
    n, operand = item
    frame = kernel_frame(left_matrix(n, operand))
    result: dict[str, Any] = {"kernel": frame.ncols()}
    for kind in ("w1", "w2"):
        result[kind] = square_form(compression(frame, left_matrix(n, operand_w(n, kind))).charpoly())
    return result


def four_term(n: int, second: int) -> list[Operand]:
    """e_1 +- e_second +- e_b +- e_c with second < b < c < 2^n, in enumeration order."""
    points: list[Operand] = []
    for b, c in itertools.combinations(range(second + 1, 1 << n), 2):
        for signs in itertools.product((1, -1), repeat=3):
            points.append(((1, 1), (second, signs[0]), (b, signs[1]), (c, signs[2])))
    return points


def nullity(n: int, operand: Operand) -> int:
    return (1 << n) - int(fmpz_mat(left_matrix(n, operand)).rank())


def census5_item(second: int) -> dict[str, Any]:
    without: Counter[int] = Counter()
    with16: Counter[int] = Counter()
    eight: list[Operand] = []
    higher: list[Operand] = []
    for point in four_term(5, second):
        k = nullity(5, point)
        if any(p == 16 for p, _c in point):
            with16[k] += 1
            continue
        without[k] += 1
        if k == 8:
            eight.append(point)
        elif k in (12, 16):
            higher.append(point)
    return {"without": dict(without), "with16": dict(with16), "eight": eight, "higher": higher}


def census7_item(b: int) -> dict[str, Any]:
    """K11: nullities of e_1 +- e_2 +- e_b +- e_c in A_7 for 64 <= c < 128, with the first point of each nullity."""
    tally: Counter[int] = Counter()
    with64: Counter[int] = Counter()
    first: dict[int, Operand] = {}
    for c in range(64, 128):
        for signs in itertools.product((1, -1), repeat=3):
            point = ((1, 1), (2, signs[0]), (b, signs[1]), (c, signs[2]))
            k = nullity(7, point)
            if c == 64:
                with64[k] += 1
                continue
            tally[k] += 1
            first.setdefault(k, point)
    return {"tally": dict(tally), "with64": dict(with64), "first": first}


def unit_pair_value(m: int, p: Operand, s: int) -> int:
    """The value of statement 12 for the nullity of p + e_(2h + s) in A_(m+2), h = 2^m, p pure in A_m, 0 < s < 2h."""
    h = 1 << m
    if s < h:
        return 2 * nullity(m + 1, (*p, (h + s, 1)))
    if s == h:
        left = fmpz_mat(left_matrix(m, p))
        identity = fmpz_mat([[int(i == j) for j in range(h)] for i in range(h)])
        return 2 * (h - int((left * left + identity).rank()))
    return 2 * sum(nullity(m, (*p, (s - h, sign))) for sign in (1, -1))


def unit_pair_item(item: tuple[int, tuple[Operand, ...], tuple[int, ...]]) -> dict[str, Any]:
    """K16, K17: the nullity of p + e_(2h + s) against unit_pair_value, for every p and s of the item."""
    m, elements, units = item
    tally: Counter[int] = Counter()
    departures = 0
    for p in elements:
        for s in units:
            k = nullity(m + 2, (*p, ((2 << m) + s, 1)))
            tally[k] += 1
            departures += int(k != unit_pair_value(m, p, s))
    return {"tally": dict(tally), "departures": departures}


def unit_pair_boxes() -> dict[str, list[tuple[int, tuple[Operand, ...], tuple[int, ...]]]]:
    """The items of K16 (the K11 box off c = 64), K17 (a) in A_6, K17 (b) and K19 in A_8, and K17 (c), where |p| = 1."""
    signs = tuple(itertools.product((1, -1), repeat=2))
    a6_units, a7_units, a8_units = tuple(range(1, 32)), tuple(range(1, 64)), tuple(range(1, 128))
    return {
        "a7_k11_box": [(5, tuple(((1, 1), (2, s), (b, t)) for s, t in signs), a7_units) for b in A7_B],
        "a6_two_term": [(4, tuple(((a, 1), (b, 2)) for b in range(1, 16) if b != a), a6_units) for a in range(1, 16)],
        "a8_three_term": [(6, (((5, 1), (b, s), (17, 2 * t)),), a8_units) for b in A8_B for s, t in signs],
        "a8_kernels": [(6, (((1, 1), (2, 1), (b, s)),), a8_units) for b in A8_KERNEL_B for s in (1, -1)],
        "a6_unit_norm": [(4, (((a, 1),),), a6_units) for a in range(1, 16)],
    }


def scalar_anticommutators(forms: list[fmpq_mat], k: int) -> bool:
    """Whether A B + B A is a scalar matrix for every A and B of forms, A = B included."""
    identity = fmpq_mat(k, k, [int(i == t) for i in range(k) for t in range(k)])
    products = (a * b + b * a for a, b in itertools.combinations_with_replacement(forms, 2))
    return all(product == product[0, 0] * identity for product in products)


def doubling_unit_holds(unit: fmpq_mat, forms: list[fmpq_mat], k: int) -> bool:
    """Whether unit^2 = -I and unit C = -C unit for every C of forms."""
    identity = fmpq_mat(k, k, [int(i == t) for i in range(k) for t in range(k)])
    return unit * unit == -identity and all(unit * c + c * unit == fmpq_mat(k, k) for c in forms)


def repeated_root_item(item: tuple[int, Operand], unit: int | None = None) -> dict[str, Any]:
    """K18: whether every C_u, u outside {0, h}, vanishes and whether every C_u C_v + C_v C_u is a scalar matrix.

    "doubling_unit" reads the two facts that carry the result from C_(w') to C_w = C_(w') + w_h J_K: J_K^2 = -I and
    J_K C_u = -C_u J_K for every u outside {0, h}. A given unit takes the place of h: a control.
    """
    n, operand = item
    h = 1 << (n - 1) if unit is None else unit
    frame = kernel_frame(left_matrix(n, operand))
    k = frame.ncols()
    forms = [compression(frame, left_matrix(n, ((u, 1),))) for u in range(1, 1 << n) if u != h]
    doubling = compression(frame, left_matrix(n, ((h, 1),)))
    return {
        "kernel": k,
        "zero": all(c == fmpq_mat(k, k) for c in forms),
        "anticommutators_scalar": scalar_anticommutators(forms, k),
        "doubling_unit": doubling_unit_holds(doubling, forms, k),
    }


def census6_item(second: int) -> dict[str, Any]:
    tally: Counter[int] = Counter()
    first: dict[int, Operand] = {}
    failures = checked = 0
    for point in four_term(6, second):
        k = nullity(6, point)
        tally[k] += 1
        first.setdefault(k, point)
        if max(p for p, _c in point) < 32:
            checked += 1
            failures += int(k != 2 * nullity(5, point))
    return {"tally": dict(tally), "first": first, "doubling_failures": failures, "doubling_checked": checked}


def pencil_symmetry(forms: list[fmpq_mat], k: int, sign: int) -> int:
    """Dimension of the X with X M + sign M X = 0 for every M of forms: sign -1 the commutant, +1 the anticommutant."""
    blocks = []
    for m in forms:
        entries = [[m[i, j] for j in range(k)] for i in range(k)]
        for i, j in itertools.product(range(k), repeat=2):
            row: list[Any] = [0] * (k * k)
            for t in range(k):
                row[i * k + t] += entries[t][j]
                row[t * k + j] += sign * entries[i][t]
            blocks.append(row)
    return k * k - int(fmpq_mat(blocks).rank())


def symmetry_item(name: str) -> dict[str, int]:
    """Kernel, commutant and anticommutant dimensions of the compressions of the 31 imaginary units, and the
    anticommutant of the 30 units other than the doubling unit e_16."""
    frame = kernel_frame(left_matrix(5, NAMED[name]))
    k = frame.ncols()
    forms = {u: compression(frame, left_matrix(5, ((u, 1),))) for u in range(1, 32)}
    return {
        "kernel": k,
        "commutant": pencil_symmetry(list(forms.values()), k, -1),
        "anticommutant": pencil_symmetry(list(forms.values()), k, 1),
        "anticommutant_without_16": pencil_symmetry([m for u, m in forms.items() if u != 16], k, 1),
    }


def mechanism_item(item: tuple[int, Operand], unit: int | None = None) -> dict[str, Any]:
    """K9 at one operand: the compression J_K of the doubling unit e_h, h = 2^(n-1), to ker L_y.

    A given unit takes the place of h: a control."""
    n, operand = item
    h = 1 << (n - 1) if unit is None else unit
    rows = left_matrix(n, operand)
    frame = kernel_frame(rows)
    k = frame.ncols()
    doubling = left_matrix(n, ((h, 1),))
    identity = fmpq_mat(k, k, [int(i == t) for i in range(k) for t in range(k)])
    zero = fmpq_mat(k, k)
    j = compression(frame, doubling)
    anticommute = True
    for u in range(1, 1 << n):
        if u != h:
            c = compression(frame, left_matrix(n, ((u, 1),)))
            anticommute = anticommute and j * c + c * j == zero
    square_identity = True
    for kind in ("w1", "w2"):
        w = operand_w(n, kind)
        coefficient = dict(w)[h]
        rest = tuple(term for term in w if term[0] != h)
        m = compression(frame, left_matrix(n, w))
        m_rest = compression(frame, left_matrix(n, rest))
        square_identity = square_identity and m * m == m_rest * m_rest - coefficient * coefficient * identity
    return {
        "kernel": k,
        "j_stable": fmpz_mat(rows) * fmpz_mat(doubling) * frame == fmpz_mat(1 << n, k),
        "j_squared_minus_identity": j * j == -identity,
        "j_charpoly_power": j.charpoly() == fmpq_poly([1, 0, 1]) ** (k // 2),
        "anticommute": anticommute,
        "square_identity": square_identity,
    }


def control_item(kind: str) -> dict[str, bool]:
    """Whether the control compression at e_1 + e_10 in A_5 has a square characteristic polynomial s(x^2)^2.

    coordinate is the frame e_0 to e_7 of the octonion subalgebra, where the compression is L of the pure octonion
    part v of w1 and alternativity gives (x^2 + |v|^2)^4 (predictions-revision.md); dense is the Vandermonde frame
    (i + 1)^j, of rank 8, with no such structure."""
    operand = NAMED["e1+e10"]
    if kind == "coordinate":
        frame = fmpz_mat([[1 if i == j else 0 for j in range(8)] for i in range(32)])
    elif kind == "dense":
        frame = fmpz_mat([[(i + 1) ** j for j in range(8)] for i in range(32)])
    else:
        frame = kernel_frame(left_matrix(5, operand))
    if kind == "mutant":
        target = left_matrix(5, operand_w(5, "w1"), mutant=True)
    elif kind == "skew":
        target = [[(7 * i + 13 * j) % 11 - (7 * j + 13 * i) % 11 for j in range(32)] for i in range(32)]
    else:
        target = left_matrix(5, operand_w(5, "w1"))
    poly = compression(frame, target).charpoly()
    result = {"square": bool(square_form(poly)["square"])}
    if kind == "coordinate":
        octonion_norm = sum(p * p for p in primes(7))
        result["octonion_fourth_power"] = poly == fmpq_poly([octonion_norm, 0, 1]) ** 4
    return result


def retained_census() -> dict[int, int]:
    """The nullity tally of the retained sign census, with the nullity-8 orbit and type labels merged."""
    tally: Counter[int] = Counter()
    for label_text, count in json.loads((ROOT / SIGN_CENSUS).read_text(encoding="utf-8"))["tally"].items():
        tally[int(label_text.split(",")[0].removeprefix("nullity "))] += count
    return dict(tally)


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def label(point: Operand) -> str:
    return " ".join(f"{c:+d}e{p}" for p, c in point)


def build_result() -> dict[str, Any]:
    widths = parallel.ordered_map(width_item, [(n, False) for n in WIDTH_LEVELS], 1)
    mutant_widths = parallel.ordered_map(width_item, [(n, True) for n in MUTANT_WIDTH_LEVELS], 1)
    unit_items = [(n, p) for n in UNIT_BOND_LEVELS for p in range(1, 1 << n)]
    unit_bonds = parallel.ordered_map(unit_bond_item, unit_items)
    by_level: dict[int, Counter[int]] = {n: Counter() for n in UNIT_BOND_LEVELS}
    for (n, _p), value in zip(unit_items, unit_bonds, strict=True):
        by_level[n][value] += 1
    point_items = [(name, n) for name in NAMED for n in POINT_BOND_LEVELS if n >= 5 or name == "e1+e10"]
    point_bonds = parallel.ordered_map(point_bond_item, point_items, 1)
    named_bonds: dict[str, dict[str, int]] = {name: {} for name in NAMED}
    for (name, n), value in zip(point_items, point_bonds, strict=True):
        named_bonds[name][str(n)] = value

    census5 = parallel.ordered_map(census5_item, list(range(2, 30)), 1)
    without: Counter[int] = Counter()
    with16: Counter[int] = Counter()
    eight: list[Operand] = []
    higher: list[Operand] = []
    for chunk in census5:
        without.update(chunk["without"])
        with16.update(chunk["with16"])
        eight.extend(chunk["eight"])
        higher.extend(chunk["higher"])
    census7 = parallel.ordered_map(census7_item, list(A7_B), 1)
    tally7: Counter[int] = Counter()
    with64: Counter[int] = Counter()
    first7: dict[int, Operand] = {}
    for chunk in census7:
        tally7.update(chunk["tally"])
        with64.update(chunk["with64"])
        for k, point in chunk["first"].items():
            first7.setdefault(k, point)
    census6 = parallel.ordered_map(census6_item, list(range(2, 62)), 1)
    tally6: Counter[int] = Counter()
    first6: dict[int, Operand] = {}
    failures = checked = 0
    for chunk in census6:
        tally6.update(chunk["tally"])
        for k, point in chunk["first"].items():
            first6.setdefault(k, point)
        failures += chunk["doubling_failures"]
        checked += chunk["doubling_checked"]

    family = parallel.ordered_map(spectrum_item, [(5, point) for point in eight])
    family_summary: Counter[str] = Counter()
    for row in family:
        family_summary[f"kernel {row['kernel']}"] += 1
        for kind in ("w1", "w2"):
            form = row[kind]
            family_summary[f"{kind} square"] += int(form["square"])
            family_summary[f"{kind} degree {form.get('degree')}"] += 1
            family_summary[f"{kind} squarefree"] += int(form.get("squarefree", False))
    higher_rows = parallel.ordered_map(spectrum_item, [(5, point) for point in higher])
    higher_summary: Counter[str] = Counter()
    for row in higher_rows:
        higher_summary[f"kernel {row['kernel']}"] += 1
        for kind in ("w1", "w2"):
            form = row[kind]
            higher_summary[f"{kind} square"] += int(form["square"])
            higher_summary[f"{kind} degree k/4"] += int(form.get("degree") == row["kernel"] // 4)
            higher_summary[f"{kind} squarefree"] += int(form.get("squarefree", False))
        higher_summary["squarefree for w1 or w2"] += int(
            row["w1"].get("squarefree", False) or row["w2"].get("squarefree", False)
        )
    census7w = parallel.ordered_map(census7_item, list(A7_WIDE_B), 1)
    tally7w: Counter[int] = Counter()
    with64w: Counter[int] = Counter()
    first7w: dict[int, Operand] = {}
    for chunk in census7w:
        tally7w.update(chunk["tally"])
        with64w.update(chunk["with64"])
        for k, point in chunk["first"].items():
            first7w.setdefault(k, point)
    a7_labels = list(A7_NAMED_NULLITY) + [f"first of nullity {k}: {label(first7[k])}" for k in sorted(first7) if k > 0]
    a7_labels += [f"wide first of nullity {k}: {label(first7w[k])}" for k in sorted(first7w) if k > 0]
    a7_points = [(7, NAMED[name]) for name in A7_NAMED_NULLITY] + [(7, first7[k]) for k in sorted(first7) if k > 0]
    a7_points += [(7, first7w[k]) for k in sorted(first7w) if k > 0]
    a7_spectra = dict(zip(a7_labels, parallel.ordered_map(spectrum_item, a7_points, 1), strict=True))
    named_points = [(5, NAMED[name]) for name in NAMED]
    a6_points = [(6, NAMED["e1+e10"]), (6, NAMED["e3+e20"])] + [(6, first6[k]) for k in sorted(first6) if k > 0]
    spectra = parallel.ordered_map(spectrum_item, named_points + a6_points, 1)
    named_spectra = {name: spectra[i] for i, name in enumerate(NAMED)}
    a6_labels = ["e1+e10", "e3+e20"] + [f"first of nullity {k}: {label(first6[k])}" for k in sorted(first6) if k > 0]
    a6_spectra = {name: spectra[len(NAMED) + i] for i, name in enumerate(a6_labels)}

    control_kinds = ["mutant", "skew", "coordinate", "dense", "kernel"]
    controls = dict(zip(control_kinds, parallel.ordered_map(control_item, control_kinds, 1), strict=True))
    symmetry = dict(zip(NAMED, parallel.ordered_map(symmetry_item, list(NAMED), 1), strict=True))
    mechanism_points = [(5, NAMED[name]) for name in NAMED] + a6_points + a7_points
    mechanism_labels = (
        [f"A5 {name}" for name in NAMED] + [f"A6 {name}" for name in a6_labels] + [f"A7 {name}" for name in a7_labels]
    )
    mechanism = dict(zip(mechanism_labels, parallel.ordered_map(mechanism_item, mechanism_points, 1), strict=True))
    shift_points = [(5, NAMED[name]) for name in NAMED] + [(7, first7w[28])]
    shift_labels = [f"A5 {name}" for name in NAMED] + [f"A7 wide first of nullity 28: {label(first7w[28])}"]
    shift = dict(zip(shift_labels, parallel.ordered_map(shift_item, shift_points, 1), strict=True))
    unit_pairs: dict[str, Any] = {}
    for box, items in unit_pair_boxes().items():
        box_tally: Counter[int] = Counter()
        departures = 0
        for chunk in parallel.ordered_map(unit_pair_item, items, 1):
            box_tally.update(chunk["tally"])
            departures += chunk["departures"]
        unit_pairs[box] = {
            "points": sum(box_tally.values()),
            "tally": {str(k): v for k, v in sorted(box_tally.items())},
            "departures": departures,
        }
    repeated = dict(
        zip(
            REPEATED_ROOT,
            parallel.ordered_map(repeated_root_item, [(6, y) for y in REPEATED_ROOT.values()], 1),
            strict=True,
        )
    )
    return {
        "unit_pair_nullity": unit_pairs,
        "repeated_root": repeated,
        "width": {str(n): row for n, row in zip(WIDTH_LEVELS, widths, strict=True)},
        "width_mutant": {
            str(n): row["max_top_down"] for n, row in zip(MUTANT_WIDTH_LEVELS, mutant_widths, strict=True)
        },
        "unit_bond": {str(n): {str(v): c for v, c in sorted(by_level[n].items())} for n in UNIT_BOND_LEVELS},
        "named_bond": named_bonds,
        "spectra_a5_family": {"points": len(family), "summary": dict(sorted(family_summary.items()))},
        "spectra_named": named_spectra,
        "spectra_a6": a6_spectra,
        "spectra_a5_higher": {"points": len(higher_rows), "summary": dict(sorted(higher_summary.items()))},
        "spectra_a7": a7_spectra,
        "census_a7": {
            "tally": {str(k): v for k, v in sorted(tally7.items())},
            "with_64": {str(k): v for k, v in sorted(with64.items())},
        },
        "census_a7_wide": {
            "tally": {str(k): v for k, v in sorted(tally7w.items())},
            "with_64": {str(k): v for k, v in sorted(with64w.items())},
        },
        "controls_square": controls,
        "symmetry": symmetry,
        "mechanism": mechanism,
        "shift_w_h": shift,
        "census_a5": {
            "without_16": {str(k): v for k, v in sorted(without.items())},
            "with_16": {str(k): v for k, v in sorted(with16.items())},
        },
        "census_a6": {
            "tally": {str(k): v for k, v in sorted(tally6.items())},
            "doubling_failures": failures,
            "doubling_checked": checked,
        },
        "sources": sources(),
    }


def validate(result: dict[str, Any]) -> None:
    for n in WIDTH_LEVELS:
        row = result["width"][str(n)]
        require(row["max_bottom_up_at_pair_boundaries"] <= 10, f"K1: boundary width at most 10 at n = {n}")
        if n >= 4:
            require(row["max_bottom_up_at_pair_boundaries"] == 6, f"boundary width 6 at n = {n}")
        if n >= 5:
            require(row["max_top_down"] == 20 and row["max_bottom_up"] == 11, f"K1: widths 20 and 11 at n = {n}")
        for key in BASIS_IDENTITIES:
            require(row[key], f"K10: {key} at n = {n}")
    mutant = [result["width_mutant"][str(n)] for n in MUTANT_WIDTH_LEVELS]
    require(all(a < b for a, b in itertools.pairwise(mutant)), "K2: the mutant width increases strictly")
    require(tuple(mutant) == MUTANT_WIDTHS, "the mutant widths of the README")
    for n in UNIT_BOND_LEVELS:
        require(max(int(v) for v in result["unit_bond"][str(n)]) <= 3, f"K3: every unit has bond at most 3 at n = {n}")
        require(sum(result["unit_bond"][str(n)].values()) == (1 << n) - 1, f"every unit read at n = {n}")
        values = {int(v) for v in result["unit_bond"][str(n)]}
        require(values == UNIT_BOND_VALUES.get(n, {2, 3}), f"the unit bond values of the README at n = {n}")
    require(all(v == 5 for v in result["named_bond"]["e1+e10"].values()), "K3: e1+e10 has bond 5 at n = 4 to 9")
    for name, row in result["named_bond"].items():
        require(len({row[str(n)] for n in (6, 7, 8, 9)}) == 1, f"K3: bond of {name} constant at n = 6 to 9")
        require(set(row.values()) == {NAMED_BOND[name]}, f"bond of {name} at n = 5 to 9")
    family = result["spectra_a5_family"]
    require(family["points"] == A5_TALLY[8], "K4: every nullity-8 point of the A_5 family")
    require(family["summary"]["kernel 8"] == family["points"], "K4: every family point has nullity 8")
    for kind in ("w1", "w2"):
        require(family["summary"][f"{kind} square"] == family["points"], f"K4: {kind} square on the family")
        require(family["summary"][f"{kind} degree 2"] == family["points"], f"K4: {kind} degree k/4 on the family")
    for kind in ("w1", "w2"):
        require(family["summary"][f"{kind} squarefree"] == family["points"], f"K4: {kind} squarefree on the family")
    for name, row in result["spectra_named"].items():
        require(row["kernel"] == NAMED_NULLITY[name], f"kernel dimension of {name}")
        for kind in ("w1", "w2"):
            require(row[kind]["square"] and row[kind]["degree"] == row["kernel"] // 4, f"K4: {kind} at {name}")
        require(row["w1"]["squarefree"] and row["w2"]["squarefree"], f"K4: squarefree at {name}")
    a6 = result["spectra_a6"]
    require(len(a6) == 12, "two named A_6 points and the first of each of ten nonzero nullities")
    require(a6["e1+e10"]["kernel"] == 16 and a6["e3+e20"]["kernel"] == 24, "kernels of the named A_6 points")
    firsts = {int(name.split(":")[0].removeprefix("first of nullity ")) for name in a6 if name.startswith("first")}
    require(firsts == set(range(4, 41, 4)), "a first point of every nonzero A_6 nullity 4 to 40")
    require(
        all(
            a6[name]["kernel"] == int(name.split(":")[0].removeprefix("first of nullity "))
            for name in a6
            if name.startswith("first")
        ),
        "each first point has its nullity",
    )
    for name, row in result["spectra_a6"].items():
        for kind in ("w1", "w2"):
            require(row[kind]["square"] and row[kind]["degree"] == row["kernel"] // 4, f"K4: {kind} at A_6 {name}")
            require(row[kind]["squarefree"], f"{kind} squarefree at A_6 {name}")
    controls = result["controls_square"]
    require(controls["kernel"]["square"], "K5: the kernel compression is square")
    require(not (controls["mutant"]["square"] or controls["skew"]["square"]), "K5 (a), (b): no square")
    require(controls["coordinate"]["square"], "K5 (c) fails as written: the octonion frame is square")
    require(controls["coordinate"]["octonion_fourth_power"], "K5c'': (x^2 + 666)^4 on the octonion frame")
    require(not controls["dense"]["square"], "K5c': the dense frame is no square")
    for name, row in result["symmetry"].items():
        require(row["kernel"] == NAMED_NULLITY[name], f"K6: kernel of {name}")
        require(row["anticommutant"] == 0, f"K6: zero anticommutant at {name}")
        require(row["commutant"] == NAMED_COMMUTANT[name], f"K6: commutant at {name}")
        require(
            row["anticommutant_without_16"] == NAMED_ANTICOMMUTANT_30[name], f"K9 (d): 30-unit anticommutant at {name}"
        )
        require(
            row["anticommutant_without_16"] == row["commutant"] + row["anticommutant"],
            f"conjugation by J_K splits the 30-unit anticommutant at {name}",
        )
    spectra7 = result["spectra_a7"]
    mechanism = result["mechanism"]
    require(len(mechanism) == len(NAMED) + 12 + len(spectra7), "K9 and K11 at the A_5, A_6 and A_7 points")
    for name, row in mechanism.items():
        for key in ("j_stable", "j_squared_minus_identity", "anticommute", "square_identity"):
            require(row[key], f"K9, K11 (c): {key} at {name}")
        require(row["j_charpoly_power"], f"K13: the compression of the doubling unit is (x^2 + 1)^(k/2) at {name}")
    census7 = result["census_a7"]
    require(
        sum(census7["tally"].values()) + sum(census7["with_64"].values()) == len(A7_B) * 64 * 8 == 14848,
        "K11: the 14,848 points of the A_7 scan",
    )
    require(census7["with_64"] == {"0": 232}, "K11 (a): every scanned point with e_64 has nullity 0")
    require(all(int(k) % 4 == 0 for k in census7["tally"]), "K11 (a): every A_7 nullity is divisible by 4")
    require(census7["tally"] == {str(k): v for k, v in A7_TALLY.items()}, "the A_7 tally of the README")
    wide = result["census_a7_wide"]
    require(wide["with_64"] == {"0": 64}, "K14 (a): the 64 points with e_64 in the wide box have nullity 0")
    require(wide["tally"] == {str(k): v for k, v in A7_WIDE_TALLY.items()}, "the wide A_7 tally of the README")
    require(sum(wide["tally"].values()) + 64 == len(A7_WIDE_B) * 64 * 8 == 4096, "the 4,096 points of the wide A_7 box")
    for name, k in A7_NAMED_NULLITY.items():
        require(spectra7[name]["kernel"] == k, f"K11 (b): nullity {k} of {name} in A_7")
    firsts7 = {
        int(name.split(":")[0].removeprefix("first of nullity ")) for name in spectra7 if name.startswith("first")
    }
    require(firsts7 == {int(k) for k in census7["tally"]} - {0}, "K11 (c): a first point of every nonzero A_7 nullity")
    wide_firsts = {
        int(name.split(":")[0].removeprefix("wide first of nullity "))
        for name in spectra7
        if name.startswith("wide first")
    }
    require(wide_firsts == set(A7_WIDE_TALLY) - {0}, "K14 (b): a first point of every nonzero nullity of the wide box")
    require(
        spectra7.get("wide first of nullity 28: +1e1 +1e2 +1e33 +1e66", {}).get("kernel") == 28,
        "K14 (b): the point with k = 4 mod 8 of the README is read",
    )
    require(
        set(spectra7)
        == set(A7_NAMED_NULLITY)
        | {f"first of nullity {k}: {point}" for k, point in A7_FIRST.items()}
        | {f"wide first of nullity {k}: {point}" for k, point in A7_WIDE_FIRST.items()},
        "K11 (c) and K14 (b): the first points of the README",
    )
    for k, point in A7_FIRST.items():
        require(spectra7[f"first of nullity {k}: {point}"]["kernel"] == k, f"K11 (c): nullity {k} at its first point")
    for k, point in A7_WIDE_FIRST.items():
        require(
            spectra7[f"wide first of nullity {k}: {point}"]["kernel"] == k, f"K14 (b): nullity {k} at its first point"
        )
    shift = result["shift_w_h"]
    require(len(shift) == len(NAMED) + 1, "K15: the seven named points of A_5 and the nullity-28 point of A_7")
    for name, row in shift.items():
        for kind in ("w1", "w2"):
            require(row[kind]["shift"], f"K15: s_t(u) = s_0(u + t^2) for {kind} at {name}")
            require(row[kind]["squarefree_constant"], f"K15: one squarefree flag for every t, {kind} at {name}")
    for name, row in spectra7.items():
        for kind in ("w1", "w2"):
            require(row[kind]["square"] and row[kind]["degree"] == row["kernel"] // 4, f"K11 (c): {kind} at A_7 {name}")
            require(row[kind]["squarefree"], f"{kind} squarefree at A_7 {name}")
    higher = result["spectra_a5_higher"]
    require(higher["points"] == A5_TALLY[12] + A5_TALLY[16] == 1040, "K12: every nullity-12 and nullity-16 point")
    require(
        higher["summary"]["kernel 12"] == A5_TALLY[12] and higher["summary"]["kernel 16"] == A5_TALLY[16],
        "K12: the 1,016 nullity-12 and 24 nullity-16 points",
    )
    for key in ("w1 square", "w2 square", "w1 degree k/4", "w2 degree k/4", "w1 squarefree", "w2 squarefree"):
        require(higher["summary"][key] == higher["points"], f"K12: {key} at every nullity-12 and nullity-16 point")
    require(retained_census() == A5_TALLY, "the constant tally equals the retained sign census")
    require(result["census_a5"]["without_16"] == {str(k): v for k, v in A5_TALLY.items()}, "K7: retained tally")
    require(sum(A5_TALLY.values()) == 29232 and 8 * math.comb(30, 3) == 32480, "A_5 point counts")
    require(result["census_a5"]["with_16"] == {"0": 3248}, "K7: every point with e_16 has nullity 0")
    require(result["census_a6"]["tally"] == {str(k): v for k, v in A6_TALLY.items()}, "K8: A_6 tally")
    require(sum(A6_TALLY.values()) == 8 * math.comb(62, 3) == 302560, "302,560 points with 1 < a < b < c < 64")
    require(result["census_a6"]["doubling_failures"] == 0, "K8: every A_5 point doubles in A_6")
    require(result["census_a6"]["doubling_checked"] == 32480, "K8: the doubling read on every point with c < 32")
    pairs = result["unit_pair_nullity"]
    require({box: row["points"] for box, row in pairs.items()} == UNIT_PAIR_POINTS, "K16, K17: points of each box")
    for box, row in pairs.items():
        require(sum(row["tally"].values()) == row["points"], f"K16, K17: the tally of {box}")
        if box != "a6_unit_norm":
            require(row["departures"] == 0, f"K16, K17: the nullity equals the value of statement 12 on {box}")
            require(all(int(k) % 8 == 0 for k in row["tally"]), f"K16, K17: 8 divides every nullity of {box}")
    require(any(k != "0" for k in pairs["a8_kernels"]["tally"]), "K19: the A_8 box reaches a kernel")
    halved = {k: v // 2 for k, v in A7_TALLY.items()}
    require(pairs["a7_k11_box"]["tally"] == {str(k): v for k, v in halved.items()}, "K16: half the K11 tally")
    unit_norm = {str(k): v for k, v in UNIT_NORM_TALLY.items()}
    require(pairs["a6_unit_norm"]["tally"] == unit_norm, "K17 (c): |p| = 1 reaches 4 modulo 8")
    require(pairs["a6_unit_norm"]["departures"] == 450, "K17 (c): all but the 15 points with s = a depart")
    repeated = result["repeated_root"]
    rows = {"kernel": 8, "anticommutators_scalar": True, "doubling_unit": True}
    require(repeated["scalar"] == rows | {"zero": False}, "K18 (a)")
    require(repeated["zero"] == rows | {"zero": True}, "K18 (b)")
    control = {"kernel": 16, "zero": False, "anticommutators_scalar": False, "doubling_unit": True}
    require(repeated["control"] == control, "K18 (c): e1+e10 fails the scalar test")
    require(result["sources"] == sources(), "source digests")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


MECHANISM_CONTROLS = {
    8: {"anticommute", "square_identity"},
    15: {"j_stable", "j_squared_minus_identity", "j_charpoly_power", "square_identity"},
}
"""The fields of mechanism_item that fail at e_1 + e_10 in A_5 when e_8 or e_15 takes the place of e_16."""


def self_test() -> None:
    """Each control pairs a property of the true input with a mutant on which it fails."""
    require(square_form(fmpq_poly([4, 0, 5, 0, 1]) ** 2)["square"], "a square s(x^2)^2 reads square")
    require(
        not square_form(fmpq_poly([4, 0, 5, 0, 1]) * fmpq_poly([3, 0, 1]))["square"], "a non-square reads non-square"
    )
    require(not square_form(fmpq_poly([0, 1, 1]) ** 2)["square"], "a square of an odd-degree term is no s(x^2)^2")
    require(not square_form(fmpq_poly([1, 0, 1]) ** 4)["squarefree"], "a repeated root of s is reported")
    parity = np.array([[bin(a ^ b).count("1") & 1 for b in range(16)] for a in range(16)], dtype=np.uint8)
    require(max(layered_widths(parity, 4, True)) == 2, "parity has layered width 2")
    crossed = np.array(
        [[sum((a >> i & 1) & (b >> (3 - i) & 1) for i in range(4)) & 1 for b in range(16)] for a in range(16)],
        dtype=np.uint8,
    )
    require(max(layered_widths(crossed, 4, True)) > 2, "the crossed pairing exceeds width 2")
    identity = [[1 if r == q else 0 for q in range(16)] for r in range(16)]
    require(bond_dimensions(identity, 4) == [1, 1, 1], "the identity has bond dimension 1")
    swap = [[1 if r == (q >> 2 | (q & 3) << 2) else 0 for q in range(16)] for r in range(16)]
    require(max(bond_dimensions(swap, 4)) > 1, "a swap of the bit halves exceeds bond dimension 1")
    require(unit_bond_item((5, 1)) <= 3 and point_bond_item(("e1+e10", 5)) == 5, "bond of e_1 and e_1 + e_10")
    require(nullity(5, NAMED["e1+e10"]) == 8 and nullity(5, ((1, 1), (9, 1))) == 0, "nullity of e1+e10 and e1+e9")
    require(control_item("kernel")["square"], "the kernel compression is square")
    require(not control_item("mutant")["square"], "the mutant sign table removes the square")
    rows = left_matrix(5, NAMED["e1+e10"])
    require(fmpz_mat(rows) * kernel_frame(rows) == fmpz_mat(32, 8), "the kernel frame is annihilated")
    require(not square_form(2 * fmpq_poly([1, 0, 1]) ** 2)["square"], "a non-square content reads non-square")
    require(not square_form(-(fmpq_poly([1, 0, 1]) ** 2))["square"], "a negative content reads non-square")
    require(square_form(fmpq_poly([4]) * fmpq_poly([1, 0, 1]) ** 2)["square"], "a square content reads square")
    require(retained_census() == A5_TALLY, "the retained census tally")
    frame = kernel_frame(left_matrix(5, NAMED["e1+e10"]))
    other = compression(frame, left_matrix(5, ((8, 1),)))
    broken = any(
        other * c + c * other != fmpq_mat(8, 8)
        for u in range(1, 32)
        if u != 8
        for c in [compression(frame, left_matrix(5, ((u, 1),)))]
    )
    require(broken, "a unit other than the doubling unit fails to anticommute with some unit compression")
    point = (5, NAMED["e1+e10"])
    mechanism = mechanism_item(point)
    require(mechanism.pop("kernel") == 8 and all(mechanism.values()), "K9: each field holds for the doubling unit")
    for unit, fails in MECHANISM_CONTROLS.items():
        row = mechanism_item(point, unit)
        require({key for key in mechanism if not row[key]} == fails, f"K9 control: e_{unit} fails {sorted(fails)}")
    true_signs = np.array([[cd_core.cd_sign(16, p, q) for q in range(16)] for p in range(16)], dtype=np.int8)
    require(np.array_equal(doubling_table(4), true_signs), "the doubling rule gives the cd_sign table at n = 4")
    require(not np.array_equal(doubling_table(4, conjugate=False), true_signs), "the rule without conjugation differs")
    require(all(basis_identities(true_signs).values()), "the basis identities hold on the true table")
    opposite = true_signs.T.copy()
    require(all(basis_identities(opposite).values()), "the opposite algebra keeps the three basis identities")
    require(not np.array_equal(opposite, doubling_table(4)), "the doubling rule rejects the opposite algebra")
    paired = true_signs.copy()
    paired[3, 5] *= -1
    paired[3, 6] *= -1
    identities = basis_identities(paired)
    require(
        identities["unit_skew"] and not identities["conjugation_reverses"],
        "a skew-preserving flip of (3, 5) and (3, 6) breaks the conjugation identity",
    )
    require(not identities["doubling_unit_anticommutes"], "the paired flip breaks the anticommutation identity")
    frame = kernel_frame(left_matrix(5, NAMED["e1+e10"]))
    w1 = operand_w(5, "w1")
    require(shift_check(5, frame, w1, 16)["shift"], "K15 control: the e_16 shift moves the roots of s together")
    require(not shift_check(5, frame, w1, 15)["shift"], "K15 control: a shift on e_15 does not")
    crossing = shift_check(5, frame, ((1, 3), (18, 3)), 1)
    require(not crossing["squarefree_constant"], "K15 control: a shift on e_1 changes whether s is squarefree")
    for p, q in ((3, 5), (8, 6), (1, 9)):
        flipped = true_signs.copy()
        flipped[p, q] *= -1
        require(not all(basis_identities(flipped).values()), f"a flipped entry ({p}, {q}) breaks a basis identity")
    exception = unit_pair_item((4, (((1, 1),),), (2,)))
    require(exception["departures"] == 1, "K17 control: at |p| = 1, p orthogonal to q, the value of statement 12 fails")
    require(unit_pair_item((4, (((1, 1),),), (1,)))["departures"] == 0, "K17: at |p| = 1, p = q, the value holds")
    for s in (2, 16, 17):
        case = unit_pair_item((4, (((1, 1), (10, 2)),), (s,)))
        require(case == {"tally": {8: 1}, "departures": 0}, f"K17: nullity 8 and its value at q = e_{s}")
    case = unit_pair_item((5, (((1, 1), (2, 1), (25, 1)),), (17, 32, 33)))
    require(case == {"tally": {8: 2, 16: 1}, "departures": 0}, "K16: one unit of each case at |p|^2 = 3")
    case = unit_pair_item((5, (((1, 1), (2, 1), (9, 1)),), (50,)))
    require(case == {"tally": {16: 1}, "departures": 0}, "K16: both kernels of the case q = e_(h + r) are nonzero")
    scalar, control = (repeated_root_item((6, REPEATED_ROOT[name])) for name in ("scalar", "control"))
    row = {"kernel": 8, "zero": False, "anticommutators_scalar": True, "doubling_unit": True}
    require(scalar == row, "K18: scalar anticommutators of nonzero forms")
    require(not scalar_anticommutators([fmpq_mat(2, 2, [1, 0, 0, 2])], 2), "K18 control: a square that is not scalar")
    require(not control["anticommutators_scalar"] and control["doubling_unit"], "K18 control: e_1 + e_10")
    require(
        not repeated_root_item((5, REPEATED_ROOT["control"]))["anticommutators_scalar"],
        "K18 control: e_1 + e_10 in A_5, where the units below e_16 alone have scalar anticommutators",
    )
    for unit in MECHANISM_CONTROLS:
        row = repeated_root_item((5, REPEATED_ROOT["control"]), unit)
        require(not row["doubling_unit"], f"K18 control: e_{unit} in place of the doubling unit")
    stretch = fmpq_mat(2, 2, [1, 0, 0, 2])
    require(pencil_symmetry([stretch], 2, -1) == 2, "the diagonal matrices commute with diag(1, 2)")
    require(pencil_symmetry([stretch], 2, 1) == 0, "no nonzero matrix anticommutes with diag(1, 2)")
    turn, flip = fmpq_mat(2, 2, [0, -1, 1, 0]), fmpq_mat(2, 2, [1, 0, 0, -1])
    require(doubling_unit_holds(turn, [flip], 2), "a turn squares to -1 and anticommutes with a reflection")
    require(not doubling_unit_holds(flip, [turn], 2), "K18 control: a unit whose square is 1")
    require(not doubling_unit_holds(turn, [flip, turn], 2), "K18 control: a form that commutes with the unit")
    require(census7_item(3)["with64"] == {0: 8}, "the eight points e_1 +- e_2 +- e_3 +- e_64 have nullity 0")
    require(nullity(7, NAMED["e1+e10"]) == 32, "e_1 + e_10 doubles twice into A_7")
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
