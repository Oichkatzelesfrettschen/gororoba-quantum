"""Components of {Q = f_n = 0} at n = 6, 7, 8 and the circle symmetry of f_n, by exact arithmetic modulo a prime.

Usage: components.py --out FILE | --check FILE | --self-test
--check recomputes n = 6 and 7 and validates the retained row of n = 8, which takes minutes; --out computes all.
Notation of the README, "Components at n = 6, 7 and 8": z = w + t e_s, w = (p, q), a = p + i q, b = p - i q, D = a.b.
"""

import argparse
import json
import sys
from pathlib import Path

import flint
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

# (n, prime); every prime is 1 modulo 4, so it has a square root of -1.
RUNS = ((6, 500000041), (6, 1000000009), (7, 500000041), (8, 500000041), (9, 500000041))
POINTS = 6
TABLES: dict[int, np.ndarray] = {}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(level):
    """Sign table of A_level."""
    if level not in TABLES:
        h = 1 << level
        TABLES[level] = np.array([[cd_sign(h, i, j) for j in range(h)] for i in range(h)], dtype=np.int64)
    return TABLES[level]


def left_matrix(z, p):
    s = table(len(z).bit_length() - 1)
    h = len(z)
    m = np.zeros((h, h), dtype=np.int64)
    j = np.arange(h)
    for i in range(h):
        m[i ^ j, j] = z[i] * s[i] % p
    return m


def pfaffian(a, p):
    """Pfaffian modulo p by skew elimination; the entries stay below 2^30, so every product fits int64."""
    a = a % p
    out = 1
    while len(a):
        nonzero = np.nonzero(a[0, 1:])[0]
        if not len(nonzero):
            return 0
        k = int(nonzero[0]) + 1
        if k != 1:
            a[[1, k]] = a[[k, 1]]
            a[:, [1, k]] = a[:, [k, 1]]
            out = -out
        c = int(a[0, 1])
        out = out * c % p
        u = a[0, 2:] * pow(c, -1, p) % p
        v = a[1, 2:]
        a = (a[2:, 2:] - np.outer(u, v) % p + np.outer(v, u) % p) % p
    return out % p


def cofactor(z, p):
    """f_n(z) = P_j / z_j for the first j with z_j != 0."""
    j = next(k for k in range(1, len(z)) if z[k] % p)
    keep = [k for k in range(1, len(z)) if k != j]
    return pfaffian(left_matrix(z, p)[np.ix_(keep, keep)], p) * (-1) ** (j + 1) * pow(int(z[j]), -1, p) % p


def point(a, b, t, iota, p):
    s = len(a) + 1
    z = np.zeros(2 * s, dtype=np.int64)
    z[1:s] = (a + b) % p * pow(2, -1, p) % p
    z[s + 1 :] = (a - b) % p * pow(2 * iota, -1, p) % p
    z[s] = t % p
    return z


def coefficients(xs, ys, p):
    """Coefficients of the interpolating polynomial, lowest first."""
    d = list(ys)
    for k in range(1, len(xs)):
        for i in range(len(xs) - 1, k - 1, -1):
            d[i] = (d[i] - d[i - 1]) * pow(xs[i] - xs[i - k], -1, p) % p
    poly = [0] * len(xs)
    for i in range(len(xs) - 1, -1, -1):
        shifted = [0, *poly[:-1]]
        poly = [(u - xs[i] * v) % p for u, v in zip(shifted, poly, strict=True)]
        poly[0] = (poly[0] + d[i]) % p
    return poly


def on_quadric(item):
    """(h(a, b), D) with h = f_n at z_s^2 = -D, read from the even polynomial f_n in z_s."""
    p, iota, a, b = item
    half = (len(a) - 1) // 2
    d = sum(int(x) * int(y) for x, y in zip(a, b, strict=True)) % p
    values = [cofactor(point(a, b, t, iota, p), p) for t in range(half + 1)]
    total = 0
    for c in reversed(coefficients([t * t % p for t in range(half + 1)], values, p)):
        total = (c - total * d) % p
    return total, d


def sequence(k, m, p):
    """The k-th fixed vector: successive powers of its own base, so that no two are proportional; no random draw."""
    base = (7, 11, 13, 17, 19, 23, 29, 31)[k]
    return np.array([pow(base, 1000 + i, p) for i in range(m)], dtype=np.int64)


