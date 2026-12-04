"""chi_8 transport of the Iso -> N- identification (A5-743, A5-744) to Iso -> N+.

D = diag(chi_8(k)) and the slice map P of A5-742 carry the N- weight slice onto the N+ weight slice. Every item of
predictions.md is checked exactly over Q(i) from retained files, with no Singular run:

- N1: C_ip(P s) = D C_im(s) D on the 105 assignments of the two retained Iso scripts.
- N2: Q = F_im^-1 D F_ip is diagonal with entries +1 and -1, and PF_q(N+)(P s) = w_q PF_q(N-)(s) for the 126
  quadruples, the sign w_q read from the polynomial identity and compared with the product of the four signs of Q.
- N3: the same for the header frame FH and the 17 header quadruples; the two cells share their selections.
- N4: the germ generators of the two scripts and the generators of J0 correspond under P up to units.
- N5: Lm(N+)[k, j] = w_(sel k) Lm_im[k, j] u_j equals the inverse transpose of the retained N+ map, and the two sign
  vectors equal those of ../iso-induced-slice-map/transport.json up to one common sign.

--check recomputes and compares with result.json; --self-test requires each verdict to reject its mutant.
"""

from __future__ import annotations

import argparse
import copy
import functools
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
ROOT = HERE.parents[5]
ISO_MAP = RUNS / "iso-induced-slice-map"
for _extra in (RUNS / "iso-nm-induced-map", RUNS / "iso-lift-column-certificate", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(_extra))

import check_column as cc  # noqa: E402
import iso_nm_induced_map as base  # noqa: E402

import parallel  # noqa: E402

RECORD = HERE / "result.json"
SCHEMA = "a5-iso-np-chi8-transport-v1"
SOURCES = {
    "script_minus": ISO_MAP / "map-im-qi.sing",
    "script_plus": ISO_MAP / "map-ip-qi.sing",
    "induced_minus": ISO_MAP / "induced-im.json",
    "induced_plus": ISO_MAP / "induced-ip.json",
    "retained_signs": ISO_MAP / "transport.json",
    "slice_map": RUNS / "w8-np-chi8-transport" / "result.json",
    "census": base.ATTACH / "incidence-census-result.json",
    "rees_record": base.SOURCES["rees_record"],
    "header_producer": base.SOURCES["header_producer"],
    "weight_slice_producer": base.SOURCES["weight_slice_producer"],
}
SLICE = cc.NAMES[:9]
UNITS = ("1", "-1", "i", "-i")
J0_MINUS = ("s4", "s7", "s8", "s5^2+4*s3*s6+4*s1*s9")
J0_PLUS = ("s5", "s8", "s7", "s4^2+4*s3*s6+4*s1*s9")
SIGN_CHUNKS = 8
K4_COLUMN = 6
ENTRY = re.compile(r"\((-?\d+(?:/\d+)?)\)\+\((-?\d+(?:/\d+)?)\)\*i")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def chi(mask: int) -> list[int]:
    """The grading character chi_mask on z_1..z_15."""
    return [-1 if bin(k & mask).count("1") % 2 else 1 for k in range(1, 16)]


def read_cell(script: Path) -> dict[str, Any]:
    """check_column.read_script on one of the two retained scripts."""
    saved = cc.SCRIPT
    cc.SCRIPT = script
    try:
        data: dict[str, Any] = cc.read_script()
    finally:
        cc.SCRIPT = saved
    return data


def lift_of(record: Path) -> tuple[list[list[base.Gq]], list[int], list[int]]:
    """Lm = G^-T of one retained induced record, with its selected weight and header indices."""
    saved = cc.RECORD
    cc.RECORD = record
    try:
        lm, _g, selected = base.retained_lift()
    finally:
        cc.RECORD = saved
    headers = json.loads(record.read_text(encoding="utf-8"))["selected_header"]
    return lm, selected, [int(k) for k in headers]


