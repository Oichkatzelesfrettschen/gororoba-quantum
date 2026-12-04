"""Acceptance test of the Iso -> N- induced-map theorem (theorem.md) on the retained certificates.

Every item of predictions.md is checked exactly over Q(i) from retained files, with no Singular run:

- A1: the weight frame F and the header frame FH of ../iso-induced-slice-map/map-im-qi.sing are constant and
  invertible, both pivot blocks are invertible at the origin, rank C(z_0) = 6, both Schur complements vanish at the
  origin, and (A1x) X(0) = 0 and D(0) = 0 in both frames.
- A2: PF_q = Pf(B)^3 Pf(T_F[B u q]) and H_j = Pf(B_H) Pf(T_FH[B u q_j]) as polynomials over Q(i).
- A3: Lm = c SC^T M, with Lm the inverse transpose of the retained map G, M the 10 x 10 minors of E_0 F^-1 FH on rows
  B u q and columns B u q_j, and c = Pf(B_H)(0) / Pf(B)(0)^3; the controls K1 to K6 must fail it.
- A4: the spanning constants SC are the identity on the selected rows. A5: the retained independence ranks.
- A6: FH, the header quadruples and the 126 header-slice Schur coordinates against the header producer.
- A7: transversality of the weight slice (recomputed) and of the header slice (the A5-415 record).
- A8: equivariance of C under the 14 G_2 derivations and the scaling, on the Lie algebra.

--check recomputes and compares with result.json; --self-test requires each verdict to reject its mutant.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
ROOT = HERE.parents[5]
ATTACH = ROOT / "docs" / "evidence" / "a5-kernel-attachments"
CERT = RUNS / "iso-lift-column-certificate"
for _extra in (RUNS / "w8-nm-real-limits", RUNS / "e8-induced-slice-map", CERT, ATTACH, ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(_extra))

import check_column as cc  # noqa: E402

import parallel  # noqa: E402

RECORD = HERE / "result.json"
SCHEMA = "a5-iso-nm-induced-map-v1"
INCIDENCE = "Iso->N-"
SOURCES = {
    "map_script": cc.SCRIPT,
    "induced_record": cc.RECORD,
    "span": cc.SPAN,
    "independence": CERT / "independence.json",
    "check_column": CERT / "check_column.py",
    "rees_record": ATTACH / "nullity16-rees-fibers-result.json",
    "equivariance_record": ATTACH / "kernel-equivariance-result.json",
    "header_producer": ATTACH / "nullity16_basepoints.py",
    "weight_slice_producer": ATTACH / "weight_slice_fiber_relations.py",
}
PIVOT = list(range(6))
KERNEL = list(range(6, 15))
QUADS: list[tuple[int, ...]] = list(cc.QUADRUPLES)
CONTROLS = ("K1", "K2", "K3", "K4", "K5", "K6")
CHUNKS = 8

Gq = tuple[Fraction, Fraction]
ZQ: Gq = (Fraction(0), Fraction(0))
OQ: Gq = (Fraction(1), Fraction(0))


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


# ---------------------------------------------------------------------------------------------------------------------
# Exact Gaussian rationals and constant matrices


def gadd(a: Gq, b: Gq) -> Gq:
    return (a[0] + b[0], a[1] + b[1])


def gsub(a: Gq, b: Gq) -> Gq:
    return (a[0] - b[0], a[1] - b[1])


def gmul(a: Gq, b: Gq) -> Gq:
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def ginv(a: Gq) -> Gq:
    norm = a[0] * a[0] + a[1] * a[1]
    _require(norm != 0, "inverse of zero")
    return (a[0] / norm, -a[1] / norm)


def gtext(a: Gq) -> str:
    return f"{a[0]}+({a[1]})*i"


def gmm(a: list[list[Gq]], b: list[list[Gq]]) -> list[list[Gq]]:
    out = []
    for row in a:
        line = []
        for col in range(len(b[0])):
            total = ZQ
            for k, x in enumerate(row):
                if x != ZQ and b[k][col] != ZQ:
                    total = gadd(total, gmul(x, b[k][col]))
            line.append(total)
        out.append(line)
    return out


def gt(a: list[list[Gq]]) -> list[list[Gq]]:
    return [list(col) for col in zip(*a, strict=True)]


def gsubm(a: list[list[Gq]], rows: list[int], cols: list[int]) -> list[list[Gq]]:
    return [[a[r][c] for c in cols] for r in rows]


def is_zero(a: list[list[Gq]]) -> bool:
    return all(x == ZQ for row in a for x in row)


def echelon(m: list[list[Gq]]) -> tuple[Gq, int, list[list[Gq]]]:
    """Gaussian elimination: (determinant of a square matrix, rank, reduced copy)."""
    a = [list(row) for row in m]
    det, rank, col = OQ, 0, 0
    rows, cols = len(a), len(a[0]) if a else 0
    while rank < rows and col < cols:
        pivot = next((r for r in range(rank, rows) if a[r][col] != ZQ), None)
        if pivot is None:
            det = ZQ
            col += 1
            continue
        if pivot != rank:
            a[rank], a[pivot] = a[pivot], a[rank]
            det = (-det[0], -det[1])
        det = gmul(det, a[rank][col])
        inverse = ginv(a[rank][col])
        for r in range(rank + 1, rows):
            if a[r][col] != ZQ:
                factor = gmul(a[r][col], inverse)
                a[r] = [gsub(x, gmul(factor, y)) for x, y in zip(a[r], a[rank], strict=True)]
        rank += 1
        col += 1
    if rank < rows:
        det = ZQ
    return det, rank, a


def gdet(m: list[list[Gq]]) -> Gq:
    return echelon(m)[0]


def grank(m: list[list[Gq]]) -> int:
    return echelon(m)[1]


def ginvm(m: list[list[Gq]]) -> list[list[Gq]]:
    """Inverse by Gauss-Jordan; a singular matrix is refused."""
    n = len(m)
    a = [list(row) + [OQ if c == r else ZQ for c in range(n)] for r, row in enumerate(m)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if a[r][col] != ZQ), None)
        if pivot is None:
            raise SystemExit("a singular matrix has no inverse")
        a[col], a[pivot] = a[pivot], a[col]
        inverse = ginv(a[col][col])
        a[col] = [gmul(inverse, x) for x in a[col]]
        for r in range(n):
            if r != col and a[r][col] != ZQ:
                factor = a[r][col]
                a[r] = [gsub(x, gmul(factor, y)) for x, y in zip(a[r], a[col], strict=True)]
    return [row[n:] for row in a]


def gpf(m: list[list[Gq]]) -> Gq:
    """Pfaffian of a constant skew matrix by expansion along the first row."""
    n = len(m)
    if n == 0:
        return OQ
    total = ZQ
    for j in range(1, n):
        keep = [k for k in range(1, n) if k != j]
        term = gmul(m[0][j], gpf(gsubm(m, keep, keep)))
        total = gadd(total, term) if j % 2 == 1 else gsub(total, term)
    return total


def at0(m: list[list[Any]]) -> list[list[Gq]]:
    return [[x.at_origin() for x in row] for row in m]


def constant(m: list[list[Any]]) -> bool:
    return all(x.re.total_degree() <= 0 and x.im.total_degree() <= 0 for row in m for x in row)


def gaussian(value: Any) -> Gq:
    return cc.from_sympy(value).at_origin()


# ---------------------------------------------------------------------------------------------------------------------
# A1 and the constant data of the closed form


def frames() -> dict[str, Any]:
    data = cc.read_script()
    c_poly = cc.matrix(data["C"], 15)
    f_poly, fh_poly = cc.matrix(data["F"], 15), cc.matrix(data["FH"], 15)
    c0, f, fh = at0(c_poly), at0(f_poly), at0(fh_poly)
    out: dict[str, Any] = {
        "F_constant": constant(f_poly),
        "FH_constant": constant(fh_poly),
        "det_F_nonzero": gdet(f) != ZQ,
        "det_FH_nonzero": gdet(fh) != ZQ,
        "rank_C0": grank(c0),
    }
    parts: dict[str, Any] = {}
    for name, frame in (("F", f), ("FH", fh)):
        t = gmm(gmm(gt(frame), c0), frame)
        b, x, d = gsubm(t, PIVOT, PIVOT), gsubm(t, PIVOT, KERNEL), gsubm(t, KERNEL, KERNEL)
        out[f"{name}_pivot_invertible"] = gdet(b) != ZQ
        _require(gdet(b) != ZQ, f"the pivot block of {name} is singular at the origin")
        schur = gmm(gmm(gt(x), ginvm(b)), x)
        out[f"S_{name}_0_zero"] = all(
            gadd(dv, sv) == ZQ for dr, sr in zip(d, schur, strict=True) for dv, sv in zip(dr, sr, strict=True)
        )
        out[f"X_{name}_0_zero"] = is_zero(x)
        out[f"D_{name}_0_zero"] = is_zero(d)
        parts[name] = {"B0": b, "X0": x, "pf0": gpf(b)}
    out["pf_B_0"] = gtext(parts["F"]["pf0"])
    out["pf_BH_0"] = gtext(parts["FH"]["pf0"])
    return {"record": out, "data": data, "F": f, "FH": fh, "parts": parts}


# ---------------------------------------------------------------------------------------------------------------------
# A2: the two Schur identities as polynomials


def schur_chunk(indices: list[int]) -> list[int]:
    """1 for each index whose identity fails: 0..125 the weight quadruples, 126..142 the header quadruples."""
    data, forms, _unit = cc.load_all()
    c = cc.matrix(data["C"], 15)
    frames_poly = {name: cc.matrix(data[name], 15) for name in ("F", "FH")}
    t = {name: cc.matmul(cc.matmul(cc.transpose(fr), c), fr) for name, fr in frames_poly.items()}
    out = []
    for index in indices:
        if index < len(QUADS):
            q = QUADS[index]
            rows = PIVOT + [5 + x for x in q]
            p = forms["pBW"]
            lhs, rhs = cc.pf4(forms["W"], q), p * p * p * cc.pfaffian(cc.sub(t["F"], rows, rows))
        else:
            q = data["headers"][index - len(QUADS)]
            rows = PIVOT + [5 + x for x in q]
            lhs, rhs = cc.pf4(forms["NH"], q), forms["pBH"] * cc.pfaffian(cc.sub(t["FH"], rows, rows))
        out.append(0 if (lhs - rhs).is_zero() else 1)
    return out


def schur_identities(headers: int) -> dict[str, int]:
    indices = list(range(len(QUADS) + headers))
    chunks = [indices[k::CHUNKS] for k in range(CHUNKS)]
    flags = dict.fromkeys(indices, 1)
    for chunk, result in zip(chunks, parallel.ordered_map(schur_chunk, chunks, min_items=2), strict=True):
        flags.update(zip(chunk, result, strict=True))
    weight = [flags[k] for k in range(len(QUADS))]
    header = [flags[k] for k in range(len(QUADS), len(indices))]
    return {
        "weight_count": len(weight),
        "weight_differ": sum(weight),
        "header_count": len(header),
        "header_differ": sum(header),
    }


# ---------------------------------------------------------------------------------------------------------------------
# A3 to A5: the closed form, the spanning constants and the independence record


def minors_item(item: tuple[list[list[Gq]], tuple[int, ...]]) -> list[Gq]:
    """det(N[B u q, B u q_j]) for the 126 quadruples q and one header quadruple q_j."""
    n, qj = item
    cols = PIVOT + [5 + x for x in qj]
    return [gdet(gsubm(n, PIVOT + [5 + x for x in q], cols)) for q in QUADS]


def minors(n: list[list[Gq]], headers: list[tuple[int, ...]]) -> list[list[Gq]]:
    """M[q][j] as a 126 x 17 list."""
    columns = parallel.ordered_map(minors_item, [(n, qj) for qj in headers], min_items=2)
    return [[columns[j][q] for j in range(len(headers))] for q in range(len(QUADS))]


def predicted(c: Gq, sc: list[list[Gq]], m: list[list[Gq]]) -> list[list[Gq]]:
    size = len(m[0])
    out = []
    for k in range(len(sc[0])):
        row = []
        for j in range(size):
            total = ZQ
            for q in range(len(QUADS)):
                if sc[q][k] != ZQ and m[q][j] != ZQ:
                    total = gadd(total, gmul(sc[q][k], m[q][j]))
            row.append(gmul(c, total))
        out.append(row)
    return out


def differ(a: list[list[Gq]], b: list[list[Gq]]) -> int:
    return sum(1 for ra, rb in zip(a, b, strict=True) for x, y in zip(ra, rb, strict=True) if x != y)


def retained_lift() -> tuple[list[list[Gq]], list[list[Gq]], list[int]]:
    """Lm = G^-T column by column through check_column.lift_column, G itself, and the selected weight rows."""
    import sympy

    record = json.loads(cc.RECORD.read_text(encoding="utf-8"))
    g = [[gaussian(sympy.sympify(e.replace("i", "I"))) for e in row] for row in record["map"]]
    columns = [[gaussian(x) for x in cc.lift_column(j)] for j in range(len(g))]
    lm = [[columns[j][k] for j in range(len(g))] for k in range(len(g))]
    return lm, g, [int(k) for k in record["selected_weight"]]


def spanning_constants(size: int) -> tuple[list[list[Gq]], int]:
    """SC as a 126 x 17 matrix of constants, and the number of non-constant entries (refused by A4's caller)."""
    records = cc.read_records(cc.SPAN.read_text(encoding="utf-8"), "span")["SC"]
    sc = [[ZQ] * size for _ in QUADS]
    nonconstant = 0
    for (q, k), value in records.items():
        if value.re.total_degree() > 0 or value.im.total_degree() > 0:
            nonconstant += 1
        sc[q - 1][k - 1] = value.at_origin()
    return sc, nonconstant


def closed_form(fr: dict[str, Any]) -> dict[str, Any]:
    headers = fr["data"]["headers"]
    lm, g, selected = retained_lift()
    sc, nonconstant = spanning_constants(len(lm))
    f_inv = ginvm(fr["F"])
    b0, x0 = fr["parts"]["F"]["B0"], fr["parts"]["F"]["X0"]
    shift = gmm(ginvm(b0), x0)
    e0 = [[OQ if r == c else ZQ for c in range(15)] for r in range(15)]
    for r in range(6):
        for k in range(9):
            e0[r][6 + k] = shift[r][k]
    q_matrix = gmm(f_inv, fr["FH"])
    m = minors(gmm(e0, q_matrix), headers)
    pf_b, pf_bh = fr["parts"]["F"]["pf0"], fr["parts"]["FH"]["pf0"]
    c = gmul(pf_bh, ginv(gmul(pf_b, gmul(pf_b, pf_b))))
    pred = predicted(c, sc, m)
    controls: dict[str, Any] = {"K1": differ(pred, g)}
    conjugate = [[(x[0], -x[1]) for x in row] for row in q_matrix]
    controls["K2"] = differ(predicted(c, sc, minors(gmm(e0, conjugate), headers)), lm)
    if pf_b == OQ:
        controls["K3"] = "vacuous"
    else:
        controls["K3"] = differ(predicted(gmul(c, pf_b), sc, m), lm)
    swapped = [list(row) for row in fr["FH"]]
    for row in swapped:
        row[6], row[7] = row[7], row[6]
    controls["K4"] = differ(predicted(c, sc, minors(gmm(e0, gmm(f_inv, swapped)), headers)), lm)
    # A row q with M[q, :] = 0 hides its SC entries from A3, so K5 negates an entry on a row with a nonzero minor.
    visible = [q for q in range(len(QUADS)) if any(x != ZQ for x in m[q])]
    hidden = sum(1 for q in range(len(QUADS)) if q not in visible for k in range(len(lm)) if sc[q][k] != ZQ)
    chosen = next((q, k) for q in visible for k in range(len(lm)) if q + 1 not in selected and sc[q][k] != ZQ)
    negated = [list(row) for row in sc]
    negated[chosen[0]][chosen[1]] = (-negated[chosen[0]][chosen[1]][0], -negated[chosen[0]][chosen[1]][1])
    controls["K5"] = differ(predicted(c, negated, m), lm)
    controls["K6"] = "vacuous" if is_zero(x0) else differ(predicted(c, sc, minors(q_matrix, headers)), lm)
    identity_rows = all(
        sc[q - 1][k] == (OQ if k == row else ZQ) for row, q in enumerate(selected) for k in range(len(lm))
    )
    return {
        "closed_form": {"c": gtext(c), "entries": len(lm) * len(lm), "differ": differ(pred, lm), "controls": controls},
        "span": {
            "nonconstant": nonconstant,
            "selected_rows_identity": identity_rows,
            "K5_entry": [chosen[0] + 1, chosen[1] + 1],
            "minor_rows_zero": len(QUADS) - len(visible),
            "entries_on_zero_rows": hidden,
        },
    }


def independence() -> list[list[int]]:
    levels = json.loads(SOURCES["independence"].read_text(encoding="utf-8"))["levels"]
    return [[int(level["K"]), int(level["independent"])] for level in levels]


# ---------------------------------------------------------------------------------------------------------------------
# A6 to A8: the header producer, transversality and equivariance


def _same(mine: Any, theirs: Any) -> bool:
    """A polynomial of check_column (s1..s9, v) against one of the header producer (t1..t9)."""
    re, im = theirs
    for ours, other in ((mine.re, re), (mine.im, im)):
        left = ours.to_dict()
        if any(key[9] != 0 for key in left):
            return False
        if {key[:9]: value for key, value in left.items()} != dict(other.to_dict()):
            return False
    return True


def header_binding(fr: dict[str, Any]) -> dict[str, Any]:
    import induced_slice_map as ism
    import nullity16_basepoints as nb
    import sympy
    import weight_slice_fiber_relations as ws

    census = nb._load_json(nb.CENSUS_RESULT)
    row = next(r for r in census["incidences"] if r["incidence"] == INCIDENCE)
    points = dict(filter(None, (nb._point_candidate(p) for p in census["points"])))
    task = nb._row_task(row, points=points, closures={str(row["source_orbit"]): ()})
    _pivot, frame = ism.header_frame(tuple(str(v) for v in task.boundary_point))
    frame_differ = sum(1 for a in range(15) for b in range(15) if tuple(frame[a][b]) != fr["FH"][a][b])
    rees = json.loads(SOURCES["rees_record"].read_text(encoding="utf-8"))
    rees_row = next(r for r in rees["incidences"] if r["incidence"] == INCIDENCE)
    chosen = [QUADS[i - 1] for i in rees_row["chosen_coordinate_indices_one_based"]]
    produced = nb._schur_coordinates(task)
    basis = ws._c_basis()
    phases = [ws._phase(k) for k in range(15)]
    columns = list(produced.slice_columns)
    point = [sympy.Rational(v.numerator, v.denominator) for v in task.boundary_point]
    const = sum((phases[k] * point[k] * basis[k] for k in range(15)), sympy.zeros(15))
    entries: dict[tuple[int, int], Any] = {}
    for a in range(15):
        for b in range(15):
            value = cc.from_sympy(sympy.expand(const[a, b]))
            for slot, column in enumerate(columns):
                coefficient = sympy.expand(phases[column] * basis[column][a, b])
                if coefficient != 0:
                    value = value + cc.from_sympy(coefficient) * cc.G(cc.GENS[f"s{slot + 1}"])
            entries[(a, b)] = value
    forms = cc.schur_forms({"C": entries, "F": fr["data"]["F"], "FH": fr["data"]["FH"]})
    mine = [cc.pf4(forms["NH"], q) for q in QUADS]
    coordinates_differ = sum(
        1 for ours, theirs in zip(mine, produced.coordinates, strict=True) if not _same(ours, theirs)
    )
    return {
        "frame_differ": frame_differ,
        "quadruples_equal": chosen == list(fr["data"]["headers"]),
        "coordinates_count": len(produced.coordinates),
        "coordinates_differ": coordinates_differ,
        "producer_hash_matches": produced.coordinate_sha256 == rees_row["schur_coordinate_sha256"],
        "slice_columns": columns,
    }


def _find_row(node: Any) -> dict[str, Any] | None:
    if isinstance(node, dict):
        if node.get("incidence") == INCIDENCE and "rank_of_tangent_span_with_slice" in node:
            return node
        children: Any = node.values()
    elif isinstance(node, list):
        children = node
    else:
        return None
    for child in children:
        found = _find_row(child)
        if found is not None:
            return found
    return None


def transversality() -> dict[str, Any]:
    import w8_nm_real_limits as w8r

    c_text = "\n".join(line for line in cc.SCRIPT.read_text(encoding="utf-8").splitlines() if line.startswith("C["))
    weight = w8r.slice_binding(c_text)
    row = _find_row(json.loads(SOURCES["equivariance_record"].read_text(encoding="utf-8")))
    if row is None:
        raise SystemExit(f"the A5-415 record has no row {INCIDENCE}")
    header = {
        "tangent": int(row["tangent_rank_equivariant_span"]),
        "joint": int(row["rank_of_tangent_span_with_slice"]),
    }
    return {"weight": weight, "header": header}


def equivariance() -> dict[str, int]:
    import sympy
    import weight_slice_fiber_relations as ws

    phase = ws._phase_matrix()
    generators = [phase * ws._derivation_matrix(k) * phase.inv() for k in range(len(ws.independent.DERS))]
    basis = ws._c_basis()
    failures = flipped = checks = 0
    for xi in generators:
        for k in range(15):
            image = sum((xi[j, k] * basis[j] for j in range(15)), sympy.zeros(15))
            checks += 1
            if not (image + xi.T * basis[k] + basis[k] * xi).applyfunc(sympy.expand).is_zero_matrix:
                failures += 1
            if not (image - xi.T * basis[k] - basis[k] * xi).applyfunc(sympy.expand).is_zero_matrix:
                flipped += 1
    half = sympy.Rational(1, 2)
    for k in range(15):
        checks += 1
        if not (basis[k] - half * basis[k] - basis[k] * half).applyfunc(sympy.expand).is_zero_matrix:
            failures += 1
    return {"derivations": len(generators), "checks": checks, "failures": failures, "flipped_failures": flipped}


# ---------------------------------------------------------------------------------------------------------------------
# The record


def build() -> dict[str, Any]:
    fr = frames()
    record: dict[str, Any] = {
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            **{f"{key}_sha256": hashlib.sha256(path.read_bytes()).hexdigest() for key, path in sorted(SOURCES.items())},
        },
        "frames": fr["record"],
        "schur": schur_identities(len(fr["data"]["headers"])),
        "independence": independence(),
        "header_binding": header_binding(fr),
        "transversality": transversality(),
        "equivariance": equivariance(),
    }
    record.update(closed_form(fr))
    return record


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    out: list[str] = []
    f = record["frames"]
    for key in (
        "F_constant",
        "FH_constant",
        "det_F_nonzero",
        "det_FH_nonzero",
        "F_pivot_invertible",
        "FH_pivot_invertible",
        "S_F_0_zero",
        "S_FH_0_zero",
    ):
        if f.get(key) is not True:
            out.append(f"A1: {key} is {f.get(key)}")
    if f.get("rank_C0") != 6:
        out.append(f"A1: rank C(z_0) = {f.get('rank_C0')}")
    for key in ("X_F_0_zero", "D_F_0_zero", "X_FH_0_zero", "D_FH_0_zero"):
        if f.get(key) is not True:
            out.append(f"A1x: {key} is {f.get(key)}")
    s = record["schur"]
    if s != {"weight_count": 126, "weight_differ": 0, "header_count": 17, "header_differ": 0}:
        out.append(f"A2: {s}")
    cf = record["closed_form"]
    if cf["entries"] != 289 or cf["differ"] != 0:
        out.append(f"A3: {cf['differ']} of {cf['entries']} entries differ")
    controls = cf["controls"]
    for name in CONTROLS:
        value = controls.get(name)
        if value == "vacuous":
            if name == "K3" and f.get("pf_B_0") != "1+(0)*i":
                out.append("K3: vacuous although Pf(B)(0) != 1")
            if name == "K6" and f.get("X_F_0_zero") is not True:
                out.append("K6: vacuous although X(0) != 0")
            if name not in ("K3", "K6"):
                out.append(f"{name}: vacuous")
        elif not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            out.append(f"{name}: the control passes A3 ({value})")
    span = record["span"]
    if span["nonconstant"] != 0 or span["selected_rows_identity"] is not True:
        out.append(f"A4: {span}")
    if record["independence"] != [[1, 12], [2, 15], [3, 17], [4, 17]]:
        out.append(f"A5: {record['independence']}")
    hb = record["header_binding"]
    if hb["frame_differ"] != 0 or hb["quadruples_equal"] is not True:
        out.append(f"A6: frame differs at {hb['frame_differ']} entries, quadruples equal {hb['quadruples_equal']}")
    if hb["coordinates_count"] != 126 or hb["coordinates_differ"] != 0 or hb["producer_hash_matches"] is not True:
        out.append(
            f"A6c: {hb['coordinates_differ']} of {hb['coordinates_count']} differ, hash {hb['producer_hash_matches']}"
        )
    tr = record["transversality"]
    if tr["weight"] != {"c_entries": 105, "c_entries_differ": 0, "tangent_rank": 6, "joint_rank": 15}:
        out.append(f"A7: weight slice {tr['weight']}")
    if tr["header"] != {"tangent": 6, "joint": 15}:
        out.append(f"A7: header slice {tr['header']}")
    eq = record["equivariance"]
    if eq["checks"] != 225 or eq["failures"] != 0:
        out.append(f"A8: {eq['failures']} of {eq['checks']} fail")
    return out


