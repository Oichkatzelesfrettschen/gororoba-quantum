"""Independent exact check of the exported certificate of the Iso -> N- lift (ledger row A5-731) over Q(i).

The check trusts no polynomial that Singular computed except the exported cofactors and the germ generators J_g, which
it checks against the retained germ J0 in both directions:

- It rebuilds the frames C, F and FH, the germ equations J0 and the 17 header quadruples from the retained script
  ../iso-induced-slice-map/map-im-qi.sing, checks that F and FH are invertible and that B_H A_H = Pf(B_H) I, and
  recomputes the Schur forms W = det(B) D + X^T adj(B) X and N_H = Pf(B_H) D_H + X_H^T A_H X_H, every raw 4-Pfaffian
  PF_q = pf4(W, q), the header Pfaffians H_j and the axis unit u0 = Pf(B)|axis * Pf(B_H)|axis.
- It takes each column of Lm from the retained map alone: Lm = inverse(transpose(G)), G the map of induced-im.json,
  and requires the exported column to equal it.
- unit.txt: u0(0) != 0; w and J_g lie in Q(i)[s1..s9]; w(0) != 0; w J_g[l] = sum_t CW[l, t] J0[t] and
  J0[t] = sum_l CJ[t, l] J_g[l]. column-j.txt: H_j - sum_k Lm[k, j] PF_(sel k) = sum a_l J_g[l] + a_v (v u0 - 1)
  + sum b s_r PF_p. span.txt: PF_q - sum_k c_qk PF_(sel k) = the same kind of combination, with constant c_qk.
- Each file is read by its own reader: a record with another tag or arity, an index out of range, a repeated record or
  an empty or doubly signed polynomial is refused.

Polynomials over Q(i) are pairs (real part, imaginary part) of python-flint fmpq_mpoly in s1..s9, v. The unit, the 17
columns and eight chunks of span targets run through parallel.ordered_map.

--check prints the verdict and exits nonzero on any failure; --self-test requires fifteen tampered inputs to fail, each
for its named reason.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Any

import flint
import sympy

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "iso-induced-slice-map"
SCRIPT = SOURCE / "map-im-qi.sing"
RECORD = SOURCE / "induced-im.json"
UNIT = HERE / "unit.txt"
SPAN = HERE / "span.txt"
sys.path.insert(0, str(HERE.parents[5] / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402

NAMES = ("s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "v")
CTX = flint.fmpq_mpoly_ctx.get(NAMES, "lex")
GENS = dict(zip(NAMES, CTX.gens(), strict=True))
QUADRUPLES = list(combinations(range(1, 10), 4))


class G:
    """A polynomial over Q(i) as re + i im."""

    __slots__ = ("im", "re")

    def __init__(self, re: Any = None, im: Any = None) -> None:
        self.re = CTX.from_dict({}) if re is None else re
        self.im = CTX.from_dict({}) if im is None else im

    def __add__(self, o: G) -> G:
        return G(self.re + o.re, self.im + o.im)

    def __sub__(self, o: G) -> G:
        return G(self.re - o.re, self.im - o.im)

    def __neg__(self) -> G:
        return G(-self.re, -self.im)

    def __mul__(self, o: G) -> G:
        return G(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    def is_zero(self) -> bool:
        return bool(self.re.is_zero() and self.im.is_zero())

    def at_origin(self) -> tuple[Fraction, Fraction]:
        zero: dict[str | int, int] = dict.fromkeys(NAMES, 0)
        return value_of(self.re.subs(zero)), value_of(self.im.subs(zero))

    def restrict_away(self, drop: str) -> G:
        """The polynomial with the variable drop set to 0."""
        zero: dict[str | int, int] = {drop: 0}
        return G(self.re.subs(zero), self.im.subs(zero))

    def restrict(self, keep: str) -> G:
        others: dict[str | int, int] = {name: 0 for name in NAMES if name != keep}
        return G(self.re.subs(others), self.im.subs(others))


def value_of(poly: Any) -> Fraction:
    """The value of a constant polynomial."""
    if poly.is_zero():
        return Fraction(0)
    value = poly.leading_coefficient()
    return Fraction(int(value.p), int(value.q))


ZERO = G()
ONE = G(CTX.from_dict({(0,) * len(NAMES): 1}))
IMAG = G(None, CTX.from_dict({(0,) * len(NAMES): 1}))


def constant(value: Fraction) -> G:
    return G(CTX.from_dict({(0,) * len(NAMES): flint.fmpq(value.numerator, value.denominator)}))


def split_top(text: str, separators: str) -> list[tuple[str, str]]:
    """(sign or separator, piece) at parenthesis depth 0."""
    out: list[tuple[str, str]] = []
    depth, start, lead = 0, 0, ""
    for k, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif depth == 0 and ch in separators and k > start:
            if separators == "+-" and text[k - 1] in "^e":
                continue
            out.append((lead, text[start:k]))
            lead, start = ch, k + 1
        elif depth == 0 and ch in separators and k == start:
            if lead:
                raise ValueError(f"two separators in a row in {text!r}")
            lead, start = ch, k + 1
    out.append((lead, text[start:]))
    return out


def parse(text: str) -> G:
    """A Singular polynomial string over Q(i) in s1..s9, v."""
    text = text.replace(" ", "")
    if not text:
        raise ValueError("an empty polynomial")
    total = ZERO
    for sign, term in split_top(text, "+-"):
        if term == "":
            continue
        value = ONE
        for _sep, factor in split_top(term, "*"):
            value = value * parse_factor(factor)
        total = total - value if sign == "-" else total + value
    return total


def parse_factor(factor: str) -> G:
    if factor.startswith("(") and factor.endswith(")"):
        return parse(factor[1:-1])
    if factor == "i":
        return IMAG
    match = re.fullmatch(r"(s[1-9]|v)(?:\^(\d+))?", factor)
    if match:
        base = G(GENS[match.group(1)])
        out = ONE
        for _ in range(int(match.group(2) or 1)):
            out = out * base
        return out
    if re.fullmatch(r"\d+(?:/\d+)?", factor):
        return constant(Fraction(factor))
    raise ValueError(f"unparsed factor {factor!r}")


def read_script() -> dict[str, Any]:
    text = SCRIPT.read_text(encoding="utf-8")
    entries: dict[str, dict[tuple[int, int], G]] = {"C": {}, "F": {}, "FH": {}}
    for name in entries:
        for a, b, body in re.findall(rf"(?<![A-Za-z]){name}\[(\d+),(\d+)\]=([^;]*);", text):
            if body.startswith("-"):
                if name != "C":
                    raise ValueError(f"{name}[{a},{b}] has an unparenthesized leading minus")
                continue
            entries[name][(int(a) - 1, int(b) - 1)] = parse(body)
    germ = re.search(r"ideal J=([^;]*);", text)
    headers = re.findall(r"HP\[hq\]=reduce\(pf4\(NHm,(\d),(\d),(\d),(\d)\),J\);", text)
    if germ is None or not headers:
        raise ValueError("the retained script lacks the germ or the first header Pfaffian")
    c = entries["C"]
    for (a, b), value in list(c.items()):
        c[(b, a)] = -value
    return {
        "C": c,
        "F": entries["F"],
        "FH": entries["FH"],
        "J0": [parse(piece) for _sep, piece in split_top(germ.group(1), ",")],
        "headers": [tuple(int(x) for x in quad) for quad in headers],
    }


def matrix(entries: dict[tuple[int, int], G], n: int) -> list[list[G]]:
    return [[entries.get((a, b), ZERO) for b in range(n)] for a in range(n)]


def matmul(a: list[list[G]], b: list[list[G]]) -> list[list[G]]:
    out = [[ZERO] * len(b[0]) for _ in a]
    for r, row in enumerate(a):
        for k, x in enumerate(row):
            if x.is_zero():
                continue
            for c, y in enumerate(b[k]):
                if not y.is_zero():
                    out[r][c] = out[r][c] + x * y
    return out


def transpose(a: list[list[G]]) -> list[list[G]]:
    return [list(col) for col in zip(*a, strict=True)]


def sub(a: list[list[G]], rows: list[int], cols: list[int]) -> list[list[G]]:
    return [[a[r][c] for c in cols] for r in rows]


def det(a: list[list[G]]) -> G:
    n = len(a)
    if n == 1:
        return a[0][0]
    total = ZERO
    for c in range(n):
        if a[0][c].is_zero():
            continue
        minor = det([row[:c] + row[c + 1 :] for row in a[1:]])
        term = a[0][c] * minor
        total = total + term if c % 2 == 0 else total - term
    return total


def pfaffian(a: list[list[G]]) -> G:
    n = len(a)
    if n == 0:
        return ONE
    if n == 2:
        return a[0][1]
    total = ZERO
    for j in range(1, n):
        keep = [k for k in range(1, n) if k != j]
        term = a[0][j] * pfaffian(sub(a, keep, keep))
        total = total + term if j % 2 == 1 else total - term
    return total


def pf4(a: list[list[G]], q: tuple[int, ...]) -> G:
    p, q1, r, s = (x - 1 for x in q)
    return a[p][q1] * a[r][s] - a[p][r] * a[q1][s] + a[p][s] * a[q1][r]


def schur_forms(data: dict[str, Any]) -> dict[str, Any]:
    c = matrix(data["C"], 15)
    ra, rb = list(range(6)), list(range(6, 15))
    t = matmul(matmul(transpose(matrix(data["F"], 15)), c), matrix(data["F"], 15))
    b, x, d = sub(t, ra, ra), sub(t, ra, rb), sub(t, rb, rb)
    adj = [[ZERO] * 6 for _ in range(6)]
    for r in range(6):
        for col in range(6):
            minor = det([row[:r] + row[r + 1 :] for k, row in enumerate(b) if k != col])
            adj[r][col] = minor if (r + col) % 2 == 0 else -minor
    det_b = det(b)
    xt_adj_x = matmul(matmul(transpose(x), adj), x)
    w = [[det_b * d[r][col] + xt_adj_x[r][col] for col in range(9)] for r in range(9)]
    th = matmul(matmul(transpose(matrix(data["FH"], 15)), c), matrix(data["FH"], 15))
    bh, xh, dh = sub(th, ra, ra), sub(th, ra, rb), sub(th, rb, rb)
    p_bh = pfaffian(bh)
    ah = [[ZERO] * 6 for _ in range(6)]
    for h1 in range(6):
        for h2 in range(h1 + 1, 6):
            keep = [k for k in range(6) if k not in (h1, h2)]
            cof = pfaffian(sub(bh, keep, keep))
            if (h1 + h2) % 2 == 1:
                cof = -cof
            ah[h1][h2], ah[h2][h1] = cof, -cof
    xht = matmul(matmul(transpose(xh), ah), xh)
    nh = [[p_bh * dh[r][col] + xht[r][col] for col in range(9)] for r in range(9)]
    p_bw = pfaffian(b)
    return {"W": w, "NH": nh, "pBW": p_bw, "pBH": p_bh, "detB": det_b, "BH": bh, "AH": ah}


def lift_column(column: int = 0) -> list[Any]:
    """Column of Lm = inverse(transpose(G)) from the retained map G alone, over Q(i)."""
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    g = sympy.Matrix([[sympy.sympify(e.replace("i", "I")) for e in row] for row in record["map"]])
    target = sympy.zeros(g.shape[0], 1)
    target[column] = 1
    return [sympy.nsimplify(sympy.expand(x)) for x in g.T.solve(target)]


def from_sympy(value: Any) -> G:
    re_part, im_part = sympy.Rational(sympy.re(value)), sympy.Rational(sympy.im(value))
    return constant(Fraction(int(re_part.p), int(re_part.q))) + IMAG * constant(
        Fraction(int(im_part.p), int(im_part.q))
    )


# Tag -> (index count, carries a polynomial), per certificate file. A line with another tag, another index count, an
# index outside its range or a repeated (tag, indices) is refused, so no file can shadow another or drop a record.
SHAPES: dict[str, dict[str, tuple[int, bool]]] = {
    "unit": {"NJ": (0, False), "JG": (1, True), "U0": (0, True), "W": (0, True), "CW": (2, True), "CJ": (2, True)},
    "column": {"LM": (1, True), "AJ": (1, True), "AV": (0, True), "AP": (2, True)},
    "span": {"SC": (2, True), "SJ": (2, True), "SV": (1, True), "SP": (3, True)},
}


class CertificateError(ValueError):
    """A certificate file that does not have the shape its kind requires."""


def read_records(text: str, kind: str) -> dict[str, dict[tuple[int, ...], Any]]:
    shapes = SHAPES[kind]
    out: dict[str, dict[tuple[int, ...], Any]] = {tag: {} for tag in shapes}
    for number, line in enumerate(text.splitlines(), start=1):
        tag, _, rest = line.partition(" ")
        if tag not in shapes:
            raise CertificateError(f"{kind} line {number}: unknown record {tag!r}")
        arity, has_poly = shapes[tag]
        parts = rest.split(" ", arity) if has_poly else rest.split(" ")
        if len(parts) != arity + 1:
            raise CertificateError(f"{kind} line {number}: {tag} has another number of fields")
        key: tuple[int, ...]
        value: Any
        if not has_poly:
            key, value = (), int(parts[0])
        else:
            if not all(p.isdigit() for p in parts[:arity]):
                raise CertificateError(f"{kind} line {number}: {tag} has a non-numeric index")
            key, value = tuple(int(p) for p in parts[:arity]), parse(parts[arity])
        if key in out[tag]:
            raise CertificateError(f"{kind} line {number}: {tag} {key} repeated")
        out[tag][key] = value
    return out


def require_keys(problems: list[str], name: str, keys: Any, valid: Any) -> None:
    bad = [key for key in keys if not valid(key)]
    if bad:
        problems.append(f"{name} indices out of range: {bad[:3]}")


def axis_unit(forms: dict[str, Any]) -> G:
    return forms["pBW"].restrict("s2") * forms["pBH"].restrict("s2")


def frame_problems(data: dict[str, Any], forms: dict[str, Any]) -> list[str]:
    """Invertible frames and the Pfaffian adjugate identity B_H A_H = Pf(B_H) I behind N_H."""
    problems = []
    for name in ("F", "FH"):
        entries = data[name]
        if any(not (x.re.is_constant() and x.im.is_constant()) for x in entries.values()):
            problems.append(f"{name} has a non-constant entry")
            continue
        m = sympy.zeros(15, 15)
        for (a, b), x in entries.items():
            re_v, im_v = x.at_origin()
            m[a, b] = sympy.Rational(re_v.numerator, re_v.denominator) + sympy.I * sympy.Rational(
                im_v.numerator, im_v.denominator
            )
        if sympy.expand(m.det(method="bareiss")) == 0:
            problems.append(f"{name} is singular")
    product = matmul(forms["BH"], forms["AH"])
    for r in range(6):
        for c in range(6):
            expected = forms["pBH"] if r == c else ZERO
            if not (product[r][c] - expected).is_zero():
                problems.append("B_H A_H differs from Pf(B_H) I")
                return problems
    return problems


def unit_problems(data: dict[str, Any], forms: dict[str, Any], unit: dict[str, Any]) -> list[str]:
    """The germ generators J_g, the witness w and the axis unit u0, checked once for every column and span target."""
    problems: list[str] = []
    n_j0 = len(data["J0"])
    nj = unit["NJ"].get(())
    if nj is None or set(unit["JG"]) != {(k,) for k in range(1, nj + 1)}:
        problems.append("NJ does not match the JG records")
        return problems
    for tag in ("U0", "W"):
        if () not in unit[tag]:
            problems.append(f"no {tag} record")
            return problems
    require_keys(problems, "CW", unit["CW"], lambda k: 1 <= k[0] <= nj and 1 <= k[1] <= n_j0)
    require_keys(problems, "CJ", unit["CJ"], lambda k: 1 <= k[0] <= n_j0 and 1 <= k[1] <= nj)
    u0 = axis_unit(forms)
    if not (forms["pBW"] - forms["pBW"].restrict("s2")).is_zero():
        problems.append("the weight pivot Pfaffian is not a function of s2 alone")
    if u0.at_origin() == (0, 0):
        problems.append("u0 vanishes at the origin")
    if not (unit["U0"][()] - u0).is_zero():
        problems.append("the exported u0 differs from the recomputed one")
    w = unit["W"][()]
    if w.at_origin() == (0, 0):
        problems.append("the unit witness vanishes at the origin")
    generators = [unit["JG"][(k,)] for k in range(1, nj + 1)]
    if not (w - w.restrict_away("v")).is_zero() or any(not (g - g.restrict_away("v")).is_zero() for g in generators):
        problems.append("the unit witness or a germ generator involves v")
    for idx, jg in enumerate(generators, start=1):
        acc = ZERO
        for t, j0 in enumerate(data["J0"], start=1):
            if (idx, t) in unit["CW"]:
                acc = acc + unit["CW"][(idx, t)] * j0
        if not (acc - w * jg).is_zero():
            problems.append(f"w J_g[{idx}] is not the stated combination of J0")
    for t, j0 in enumerate(data["J0"], start=1):
        acc = ZERO
        for idx, jg in enumerate(generators, start=1):
            if (t, idx) in unit["CJ"]:
                acc = acc + unit["CJ"][(t, idx)] * jg
        if not (acc - j0).is_zero():
            problems.append(f"J0[{t}] is not the stated combination of J_g")
    return problems


def column_problems(
    data: dict[str, Any], forms: dict[str, Any], lm: list[G], unit: dict[str, Any], col: dict[str, Any], column: int
) -> list[str]:
    """D_j = H_j - sum_k Lm[k, j] PF_(sel k) = sum a_l J_g[l] + a_v (v u0 - 1) + sum b s_r PF_p, and the exported
    lift column equals the one derived from the retained map."""
    problems: list[str] = []
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    selected = [int(k) for k in record["selected_weight"]]
    nj = unit["NJ"].get((), 0)
    if set(col["LM"]) != {(k,) for k in range(1, len(selected) + 1)}:
        problems.append("the LM records do not cover the 17 selected generators once each")
    require_keys(problems, "AJ", col["AJ"], lambda k: 1 <= k[0] <= nj)
    require_keys(problems, "AP", col["AP"], lambda k: 1 <= k[0] <= 9 and 1 <= k[1] <= 126)
    if problems:
        return problems
    raw = {a: pf4(forms["W"], QUADRUPLES[a - 1]) for a in range(1, 127)}
    d = pf4(forms["NH"], data["headers"][column])
    for k, a in enumerate(selected):
        d = d - lm[k] * raw[a]
    total = ZERO
    for (idx,), cof in col["AJ"].items():
        total = total + cof * unit["JG"][(idx,)]
    if () in col["AV"]:
        total = total + col["AV"][()] * (G(GENS["v"]) * axis_unit(forms) - ONE)
    for (r, a), cof in col["AP"].items():
        total = total + cof * G(GENS[f"s{r}"]) * raw[a]
    if not (total - d).is_zero():
        problems.append("the column identity leaves a nonzero residual")
    exported = [col["LM"][(k + 1,)] for k in range(len(lm))]
    if not all((a - b).is_zero() for a, b in zip(lm, exported, strict=True)):
        problems.append("the exported lift column differs from the retained map's")
    return problems


def span_problems(forms: dict[str, Any], unit: dict[str, Any], span: dict[str, Any], targets: list[int]) -> list[str]:
    """PF_q - sum_k c_qk PF_(sel k) = sum a_l J_g[l] + a_v (v u0 - 1) + sum b s_r PF_p for each target q, with
    constant c_qk."""
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    selected = [int(k) for k in record["selected_weight"]]
    nj = unit["NJ"].get((), 0)
    problems: list[str] = []
    require_keys(problems, "SC", span["SC"], lambda k: 1 <= k[0] <= 126 and 1 <= k[1] <= len(selected))
    require_keys(problems, "SJ", span["SJ"], lambda k: 1 <= k[0] <= 126 and 1 <= k[1] <= nj)
    require_keys(problems, "SV", span["SV"], lambda k: 1 <= k[0] <= 126)
    require_keys(problems, "SP", span["SP"], lambda k: 1 <= k[0] <= 126 and 1 <= k[1] <= 9 and 1 <= k[2] <= 126)
    if problems:
        return problems
    raw = {a: pf4(forms["W"], QUADRUPLES[a - 1]) for a in range(1, 127)}
    u0 = axis_unit(forms)
    for q in targets:
        d = raw[q]
        for (target, k), c in span["SC"].items():
            if target != q:
                continue
            if c.re.total_degree() > 0 or c.im.total_degree() > 0:
                problems.append(f"span target {q}: a non-constant coefficient")
            d = d - c * raw[selected[k - 1]]
        total = ZERO
        for (target, idx), cof in span["SJ"].items():
            if target == q:
                total = total + cof * unit["JG"][(idx,)]
        if (q,) in span["SV"]:
            total = total + span["SV"][(q,)] * (G(GENS["v"]) * u0 - ONE)
        for (target, r, a), cof in span["SP"].items():
            if target == q:
                total = total + cof * G(GENS[f"s{r}"]) * raw[a]
        if not (total - d).is_zero():
            problems.append(f"span target {q}: the identity leaves a nonzero residual")
    return problems


def load_all() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    data = read_script()
    forms = schur_forms(data)
    unit = read_records(UNIT.read_text(encoding="utf-8"), "unit")
    return data, forms, unit


def check_item(column: int) -> list[str]:
    """Every problem of one column; the unit file is validated by itself in its own item."""
    data, forms, unit = load_all()
    lm = [from_sympy(x) for x in lift_column(column)]
    try:
        col = read_records((HERE / f"column-{column + 1}.txt").read_text(encoding="utf-8"), "column")
    except (CertificateError, ValueError) as error:
        return [f"column {column + 1}: {error}"]
    return [f"column {column + 1}: {p}" for p in column_problems(data, forms, lm, unit, col, column)]


def unit_item(_index: int) -> list[str]:
    data, forms, unit = load_all()
    return [f"unit: {p}" for p in [*frame_problems(data, forms), *unit_problems(data, forms, unit)]]


def span_item(targets: list[int]) -> list[str]:
    _data, forms, unit = load_all()
    try:
        span = read_records(SPAN.read_text(encoding="utf-8"), "span")
    except (CertificateError, ValueError) as error:
        return [f"span: {error}"]
    return span_problems(forms, unit, span, targets)


def refused(text: str, kind: str) -> bool:
    try:
        read_records(text, kind)
    except CertificateError, ValueError:
        return True
    return False


def self_test() -> None:
    data, forms, unit = load_all()
    lm = [from_sympy(x) for x in lift_column(0)]
    col = read_records((HERE / "column-1.txt").read_text(encoding="utf-8"), "column")
    if (
        column_problems(data, forms, lm, unit, col, 0)
        or unit_problems(data, forms, unit)
        or frame_problems(data, forms)
    ):
        raise AssertionError("the clean certificate fails")
    residual = ["the column identity leaves a nonzero residual"]
    k = next(k for k, x in enumerate(lm) if not x.is_zero())
    flipped = list(lm)
    flipped[k] = -flipped[k]
    if column_problems(data, forms, flipped, unit, col, 0)[:1] != residual:
        raise AssertionError("control a: a negated entry of Lm passes")
    if column_problems(data, forms, lm, unit, {**col, "AV": {}}, 0) != residual:
        raise AssertionError("control b: the certificate without v u0 - 1 passes")
    w = unit["W"][()]
    u0 = axis_unit(forms)
    re0, im0 = u0.at_origin()
    if im0 != 0:
        raise AssertionError("the self-test assumes a real u0(0)")
    vanishing = ONE - constant(Fraction(1) / re0) * u0
    scaled = {key: c * vanishing for key, c in unit["CW"].items()}
    tampered = {**unit, "W": {(): w * vanishing}, "CW": scaled}
    if unit_problems(data, forms, tampered) != ["the unit witness vanishes at the origin"]:
        raise AssertionError("control c: a witness vanishing at the origin passes or fails otherwise")
    factor = ONE + G(GENS["v"]) * G(GENS["s1"])
    tampered = {**unit, "W": {(): w * factor}, "CW": {key: c * factor for key, c in unit["CW"].items()}}
    if unit_problems(data, forms, tampered) != ["the unit witness or a germ generator involves v"]:
        raise AssertionError("control d: a witness involving v passes or fails otherwise")
    nj = unit["NJ"][()]
    smaller = {**unit, "NJ": {(): nj - 1}, "JG": {key: g for key, g in unit["JG"].items() if key[0] < nj}}
    smaller["CW"] = {key: c for key, c in unit["CW"].items() if key[0] < nj}
    smaller["CJ"] = {key: c for key, c in unit["CJ"].items() if key[1] < nj}
    if not any("is not the stated combination of J_g" in p for p in unit_problems(data, forms, smaller)):
        raise AssertionError("control f: a germ ideal missing a generator passes the reverse inclusion")
    span = read_records(SPAN.read_text(encoding="utf-8"), "span")
    target, kk = next(key for key in sorted(span["SC"]))
    if span_problems(forms, unit, span, [target]):
        raise AssertionError("the clean span target fails")
    negated = {**span, "SC": {**span["SC"], (target, kk): -span["SC"][(target, kk)]}}
    if span_problems(forms, unit, negated, [target]) != [
        f"span target {target}: the identity leaves a nonzero residual"
    ]:
        raise AssertionError("control e: a negated span coefficient passes")
    moving = {**span, "SC": {**span["SC"], (target, kk): span["SC"][(target, kk)] * G(GENS["s1"])}}
    if f"span target {target}: a non-constant coefficient" not in span_problems(forms, unit, moving, [target]):
        raise AssertionError("control g: a non-constant span coefficient passes")
    exported = {**col, "LM": {**col["LM"], (k + 1,): -col["LM"][(k + 1,)]}}
    if column_problems(data, forms, lm, unit, exported, 0) != [
        "the exported lift column differs from the retained map's"
    ]:
        raise AssertionError("control h: a negated exported lift entry passes")
    unit_text = UNIT.read_text(encoding="utf-8")
    for name, text, kind in (
        ("a repeated record", unit_text + unit_text.splitlines()[1] + "\n", "unit"),
        ("an unknown record", unit_text + "BOGUS 1\n", "unit"),
        ("a unit record in a column file", "W 1\n" + (HERE / "column-1.txt").read_text(encoding="utf-8"), "column"),
        ("a doubled sign", "LM 1 --1\n", "column"),
        ("an empty polynomial", "LM 1 \n", "column"),
    ):
        if not refused(text, kind):
            raise AssertionError(f"control: {name} is read")
    if not span_problems(forms, unit, {**span, "SC": {**span["SC"], (target, 0): ONE}}, [target]):
        raise AssertionError("control: a span coefficient with index 0 passes")
    if not unit_problems(data, forms, {**unit, "NJ": {(): nj + 1}}):
        raise AssertionError("control: an NJ that the JG records contradict passes")
    print("self-test: 15 controls rejected")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    columns = len(read_script()["headers"])
    start = time.perf_counter()
    try:
        read_records(UNIT.read_text(encoding="utf-8"), "unit")
    except (CertificateError, ValueError) as error:
        print("PROBLEM unit:", error, file=sys.stderr)
        print("check_column: FAIL")
        return 1
    problems = [p for found in ordered_map(unit_item, [0], min_items=2) for p in found]
    problems += [p for found in ordered_map(check_item, list(range(columns)), min_items=2) for p in found]
    chunks = [list(range(start, 127, 8)) for start in range(1, 9)]
    problems += [p for found in ordered_map(span_item, chunks, min_items=2) for p in found]
    for problem in problems:
        print("PROBLEM", problem, file=sys.stderr)
    print(
        f"check_column: {columns} columns and 126 span targets in {time.perf_counter() - start:.1f} s:",
        "FAIL" if problems else "PASS",
    )
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