def slice_matrix() -> list[list[Fraction]]:
    """The 9 x 9 matrix of P from the A5-742 record: N+ coordinate r is sum_c P[r][c] s_c."""
    record = json.loads(SOURCES["slice_map"].read_text(encoding="utf-8"))["slice_map"]
    _require(record["monomial"] and record["outside_span"] == 0, "the retained slice map is not monomial")
    rows = []
    for row in record["matrix"]:
        values = []
        for text in row:
            found = ENTRY.fullmatch(text)
            if found is None or Fraction(found.group(2)) != 0:
                raise SystemExit(f"slice map entry {text!r} is not rational")
            values.append(Fraction(found.group(1)))
        rows.append(values)
    return rows


def images(p: list[list[Fraction]]) -> list[Any]:
    """The substitution s_r -> sum_c P[r][c] s_c as polynomials, with v fixed."""
    out = []
    for row in p:
        total = cc.ZERO
        for c, value in enumerate(row):
            if value != 0:
                total = total + cc.constant(value) * cc.G(cc.GENS[SLICE[c]])
        out.append(total.re)
    out.append(cc.GENS["v"])
    return out


def compose(value: Any, subst: list[Any]) -> Any:
    return cc.G(value.re.compose(*subst), value.im.compose(*subst))


def signed(value: Any, sign: int) -> Any:
    return value if sign == 1 else -value


def chart_differ(minus: dict[str, Any], plus: dict[str, Any], signs: list[int], subst: list[Any]) -> int:
    """Entries a < b with C_ip(P s)[a, b] != signs[a] signs[b] C_im(s)[a, b]."""
    count = 0
    for a in range(15):
        for b in range(a + 1, 15):
            left = compose(plus["C"][(a, b)], subst)
            if not (left - signed(minus["C"][(a, b)], signs[a] * signs[b])).is_zero():
                count += 1
    return count


def frame_signs(minus: dict[str, Any], plus: dict[str, Any], name: str, signs: list[int]) -> dict[str, Any]:
    """Q = F_im^-1 D F_ip: its off-diagonal support and, when diagonal with entries +-1, its signs."""
    fm_poly, fp_poly = cc.matrix(minus[name], 15), cc.matrix(plus[name], 15)
    _require(base.constant(fm_poly) and base.constant(fp_poly), f"the frame {name} is not constant")
    fm, fp = base.at0(fm_poly), base.at0(fp_poly)
    dfp = [[base.gmul((Fraction(signs[r]), Fraction(0)), x) for x in row] for r, row in enumerate(fp)]
    q = base.gmm(base.ginvm(fm), dfp)
    off = sum(1 for r in range(15) for c in range(15) if r != c and q[r][c] != base.ZQ)
    diagonal = [q[k][k] for k in range(15)]
    plus_one, minus_one = (Fraction(1), Fraction(0)), (Fraction(-1), Fraction(0))
    unit = all(x in (plus_one, minus_one) for x in diagonal)
    return {
        "off_diagonal_nonzero": off,
        "diagonal_units": unit,
        "signs": [1 if x == plus_one else -1 for x in diagonal] if unit else None,
    }


def chart_item(variant: str) -> int:
    """chart_differ for the transport or for one of the controls K1 (identity), K2 (chi4), K3 (no_transposition)."""
    context = _sign_context()
    subst = context["subst"]
    if variant == "identity":
        subst = images([[Fraction(int(r == c)) for c in range(9)] for r in range(9)])
    elif variant == "no_transposition":
        untwisted = slice_matrix()
        untwisted[6], untwisted[7] = untwisted[7], untwisted[6]
        subst = images(untwisted)
    return chart_differ(context["minus"], context["plus"], chi(4) if variant == "chi4" else chi(8), subst)


@functools.lru_cache(maxsize=1)
def _frame_forms() -> tuple[list[list[Any]], list[list[Any]], list[int]]:
    """T = F^T C F for the two cells and the signs of Q, built once in each process."""
    context = _sign_context()
    t = []
    for data in (context["minus"], context["plus"]):
        f = cc.matrix(data["F"], 15)
        t.append(cc.matmul(cc.matmul(cc.transpose(f), cc.matrix(data["C"], 15)), f))
    signs = frame_signs(context["minus"], context["plus"], "F", chi(8))["signs"]
    if signs is None:
        raise SystemExit("the weight frame change is not a sign matrix")
    return t[0], t[1], [int(x) for x in signs]


