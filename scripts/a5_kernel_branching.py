"""Record of kernel branching in the Cayley-Dickson tower: sign width, bond dimension, compression spectra, census.

Claim. docs/evidence/a5-kernel-branching/predictions.md states K1 to K8 with their falsifiers, committed before this
producer. The sign function phi_n of cd_core has bounded layered width on interleaved bit pairs (K1), a mutant with a
crossed pairing term does not (K2); left multiplications of basis units and of named operands have bounded
operator-Schmidt rank across bit cuts (K3); the compression of a fixed operand L_w to a kernel ker L_y has a
characteristic polynomial s(x^2)^2, so every eigenvalue has even multiplicity (K4), which three controls lack (K5) and
which neither a common anticommuting operator nor the commutant explains (K6); the four-term censuses of A_5 and A_6
give the counts of K7 and K8.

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
    return {
        "max_top_down": max(top),
        "max_bottom_up": max(bottom),
        "max_bottom_up_at_pair_boundaries": max(bottom[0::2]),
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


def square_form(poly: fmpq_poly) -> dict[str, Any]:
    """Whether poly = s(x^2)^2 for a rational s, with the degree of s and whether s is squarefree."""
    content, factors = poly.factor()
    numerator, denominator = int(content.p), int(content.q)
    if numerator <= 0 or math.isqrt(numerator) ** 2 != numerator or math.isqrt(denominator) ** 2 != denominator:
        return {"square": False}
    if any(exponent % 2 for _factor, exponent in factors):
        return {"square": False}
    root = fmpq_poly([math.isqrt(numerator)]) / math.isqrt(denominator)
    for factor, exponent in factors:
        root *= factor ** (exponent // 2)
    coefficients = root.coeffs()
    if any(coefficients[i] != 0 for i in range(1, len(coefficients), 2)):
        return {"square": False}
    s = fmpq_poly(coefficients[0::2])
    return {"square": True, "degree": s.degree(), "squarefree": s.gcd(s.derivative()).degree() == 0}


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
    for point in four_term(5, second):
        k = nullity(5, point)
        if any(p == 16 for p, _c in point):
            with16[k] += 1
            continue
        without[k] += 1
        if k == 8:
            eight.append(point)
    return {"without": dict(without), "with16": dict(with16), "eight": eight}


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


def mechanism_item(item: tuple[int, Operand]) -> dict[str, Any]:
    """K9 at one operand: the compression J_K of the doubling unit e_h, h = 2^(n-1), to ker L_y."""
    n, operand = item
    h = 1 << (n - 1)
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
    for chunk in census5:
        without.update(chunk["without"])
        with16.update(chunk["with16"])
        eight.extend(chunk["eight"])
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
    named_points = [(5, NAMED[name]) for name in NAMED]
    a6_points = [(6, NAMED["e1+e10"]), (6, NAMED["e3+e20"])] + [(6, first6[k]) for k in sorted(first6) if k > 0]
    spectra = parallel.ordered_map(spectrum_item, named_points + a6_points, 1)
    named_spectra = {name: spectra[i] for i, name in enumerate(NAMED)}
    a6_labels = ["e1+e10", "e3+e20"] + [f"first of nullity {k}: {label(first6[k])}" for k in sorted(first6) if k > 0]
    a6_spectra = {name: spectra[len(NAMED) + i] for i, name in enumerate(a6_labels)}

    control_kinds = ["mutant", "skew", "coordinate", "dense", "kernel"]
    controls = dict(zip(control_kinds, parallel.ordered_map(control_item, control_kinds, 1), strict=True))
    symmetry = dict(zip(NAMED, parallel.ordered_map(symmetry_item, list(NAMED), 1), strict=True))
    mechanism_points = [(5, NAMED[name]) for name in NAMED] + a6_points
    mechanism_labels = [f"A5 {name}" for name in NAMED] + [f"A6 {name}" for name in a6_labels]
    mechanism = dict(zip(mechanism_labels, parallel.ordered_map(mechanism_item, mechanism_points, 1), strict=True))
    return {
        "width": {str(n): row for n, row in zip(WIDTH_LEVELS, widths, strict=True)},
        "width_mutant": {
            str(n): row["max_top_down"] for n, row in zip(MUTANT_WIDTH_LEVELS, mutant_widths, strict=True)
        },
        "unit_bond": {str(n): {str(v): c for v, c in sorted(by_level[n].items())} for n in UNIT_BOND_LEVELS},
        "named_bond": named_bonds,
        "spectra_a5_family": {"points": len(family), "summary": dict(sorted(family_summary.items()))},
        "spectra_named": named_spectra,
        "spectra_a6": a6_spectra,
        "controls_square": controls,
        "symmetry": symmetry,
        "mechanism": mechanism,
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
    mechanism = result["mechanism"]
    require(len(mechanism) == len(NAMED) + 12, "K9 at the seven A_5 points and the twelve A_6 points")
    for name, row in mechanism.items():
        for key in ("j_stable", "j_squared_minus_identity", "anticommute", "square_identity"):
            require(row[key], f"K9: {key} at {name}")
    require(retained_census() == A5_TALLY, "the constant tally equals the retained sign census")
    require(result["census_a5"]["without_16"] == {str(k): v for k, v in A5_TALLY.items()}, "K7: retained tally")
    require(sum(A5_TALLY.values()) == 29232 and 8 * math.comb(30, 3) == 32480, "A_5 point counts")
    require(result["census_a5"]["with_16"] == {"0": 3248}, "K7: every point with e_16 has nullity 0")
    require(result["census_a6"]["tally"] == {str(k): v for k, v in A6_TALLY.items()}, "K8: A_6 tally")
    require(sum(A6_TALLY.values()) == 8 * math.comb(62, 3) == 302560, "302,560 points with 1 < a < b < c < 64")
    require(result["census_a6"]["doubling_failures"] == 0, "K8: every A_5 point doubles in A_6")
    require(result["census_a6"]["doubling_checked"] == 32480, "K8: the doubling read on every point with c < 32")
    require(result["sources"] == sources(), "source digests")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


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
    require(mechanism_item((5, NAMED["e1+e10"]))["anticommute"], "the doubling unit anticommutes")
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
