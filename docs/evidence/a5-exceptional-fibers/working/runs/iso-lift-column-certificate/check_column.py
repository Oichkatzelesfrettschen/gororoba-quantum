"""Independent exact check of every exported column of the Iso -> N- lift (ledger row A5-727) over Q(i).

The check trusts no polynomial that Singular computed except the exported cofactors and the two auxiliary ideals they
refer to, and it checks those through identities:

- It rebuilds the frames C, F and FH, the germ equations J0 and the header quadruple of column 1 from the retained
  script ../iso-induced-slice-map/map-im-qi.sing, and recomputes the Schur forms W = det(B) D + X^T adj(B) X and
  N_H = Pf(B_H) D_H + X_H^T A_H X_H, every raw 4-Pfaffian PF_q = pf4(W, q), the header Pfaffian H_1 and the axis unit
  u0 = Pf(B)|axis * Pf(B_H)|axis.
- It takes column 1 of Lm from the retained map alone: Lm = inverse(transpose(G)), G the map of induced-im.json.
- It checks D_1 = H_1 - sum_k Lm[k, 1] PF_(sel k) = sum_l a_l J_g[l] + a_v (v u0 - 1) + sum_(r, q) b_(r, q) s_r PF_q
  exactly, with the cofactors of column-1.txt; that w(0) != 0 and w J_g[l] = sum_t c_(l, t) J0[t] for every l; and
  that u0(0) != 0. In the local ring at the origin w and u0 are units, so D_1 lies in J0 + m PF there.

Polynomials over Q(i) are pairs (real part, imaginary part) of python-flint fmpq_mpoly in s1..s9, v.

--check prints the verdict and exits nonzero on any failure; --self-test requires three tampered certificates to fail:
one nonzero entry of Lm[., 1] negated, the generator v u0 - 1 removed, and a witness w that vanishes at the origin.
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
            lead, start = ch, k + 1
    out.append((lead, text[start:]))
    return out


def parse(text: str) -> G:
    """A Singular polynomial string over Q(i) in s1..s9, v."""
    text = text.replace(" ", "")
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
    return {"W": w, "NH": nh, "pBW": p_bw, "pBH": p_bh, "detB": det_b}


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


def read_certificate(text: str) -> dict[str, Any]:
    cert: dict[str, Any] = {"JG": {}, "AJ": {}, "AV": None, "AP": {}, "CW": {}, "LM": {}}
    for line in text.splitlines():
        parts = line.split(" ", 3)
        kind = parts[0]
        if kind == "NJ":
            cert["NJ"] = int(parts[1])
        elif kind in ("JG", "AJ", "LM"):
            cert[kind][int(parts[1])] = parse(line.split(" ", 2)[2])
        elif kind in ("U0", "W", "AV"):
            cert[kind] = parse(line.split(" ", 1)[1])
        elif kind == "AP":
            cert["AP"][(int(parts[1]), int(parts[2]))] = parse(parts[3])
        elif kind == "CW":
            cert["CW"][(int(parts[1]), int(parts[2]))] = parse(parts[3])
    return cert


def verdict(
    data: dict[str, Any], forms: dict[str, Any], lm: list[G], cert: dict[str, Any], column: int = 0
) -> list[str]:
    problems: list[str] = []
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    selected = [int(k) for k in record["selected_weight"]]
    raw = {a: pf4(forms["W"], QUADRUPLES[a - 1]) for a in range(1, 127)}
    d = pf4(forms["NH"], data["headers"][column])
    for k, a in enumerate(selected):
        d = d - lm[k] * raw[a]
    u0 = forms["pBW"].restrict("s2") * forms["pBH"].restrict("s2")
    if not (forms["pBW"] - forms["pBW"].restrict("s2")).is_zero():
        problems.append("the weight pivot Pfaffian is not a function of s2 alone")
    if u0.at_origin() == (0, 0):
        problems.append("u0 vanishes at the origin")
    if cert.get("U0") is None or not (cert["U0"] - u0).is_zero():
        problems.append("the exported u0 differs from the recomputed one")
    total = ZERO
    for idx, cof in cert["AJ"].items():
        total = total + cof * cert["JG"][idx]
    if cert["AV"] is not None:
        total = total + cert["AV"] * (G(GENS["v"]) * u0 - ONE)
    for (r, a), cof in cert["AP"].items():
        total = total + cof * G(GENS[f"s{r}"]) * raw[a]
    if not (total - d).is_zero():
        problems.append("the column identity leaves a nonzero residual")
    w = cert.get("W")
    if w is None or w.at_origin() == (0, 0):
        problems.append("the unit witness vanishes at the origin")
    if (
        w is None
        or not (w - w.restrict_away("v")).is_zero()
        or any(not (g - g.restrict_away("v")).is_zero() for g in cert["JG"].values())
    ):
        problems.append("the unit witness or a germ generator involves v")
    for idx, jg in cert["JG"].items():
        acc = ZERO
        for t, j0 in enumerate(data["J0"], start=1):
            if (idx, t) in cert["CW"]:
                acc = acc + cert["CW"][(idx, t)] * j0
        if w is None or not (acc - w * jg).is_zero():
            problems.append(f"w J_g[{idx}] is not the stated combination of J0")
    return problems


def prepare(column: int = 0) -> tuple[dict[str, Any], dict[str, Any], list[G], dict[str, Any]]:
    data = read_script()
    forms = schur_forms(data)
    lm = [from_sympy(x) for x in lift_column(column)]
    text = UNIT.read_text(encoding="utf-8") + (HERE / f"column-{column + 1}.txt").read_text(encoding="utf-8")
    return data, forms, lm, read_certificate(text)


def check_item(column: int) -> list[str]:
    """Every problem of one column, with the agreement of the exported lift column with the retained map's."""
    data, forms, lm, cert = prepare(column)
    exported = [cert["LM"].get(k + 1, ZERO) for k in range(len(lm))]
    problems = verdict(data, forms, lm, cert, column)
    if not all((a - b).is_zero() for a, b in zip(lm, exported, strict=True)):
        problems.append("the exported lift column differs from the retained map's")
    return [f"column {column + 1}: {p}" for p in problems]