def congruence_item(item: tuple[str, int]) -> int:
    """Entries of row a with T_ip(P s) != Q T_im(s) Q (kind t) or W_ip(P s) != Q_K W_im(s) Q_K (kind w)."""
    kind, a = item
    context = _sign_context()
    t_minus, t_plus, signs = _frame_forms()
    subst = context["subst"]
    if kind == "t":
        return sum(
            1
            for b in range(15)
            if not (compose(t_plus[a][b], subst) - signed(t_minus[a][b], signs[a] * signs[b])).is_zero()
        )
    w_minus, w_plus = context["forms_minus"]["W"], context["forms_plus"]["W"]
    return sum(
        1
        for b in range(9)
        if not (compose(w_plus[a][b], subst) - signed(w_minus[a][b], signs[6 + a] * signs[6 + b])).is_zero()
    )


def congruence() -> dict[str, int]:
    """Entries with T_ip(P s) != Q T_im(s) Q (T = F^T C F) and with W_ip(P s) != Q_K W_im(s) Q_K."""
    items = [("t", a) for a in range(15)] + [("w", a) for a in range(9)]
    counts = parallel.ordered_map(congruence_item, items, min_items=2)
    return {"t_entries": 225, "t_differ": sum(counts[:15]), "w_entries": 81, "w_differ": sum(counts[15:])}


def g2_item(k: int) -> int:
    """1 when D = diag(chi_8) fails to commute with the k-th G_2 derivation in the coordinates of C(z)."""
    import sympy
    import weight_slice_fiber_relations as ws

    phase = ws._phase_matrix()
    xi = phase * ws._derivation_matrix(k) * phase.inv()
    dm = sympy.diag(*chi(8))
    return int(not (dm * xi - xi * dm).applyfunc(sympy.expand).is_zero_matrix)


def eigen_item(k: int) -> int:
    """1 when D B_k D differs from chi_8(k) B_k."""
    import sympy
    import weight_slice_fiber_relations as ws

    d = chi(8)
    dm = sympy.diag(*d)
    basis = ws._c_basis()
    return int(dm * basis[k] * dm != d[k] * basis[k])


def identity_sign(left: Any, right: Any) -> int | None:
    """The sign e with left = e right as polynomials; None when neither sign holds."""
    if (left - right).is_zero():
        return 1
    if (left + right).is_zero():
        return -1
    return None


def pfaffian_signs(
    mm: list[list[Any]], mp: list[list[Any]], quads: list[tuple[int, ...]], subst: list[Any]
) -> list[int | None]:
    return [identity_sign(compose(cc.pf4(mp, q), subst), cc.pf4(mm, q)) for q in quads]


def products(signs: list[int], quads: list[tuple[int, ...]]) -> list[int]:
    """The product of the four frame signs on the kernel indices of each quadruple."""
    out = []
    for q in quads:
        value = 1
        for index in q:
            value *= signs[5 + index]
        out.append(value)
    return out


def matched(left: list[Any], right: list[Any]) -> int:
    """Generators of left equal to a unit times a generator of right, each right generator used once."""
    free = list(range(len(right)))
    count = 0
    for g in left:
        for k in free:
            candidates = (right[k], -right[k], cc.IMAG * right[k], -(cc.IMAG * right[k]))
            if any((g - c).is_zero() for c in candidates):
                free.remove(k)
                count += 1
                break
    return count


def _at(value: Any, **fixed: int) -> Any:
    """value with the named coordinates set to integer constants."""
    zero = cc.ONE.re - cc.ONE.re
    subst = [(cc.ONE.re if fixed[name] == 1 else zero) if name in fixed else cc.GENS[name] for name in cc.NAMES]
    return compose(value, subst)


def _det(m: list[list[Any]]) -> Any:
    """Laplace expansion along the first row."""
    if len(m) == 1:
        return m[0][0]
    total = cc.ZERO
    for c, x in enumerate(m[0]):
        if x.is_zero():
            continue
        minor = _det([row[:c] + row[c + 1 :] for row in m[1:]])
        total = total + (x * minor if c % 2 == 0 else -(x * minor))
    return total


