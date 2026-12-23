"""Record of the kernel-limit tree of A_5: limits of ker L along lines and arcs, order by order on the kernel.

Claim. docs/evidence/a5-kernel-limit-tree/predictions.md states E1 to E7 with their falsifiers, committed before this
producer. At the W8 point y_0 = e_1 + e_10 the limit of ker L_(y_0 + s w) as s -> 0 is read on K = ker L_(y_0): the
first-order form C1_w = K^T L_w K decides the 930 signed two-term directions into ranks 8, 0 and 4 (E2); where its
rank is 4 the limit is K ker C1_w (E3); where C1_w = 0 the second-order form C2_w = K^T L_w X_w, L_(y_0) X_w = -L_w K,
decides them again (E4, E5). The sign rows of cd_core are affine functions plus at most 2 (n - 1) prefix point
indicators (E6). On the retained W8 -> N- slice the same reading gives the valuations of the invariant factors and the
limit planes of the arcs a, b, c and b-tangent of A5-741 (E7).

Certificate. A limit is certified apart from the reduction that predicts it: the s^0 coefficients of the polynomial
kernel vectors of degree at most N of a polynomial matrix A(s) lie in the limit of ker A(s), and once their span has
the dimension of ker A(s_1) at one rational s_1 (an upper bound for the generic nullity) it is the limit.

Arithmetic. Python integers, Fraction and python-flint fmpz_mat and fmpq_mat; a Gaussian rational matrix is a pair of
rational matrices and every complex rank is half the rank of its real form [[A, -B], [B, A]]. The slice entries and
arcs are expanded once with sympy in the polynomial ring Q[r, j] and reduced by j^2 = -1. No random draw enters.
Independent items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_kernel_limit_tree.py --out PATH
    "$PYTHON" -B -W error scripts/a5_kernel_limit_tree.py --check PATH
    "$PYTHON" -B -W error scripts/a5_kernel_limit_tree.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

import sympy as sp
from flint import fmpq, fmpq_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

SCHEMA = "gororoba.a5.kernel-limit-tree/1"
DIM = 32
Y0 = ((1, 1), (10, 1))
INVERTIBLE = ((1, 1), (9, 1))
S1 = Fraction(1, 7)
R1 = Fraction(3, 7)
MAX_CERTIFICATE_DEGREE = 8
MAX_JET_ORDER = 6
SIGN_LEVELS = tuple(range(1, 11))
STATEMENT3 = ((9, 1, 26), (2, 1, 17))
RUNS = ROOT / "docs" / "evidence" / "a5-exceptional-fibers" / "working" / "runs"
SLICE_SCRIPT = RUNS / "w8-induced-slice-map" / "map-wm-qi.sing"
ARC_SOURCE = RUNS / "w8-nm-real-limits" / "w8_nm_real_limits.py"
ARC_NAMES = ("a", "b", "c", "b-tangent")
ARC_CONTROL = "b-flip"
SLICE_VARIABLES = tuple(f"s{k}" for k in range(1, 10))
C_ENTRY = re.compile(r"^C\[(\d+),(\d+)\]=(.*?); C\[(\d+),(\d+)\]=-C\[(\d+),(\d+)\];$")
ARC_ENTRY = re.compile(r'^\s+"([a-z-]+)": \((.*)\),$')
SAFE = re.compile(r"^[0-9a-z()*+\-/^ ]*$")

Matrix = list[list[Fraction]]
Complex = tuple[Matrix, Matrix]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# Exact linear algebra on Fraction matrices through python-flint.


def zeros(rows: int, cols: int) -> Matrix:
    return [[Fraction(0)] * cols for _ in range(rows)]


def to_flint(m: Matrix) -> fmpq_mat:
    rows, cols = len(m), len(m[0]) if m else 0
    return fmpq_mat(rows, cols, [fmpq(x.numerator, x.denominator) for row in m for x in row])


def from_flint(m: fmpq_mat) -> Matrix:
    return [[Fraction(int(x.p), int(x.q)) for x in row] for row in m.tolist()]


def rank(m: Matrix) -> int:
    return int(to_flint(m).rank()) if m and m[0] else 0


def nullspace(m: Matrix) -> Matrix:
    """Columns spanning the rational kernel of m, as a len(m[0]) x k matrix."""
    numer, _ = to_flint(m).numer_denom()
    basis, nullity = numer.nullspace()
    cols = [[Fraction(int(basis[row, c])) for row in range(basis.nrows())] for c in range(int(nullity))]
    return [[col[row] for col in cols] for row in range(len(m[0]))]


def mul(a: Matrix, b: Matrix) -> Matrix:
    return from_flint(to_flint(a) * to_flint(b))


def transpose(m: Matrix) -> Matrix:
    return [list(col) for col in zip(*m, strict=True)] if m else []


def hstack(*blocks: Matrix) -> Matrix:
    return [sum((list(block[row]) for block in blocks), []) for row in range(len(blocks[0]))]


def columns(m: Matrix) -> int:
    return len(m[0]) if m else 0


def span_rank(m: Matrix) -> int:
    return rank(m) if columns(m) else 0


def same_span(a: Matrix, b: Matrix) -> bool:
    ra, rb = span_rank(a), span_rank(b)
    return ra == rb and span_rank(hstack(a, b)) == ra


def projector(basis: Matrix) -> Matrix:
    gram = to_flint(mul(transpose(basis), basis))
    return mul(mul(basis, from_flint(gram.inv())), transpose(basis))


def trace(m: Matrix) -> Fraction:
    return sum((m[k][k] for k in range(len(m))), Fraction(0))


def canonical(basis: Matrix) -> tuple[str, ...]:
    """The reduced row echelon form of the row space of basis^T: equal for equal column spans."""
    reduced, r = to_flint(transpose(basis)).rref()
    return tuple(str(x) for row in reduced.tolist()[: int(r)] for x in row)


# Left multiplication in A_5 and the sign rows of every A_n.


def left(terms: tuple[tuple[int, int], ...], dim: int = DIM) -> Matrix:
    m = zeros(dim, dim)
    for index, coefficient in terms:
        for q in range(dim):
            m[index ^ q][q] += coefficient * cd_core.cd_sign(dim, index, q)
    return m


def direction(item: tuple[int, int, int]) -> tuple[tuple[int, int], ...]:
    i, sigma, j = item
    return ((i, 1), (j, sigma))


def directions() -> list[tuple[int, int, int]]:
    return [(i, sigma, j) for i, j in itertools.combinations(range(1, DIM), 2) for sigma in (1, -1)]


@functools.lru_cache(maxsize=4)
def frame(terms: tuple[tuple[int, int], ...] = Y0) -> dict[str, Any]:
    l0 = left(terms)
    kernel = nullspace(l0)
    skew = all(l0[a][b] == -l0[b][a] for a in range(DIM) for b in range(DIM))
    return {"l0": l0, "kernel": kernel, "skew": skew}


def pencil(l0: Matrix, lw: Matrix, s: Fraction) -> Matrix:
    return [[l0[a][b] + s * lw[a][b] for b in range(DIM)] for a in range(DIM)]


def certificate(coefficients: list[Matrix], target: int, max_degree: int) -> tuple[int, Matrix]:
    """The least N <= max_degree at which the s^0 parts of the degree-N polynomial kernel vectors of
    sum_k coefficients[k] s^k span a space of dimension target, and that span; (-1, []) when none does."""
    size = len(coefficients[0])
    top = len(coefficients) - 1
    for degree in range(max_degree + 1):
        blocks_out, blocks_in = degree + 1 + top, degree + 1
        system = zeros(size * blocks_out, size * blocks_in)
        for col in range(blocks_in):
            for k, coefficient in enumerate(coefficients):
                for a in range(size):
                    for b in range(size):
                        system[(col + k) * size + a][col * size + b] = coefficient[a][b]
        kernel = nullspace(system)
        head = [kernel[a] for a in range(size)]
        if columns(kernel) and span_rank(head) == target:
            return degree, head
    return -1, []


def direction_item(args: tuple[tuple[int, int, int], tuple[tuple[int, int], ...]]) -> dict[str, Any]:
    """First and second order on one direction w at the point y, with the certificate where the order decides."""
    item, terms = args
    base = frame(terms)
    l0, kernel = base["l0"], base["kernel"]
    lw = left(direction(item))
    c1 = mul(mul(transpose(kernel), lw), kernel)
    row: dict[str, Any] = {"direction": list(item), "rank1": rank(c1)}
    nullity = DIM - rank(pencil(l0, lw, S1))
    row["nullity_s1"] = nullity
    plane: Matrix = []
    if row["rank1"] == 0:
        gram = mul(l0, transpose(l0))
        shift = mul(kernel, transpose(kernel))
        metric = [[gram[a][b] + shift[a][b] for b in range(DIM)] for a in range(DIM)]
        solved = from_flint(to_flint(metric).solve(to_flint(mul(lw, kernel))))
        x = [[-v for v in r] for r in mul(transpose(l0), solved)]
        residual = mul(l0, x)
        target = mul(lw, kernel)
        require(
            all(residual[a][b] == -target[a][b] for a in range(DIM) for b in range(columns(kernel))), "L0 X = -Lw K"
        )
        c2 = mul(mul(transpose(kernel), lw), x)
        row["rank2"] = rank(c2)
        if columns(kernel) - row["rank2"] == nullity and 0 < nullity < columns(kernel):
            plane = mul(kernel, nullspace(c2))
        elif row["rank2"] == 0 and nullity == columns(kernel):
            plane = kernel
    elif columns(kernel) - row["rank1"] == nullity and nullity > 0:
        plane = mul(kernel, nullspace(c1))
    if plane:
        degree, head = certificate([l0, lw], nullity, MAX_CERTIFICATE_DEGREE)
        row["certificate_degree"] = degree
        row["certificate_equals_plane"] = degree >= 0 and same_span(head, plane)
        moved = mul(lw, plane)
        row["constant_plane"] = all(v == 0 for r in moved for v in r)
        row["plane"] = list(canonical(plane))
    return row


def tree(terms: tuple[tuple[int, int], ...] = Y0) -> list[dict[str, Any]]:
    return parallel.ordered_map(direction_item, [(item, terms) for item in directions()], min_items=1)


def plane_matrix(key: list[str]) -> Matrix:
    values = [Fraction(v) for v in key]
    rows = len(values) // DIM
    return transpose([values[r * DIM : (r + 1) * DIM] for r in range(rows)])


def plane_summary(rows: list[dict[str, Any]], kernel: Matrix) -> dict[str, Any]:
    keys = sorted({tuple(r["plane"]) for r in rows if "plane" in r})
    projectors = [projector(plane_matrix(list(k))) for k in keys]
    full = projector(kernel)
    traces = sorted({str(trace(mul(p, q))) for p, q in itertools.combinations(projectors, 2)})
    pairs = [
        [a, b]
        for a, b in itertools.combinations(range(len(keys)), 2)
        if all(projectors[a][x][y] + projectors[b][x][y] == full[x][y] for x in range(DIM) for y in range(DIM))
    ]
    return {"keys": [list(k) for k in keys], "traces": traces, "complementary_pairs": pairs}


# E6: the sign rows as an affine part plus prefix point indicators.


def sign_bit(n: int, m: int, x: int) -> int:
    return (1 - cd_core.cd_sign(1 << n, m, x)) // 2


def recursive_bit(n: int, m: int, x: int, drop_partner: bool = False) -> int:
    """f_m(y, xi) = f_(m')(y) + xi (N(m') + d_0(y) + d_(m')(y)) + alpha (1 + d_0(y) + xi).

    drop_partner removes d_(m').
    """
    value = 0
    for k in range(n, 0, -1):
        half = 1 << (k - 1)
        low, alpha = m & (half - 1), (m >> (k - 1)) & 1
        y, xi = x & (half - 1), (x >> (k - 1)) & 1
        d0 = int(y == 0)
        dm = 0 if drop_partner else int(y == low)
        value ^= (xi & (int(low != 0) ^ d0 ^ dm)) ^ (alpha & (1 ^ d0 ^ xi))
    return value


def unrolled(n: int, m: int) -> tuple[list[tuple[int, int, int]], list[int]]:
    """Indicators (length, pattern, coefficient 1) and the affine part (constant, then one coefficient per bit)."""
    indicators: list[tuple[int, int, int]] = []
    affine = [0] * (n + 1)
    for k in range(1, n + 1):
        low = m & ((1 << (k - 1)) - 1)
        alpha = (m >> (k - 1)) & 1
        if low:
            # xi (1 + d_0 + d_low) + alpha (1 + d_0 + xi)
            #   = xi (1 + alpha) + alpha + [y = 0, xi = 1 + alpha] + [y = low, xi = 1]
            affine[0] ^= alpha
            affine[k] ^= 1 ^ alpha
            indicators.append((k, ((1 ^ alpha) << (k - 1)), 1))
            indicators.append((k, low | (1 << (k - 1)), 1))
        elif alpha:
            # alpha (1 + d_0 + xi) with d_0 = d_low: 1 + xi + [y = 0]; at k = 1 the indicator is the constant 1
            affine[0] ^= 1
            affine[k] ^= 1
            if k == 1:
                affine[0] ^= 1
            else:
                indicators.append((k - 1, 0, 1))
    return indicators, affine


def evaluate(n: int, indicators: list[tuple[int, int, int]], affine: list[int], x: int) -> int:
    value = affine[0]
    for k in range(1, n + 1):
        value ^= affine[k] & (x >> (k - 1)) & 1
    for length, pattern, _ in indicators:
        value ^= int(x & ((1 << length) - 1) == pattern)
    return value


def sign_item(args: tuple[int, int]) -> dict[str, int]:
    n, m = args
    indicators, affine = unrolled(n, m)
    expected = sum(2 if m % (1 << (k - 1)) else (m >> (k - 1)) & 1 for k in range(2, n + 1))
    require(len(indicators) == expected, f"indicator count of row {m} at n = {n}")
    mismatches = unrolled_mismatches = control = 0
    for x in range(1 << n):
        truth = sign_bit(n, m, x)
        mismatches += int(recursive_bit(n, m, x) != truth)
        unrolled_mismatches += int(evaluate(n, indicators, affine, x) != truth)
        control += int(recursive_bit(n, m, x, drop_partner=True) != truth)
    return {
        "n": n,
        "m": m,
        "indicators": len(indicators),
        "mismatches": mismatches,
        "unrolled_mismatches": unrolled_mismatches,
        "control": control,
    }


def sign_summary(levels: tuple[int, ...] = SIGN_LEVELS) -> list[dict[str, Any]]:
    items = [(n, m) for n in levels for m in range(1 << n)]
    rows = parallel.ordered_map(sign_item, items, min_items=1)
    out = []
    for n in levels:
        mine = [r for r in rows if r["n"] == n]
        top = max(r["indicators"] for r in mine)
        out.append(
            {
                "n": n,
                "mismatches": sum(r["mismatches"] for r in mine),
                "unrolled_mismatches": sum(r["unrolled_mismatches"] for r in mine),
                "control_mismatches": sum(r["control"] for r in mine),
                "max_indicators": top,
                "rows_at_max": sorted(r["m"] for r in mine if r["indicators"] == top),
            }
        )
    return out


# E7: the retained W8 -> N- slice and arcs.


def arcs() -> dict[str, tuple[str, ...]]:
    found: dict[str, tuple[str, ...]] = {}
    for line in ARC_SOURCE.read_text(encoding="utf-8").splitlines():
        hit = ARC_ENTRY.match(line)
        if hit:
            found[hit.group(1)] = tuple(part.strip().strip('"') for part in hit.group(2).split('", "'))
    require(set(ARC_NAMES) | {ARC_CONTROL} <= set(found), f"arcs of {ARC_SOURCE.name}: {sorted(found)}")
    require(all(len(v) == 9 for v in found.values()), "every arc has nine slice coordinates")
    return found


def slice_entries() -> dict[tuple[int, int], str]:
    entries: dict[tuple[int, int], str] = {}
    for line in SLICE_SCRIPT.read_text(encoding="utf-8").splitlines():
        if not line.startswith("C["):
            continue
        hit = C_ENTRY.match(line)
        if hit is None:
            raise ValueError(f"unparsed C line: {line[:60]}")
        a, b, ma, mb, oa, ob = (int(hit.group(k)) for k in (1, 2, 4, 5, 6, 7))
        require((ma, mb, oa, ob) == (b, a, a, b) and a < b, f"C[{a},{b}] is no upper-triangle entry with its mirror")
        require(SAFE.match(hit.group(3)) is not None, f"C[{a},{b}] leaves the polynomial alphabet")
        entries[(a, b)] = hit.group(3)
    require(len(entries) == 105, f"{len(entries)} C entries, expected 105")
    return entries


def arc_coefficients(name: str) -> list[Complex]:
    """The Gaussian rational coefficient matrices of C(s(r)) in r."""
    r, j = sp.symbols("r j")
    slots = sp.symbols(" ".join(SLICE_VARIABLES))
    arc = arcs()[name]
    image = {slots[k]: sp.sympify(arc[k].replace("^", "**"), locals={"r": r}) for k in range(9)}
    table: dict[tuple[int, int], dict[int, tuple[Fraction, Fraction]]] = {}
    top = 0
    for (a, b), text in slice_entries().items():
        expression = sp.sympify(
            text.replace("^", "**").replace("i", "j"), locals={"j": j, **dict(zip(SLICE_VARIABLES, slots, strict=True))}
        )
        poly = sp.Poly(sp.expand(expression.subs(image)), r, j, domain="QQ")
        terms: dict[int, list[Fraction]] = {}
        for (dr, dj), coefficient in poly.terms():
            value = Fraction(int(coefficient.numerator), int(coefficient.denominator)) * (-1 if dj % 4 in (2, 3) else 1)
            slot = terms.setdefault(dr, [Fraction(0), Fraction(0)])
            slot[dj % 2] += value
        table[(a, b)] = {d: (v[0], v[1]) for d, v in terms.items()}
        top = max([top, *terms])
    out: list[Complex] = []
    for d in range(top + 1):
        real, imag = zeros(15, 15), zeros(15, 15)
        for (a, b), terms_ab in table.items():
            re_, im_ = terms_ab.get(d, (Fraction(0), Fraction(0)))
            real[a - 1][b - 1], real[b - 1][a - 1] = re_, -re_
            imag[a - 1][b - 1], imag[b - 1][a - 1] = im_, -im_
        out.append((real, imag))
    return out


def real_form(m: Complex) -> Matrix:
    a, b = m
    return [ra + [-v for v in rb] for ra, rb in zip(a, b, strict=True)] + [rb + ra for ra, rb in zip(a, b, strict=True)]


def complex_rank(m: Complex) -> int:
    value = rank(real_form(m))
    require(value % 2 == 0, "a real form has even rank")
    return value // 2


def at(coefficients: list[Complex], value: Fraction) -> Complex:
    size = len(coefficients[0][0])
    real, imag = zeros(size, size), zeros(size, size)
    for d, (a, b) in enumerate(coefficients):
        for x in range(size):
            for y in range(size):
                real[x][y] += a[x][y] * value**d
                imag[x][y] += b[x][y] * value**d
    return real, imag


def jet_kernel_dimensions(coefficients: list[Complex], orders: int) -> list[int]:
    """Complex dim ker of the truncated map on jets mod r^(N + 1), N = 0 .. orders - 1."""
    size = len(coefficients[0][0])
    out = []
    for n in range(orders):
        blocks = n + 1
        real, imag = zeros(size * blocks, size * blocks), zeros(size * blocks, size * blocks)
        for row in range(blocks):
            for col in range(row + 1):
                if row - col < len(coefficients):
                    a, b = coefficients[row - col]
                    for x in range(size):
                        for y in range(size):
                            real[row * size + x][col * size + y] = a[x][y]
                            imag[row * size + x][col * size + y] = b[x][y]
        out.append(size * blocks - complex_rank((real, imag)))
    return out


def valuations(dims: list[int], generic: int) -> list[int]:
    """Positive finite valuations v from dim ker T_N = sum min(v, N + 1) + generic (N + 1) and the unit count."""
    counts = [dims[0] - generic] + [dims[n] - dims[n - 1] - generic for n in range(1, len(dims))]
    require(counts[-1] == 0, "the jet orders reach every finite valuation")
    exact = [counts[n] - counts[n + 1] for n in range(len(counts) - 1)]
    return sorted(v + 1 for v, c in enumerate(exact) for _ in range(c))


def complex_kernel(m: Complex) -> Complex:
    basis = nullspace(real_form(m))
    size = len(m[0])
    return [r[:] for r in basis[:size]], [r[:] for r in basis[size:]]


def complex_mul(x: Complex, y: Complex) -> Complex:
    a, b = x
    c, d = y
    ac, bd, ad, bc = mul(a, c), mul(b, d), mul(a, d), mul(b, c)
    return (
        [[p - q for p, q in zip(r1, r2, strict=True)] for r1, r2 in zip(ac, bd, strict=True)],
        [[p + q for p, q in zip(r1, r2, strict=True)] for r1, r2 in zip(ad, bc, strict=True)],
    )


def complex_transpose(x: Complex, conjugate: bool = False) -> Complex:
    a, b = x
    return transpose(a), [[-v for v in r] for r in transpose(b)] if conjugate else transpose(b)


def arc_item(args: tuple[str, bool]) -> dict[str, Any]:
    name, conjugate = args
    coefficients = arc_coefficients(name)
    skew = all(
        part[x][y] == -part[y][x]
        for coefficient in coefficients
        for part in coefficient
        for x in range(15)
        for y in range(15)
    )
    kernel = complex_kernel(coefficients[0])
    left_kernel = complex_mul(complex_transpose(kernel), coefficients[0])
    block = complex_mul(complex_mul(complex_transpose(kernel, conjugate), coefficients[1]), kernel)
    generic = 15 - complex_rank(at(coefficients, R1))
    stacked = [real_form(c) for c in coefficients]
    degree, head = certificate(stacked, 2 * generic, MAX_CERTIFICATE_DEGREE)
    dims = jet_kernel_dimensions(coefficients, MAX_JET_ORDER)
    row: dict[str, Any] = {
        "arc": name,
        "conjugate_block": conjugate,
        "rank_at_0": complex_rank(coefficients[0]),
        "generic_nullity": generic,
        "certificate_degree": degree,
        "jet_kernel_dimensions": dims,
        "skew": skew,
        "left_kernel_is_transpose": all(v == 0 for part in left_kernel for r in part for v in r),
        "block_complex_rank": rank(real_form(block)) // 2,
    }
    if degree >= 0:
        row["valuations"] = valuations(dims, generic)
        row["limit_plane"] = list(canonical(head))
    return row


def build_result() -> dict[str, Any]:
    base = frame()
    rows = tree()
    first = [r for r in rows if r["rank1"] == 4]
    second = [r for r in rows if r["rank1"] == 0]
    arc_rows = parallel.ordered_map(arc_item, [(name, False) for name in ARC_NAMES], min_items=1)
    planes_first = plane_summary(first, base["kernel"])
    planes_second = plane_summary([r for r in second if r["nullity_s1"] == 4], base["kernel"])
    index = {tuple(r["direction"]): r for r in rows}
    statement3 = [index[item].get("plane") for item in STATEMENT3]
    kernel_t = transpose(base["kernel"])
    zero_units = [u for u in range(1, DIM) if rank(mul(kernel_t, mul(left(((u, 1),)), base["kernel"]))) == 0]
    off_pairs = [r for r in second if not (r["direction"][0] in zero_units and r["direction"][2] in zero_units)]
    return {
        "schema": SCHEMA,
        "inputs": {
            "scripts/a5_kernel_limit_tree.py": sha256(Path(__file__)),
            "gororoba_quantum/cd_core.py": sha256(ROOT / "gororoba_quantum" / "cd_core.py"),
            SLICE_SCRIPT.relative_to(ROOT).as_posix(): sha256(SLICE_SCRIPT),
            ARC_SOURCE.relative_to(ROOT).as_posix(): sha256(ARC_SOURCE),
        },
        "frame": {"skew": base["skew"], "kernel_dimension": columns(base["kernel"])},
        "first_order": {
            "rank_counts": {str(k): v for k, v in sorted(Counter(r["rank1"] for r in rows).items())},
            "nullity_counts_on_rank4": {str(k): v for k, v in sorted(Counter(r["nullity_s1"] for r in first).items())},
            "nullity_counts_on_rank8": {
                str(k): v for k, v in sorted(Counter(r["nullity_s1"] for r in rows if r["rank1"] == 8).items())
            },
            "certified": sum(1 for r in first if r.get("certificate_equals_plane")),
            "certificate_degrees": {
                str(k): v for k, v in sorted(Counter(r.get("certificate_degree") for r in first).items())
            },
            "distinct_planes": len(planes_first["keys"]),
            "traces": planes_first["traces"],
            "complementary_pairs": planes_first["complementary_pairs"],
            "statement3_in_rank4": all(index[item]["rank1"] == 4 for item in STATEMENT3),
            "statement3_pair": [planes_first["keys"].index(p) if p in planes_first["keys"] else -1 for p in statement3],
        },
        "second_order": {
            "pair_counts": {
                f"{a},{b}": v for (a, b), v in sorted(Counter((r["rank2"], r["nullity_s1"]) for r in second).items())
            },
            "planes": sum(1 for r in second if "plane" in r and r["nullity_s1"] == 4),
            "certified": sum(1 for r in second if r.get("certificate_equals_plane") and r["nullity_s1"] == 4),
            "whole_kernel_certified": sum(
                1 for r in second if r["nullity_s1"] == 8 and r.get("certificate_equals_plane")
            ),
            "whole_kernel_constant": sum(1 for r in second if r["nullity_s1"] == 8 and r.get("constant_plane")),
            "whole_kernel_degrees": {
                str(k): v
                for k, v in sorted(Counter(r["certificate_degree"] for r in second if r["nullity_s1"] == 8).items())
            },
            "certificate_degrees": {
                str(k): v
                for k, v in sorted(
                    Counter(r["certificate_degree"] for r in second if "plane" in r and r["nullity_s1"] == 4).items()
                )
            },
            "constant_planes": sum(1 for r in second if r.get("constant_plane") and r["nullity_s1"] == 4),
            "distinct_planes": len(planes_second["keys"]),
            "among_first_order": sum(1 for k in planes_second["keys"] if k in planes_first["keys"]),
            "complementary_pairs": planes_second["complementary_pairs"],
            "zero_compression_units": zero_units,
            "outside_unit_pairs": [
                {"direction": r["direction"], "nullity_s1": r["nullity_s1"], "constant": r.get("constant_plane")}
                for r in off_pairs
            ],
        },
        "sign_rows": sign_summary(),
        "arcs": arc_rows,
        "arc_planes": {
            "b_equals_c": arc_rows[1].get("limit_plane") == arc_rows[2].get("limit_plane"),
            "a_equals_b": arc_rows[0].get("limit_plane") == arc_rows[1].get("limit_plane"),
        },
        "planes": {"first_order": planes_first["keys"], "second_order": planes_second["keys"]},
    }


EXPECTED_ARCS = {
    "a": {"generic_nullity": 5, "valuations": [1, 1, 1, 1], "block_complex_rank": 4, "pfaffian_order": 2, "degree": 1},
    "b": {"generic_nullity": 5, "valuations": [1, 1, 3, 3], "block_complex_rank": 2, "pfaffian_order": 4, "degree": 3},
    "c": {"generic_nullity": 5, "valuations": [1, 1, 3, 3], "block_complex_rank": 2, "pfaffian_order": 4, "degree": 2},
    "b-tangent": {
        "generic_nullity": 7,
        "valuations": [1, 1],
        "block_complex_rank": 2,
        "pfaffian_order": None,
        "degree": 2,
    },
}


def validate(result: dict[str, Any]) -> None:
    require(result["schema"] == SCHEMA, "schema")
    require(result["frame"] == {"skew": True, "kernel_dimension": 8}, "E1: L_(y_0) skew with an 8-dimensional kernel")
    first = result["first_order"]
    require(first["rank_counts"] == {"0": 384, "4": 32, "8": 514}, f"E2: first-order ranks {first['rank_counts']}")
    require(first["nullity_counts_on_rank4"] == {"4": 32}, "E3: nullity 4 at s_1 on the 32")
    require(first["certified"] == 32, "E3: every first-order plane is certified")
    require(first["certificate_degrees"] == {"0": 32}, f"E3: certificate degrees {first['certificate_degrees']}")
    require(first["distinct_planes"] == 6, f"E3: {first['distinct_planes']} planes")
    require(first["traces"] == ["0", "2"], f"E3: traces of distinct planes {first['traces']}")
    require(first["nullity_counts_on_rank8"] == {"0": 514}, "E2: nullity 0 at s_1 on the 514")
    require(len(first["complementary_pairs"]) == 3, "E3: three complementary pairs")
    require(first["statement3_in_rank4"], "E3: the directions of statement 3 have rank 4")
    require(
        sorted(first["statement3_pair"]) in [sorted(p) for p in first["complementary_pairs"]], "E3: statement 3 pair"
    )
    second = result["second_order"]
    require(second["pair_counts"] == {"0,8": 164, "4,4": 20, "8,0": 200}, f"E4: {second['pair_counts']}")
    require(second["planes"] == 20 and second["certified"] == 20, "E5: every second-order plane is certified")
    require(second["distinct_planes"] == 2 and second["among_first_order"] == 2, "E5: two planes, both first-order")
    require(second["constant_planes"] == 4, f"E5: constant planes {second['constant_planes']}")
    require(second["certificate_degrees"] == {"0": 4, "3": 16}, f"E5: degrees {second['certificate_degrees']}")
    require(
        second["whole_kernel_certified"] == 164, f"E4: whole-kernel certificates {second['whole_kernel_certified']}"
    )
    require(second["complementary_pairs"] == [[0, 1]], "E5: the two second-order planes are complementary")
    require(len(second["zero_compression_units"]) == 20, "E4: twenty units of zero compression")
    require(
        [row["direction"] for row in second["outside_unit_pairs"]]
        == [[1, 1, 10], [2, -1, 9], [17, 1, 26], [18, -1, 25]]
        and all(row["nullity_s1"] == 8 and row["constant"] for row in second["outside_unit_pairs"]),
        "E4: the four directions outside pairs of zero-compression units annihilate K",
    )
    require(second["whole_kernel_constant"] == 4, "E4: L_w K = 0 on exactly the four")
    require(
        second["whole_kernel_degrees"] == {"0": 4, "1": 8, "2": 152}, f"E4: degrees {second['whole_kernel_degrees']}"
    )
    for row in result["sign_rows"]:
        n = row["n"]
        require(row["mismatches"] == 0, f"E6: recursion mismatches at n = {n}")
        require(row["unrolled_mismatches"] == 0, f"E6: unrolled-form mismatches at n = {n}")
        require(row["control_mismatches"] == 2 ** (2 * n - 1), f"E6: control count at n = {n}")
        require(row["max_indicators"] == 2 * (n - 1), f"E6: indicator maximum at n = {n}")
        odd = [m for m in range(1 << n) if m % 2]
        require(row["rows_at_max"] == (odd if n > 1 else [0, 1]), f"E6: rows at the maximum at n = {n}")
    for row in result["arcs"]:
        want = EXPECTED_ARCS[row["arc"]]
        require(row["rank_at_0"] == 6, f"E7: rank at 0 on {row['arc']}")
        require(row["certificate_degree"] == want["degree"], f"E7: certificate degree on {row['arc']}")
        require(row["generic_nullity"] == want["generic_nullity"], f"E7: generic nullity on {row['arc']}")
        require(row["valuations"] == want["valuations"], f"E7: valuations on {row['arc']}: {row['valuations']}")
        require(
            row["skew"] and row["left_kernel_is_transpose"], f"E7: skew coefficients and K^T C_0 = 0 on {row['arc']}"
        )
        require(row["block_complex_rank"] == want["block_complex_rank"], f"E7: first-order block on {row['arc']}")
        if want["pfaffian_order"] is not None:
            require(sum(row["valuations"]) // 2 == want["pfaffian_order"], f"E7: ten-Pfaffian order on {row['arc']}")
    require(not result["arc_planes"]["b_equals_c"], "E7: b and c reach different planes")
    require(not result["arc_planes"]["a_equals_b"], "E7: a and b reach different planes")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def self_test() -> list[str]:
    """Controls: each property holds on the record's input and fails on a mutant."""
    passed = []
    require(columns(frame()["kernel"]) == 8 and columns(frame(INVERTIBLE)["kernel"]) == 0, "invertible control")
    passed.append("the frame has dimension 8 at e_1 + e_10 and 0 at the invertible e_1 + e_9")
    row = direction_item(((9, 1, 26), Y0))
    require(row["certificate_equals_plane"], "statement-3 direction certifies")
    wrong = frame()
    other = left(direction((2, 1, 17)))
    degree, head = certificate([wrong["l0"], other], 4, MAX_CERTIFICATE_DEGREE)
    require(degree >= 0 and not same_span(head, plane_matrix(row["plane"])), "certificate of another direction differs")
    passed.append("the certificate of e_2 + e_17 spans a plane other than that of e_9 + e_26")
    sample = sign_item((5, 11))
    require(sample["mismatches"] == 0 and sample["unrolled_mismatches"] == 0, "prefix form on row 11 of A_5")
    require(sample["control"] > 0, "the dropped-partner recursion fails")
    passed.append("the recursion and its unrolled form hold on row 11 of A_5 and the dropped-partner recursion fails")
    flipped = unrolled(5, 11)
    flipped[1][1] ^= 1
    require(any(evaluate(5, *flipped, x) != sign_bit(5, 11, x) for x in range(32)), "affine mutant fails")
    passed.append("a flipped affine coefficient breaks the prefix form")
    conjugated = arc_item(("b", True))
    require(conjugated["block_complex_rank"] == 3, f"sesquilinear block rank {conjugated['block_complex_rank']}")
    passed.append("the sesquilinear block K^H C_1 K on arc b has complex rank 3, odd, which no complex skew form has")
    a0, a1, a2 = zeros(4, 4), zeros(4, 4), zeros(4, 4)
    a0[0][1], a0[1][0], a2[2][3], a2[3][2] = Fraction(1), Fraction(-1), Fraction(1), Fraction(-1)
    k = nullspace(a0)
    linear = mul(transpose(k), mul(a1, zeros(4, columns(k))))
    quadratic = mul(transpose(k), mul(a2, k))
    at_one = [[a0[i][j] + a1[i][j] + a2[i][j] for j in range(4)] for i in range(4)]
    require(columns(k) == 2 and rank(linear) == 0 and rank(quadratic) == 2, "quadratic-term control")
    require(rank(at_one) == 4, "diag(J, J) is invertible, so the generic nullity of diag(J, s^2 J) is 0")
    passed.append(
        "on diag(J, s^2 J) the linear-pencil form K^T A_1 X vanishes on the 2-dimensional ker A_0,"
        " while the limit is 0; the term K^T A_2 K has rank 2 and decides it"
    )
    flip = arc_item((ARC_CONTROL, False))
    require(flip["generic_nullity"] == 3, "b-flip leaves the W8 germ")
    passed.append("arc b-flip has nullity 3 at r = 3/7, so generic nullity at most 3, off the W8 value 5")
    return passed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        for line in self_test():
            print("ok:", line)
        return 0
    result = build_result()
    validate(result)
    text = serialize(result)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        return 0
    held = args.check.read_text(encoding="utf-8")
    validate(json.loads(held))
    if held != text:
        print(f"{args.check}: differs from the recomputed record", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