def square_root_of_minus_one(p):
    return next(x for x in (pow(g, (p - 1) // 4, p) for g in range(2, 100)) if x * x % p == p - 1)


def bivariate(values, size, ctx, p):
    xs = list(range(size))
    rows = [coefficients(xs, values[x * size : (x + 1) * size], p) for x in xs]
    columns = [coefficients(xs, [rows[x][j] for x in xs], p) for j in range(size)]
    return ctx.from_dict({(i, j): columns[j][i] for j in xs for i in xs if columns[j][i]})


def symmetry(n, p):
    """Values of f_n at (a, b), (c a, b / c) and the control (c a, b), at one fixed point with c = 5."""
    iota, m = square_root_of_minus_one(p), 2 ** (n - 2) - 1
    a, b = sequence(6, m, p), sequence(7, m, p)
    pairs = ((a, b), (5 * a % p, b * pow(5, -1, p) % p), (5 * a % p, b))
    f = [cofactor(point(u, v, 12345, iota, p), p) for u, v in pairs]
    return {"invariant": f[0] == f[1], "control_differs": f[0] != f[2]}


def run(n, p):
    degree = 2 ** (n - 2) - 2
    size = degree + 1
    items = [plane_point(n, p, x, y) for x in range(size) for y in range(size)]
    values = ordered_map(on_quadric, items)
    ctx = flint.nmod_mpoly_ctx.get(("x", "y"), p, "lex")
    h, d = (bivariate([r[k] for r in values], size, ctx, p) for k in (0, 1))
    out = {"n": n, "prime": p, "degree_f": degree, "degree_h": int(h.total_degree()) if h else -1}
    out["symmetry"] = symmetry(n, p)
    if not h:
        return out
    g, rest = divmod(h, d)
    out["d_divides_h"] = not rest
    out["d_divides_g"] = not divmod(g, d)[1]
    out["degree_g"] = int(g.total_degree())
    out["factors_g"] = sorted([int(q.total_degree()), int(e)] for q, e in g.factor()[1])
    terms = g.to_dict().items()
    found, x = [], 0
    while (len(found) < POINTS or len({c for *_, c in found}) < 2) and x < 1000:
        x += 1
        line = [0] * (g.total_degree() + 1)
        for (i, j), c in terms:
            line[j] = (line[j] + int(c) * pow(x, i, p)) % p
        for q, _ in flint.nmod_poly(line, p).factor()[1]:
            if q.degree() == 1:
                y = int(-q[0] / q[1])
                smooth = int(g.derivative(1)(x, y))
                value = int(d(x, y))
                if smooth and value:
                    found.append([x, y, 1 if pow(p - value, (p - 1) // 2, p) == 1 else -1])
    out["smooth_points_with_character_of_minus_d"] = found
    return out


def plane_point(n, p, x, y):
    iota, m = square_root_of_minus_one(p), 2 ** (n - 2) - 1
    v = [sequence(k, m, p) for k in range(6)]
    return p, iota, (v[0] + x * v[1] % p + y * v[2] % p) % p, (v[3] + x * v[4] % p + y * v[5] % p) % p


def derivative_at_zero(values, p):
    """f'(0) of the polynomial of degree < len(values) with f(j) = values[j], from the Lagrange basis."""
    size, total = len(values), 0
    for j in range(1, size):
        weight = 1
        for k in range(1, size):
            if k != j:
                weight = weight * k % p * pow(k - j, -1, p) % p
        total += (values[j] - values[0]) * weight * pow(j, -1, p)
    return total % p


def require_smooth(values, p):
    """The values of h on the line through a zero along the second axis; h = -D g with D != 0 there."""
    require(derivative_at_zero(values, p) != 0, "no smoothness along the second axis")


def check_zeros(row):
    """Each retained point is a zero of g with D != 0 and the stated character of -D, evaluated anew."""
    n, p = row["n"], row["prime"]
    found = row["smooth_points_with_character_of_minus_d"]
    require(all(type(v) is int for q in found for v in q), "a point holds a value that is no integer")
    require(len({(x, y) for x, y, _ in found}) == len(found) >= POINTS, "too few or repeated points")
    require(all(0 <= x < p and 0 <= y < p for x, y, _ in found), "point coordinates")
    for (h, d), (*_, c) in zip(
        ordered_map(on_quadric, [plane_point(n, p, x, y) for x, y, _ in found], min_items=1), found, strict=True
    ):
        require(h == 0 and d != 0, "a retained point is no zero of g off D = 0")
        require(c == (1 if pow(p - d, (p - 1) // 2, p) == 1 else -1), "a wrong character")


def check_points(row):
    """check_zeros, and the zero set of g is smooth at each point."""
    check_zeros(row)
    n, p, found = row["n"], row["prime"], row["smooth_points_with_character_of_minus_d"]
    size = 2 ** (n - 2) - 1
    lines = [plane_point(n, p, x, (y + s) % p) for x, y, _ in found for s in range(size)]
    values = [h for h, _ in ordered_map(on_quadric, lines)]
    for k in range(len(found)):
        require_smooth(values[k * size : (k + 1) * size], p)


def validate_row(r):
    e = 2 ** (r["n"] - 2) - 2
    require(r["symmetry"] == {"invariant": True, "control_differs": True}, "symmetry")
    require(r["degree_f"] == e and r["degree_h"] == e and r["degree_g"] == e - 2, "a degree drops on the plane")
    require(r["d_divides_h"] and not r["d_divides_g"], "divisibility by D")
    require(r["factors_g"] == [[e - 2, 1]], "g factors on the plane")
    signs = {c for *_, c in r["smooth_points_with_character_of_minus_d"]}
    require(signs == {1, -1}, "one quadratic character of -D")


def validate(record):
    require(record.get("schema") == "stiefel-components-v1", "schema")
    require([(r["n"], r["prime"]) for r in record["runs"]] == list(RUNS), "runs")
    for r in record["runs"]:
        validate_row(r)


def self_test():
    p = RUNS[0][1]
    require(run(5, p)["degree_h"] == -1, "f_5 = Q G vanishes on Q = 0")
    m = np.array([[0, 2, 3, 5], [-2, 0, 7, 11], [-3, -7, 0, 13], [-5, -11, -13, 0]], dtype=np.int64)
    require(pfaffian(m, p) == (2 * 13 - 3 * 11 + 5 * 7) % p, "Pfaffian of order 4")
    ctx = flint.nmod_mpoly_ctx.get(("x", "y"), p, "lex")
    x, y = ctx.gens()
    require(len(((x * x + y + 1) * (x + y * y + 3)).factor()[1]) == 2, "a product is split")
    require(derivative_at_zero([(7 + 2 * s**3) % p for s in range(6)], p) == 0, "a zero derivative is seen")
    require(derivative_at_zero([(3 + 5 * s + 2 * s**3) % p for s in range(6)], p) == 5, "derivative at zero")
    good = run(6, p)
    validate_row(good)
    check_points(good)
    points = "smooth_points_with_character_of_minus_d"
    moved = [[x + 1, y, c] for x, y, c in good[points]]
    flipped = [[x, y, -c] for x, y, c in good[points]]
    repeated = [good[points][0]] * len(good[points])
    for check, key, bad in (
        (validate_row, "factors_g", [[6, 1], [6, 1]]),
        (validate_row, "d_divides_g", True),
        (validate_row, "degree_h", 13),
        (check_points, points, moved),
        (check_points, points, flipped),
        (check_points, points, repeated),
    ):
        try:
            check({**good, key: bad})
        except ValueError:
            continue
        raise RuntimeError(f"accepted a wrong {key}")
    try:
        require_smooth([5 * s**2 % p for s in range(15)], p)
    except ValueError:
        print("self-test: 12 controls pass")
        return
    raise RuntimeError("accepted a singular zero")


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    retained = json.loads(args.check.read_text(encoding="utf-8"))["runs"] if args.check else []
    rows = [run(n, p) if n < 8 or args.out else retained[k] for k, (n, p) in enumerate(RUNS)]
    for row, level in zip(rows, RUNS, strict=True):
        require(set(row) == set(rows[0]), "the fields of a row")
        require(level[0] < 8 or row["symmetry"] == symmetry(*level), "symmetry at n = 8 and 9")
    record = {"schema": "stiefel-components-v1", "runs": rows}
    validate(record)
    check_points(rows[-2])
    # One line through a point of n = 9 costs 127 values of about 2.5 s, so its smoothness is left to --out.
    (check_points if args.out else check_zeros)(rows[-1])
    text = json.dumps(record, indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    elif args.check.read_text(encoding="utf-8") != text:
        raise SystemExit("the record differs")
    print("components: pass")


if __name__ == "__main__":
    main()