def cofactors(gens: list[Any], linear: tuple[str, str, str], quadric: str) -> dict[str, Any]:
    """gens = M (l1, l2, l3, q)^T with polynomial M, and det M.

    Each generator is tried as e l1 + a l2 + b l3 + c q with e, a, b free of the three linear coordinates and c
    constant. When all reconstruct, the generators lie in (l1, l2, l3, q) with polynomial cofactors, and the converse
    inclusion holds in the local ring at the origin exactly when det M is nonzero there.
    """
    q = cc.parse(quadric)
    off = dict.fromkeys(linear, 0)
    rows, rebuilt = [], 0
    for g in gens:
        rest = _at(g, **off)
        cre, cim = _at(rest, s4=1, s5=1, s1=0, s2=0, s3=0, s6=0, s9=0).at_origin()
        c = cc.constant(cre) + cc.IMAG * cc.constant(cim)
        row = [_at(g, **{**off, name: 1}) - rest for name in linear] + [c]
        total = c * q
        for name, coefficient in zip(linear, row[:3], strict=True):
            total = total + coefficient * cc.G(cc.GENS[name])
        rebuilt += int((total - g).is_zero())
        rows.append(row)
    det = _det(rows)
    return {
        "reconstructed": rebuilt,
        "det_nonzero_at_origin": det.at_origin() != base.ZQ,
        "det_degree": int(max(det.re.total_degree(), det.im.total_degree())),
    }


def germ(minus: dict[str, Any], plus: dict[str, Any], subst: list[Any]) -> dict[str, Any]:
    j0m = [cc.parse(text) for text in J0_MINUS]
    plain_plus = [cc.parse(text) for text in J0_PLUS]
    j0p = [compose(g, subst) for g in plain_plus]
    wrong = [compose(cc.parse(text), subst) for text in J0_MINUS]
    script_plus = [compose(g, subst) for g in plus["J0"]]
    return {
        "generators": len(j0m),
        "j0_matched": matched(j0p, j0m),
        "script_generators": len(plus["J0"]),
        "script_matched": matched(script_plus, minus["J0"]),
        "direct_unit_matched": matched(plain_plus, plus["J0"]),
        "direct": cofactors(plus["J0"], ("s5", "s7", "s8"), J0_PLUS[3]),
        "k6_matched": matched(wrong, j0m),
        "k6_direct": cofactors(plus["J0"], ("s4", "s7", "s8"), J0_MINUS[3]),
    }


def flipped_column(data: dict[str, Any], column: int) -> dict[str, Any]:
    """The cell with one column of its weight frame F negated (control K4)."""
    out = dict(data)
    out["F"] = {key: (-value if key[1] == column else value) for key, value in data["F"].items()}
    return out


@functools.lru_cache(maxsize=1)
def _sign_context() -> dict[str, Any]:
    """The two cells, their Schur forms and the substitution, built once in each process."""
    minus, plus = read_cell(SOURCES["script_minus"]), read_cell(SOURCES["script_plus"])
    forms_minus, forms_plus = cc.schur_forms(minus), cc.schur_forms(plus)
    quads = [tuple(q) for q in cc.QUADRUPLES]
    return {
        "minus": minus,
        "plus": plus,
        "forms_minus": forms_minus,
        "forms_plus": forms_plus,
        "subst": images(slice_matrix()),
        "quads": quads,
        "weight": (forms_minus["W"], forms_plus["W"], quads),
        "header": (forms_minus["NH"], forms_plus["NH"], list(plus["headers"])),
    }


@functools.lru_cache(maxsize=1)
def _k4_form() -> list[list[Any]]:
    """The weight Schur form of the N+ cell with column K4_COLUMN of F negated."""
    result: list[list[Any]] = cc.schur_forms(flipped_column(_sign_context()["plus"], K4_COLUMN))["W"]
    return result


def sign_chunk(item: tuple[str, list[int]]) -> list[int | None]:
    """The Pfaffian identity signs of one chunk of quadruples of one kind (weight, header or k4)."""
    kind, indices = item
    context = _sign_context()
    if kind == "k4":
        mm, mp, quads = context["forms_minus"]["W"], _k4_form(), context["quads"]
    else:
        mm, mp, quads = context[kind]
    return pfaffian_signs(mm, mp, [quads[k] for k in indices], context["subst"])