def read_span(text: str) -> dict[int, dict[str, Any]]:
    """Per target q: SC constants, SJ cofactors of J_g, SV of v u0 - 1, SP of s_r PF_p."""
    out: dict[int, dict[str, Any]] = {}
    for line in text.splitlines():
        parts = line.split(" ", 4)
        entry = out.setdefault(int(parts[1]), {"SC": {}, "SJ": {}, "SV": None, "SP": {}})
        if parts[0] == "SC":
            entry["SC"][int(parts[2])] = parse(line.split(" ", 3)[3])
        elif parts[0] == "SJ":
            entry["SJ"][int(parts[2])] = parse(line.split(" ", 3)[3])
        elif parts[0] == "SV":
            entry["SV"] = parse(line.split(" ", 2)[2])
        elif parts[0] == "SP":
            entry["SP"][(int(parts[2]), int(parts[3]))] = parse(parts[4])
    return out


def span_problems(
    forms: dict[str, Any], unit: dict[str, Any], span: dict[int, dict[str, Any]], targets: list[int]
) -> list[str]:
    """PF_q - sum_k c_qk PF_(sel k) = sum a_l J_g[l] + a_v (v u0 - 1) + sum b s_r PF_p for each target q."""
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    selected = [int(k) for k in record["selected_weight"]]
    raw = {a: pf4(forms["W"], QUADRUPLES[a - 1]) for a in range(1, 127)}
    u0 = forms["pBW"].restrict("s2") * forms["pBH"].restrict("s2")
    problems = []
    for q in targets:
        entry = span.get(q, {"SC": {}, "SJ": {}, "SV": None, "SP": {}})
        d = raw[q]
        for k, c in entry["SC"].items():
            if c.re.total_degree() > 0 or c.im.total_degree() > 0:
                problems.append(f"span target {q}: a non-constant coefficient")
            d = d - c * raw[selected[k - 1]]
        total = ZERO
        for idx, cof in entry["SJ"].items():
            total = total + cof * unit["JG"][idx]
        if entry["SV"] is not None:
            total = total + entry["SV"] * (G(GENS["v"]) * u0 - ONE)
        for (r, a), cof in entry["SP"].items():
            total = total + cof * G(GENS[f"s{r}"]) * raw[a]
        if not (total - d).is_zero():
            problems.append(f"span target {q}: the identity leaves a nonzero residual")
    return problems


def span_item(targets: list[int]) -> list[str]:
    data = read_script()
    forms = schur_forms(data)
    unit = read_certificate(UNIT.read_text(encoding="utf-8"))
    return span_problems(forms, unit, read_span(SPAN.read_text(encoding="utf-8")), targets)


def self_test() -> None:
    data, forms, lm, cert = prepare(0)
    if verdict(data, forms, lm, cert):
        raise AssertionError("the clean certificate fails")
    k = next(k for k, x in enumerate(lm) if not x.is_zero())
    flipped = list(lm)
    flipped[k] = -flipped[k]
    if not verdict(data, forms, flipped, cert):
        raise AssertionError("control a: a negated entry of Lm passes")
    if "the column identity leaves a nonzero residual" not in verdict(data, forms, lm, {**cert, "AV": None}):
        raise AssertionError("control b: the certificate without v u0 - 1 passes")
    w = cert["W"]
    re0, im0 = w.at_origin()
    shifted = w - constant(re0) - IMAG * constant(im0)
    if "the unit witness vanishes at the origin" not in verdict(data, forms, lm, {**cert, "W": shifted}):
        raise AssertionError("control c: a witness vanishing at the origin passes")
    with_v = {**cert, "W": cert["W"] + G(GENS["v"]) * G(GENS["s1"])}
    if "the unit witness or a germ generator involves v" not in verdict(data, forms, lm, with_v):
        raise AssertionError("control d: a witness involving v passes")
    unit = read_certificate(UNIT.read_text(encoding="utf-8"))
    span = read_span(SPAN.read_text(encoding="utf-8"))
    target = next(q for q, e in sorted(span.items()) if e["SC"])
    if span_problems(forms, unit, span, [target]):
        raise AssertionError("the clean span target fails")
    k = next(iter(span[target]["SC"]))
    span[target]["SC"][k] = -span[target]["SC"][k]
    if not span_problems(forms, unit, span, [target]):
        raise AssertionError("control e: a negated span coefficient passes")
    print("self-test: 5 controls rejected")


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
    problems = [p for found in ordered_map(check_item, list(range(columns)), min_items=2) for p in found]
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
