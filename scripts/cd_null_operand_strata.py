"""Nullity strata of null operands x = (a, b) of the complexified sedenions, against a closed rule.

a', b' are the imaginary parts of the octonions a and b, and a' x b' is the imaginary part of a' b'. The record holds:

- the two identities on the associator form w(u, v) = <[a', u, b'], v>: (w ^ w)/2 = -4 contr(a' ^ b' ^ (a' x b')) vol
  as a polynomial identity, and the injectivity of a' ^ b' -> w on the bivectors;
- the identities x* (a e_8) - x* b = (N(a) + N(b)) e_8 and x* (b e_8) + x* a = N(a) + N(b), which let the four
  generators x*, x* e_8, x* a, x* b of the kernel turn with the real parts of x;
- operands of seven families modulo three primes: nullity of L_x and rank of the generators per case of the rule, the
  failures of the rule without its clause on pure operands, and the splitting of the kernel of a pure operand;
- one operand over Z[i] for each case, and the element whose nullity is not half the multiplicity of N(y) in L_y^T L_y.

Signs come from gororoba_quantum/cd_core.py; ranks from python-flint. Seeds are ANU values cited by file and index.

Usage:
    "$PYTHON" scripts/cd_null_operand_strata.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from typing import Any

import sympy as sp
from flint import fmpz_mat, nmod_mat

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / "scripts", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(folder))
from cd_null_operand_kernels import require, sign_table, square_root  # noqa: E402

from parallel import ordered_map  # noqa: E402
from qrng_seeds import resolve  # noqa: E402

SCHEMA = "cd-null-operand-strata-v1"
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-24T213726Z.json"
FIRST_VALUE = 20
PRIMES = (17, 37, 32009)
FAMILIES = ("uniform", "null pair", "multiple", "turned multiple", "null in the kernel", "eigenvector", "scalar")
DRAWS = 90
# Case of the rule: (nullity of L_x, rank of the four generators).
RULE = {
    "a', b', a' x b' independent": (4, 4),
    "a' x b' in the plane of a', b'": (6, 3),
    "pure, isotropic plane, a' x b' = 0": (8, 2),
    "a', b' on one line": (8, 2),
    "a' = b' = 0": (8, 1),
    "pure, b = +-i a, a null": (10, 1),
}
CASES = list(RULE)
UNRESTRICTED = {CASES[2]: CASES[1], CASES[5]: CASES[3]}
Gauss = tuple[int, int]
EXACT: dict[str, dict[int, Gauss]] = {
    CASES[0]: {1: (1, 0), 10: (0, 1)},
    CASES[1]: {0: (0, 1), 1: (1, 0), 10: (1, 0), 11: (0, 1)},
    CASES[2]: {1: (1, 0), 2: (0, 1), 12: (1, 0), 15: (0, -1)},
    CASES[3]: {1: (1, 0), 9: (0, 1)},
    CASES[4]: {0: (1, 0), 8: (0, 1)},
    CASES[5]: {1: (1, 0), 2: (0, 1), 9: (0, 1), 10: (-1, 0)},
}
COUNTEREXAMPLE: dict[int, Gauss] = {1: (1, 0), 10: (1, 0), 11: (0, 1)}
S8, S16 = sign_table(3), sign_table(4)
Vector = list[int]


def multiply(signs: list[list[int]], x: Vector, y: Vector) -> Vector:
    out = [0] * len(x)
    for i, u in enumerate(x):
        if u:
            for k, v in enumerate(y):
                out[i ^ k] += signs[i][k] * u * v
    return out


def norm(x: Vector) -> int:
    return sum(v * v for v in x)


def matrix(x: Vector, *, right: bool = False, signs: list[list[int]] = S16) -> list[Vector]:
    """The matrix of y -> x y, or of y -> y x."""
    size = range(len(x))
    return [[(signs[k][r ^ k] if right else signs[r ^ k][k]) * x[r ^ k] for k in size] for r in size]


def generators(x: Vector) -> list[Vector]:
    """x* y for y = 1, e_8, (a, 0), (b, 0)."""
    star = [x[0], *(-v for v in x[1:])]
    seeds = [[1, *[0] * 15], [int(k == 8) for k in range(16)], x[:8] + [0] * 8, x[8:] + [0] * 8]
    return [multiply(S16, star, seed) for seed in seeds]


def associator_form() -> dict[tuple[int, int, int, int], int]:
    """<[e_i, e_u, e_j], e_v> on the imaginary units."""
    form = {}
    for i, j, u in product(range(1, 8), repeat=3):
        value = S8[i][u] * S8[i ^ u][j] - S8[u][j] * S8[i][u ^ j]
        if value and i ^ j ^ u:
            form[i, j, u, i ^ j ^ u] = value
    return form


def pfaffian_constants() -> list[int]:
    """The constants c with (w ^ w)/2 = c contr(a ^ b ^ (a x b)) vol; the components of that half are Pfaffians."""
    a, b = sp.symbols("a1:8"), sp.symbols("b1:8")
    form = associator_form()
    zero = sp.Poly(0, *a, *b)
    w = [[zero] * 7 for _ in range(7)]
    for (i, j, u, v), value in form.items():
        w[u - 1][v - 1] += sp.Poly(value * a[i - 1] * b[j - 1], *a, *b)
    cross = [zero] * 7
    for i, j in product(range(1, 8), repeat=2):
        if i != j:
            cross[(i ^ j) - 1] += sp.Poly(S8[i][j] * a[i - 1] * b[j - 1], *a, *b)
    found = set()
    for chosen in combinations(range(7), 3):
        rest = [k for k in range(7) if k not in chosen]
        order = [*chosen, *rest]
        sign = (-1) ** sum(order[p] > order[q] for p, q in combinations(range(7), 2))
        p, q, r = chosen
        k, m, n, s = rest
        minors = [(p, q, r), (q, r, p), (r, p, q)]
        wedge = zero
        for first, second, third in minors:
            wedge += sp.Poly(a[first] * b[second] - a[second] * b[first], *a, *b) * cross[third]
        pfaffian = w[k][m] * w[n][s] - w[k][n] * w[m][s] + w[k][s] * w[m][n]
        require(not wedge.is_zero, "a nonzero component on the right side")
        constant = sp.Rational(pfaffian.LC(), sign * wedge.LC())
        require((pfaffian - constant * sign * wedge).is_zero, "the components are proportional")
        found.add(int(constant))
    return sorted(found)


def bivector_rank() -> int:
    form = associator_form()
    pairs = list(combinations(range(1, 8), 2))
    return int(fmpz_mat([[form.get((*p, *q), 0) for q in pairs] for p in pairs]).rank())


def seed_failures() -> int:
    """The two quadratic identities on every e_i and e_i + e_j, which decide a quadratic form."""
    failures = 0
    for i in range(16):
        for j in range(i, 16):
            x = [int(k in (i, j)) for k in range(16)]
            star = [x[0], *(-v for v in x[1:])]
            total = norm(x)
            on_a = multiply(S16, star, [0] * 8 + x[:8]), multiply(S16, star, x[8:] + [0] * 8)
            on_b = multiply(S16, star, [0] * 8 + x[8:]), multiply(S16, star, x[:8] + [0] * 8)
            failures += [u - v for u, v in zip(*on_a, strict=True)] != [total * (k == 8) for k in range(16)]
            failures += [u + v for u, v in zip(*on_b, strict=True)] != [total * (k == 0) for k in range(16)]
    return failures


def rank(rows: list[Vector], prime: int) -> int:
    return int(nmod_mat([[v % prime for v in row] for row in rows], prime).rank())


def case(x: Vector, prime: int) -> str:
    """The case of the rule that holds x."""
    a, b = [0, *x[1:8]], [0, *x[9:]]
    cross = [0, *multiply(S8, a, b)[1:]]
    plane = rank([a, b], prime)
    if rank([a, b, cross], prime) == 3:
        return CASES[0]
    pure = x[0] % prime == 0 == x[8] % prime
    gram = [norm(a), norm(b), sum(u * v for u, v in zip(a, b, strict=True))]
    isotropic = pure and not any(v % prime for v in gram)
    if plane == 2:
        return CASES[2] if isotropic else CASES[1]
    if plane == 0:
        return CASES[4]
    turned = all((u * u + v * v) % prime == 0 for u, v in zip(a, b, strict=True))
    return CASES[5] if isotropic and turned else CASES[3]


def operand(rng: random.Random, family: str, prime: int, root: int) -> Vector | None:
    """A null operand of the family; its real parts vanish, lie on a null line, or complete N(x) to 0."""

    def draw() -> Vector:
        return [0, *(rng.randrange(prime) for _ in range(7))]

    def null() -> Vector:
        while True:
            v = draw()
            last = square_root(-norm(v[:7]), prime)
            if last is not None and any(v[:7]):
                return [*v[:7], last]

    a, b = draw(), draw()
    if family == "null pair":
        a, b = null(), null()
    elif family == "multiple":
        a = rng.choice([a, null()])
        factor = rng.randrange(prime)
        b = [factor * v for v in a]
    elif family == "turned multiple":
        a = null()
        factor = rng.choice([root, -root])
        b = [factor * v for v in a]
    elif family == "null in the kernel":
        a = null()
        first, second = multiply(S8, a, draw()), multiply(S8, a, draw())
        b = [second[0] * u - first[0] * v for u, v in zip(first, second, strict=True)]
    elif family == "eigenvector":
        value = square_root(-norm(a), prime)
        if value is None or not value:
            return None
        w = draw()
        inner = sum(u * v for u, v in zip(a, w, strict=True))
        w = [norm(a) * v - inner * u for u, v in zip(a, w, strict=True)]
        shift = rng.randrange(prime)
        b = [p + value * v + shift * u for p, v, u in zip(multiply(S8, a, w), w, a, strict=True)]
    elif family == "scalar":
        a = b = [0] * 8
    total = -(norm(a) + norm(b)) % prime
    if total == 0 and family != "scalar" and rng.randrange(2):
        real = (0, 0)
    elif total == 0:
        value = rng.randrange(1, prime)
        real = (value, root * value)
    else:
        value = rng.randrange(1, prime)
        inverse = pow(value, -1, prime)
        half = pow(2, -1, prime)
        # (p + i q)(p - i q) = total with p + i q = value.
        real = (half * (value + total * inverse), half * (value - total * inverse) * pow(root, -1, prime))
    x = [v % prime for v in (real[0], *a[1:], real[1], *b[1:])]
    require(norm(x) % prime == 0, "a null operand")
    return x if any(x) else None


def split_nullity(x: Vector, prime: int, root: int) -> int:
    """The nullity of L_a + i R_b plus that of L_a - i R_b on the octonions."""
    left, right = matrix(x[:8], signs=S8), matrix(x[8:], right=True, signs=S8)
    total = 0
    for sign in (root, -root):
        rows = [[u + sign * v for u, v in zip(p, q, strict=True)] for p, q in zip(left, right, strict=True)]
        total += 8 - rank(rows, prime)
    return total


def sample_row(item: tuple[str, int, int]) -> dict[str, Any]:
    family, prime, seed = item
    rng = random.Random(seed)
    root = square_root(-1, prime)
    if root is None:
        raise ValueError(f"no square root of -1 modulo {prime}")
    counts: Counter[tuple[str, int, int]] = Counter()
    unrestricted = split = 0
    drawn = 0
    while drawn < DRAWS:
        x = operand(rng, family, prime, root)
        if x is None:
            continue
        drawn += 1
        name = case(x, prime)
        nullity = 16 - rank(matrix(x), prime)
        pair = nullity, rank(generators(x), prime)
        counts[name, *pair] += 1
        unrestricted += RULE[UNRESTRICTED.get(name, name)] != pair
        if x[0] == 0 == x[8]:
            split += split_nullity(x, prime, root) != nullity
    return {
        "family": family,
        "prime": prime,
        "counts": [
            {"case": name, "nullity": n, "generators": g, "draws": counts[name, n, g]}
            for name, n, g in sorted(counts, key=lambda key: (CASES.index(key[0]), key[1:]))
        ],
        "unrestricted_failures": unrestricted,
        "split_failures": split,
    }


def sample_items() -> list[tuple[str, int, int]]:
    keys = [(family, prime) for family in FAMILIES for prime in PRIMES]
    return [(*key, resolve(f"{DRAW}#{FIRST_VALUE + index}")[0]) for index, key in enumerate(keys)]


def real_form(real: list[Vector], imaginary: list[Vector]) -> fmpz_mat:
    """The real matrix of real + i imaginary, whose rank is twice the complex one."""
    top = [[*p, *(-v for v in q)] for p, q in zip(real, imaginary, strict=True)]
    return fmpz_mat(top + [[*q, *p] for p, q in zip(real, imaginary, strict=True)])


def parts(entries: dict[int, Gauss]) -> tuple[Vector, Vector]:
    return tuple([entries.get(k, (0, 0))[part] for k in range(16)] for part in (0, 1))  # type: ignore[return-value]


def exact_pair(entries: dict[int, Gauss]) -> dict[str, int]:
    """Nullity of L_x and rank of the generators over Q(i)."""
    re, im = parts(entries)
    require(norm(re) == norm(im) and not sum(u * v for u, v in zip(re, im, strict=True)), "a null operand over Z[i]")
    left = real_form(matrix(re), matrix(im))
    star = [v if k == 0 else -v for k, v in enumerate(re)], [v if k == 0 else -v for k, v in enumerate(im)]
    zero = [0] * 8
    unit = [1, *[0] * 15], [int(k == 8) for k in range(16)]
    seeds = [(unit[0], [0] * 16), (unit[1], [0] * 16)]
    seeds += [(re[:8] + zero, im[:8] + zero), (re[8:] + zero, im[8:] + zero)]
    rows_re, rows_im = [], []
    for p, q in seeds:
        rr, ii = multiply(S16, star[0], p), multiply(S16, star[1], q)
        ri, ir = multiply(S16, star[0], q), multiply(S16, star[1], p)
        rows_re.append([u - v for u, v in zip(rr, ii, strict=True)])
        rows_im.append([u + v for u, v in zip(ri, ir, strict=True)])
    return {"nullity": 16 - int(left.rank()) // 2, "generators": int(real_form(rows_re, rows_im).rank()) // 2}


def counterexample() -> dict[str, int]:
    """Half the multiplicity of N(y) = 1 in L_y^T L_y, and the nullity of L_(i + y)."""
    re, im = parts(COUNTEREXAMPLE)
    require(norm(re) - norm(im) == 1, "N(y) = 1")
    left = real_form(matrix(re), matrix(im))
    transposed = real_form(
        [list(c) for c in zip(*matrix(re), strict=True)], [list(c) for c in zip(*matrix(im), strict=True)]
    )
    shifted = transposed * left - fmpz_mat([[int(r == c) for c in range(32)] for r in range(32)])
    for _ in range(4):
        shifted = shifted * shifted
    multiplicity = 16 - int(shifted.rank()) // 2
    return {"half_multiplicity": multiplicity // 2, "nullity": exact_pair({0: (0, 1), **COUNTEREXAMPLE})["nullity"]}


def record() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "draw": DRAW,
        "pfaffian_constants": pfaffian_constants(),
        "bivector_rank": bivector_rank(),
        "seed_failures": seed_failures(),
        "samples": ordered_map(sample_row, sample_items(), min_items=2),
        "exact": {name: exact_pair(entries) for name, entries in EXACT.items()},
        "counterexample": counterexample(),
    }


def verify(data: dict[str, Any]) -> None:
    require((data["schema"], data["draw"]) == (SCHEMA, DRAW), "schema and draw")
    require(data["pfaffian_constants"] == [-4], "(w ^ w)/2 = -4 contr(a ^ b ^ (a x b)) vol")
    require(data["bivector_rank"] == 21, "a' ^ b' -> w is injective")
    require(data["seed_failures"] == 0, "the generators turn with the real parts")
    require(
        [(r["family"], r["prime"]) for r in data["samples"]] == [i[:2] for i in sample_items()], "the sampled cases"
    )
    for prime in PRIMES:
        rows = [row for row in data["samples"] if row["prime"] == prime]
        entries = [entry for row in rows for entry in row["counts"]]
        require({entry["case"] for entry in entries} == set(RULE), f"every case is drawn modulo {prime}")
        for entry in entries:
            require((entry["nullity"], entry["generators"]) == RULE[entry["case"]], f"the rule at {entry}")
        require(sum(row["unrestricted_failures"] for row in rows) > 0, "the rule needs its clause on pure operands")
    for row in data["samples"]:
        require(len({entry["case"] for entry in row["counts"]}) == len(row["counts"]), f"one entry a case in {row}")
        require(sum(entry["draws"] for entry in row["counts"]) == DRAWS, f"number of draws in {row}")
        require(row["unrestricted_failures"] <= DRAWS, f"failures in {row}")
        require(row["split_failures"] == 0, "the kernel of a pure operand splits")
    require({n: (v["nullity"], v["generators"]) for n, v in data["exact"].items()} == RULE, "the rule over Q(i)")
    require(data["counterexample"] == {"half_multiplicity": 8, "nullity": 6}, "the counterexample")


def self_test() -> None:
    require(bivector_rank() == 21 and seed_failures() == 0, "the linear identities")
    require(case([0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0], 17) == CASES[0], "e_1 + 4 e_10 modulo 17")
    require(exact_pair(EXACT[CASES[5]]) == {"nullity": 10, "generators": 1}, "nullity 10")
    x = [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0]
    require(16 - int(fmpz_mat(matrix(x)).rank()) == 4, "nullity of e_1 + e_10")
    require(
        multiply(S8, [0, 1, *[0] * 6], [0, 0, 1, *[0] * 5]) == [row[2] for row in matrix([0, 1, *[0] * 6], signs=S8)],
        "L",
    )
    require(
        multiply(S8, [0, 0, 1, *[0] * 5], [0, 1, *[0] * 6])
        == [r[2] for r in matrix([0, 1, *[0] * 6], right=True, signs=S8)],
        "R",
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test: pass")
        return 0
    data = record()
    text = json.dumps(data, indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    verify(data)
    if args.check:
        require(args.check.read_text() == text, f"{args.check} differs from the replay")
    print("record: pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