def mapped_signs(kind: str, count: int) -> list[int | None]:
    """sign_chunk over all quadruples of one kind, through the process pool, in order."""
    chunks = [(kind, list(range(k, count, SIGN_CHUNKS))) for k in range(min(SIGN_CHUNKS, count))]
    out: list[int | None] = [None] * count
    for (_kind, indices), signs in zip(chunks, parallel.ordered_map(sign_chunk, chunks, min_items=2), strict=True):
        for index, sign in zip(indices, signs, strict=True):
            out[index] = sign
    return out


def plus_binding() -> dict[str, Any]:
    """Part B at N+: the retained N+ script against the header producer, by the N- record's own check."""
    saved = (cc.SCRIPT, base.INCIDENCE)
    cc.SCRIPT, base.INCIDENCE = SOURCES["script_plus"], "Iso->N+"
    try:
        out: dict[str, Any] = base.header_binding(base.frames())
    finally:
        cc.SCRIPT, base.INCIDENCE = saved
    return out


def g2_commutation() -> dict[str, int]:
    """D against the G_2 derivations in the coordinates of C(z)."""
    import weight_slice_fiber_relations as ws

    count = len(ws.independent.DERS)
    failures = sum(parallel.ordered_map(g2_item, list(range(count)), min_items=2))
    return {"derivations": count, "commutator_failures": failures}


def header_slice(d: list[int]) -> dict[str, Any]:
    """D carries the N- header slice onto the N+ header slice.

    The header slice of a cell is z_k = phase_k (point_k + t_slot) on its nine slice columns and
    z_k = phase_k point_k elsewhere, with C(z) = sum_k z_k B_k. When D B_k D = d_k B_k for the 15 independent
    B_k, the D-image of the N- slice is the N+ slice exactly when the two cells move the same columns and
    d_k point_k(N-) = point_k(N+) on the other six.
    """
    import nullity16_basepoints as nb
    import sympy
    import weight_slice_fiber_relations as ws

    census = nb._load_json(nb.CENSUS_RESULT)
    points = dict(filter(None, (nb._point_candidate(p) for p in census["points"])))
    cells = []
    for incidence in ("Iso->N-", "Iso->N+"):
        row = next(r for r in census["incidences"] if r["incidence"] == incidence)
        task = nb._row_task(row, points=points, closures={str(row["source_orbit"]): ()})
        columns = sorted(int(c) for c in nb._schur_coordinates(task).slice_columns)
        cells.append(([Fraction(v.numerator, v.denominator) for v in task.boundary_point], columns))
    (point_minus, columns_minus), (point_plus, columns_plus) = cells
    basis = ws._c_basis()
    eigen = sum(parallel.ordered_map(eigen_item, list(range(15)), min_items=2))
    rank = sympy.Matrix([list(basis[k]) for k in range(15)]).rank()
    fixed = [k for k in range(15) if k not in columns_minus]
    return {
        "columns_equal": columns_minus == columns_plus,
        "columns": columns_minus,
        "basis_eigen_differ": eigen,
        "basis_rank": int(rank),
        "fixed_coordinates": len(fixed),
        "basepoint_differ": sum(1 for k in fixed if d[k] * point_minus[k] != point_plus[k]),
        "origin_differ": sum(1 for k in range(15) if d[k] * point_minus[k] != point_plus[k]),
        "identity_basepoint_differ": sum(1 for k in fixed if point_minus[k] != point_plus[k]),
    }


def lift(w_selected: list[int], u: list[int], lm_minus: list[list[base.Gq]], lm_plus: list[list[base.Gq]]) -> int:
    """Entries with w_k Lm_im[k][j] u_j != Lm_ip[k][j]."""
    count = 0
    for k, row in enumerate(lm_minus):
        for j, value in enumerate(row):
            sign = (Fraction(w_selected[k] * u[j]), Fraction(0))
            if base.gmul(sign, value) != lm_plus[k][j]:
                count += 1
    return count


def common_sign(w: list[int], u: list[int], rows: list[int], header: list[int]) -> int | None:
    for e in (1, -1):
        if rows == [e * x for x in w] and header == [e * x for x in u]:
            return e
    return None