def self_test() -> list[str]:
    """Each verdict rejects its mutant: the retained record passes, and each mutated record fails."""
    problems: list[str] = []
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    if verdicts(record):
        problems.append(f"the retained record fails: {verdicts(record)}")
    mutants: list[tuple[str, Any]] = [
        ("frames.FH_constant", False),
        ("frames.rank_C0", 7),
        ("frames.S_F_0_zero", False),
        ("frames.X_F_0_zero", False),
        ("schur.weight_differ", 1),
        ("schur.header_differ", 1),
        ("closed_form.differ", 1),
        ("closed_form.entries", 288),
        ("closed_form.controls.K1", 0),
        ("closed_form.controls.K1", True),
        ("closed_form.controls.K2", 0),
        ("closed_form.controls.K3", 0),
        ("closed_form.controls.K3", "vacuous"),
        ("closed_form.controls.K4", 0),
        ("closed_form.controls.K5", 0),
        ("closed_form.controls.K6", 0),
        ("span.selected_rows_identity", False),
        ("independence.2.1", 16),
        ("header_binding.frame_differ", 1),
        ("header_binding.quadruples_equal", False),
        ("header_binding.coordinates_differ", 1),
        ("header_binding.producer_hash_matches", False),
        ("transversality.weight.joint_rank", 14),
        ("transversality.header.joint", 14),
        ("equivariance.failures", 1),
    ]
    for path, value in mutants:
        mutant = json.loads(json.dumps(record))
        node: Any = mutant
        keys = path.split(".")
        for key in keys[:-1]:
            node = node[int(key)] if isinstance(node, list) else node[key]
        last = keys[-1]
        if isinstance(node, list):
            node[int(last)] = value
        else:
            node[last] = value
        if not verdicts(mutant):
            problems.append(f"mutant {path} = {value!r} passes")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each verdict rejects its mutant")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("iso_nm_induced_map self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = verdicts(record)
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same = RECORD.read_text(encoding="utf-8") == text
        print(
            "iso_nm_induced_map:",
            "record reproduced" if same else "record differs",
            "; predictions held" if not failed else f"; failed {failed}",
        )
        return 0 if same and not failed else 1
    if failed:
        (HERE / "result-failed.json").write_text(text, encoding="utf-8")
        print("iso_nm_induced_map: predictions failed, wrote result-failed.json:", failed)
        return 1
    RECORD.write_text(text, encoding="utf-8")
    print("iso_nm_induced_map: wrote result.json ; predictions held")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