def build() -> dict[str, Any]:
    context = _sign_context()
    minus, plus = context["minus"], context["plus"]
    p = slice_matrix()
    subst = context["subst"]
    d = chi(8)
    charts = parallel.ordered_map(chart_item, ["transport", "identity", "chi4", "no_transposition"], min_items=2)
    chart = {
        "entries": 105,
        "differ": charts[0],
        "k1_identity_differ": charts[1],
        "k2_chi4_differ": charts[2],
        "k3_no_transposition_differ": charts[3],
    }
    quads = context["quads"]
    weight = frame_signs(minus, plus, "F", d)
    header = frame_signs(minus, plus, "FH", d)
    w = mapped_signs("weight", len(quads))
    u = mapped_signs("header", len(plus["headers"]))
    _require(weight["signs"] is not None and header["signs"] is not None, "a frame change is not a sign matrix")
    _require(None not in w and None not in u, "a Pfaffian identity holds with neither sign")
    w_int, u_int = [int(x) for x in w if x is not None], [int(x) for x in u if x is not None]
    from_q = products(weight["signs"], quads)
    plus_k4 = flipped_column(plus, K4_COLUMN)
    weight_k4 = frame_signs(minus, plus_k4, "F", d)
    w_k4 = mapped_signs("k4", len(quads))
    _require(weight_k4["signs"] is not None and None not in w_k4, "the K4 frame change is not a sign matrix")
    w_k4_int = [int(x) for x in w_k4 if x is not None]
    through = [1 in q for q in quads]
    weight.update(
        identities=len(quads),
        identity_signs=w_int,
        differ_from_frame=sum(1 for a, b in zip(w_int, from_q, strict=True) if a != b),
        **congruence(),
        k4={
            "off_diagonal_nonzero": weight_k4["off_diagonal_nonzero"],
            "changed_frame_signs": [
                k for k, (a, b) in enumerate(zip(weight["signs"], weight_k4["signs"], strict=True)) if a != b
            ],
            "identity_signs_changed": sum(1 for a, b in zip(w_int, w_k4_int, strict=True) if a != b),
            "changed_off_column": sum(1 for a, b, hit in zip(w_int, w_k4_int, through, strict=True) if (a != b) != hit),
            "differ_from_frame": sum(
                1 for a, b in zip(w_k4_int, products(weight_k4["signs"], quads), strict=True) if a != b
            ),
        },
    )
    header.update(
        identities=len(u_int),
        identity_signs=u_int,
        differ_from_frame=sum(
            1 for a, b in zip(u_int, products(header["signs"], list(plus["headers"])), strict=True) if a != b
        ),
    )
    lm_minus, selected_minus, header_minus = lift_of(SOURCES["induced_minus"])
    lm_plus, selected_plus, header_plus = lift_of(SOURCES["induced_plus"])
    w_selected = [w_int[k - 1] for k in selected_minus]
    k4_selected = [w_k4_int[k - 1] for k in selected_minus]
    k5 = list(w_selected)
    k5[0] = -k5[0]
    retained = json.loads(SOURCES["retained_signs"].read_text(encoding="utf-8"))
    return {
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            **{f"{key}_sha256": hashlib.sha256(path.read_bytes()).hexdigest() for key, path in sorted(SOURCES.items())},
        },
        "slice_map": [[str(x) for x in row] for row in p],
        "chart": chart,
        "weight_frame": weight,
        "header_frame": header,
        "header_slice": header_slice(d),
        "header_binding_plus": plus_binding(),
        "g2": g2_commutation(),
        "selections": {
            "header_quadruples_equal": list(minus["headers"]) == list(plus["headers"]),
            "selected_weight_equal": selected_minus == selected_plus,
            "selected_header_equal": header_minus == header_plus,
            "selected_weight": selected_minus,
        },
        "germ": germ(minus, plus, subst),
        "lift": {
            "entries": len(lm_minus) * len(lm_minus[0]),
            "nonzero": sum(1 for row in lm_plus for x in row if x != base.ZQ),
            "differ": lift(w_selected, u_int, lm_minus, lm_plus),
            "row_signs": w_selected,
            "header_signs": u_int,
            "common_sign_with_retained": common_sign(w_selected, u_int, retained["rows"], retained["header_signs"]),
            "k4_differ": lift(k4_selected, u_int, lm_minus, lm_plus),
            "k4_expected": sum(
                1 for k, row in zip(selected_minus, lm_plus, strict=True) if through[k - 1] for x in row if x != base.ZQ
            ),
            "k5_differ": lift(k5, u_int, lm_minus, lm_plus),
            "first_row_nonzero": sum(1 for x in lm_plus[0] if x != base.ZQ),
        },
    }


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    failed = []
    chart, weight, header = record["chart"], record["weight_frame"], record["header_frame"]
    selections, germ_record, lift_record = record["selections"], record["germ"], record["lift"]
    if not (chart["entries"] == 105 and chart["differ"] == 0):
        failed.append("N1")
    for name, frame, count in (("N2", weight, 126), ("N3", header, 17)):
        if not (
            frame["off_diagonal_nonzero"] == 0
            and frame["diagonal_units"] is True
            and frame["identities"] == count
            and len(frame["identity_signs"]) == count
            and all(x in (1, -1) for x in frame["identity_signs"])
            and frame["differ_from_frame"] == 0
        ):
            failed.append(name)
    if not (weight["t_entries"] == 225 and weight["t_differ"] == 0 and weight["w_entries"] == 81):
        failed.append("N2")
    elif weight["w_differ"] != 0:
        failed.append("N2")
    equal = ("header_quadruples_equal", "selected_weight_equal", "selected_header_equal")
    if not all(selections[key] is True for key in equal):
        failed.append("N3-selections")
    if not (
        germ_record["j0_matched"] == germ_record["generators"] == 4
        and germ_record["script_matched"] == germ_record["script_generators"] == 4
        and germ_record["direct"]["reconstructed"] == 4
        and germ_record["direct"]["det_nonzero_at_origin"] is True
        and germ_record["direct"]["det_degree"] == 0
    ):
        failed.append("N4")
    if not (lift_record["entries"] == 289 and lift_record["differ"] == 0 and lift_record["nonzero"] > 0):
        failed.append("N5")
    if lift_record["common_sign_with_retained"] not in (1, -1):
        failed.append("N5-signs")
    slice_record = record["header_slice"]
    if not (
        slice_record["columns_equal"] is True
        and slice_record["basis_eigen_differ"] == 0
        and slice_record["basis_rank"] == 15
        and slice_record["fixed_coordinates"] == 6
        and slice_record["basepoint_differ"] == 0
        and slice_record["origin_differ"] == 0
    ):
        failed.append("H1")
    binding = record["header_binding_plus"]
    if not (
        binding["frame_differ"] == 0
        and binding["quadruples_equal"] is True
        and binding["coordinates_count"] == 126
        and binding["coordinates_differ"] == 0
        and binding["producer_hash_matches"] is True
    ):
        failed.append("B")
    if not (record["g2"]["derivations"] == 14 and record["g2"]["commutator_failures"] == 0):
        failed.append("G2")
    k4 = weight["k4"]
    controls = (
        ("K1", chart["k1_identity_differ"] > 0),
        ("K2", chart["k2_chi4_differ"] > 0),
        ("K3", chart["k3_no_transposition_differ"] > 0),
        (
            "K4",
            k4["off_diagonal_nonzero"] == 0
            and k4["changed_frame_signs"] == [6]
            and k4["identity_signs_changed"] == 56
            and k4["changed_off_column"] == 0
            and k4["differ_from_frame"] == 0
            and lift_record["k4_differ"] == lift_record["k4_expected"] > 0,
        ),
        ("K5", lift_record["k5_differ"] == lift_record["first_row_nonzero"] > 0),
        (
            "K6",
            germ_record["k6_matched"] < germ_record["generators"]
            and germ_record["k6_direct"]["reconstructed"] < germ_record["generators"],
        ),
    )
    failed.extend(name for name, held in controls if not held)
    return failed


def self_test() -> list[str]:
    """Each verdict rejects its mutant: the retained record passes, and each mutated record fails."""
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    problems = []
    if verdicts(record):
        problems.append(f"the retained record fails {verdicts(record)}")
    mutants: list[tuple[str, tuple[str, ...], Any]] = [
        ("N1", ("chart", "differ"), 1),
        ("N1", ("chart", "entries"), 104),
        ("N2", ("weight_frame", "off_diagonal_nonzero"), 2),
        ("N2", ("weight_frame", "diagonal_units"), False),
        ("N2", ("weight_frame", "differ_from_frame"), 1),
        ("N2", ("weight_frame", "identities"), 125),
        ("N3", ("header_frame", "off_diagonal_nonzero"), 1),
        ("N3", ("header_frame", "differ_from_frame"), 1),
        ("N3", ("header_frame", "identities"), 16),
        ("N3-selections", ("selections", "selected_weight_equal"), False),
        ("N3-selections", ("selections", "header_quadruples_equal"), False),
        ("N4", ("germ", "j0_matched"), 3),
        ("N4", ("germ", "script_matched"), 3),
        ("N5", ("lift", "differ"), 1),
        ("N5", ("lift", "entries"), 288),
        ("N5", ("lift", "nonzero"), 0),
        ("N5-signs", ("lift", "common_sign_with_retained"), None),
        ("K1", ("chart", "k1_identity_differ"), 0),
        ("K2", ("chart", "k2_chi4_differ"), 0),
        ("K3", ("chart", "k3_no_transposition_differ"), 0),
        ("K4", ("weight_frame", "k4", "identity_signs_changed"), 0),
        ("K4", ("weight_frame", "k4", "changed_frame_signs"), []),
        ("K4", ("weight_frame", "k4", "differ_from_frame"), 1),
        ("N4", ("germ", "direct", "reconstructed"), 3),
        ("N4", ("germ", "direct", "det_nonzero_at_origin"), False),
        ("K6", ("germ", "k6_direct", "reconstructed"), 4),
        ("N2", ("weight_frame", "t_differ"), 1),
        ("N2", ("weight_frame", "w_differ"), 1),
        ("N3", ("header_frame", "diagonal_units"), False),
        ("N3-selections", ("selections", "selected_header_equal"), False),
        ("N4", ("germ", "direct", "det_degree"), 1),
        ("H1", ("header_slice", "fixed_coordinates"), 5),
        ("H1", ("header_slice", "origin_differ"), 1),
        ("B", ("header_binding_plus", "frame_differ"), 1),
        ("B", ("header_binding_plus", "quadruples_equal"), False),
        ("B", ("header_binding_plus", "coordinates_differ"), 1),
        ("B", ("header_binding_plus", "producer_hash_matches"), False),
        ("G2", ("g2", "commutator_failures"), 1),
        ("K4", ("weight_frame", "k4", "off_diagonal_nonzero"), 1),
        ("K4", ("weight_frame", "k4", "changed_off_column"), 1),
        ("K4", ("lift", "k4_expected"), 31),
        ("H1", ("header_slice", "columns_equal"), False),
        ("H1", ("header_slice", "basis_eigen_differ"), 1),
        ("H1", ("header_slice", "basis_rank"), 14),
        ("H1", ("header_slice", "basepoint_differ"), 1),
        ("K4", ("lift", "k4_differ"), 0),
        ("K5", ("lift", "k5_differ"), 0),
        ("K6", ("germ", "k6_matched"), 4),
    ]
    for name, path, value in mutants:
        mutant = copy.deepcopy(record)
        node = mutant
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        if name not in verdicts(mutant):
            problems.append(f"{name} accepts {'.'.join(path)} = {value!r}")
    for name, key in (("N2", "weight_frame"), ("N3", "header_frame")):
        signs = copy.deepcopy(record)
        signs[key]["identity_signs"][0] = 0
        if name not in verdicts(signs):
            problems.append(f"{name} accepts a zero sign")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each verdict rejects its mutant")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("iso_np_chi8_transport self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = verdicts(record)
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same = RECORD.read_text(encoding="utf-8") == text
        print(
            "iso_np_chi8_transport:",
            "record reproduced" if same else "record differs",
            "; predictions held" if not failed else f"; failed {failed}",
        )
        return 0 if same and not failed else 1
    if failed:
        (HERE / "result-failed.json").write_text(text, encoding="utf-8")
        print("iso_np_chi8_transport: predictions failed, wrote result-failed.json:", failed)
        return 1
    RECORD.write_text(text, encoding="utf-8")
    print("iso_np_chi8_transport: wrote result.json ; predictions held")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
