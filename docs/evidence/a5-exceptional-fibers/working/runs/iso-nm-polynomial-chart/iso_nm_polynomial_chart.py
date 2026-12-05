"""Polynomial chart of the Iso -> N- local product by six nilpotent G_2 motions.

Six nilpotent derivations X_a of the retained basis have polynomial exponentials E_a(u). The chart
Phi(u, t) = E_1(u_1) ... E_6(u_6) z_H(t) is then a polynomial map with invertible Jacobian at the origin, which
replaces the analytic chart of part L3 of ../iso-nm-induced-map/theorem.md by an isomorphism of completed local
rings. Every item of predictions.md is checked exactly over Q(i):

- Q1: X_1^2 = X_2^2 = 0; X_a^3 = 0 and X_a^2 != 0 for a = 3..6.
- Q2: X_a is skew, E_a(u) E_a(-u) = I, E_a(u)^T E_a(u) = I and C(E_a(u) e_k) = E_a(u) C(e_k) E_a(u)^T in u.
- Q3: each X_a annihilates each generator of the Iso closure ideal.
- Q4: the two slices share their basepoint. Q5: both 15 x 15 Jacobians are nonzero. Q6: four named minors.
- Q7: the hypotheses of the Lean theorem pfaffianFourClass_mul_fromBlocks_mul_congr on the header frame.
- A truncated series solve of Phi(u(s), psi(s)) = z_W(s), as a control.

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

import sympy as sp

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
ROOT = HERE.parents[5]
ATTACH = ROOT / "docs" / "evidence" / "a5-kernel-attachments"
STRATA = ROOT / "docs" / "evidence" / "a5-strata-regularity"
for _extra in (STRATA, ATTACH, ROOT / "gororoba_quantum", RUNS / "iso-nm-induced-map"):
    sys.path.insert(0, str(_extra))

import iso_nm_induced_map as im  # noqa: E402
import nullity16_basepoints as nb  # noqa: E402
import strata_regularity as strata  # noqa: E402
import weight_slice_fiber_relations as ws  # noqa: E402

import parallel  # noqa: E402

RECORD = HERE / "result.json"
SCHEMA = "a5-iso-nm-polynomial-chart-v1"
SOURCES = {
    "weight_slice_producer": ATTACH / "weight_slice_fiber_relations.py",
    "header_producer": ATTACH / "nullity16_basepoints.py",
    "census": nb.CENSUS_RESULT,
    "basepoints": ws.BASEPOINTS_RESULT,
    "strata": STRATA / "strata_regularity.py",
    "strata_equations": Path(strata.eq.__file__).resolve(),
    "derivations": STRATA / "verify_regularity_independent.py",
    "induced_map_record": RUNS / "iso-nm-induced-map" / "result.json",
    "retained_script": im.cc.SCRIPT,
}
INCIDENCE = "Iso->N-"
MOTIONS: tuple[tuple[tuple[int, int], ...], ...] = (
    ((1, 1), (2, 1)),
    ((1, 1), (2, -1)),
    ((1, 1), (12, 1)),
    ((2, 1), (7, 1)),
    ((3, 1), (6, 1)),
    ((4, 1), (9, 1)),
)
ORDERS = (2, 2, 3, 3, 3, 3)
TRUNCATION = 3
U = sp.Symbol("u")
K2_FAILURES = [8, 8, 12, 12, 12, 12]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# The process-pool scheduler: ordered_map returns the item results in item order and computes no value of the record.
SCHEDULER = "gororoba_quantum/parallel.py"


def loaded_modules() -> dict[str, Path]:
    """Repository modules this process has loaded, by repository-relative path, the scheduler excepted.

    The producer is hashed apart.
    """
    found: dict[str, Path] = {}
    producer = Path(__file__).resolve()
    for module in list(sys.modules.values()):
        origin = getattr(module, "__file__", None)
        if origin is None:
            continue
        path = Path(origin).resolve()
        if path.suffix != ".py" or path == producer or "site-packages" in path.parts:
            continue
        if path.is_relative_to(ROOT) and path.relative_to(ROOT).as_posix() != SCHEDULER:
            found[path.relative_to(ROOT).as_posix()] = path
    return found


def input_digests() -> dict[str, Any]:
    return {
        "producer_sha256": digest(Path(__file__)),
        **{f"{key}_sha256": digest(path) for key, path in sorted(SOURCES.items())},
        "modules": {name: digest(path) for name, path in sorted(loaded_modules().items())},
    }


def stale_inputs(recorded: dict[str, Any]) -> list[str]:
    """Recorded digests that differ from the files on disk; the producer digest is left to --check."""
    stale = [key for key, path in sorted(SOURCES.items()) if recorded.get(f"{key}_sha256") != digest(path)]
    modules = recorded.get("modules", {})
    stale.extend(name for name, value in sorted(modules.items()) if digest(ROOT / name) != value)
    stale.extend(name for name in sorted(loaded_modules()) if name not in modules)
    return stale


def _zero(m: Any) -> bool:
    return bool(m.applyfunc(sp.expand).is_zero_matrix)


def split_matrix(terms: tuple[tuple[int, int], ...]) -> sp.Matrix:
    """sum of c D_k in split coordinates, D_k counted from 1."""
    total = sp.zeros(15, 15)
    for index, coefficient in terms:
        total += coefficient * ws._derivation_matrix(index - 1)
    return total


def original(m: sp.Matrix) -> sp.Matrix:
    phase = ws._phase_matrix()
    return phase * m * phase.inv()


def exponential(x: sp.Matrix, u: Any) -> sp.Matrix:
    """I + u X + u^2 X^2 / 2, the exponential of a matrix with X^3 = 0."""
    return sp.eye(15) + u * x + (u * u / 2) * (x * x)


def c_of(vector: sp.Matrix) -> sp.Matrix:
    basis = ws._c_basis()
    return sum((vector[k] * basis[k] for k in range(15)), sp.zeros(15, 15))


@functools.lru_cache(maxsize=1)
def slices() -> dict[str, Any]:
    """Basepoint and directions of the weight slice and of the header slice, in original coordinates."""
    piece = ws.build_slice("N-")
    census = nb._load_json(nb.CENSUS_RESULT)
    points = dict(filter(None, (nb._point_candidate(p) for p in census["points"])))
    row = next(r for r in census["incidences"] if r["incidence"] == INCIDENCE)
    task = nb._row_task(row, points=points, closures={str(row["source_orbit"]): ()})
    columns = [int(c) for c in nb._schur_coordinates(task).slice_columns]
    phase = ws._phase_matrix()
    point = sp.Matrix([sp.Rational(v.numerator, v.denominator) for v in task.boundary_point])
    header_directions = [phase[:, c] for c in columns]
    return {
        "z0_weight": sp.Matrix(piece.z0),
        "normals": [sp.Matrix(vector) for _weights, vector in piece.normal],
        "z0_header": phase * point,
        "header_directions": header_directions,
        "columns": columns,
    }


def motion_item(index: int) -> dict[str, Any]:
    """Q1 and Q2 for one motion; index 6 is control K1 (D7) and index 7 control K3 (the boost)."""
    if index < 6:
        x = original(split_matrix(MOTIONS[index]))
    elif index == 6:
        x = original(split_matrix(((7, 1),)))
    else:
        x = original(ws._boost_matrix())
    powers = [x, x * x, x * x * x]
    order = next((n + 1 for n, p in enumerate(powers) if _zero(p)), 0)
    basis = ws._c_basis()
    first_order = sum(1 for k in range(15) if not _zero(c_of(x[:, k]) - (x * basis[k] - basis[k] * x)))
    out: dict[str, Any] = {
        "nilpotency_order": order,
        "skew": _zero(x + x.T),
        "first_order_failures": first_order,
    }
    if order:
        e, e_minus = exponential(x, U), exponential(x, -U)
        out["inverse_holds"] = _zero(e * e_minus - sp.eye(15))
        out["orthogonal"] = _zero(e.T * e - sp.eye(15))
        out["group_failures"] = sum(1 for k in range(15) if not _zero(c_of(e[:, k]) - e * basis[k] * e.T))
        out["k2_inverse_congruence_failures"] = sum(
            1 for k in range(15) if not _zero(c_of(e[:, k]) - e_minus * basis[k] * e_minus.T)
        )
    return out


def closure_generators(orbit: str) -> list[Any]:
    """The generators of a closure ideal of the strata record as sympy polynomials in z'_1..z'_15."""
    zp = sp.symbols("zp1:16")
    out = []
    for f in strata.closure_ideals()[orbit]:
        total = sp.Integer(0)
        for exponents, coefficient in f.to_dict().items():
            term = sp.Rational(str(coefficient))
            for symbol, power in zip(zp, exponents, strict=True):
                term *= symbol ** int(power)
            total += term
        out.append(total)
    return out


def lie_item(item: tuple[str, int]) -> int:
    """Generators f of the closure ideal of one orbit with (M z') . grad f != 0, for one motion.

    Index 6 is the scaling and index 7 the boost (control K7). The loop over the generators of one ideal stays
    inside the item: the items already fill the pool, and a nested pool would oversubscribe it.
    """
    orbit, index = item
    zp = sp.symbols("zp1:16")
    if index < 6:
        m = split_matrix(MOTIONS[index])
    elif index == 6:
        m = sp.eye(15)
    else:
        m = ws._boost_matrix()
    moved = m * sp.Matrix(zp)
    count = 0
    for f in closure_generators(orbit):
        if sp.expand(sum(moved[k] * sp.diff(f, zp[k]) for k in range(15))) != 0:
            count += 1
    return count


def tangent_columns(motions: tuple[tuple[tuple[int, int], ...], ...]) -> sp.Matrix:
    z0 = slices()["z0_weight"]
    return sp.Matrix.hstack(*[original(split_matrix(terms)) * z0 for terms in motions])


def text(value: Any) -> str:
    return str(sp.nsimplify(sp.expand(value)))


def jacobians() -> dict[str, Any]:
    data = slices()
    tangent = tangent_columns(MOTIONS)
    header = sp.Matrix.hstack(tangent, *data["header_directions"])
    weight = sp.Matrix.hstack(tangent, *data["normals"])
    fixed = [k for k in range(15) if k not in data["columns"]]
    phase = ws._phase_matrix()
    split_tangent = phase.inv() * tangent
    dependent = (*MOTIONS[:5], ((1, 2),))
    k4 = tangent_columns(dependent)
    return {
        "basepoint_differ": sum(1 for k in range(15) if sp.expand(data["z0_weight"][k] - data["z0_header"][k]) != 0),
        "tangent_rank": int(tangent.rank()),
        "det_header": text(header.det()),
        "det_weight": text(weight.det()),
        "fixed_coordinates": fixed,
        "minor_original": text(tangent.extract(fixed, list(range(6))).det()),
        "minor_split": text(split_tangent.extract(fixed, list(range(6))).det()),
        "k4_det_header": text(sp.Matrix.hstack(k4, *data["header_directions"]).det()),
        "k4_det_weight": text(sp.Matrix.hstack(k4, *data["normals"]).det()),
    }


Gq = tuple[Fraction, Fraction]
Series = dict[tuple[int, ...], Gq]
ORIGIN = (0,) * 9


def gq(value: Any) -> Gq:
    """A Gaussian rational constant of sympy as a pair of fractions."""
    re, im = sp.re(sp.expand(value)), sp.im(sp.expand(value))
    return Fraction(int(re.p), int(re.q)), Fraction(int(im.p), int(im.q))


def s_add(a: Series, b: Series, scale: Gq = (Fraction(1), Fraction(0))) -> Series:
    """a + scale b."""
    out = dict(a)
    for mono, (br, bi) in b.items():
        x, y = out.get(mono, (Fraction(0), Fraction(0)))
        value = (x + scale[0] * br - scale[1] * bi, y + scale[0] * bi + scale[1] * br)
        if value == (0, 0):
            out.pop(mono, None)
        else:
            out[mono] = value
    return out


def s_mul(a: Series, b: Series) -> Series:
    """a b modulo degree TRUNCATION + 1."""
    out: Series = {}
    for ma, (ar, ai) in a.items():
        da = sum(ma)
        for mb, (br, bi) in b.items():
            if da + sum(mb) > TRUNCATION:
                continue
            mono = tuple(x + y for x, y in zip(ma, mb, strict=True))
            x, y = out.get(mono, (Fraction(0), Fraction(0)))
            out[mono] = (x + ar * br - ai * bi, y + ar * bi + ai * br)
    return {mono: value for mono, value in out.items() if value != (0, 0)}


def s_apply(matrix: list[list[Gq]], vector: list[Series]) -> list[Series]:
    out = []
    for row in matrix:
        total: Series = {}
        for coefficient, entry in zip(row, vector, strict=True):
            if coefficient != (0, 0) and entry:
                total = s_add(total, entry, coefficient)
        out.append(total)
    return out


def s_part(a: Series, degree: int) -> Series:
    return {mono: value for mono, value in a.items() if sum(mono) == degree}


@functools.lru_cache(maxsize=1)
def chart_data() -> dict[str, Any]:
    """Constants of the chart as Gaussian rationals."""
    data = slices()
    constant = lambda column: [gq(x) for x in column]  # noqa: E731
    jac = sp.Matrix.hstack(tangent_columns(MOTIONS), *data["header_directions"])
    return {
        "z0_header": constant(data["z0_header"]),
        "z0_weight": constant(data["z0_weight"]),
        "header_directions": [constant(d) for d in data["header_directions"]],
        "normals": [constant(n) for n in data["normals"]],
        "motions": [[[gq(x) for x in original(split_matrix(terms)).row(r)] for r in range(15)] for terms in MOTIONS],
        "inverse_jacobian": [[gq(x) for x in jac.inv().row(r)] for r in range(15)],
        "inverse_phase": [[gq(x) for x in ws._phase_matrix().inv().row(r)] for r in range(15)],
    }


def chart(u: list[Series], t: list[Series], shift: int = 0) -> list[Series]:
    """Phi(u, t) modulo degree TRUNCATION + 1 in s; shift moves the header basepoint (a control)."""
    data = chart_data()
    one: Gq = (Fraction(1), Fraction(0))
    vector: list[Series] = []
    for k in range(15):
        entry: Series = {ORIGIN: data["z0_header"][k]} if data["z0_header"][k] != (0, 0) else {}
        if shift:
            entry = s_add(entry, {ORIGIN: data["header_directions"][0][k]}, (Fraction(shift), Fraction(0)))
        for direction, value in zip(data["header_directions"], t, strict=True):
            if direction[k] != (0, 0):
                entry = s_add(entry, value, direction[k])
        vector.append(entry)
    for matrix, value in reversed(list(zip(data["motions"], u, strict=True))):
        first = s_apply(matrix, vector)
        second = s_apply(matrix, first)
        square = s_mul(value, value)
        vector = [
            s_add(s_add(v, s_mul(value, a), one), s_mul(square, b), (Fraction(1, 2), Fraction(0)))
            for v, a, b in zip(vector, first, second, strict=True)
        ]
    return vector


def closure_pullback_nonzero(point: list[Series]) -> int:
    """Iso closure generators at the series point z' that are nonzero modulo J0 and degree TRUNCATION + 1."""
    zp = sp.symbols("zp1:16")
    count = 0
    for f in closure_generators("Iso"):
        total: Series = {}
        for mono, coefficient in sp.Poly(f, *zp).terms():
            term: Series = {ORIGIN: gq(coefficient)}
            for entry, power in zip(point, mono, strict=True):
                for _ in range(power):
                    term = s_mul(term, entry)
            total = s_add(total, term)
        # modulo (s4, s7, s8): drop every monomial that contains one of them
        total = {m: v for m, v in total.items() if m[3] == 0 and m[6] == 0 and m[7] == 0}
        # modulo s5^2 + 4 s3 s6 + 4 s1 s9: rewrite s5^2 until s5 has exponent at most 1
        while any(m[4] >= 2 for m in total):
            reduced: Series = {}
            for m, value in total.items():
                if m[4] < 2:
                    reduced = s_add(reduced, {m: value})
                    continue
                base = list(m)
                base[4] -= 2
                for a, b in ((2, 5), (0, 8)):
                    target = list(base)
                    target[a] += 1
                    target[b] += 1
                    reduced = s_add(reduced, {tuple(target): value}, (Fraction(-4), Fraction(0)))
            total = reduced
        count += int(bool(total))
    return count


def series_solve(shift: int = 0) -> dict[str, Any]:
    """u(s), psi(s) with Phi(u(s), psi(s)) = z_W(s) modulo degree TRUNCATION + 1, order by order."""
    data = chart_data()
    one: Gq = (Fraction(1), Fraction(0))
    minus: Gq = (Fraction(-1), Fraction(0))
    target: list[Series] = []
    for k in range(15):
        entry: Series = {ORIGIN: data["z0_weight"][k]} if data["z0_weight"][k] != (0, 0) else {}
        for index, normal in enumerate(data["normals"]):
            if normal[k] != (0, 0):
                mono = tuple(int(j == index) for j in range(9))
                entry = s_add(entry, {mono: one}, normal[k])
        target.append(entry)

    def residual(u: list[Series], t: list[Series]) -> list[Series]:
        return [s_add(a, b, minus) for a, b in zip(chart(u, t, shift), target, strict=True)]

    u: list[Series] = [{} for _ in range(6)]
    t: list[Series] = [{} for _ in range(9)]
    constant_residual = sum(1 for e in residual(u, t) if s_part(e, 0))
    for degree in range(1, TRUNCATION + 1):
        step = s_apply(data["inverse_jacobian"], [s_part(e, degree) for e in residual(u, t)])
        u = [s_add(a, step[k], minus) for k, a in enumerate(u)]
        t = [s_add(a, step[6 + k], minus) for k, a in enumerate(t)]
    final = residual(u, t)
    linear = sp.Matrix(
        9,
        9,
        lambda r, c: sum(
            (sp.Rational(v[0].numerator, v[0].denominator) + sp.I * sp.Rational(v[1].numerator, v[1].denominator))
            for m, v in t[r].items()
            if m == tuple(int(j == c) for j in range(9))
        ),
    )
    point = s_apply(data["inverse_phase"], chart([{} for _ in range(6)], t))
    return {
        "constant_residual_nonzero": constant_residual,
        "residual_nonzero": sum(1 for e in final if e),
        "psi_linear_det_nonzero": sp.expand(linear.det()) != 0,
        "psi_linear_det": text(linear.det()),
        "u_linear_nonzero": sum(1 for a in u if s_part(a, 1)),
        "u_terms": sum(len(a) for a in u),
        "psi_terms": sum(len(a) for a in t),
        "closure_pullback_nonzero": closure_pullback_nonzero(point),
        "truncation": TRUNCATION,
    }


def gaussian(text_value: str) -> complex:
    """A retained value written a+(b)*i, as a complex number with integer parts."""
    found = re.fullmatch(r"(-?\d+)\+\((-?\d+)\)\*i", text_value)
    if found is None:
        raise SystemExit(f"unreadable Gaussian value {text_value!r}")
    return complex(int(found.group(1)), int(found.group(2)))


def frame_binding() -> dict[str, Any]:
    """The hypotheses of the Lean theorem on the header frame: values re-read from the A5-743 record.

    Only the alternating check is computed here. The pivot, the Schur complement and the frame are values of the
    A5-743 record, whose hash is an input of this one; the block size is that of its producer and the 17 header
    quadruples are those of the retained script. E_a(0) = I holds for every matrix X_a, so the identity entry
    cannot fail: the content of hP is u(0) = 0, which the zero constant residual of the series solve carries.
    """
    frames = json.loads(SOURCES["induced_map_record"].read_text(encoding="utf-8"))["frames"]
    basis = ws._c_basis()
    pivot = gaussian(frames["pf_BH_0"])
    headers = im.cc.read_script()["headers"]
    return {
        "c_alternating_failures": sum(1 for b in basis if not _zero(b + b.T) or any(b[k, k] != 0 for k in range(15))),
        "pf_BH_0": frames["pf_BH_0"],
        "pivot_unit": frames["FH_pivot_invertible"] is True and pivot != 0,
        "schur_in_maximal_ideal": frames["S_FH_0_zero"] is True,
        "frame_constant_invertible": frames["FH_constant"] is True and frames["det_FH_nonzero"] is True,
        "group_identity_at_origin": all(
            _zero(exponential(original(split_matrix(terms)), sp.Integer(0)) - sp.eye(15)) for terms in MOTIONS
        ),
        "block_size": len(im.PIVOT),
        "header_quadruples": len(headers),
        "list_length_failures": sum(1 for q in headers if len(im.PIVOT) + len(set(q)) != len(im.PIVOT) + 4),
    }


def build() -> dict[str, Any]:
    motions = parallel.ordered_map(motion_item, list(range(8)), min_items=2)
    lie_items = [(orbit, index) for orbit in ("Iso", "W8") for index in range(6)] + [("Iso", 6), ("Iso", 7)]
    lie = parallel.ordered_map(lie_item, lie_items, min_items=2)
    solves = parallel.ordered_map(series_solve, [0, 1], min_items=2)
    record: dict[str, Any] = {
        "schema": SCHEMA,
        "motions": [[list(term) for term in terms] for terms in MOTIONS],
        "nilpotency": motions[:6],
        "k1_torus_generator": motions[6],
        "k3_boost": motions[7],
        "closure": {
            "generators": len(closure_generators("Iso")),
            "iso_nonzero": lie[:6],
            "k5_w8_generators": len(closure_generators("W8")),
            "k5_w8_nonzero": lie[6:12],
            "k7_scaling_nonzero": lie[12],
            "k7_boost_nonzero": lie[13],
        },
        "jacobians": jacobians(),
        "frame_binding": frame_binding(),
        "series": solves[0],
        "k6_shifted_basepoint_series": solves[1],
    }
    # Hashed last, so that a module a stage imports lazily is in the recorded set.
    record["inputs"] = input_digests()
    return record


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md against a record; an empty list means every one held.

    "inputs" and "values" are not predictions: the first compares the recorded digests with the files on disk,
    the second pins each exact value that the ledger row or the README states beyond its prediction.
    """
    failed = []
    if stale_inputs(record["inputs"]):
        failed.append("inputs")
    rows = record["nilpotency"]
    if [row["nilpotency_order"] for row in rows] != list(ORDERS):
        failed.append("Q1")
    if not all(
        row["skew"] is True
        and row["first_order_failures"] == 0
        and row.get("inverse_holds") is True
        and row.get("orthogonal") is True
        and row.get("group_failures") == 0
        for row in rows
    ):
        failed.append("Q2")
    closure = record["closure"]
    if not (closure["generators"] == 4 and closure["iso_nonzero"] == [0] * 6):
        failed.append("Q3")
    jac = record["jacobians"]
    if jac["basepoint_differ"] != 0:
        failed.append("Q4")
    if not (jac["tangent_rank"] == 6 and jac["det_header"] != "0" and jac["det_weight"] != "0"):
        failed.append("Q5")
    if jac["minor_split"] != "-2":
        failed.append("Q6")
    binding = record["frame_binding"]
    if not (
        binding["c_alternating_failures"] == 0
        and binding["pivot_unit"] is True
        and binding["schur_in_maximal_ideal"] is True
        and binding["frame_constant_invertible"] is True
        and binding["group_identity_at_origin"] is True
        and binding["block_size"] == 6
        and binding["header_quadruples"] == 17
        and binding["list_length_failures"] == 0
    ):
        failed.append("Q7")
    series = record["series"]
    if not (
        series["constant_residual_nonzero"] == 0
        and series["residual_nonzero"] == 0
        and series["psi_linear_det_nonzero"] is True
        and series["closure_pullback_nonzero"] == 0
        and series["truncation"] == TRUNCATION
    ):
        failed.append("series")
    k1, k3 = record["k1_torus_generator"], record["k3_boost"]
    controls = (
        ("K1", k1["nilpotency_order"] == 0 and k1["first_order_failures"] == 0),
        ("K2", all(row.get("k2_inverse_congruence_failures", 0) > 0 for row in rows)),
        ("K3", k3["first_order_failures"] > 0),
        ("K4", jac["k4_det_header"] == "0" and jac["k4_det_weight"] == "0"),
        ("K6", record["k6_shifted_basepoint_series"]["constant_residual_nonzero"] > 0),
        ("K7", closure["k7_scaling_nonzero"] == 4 and closure["k7_boost_nonzero"] > 0),
    )
    failed.extend(name for name, held in controls if not held)
    if not (
        jac["det_header"] == "-2"
        and jac["det_weight"] == "-4096"
        and jac["minor_original"] == "-2*I"
        and series["psi_linear_det"] == "2048"
        and series["u_linear_nonzero"] == 6
        and k1["skew"] is True
        and [row.get("k2_inverse_congruence_failures") for row in rows] == K2_FAILURES
        and k3["first_order_failures"] == 14
        and closure["k5_w8_generators"] == 3
        and closure["k5_w8_nonzero"] == [0] * 6
        and closure["k7_boost_nonzero"] == 3
    ):
        failed.append("values")
    return failed


def self_test() -> list[str]:
    """Each verdict rejects its mutant: the retained record passes, and each mutated record fails."""
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    expected = set(record["failed_predictions"])
    problems = []
    if set(verdicts(record)) != expected:
        problems.append(f"the retained record gives {verdicts(record)}, recorded {sorted(expected)}")
    mutants: list[tuple[str, tuple[Any, ...], Any]] = [
        ("Q1", ("nilpotency", 0, "nilpotency_order"), 3),
        ("Q1", ("nilpotency", 5, "nilpotency_order"), 2),
        ("Q2", ("nilpotency", 2, "skew"), False),
        ("Q2", ("nilpotency", 2, "first_order_failures"), 1),
        ("Q2", ("nilpotency", 3, "inverse_holds"), False),
        ("Q2", ("nilpotency", 3, "orthogonal"), False),
        ("Q2", ("nilpotency", 4, "group_failures"), 1),
        ("Q3", ("closure", "generators"), 3),
        ("Q3", ("closure", "iso_nonzero"), [0, 0, 1, 0, 0, 0]),
        ("Q4", ("jacobians", "basepoint_differ"), 1),
        ("Q5", ("jacobians", "tangent_rank"), 5),
        ("Q5", ("jacobians", "det_header"), "0"),
        ("Q5", ("jacobians", "det_weight"), "0"),
        ("Q6", ("jacobians", "minor_split"), "2"),
        ("Q7", ("frame_binding", "c_alternating_failures"), 1),
        ("Q7", ("frame_binding", "pivot_unit"), False),
        ("Q7", ("frame_binding", "schur_in_maximal_ideal"), False),
        ("Q7", ("frame_binding", "frame_constant_invertible"), False),
        ("Q7", ("frame_binding", "group_identity_at_origin"), False),
        ("series", ("series", "constant_residual_nonzero"), 1),
        ("series", ("series", "residual_nonzero"), 1),
        ("series", ("series", "psi_linear_det_nonzero"), False),
        ("series", ("series", "closure_pullback_nonzero"), 1),
        ("series", ("series", "truncation"), 2),
        ("K1", ("k1_torus_generator", "nilpotency_order"), 3),
        ("K1", ("k1_torus_generator", "first_order_failures"), 1),
        ("K2", ("nilpotency", 1, "k2_inverse_congruence_failures"), 0),
        ("K3", ("k3_boost", "first_order_failures"), 0),
        ("K4", ("jacobians", "k4_det_header"), "1"),
        ("K4", ("jacobians", "k4_det_weight"), "1"),
        ("K6", ("k6_shifted_basepoint_series", "constant_residual_nonzero"), 0),
        ("K7", ("closure", "k7_scaling_nonzero"), 0),
        ("K7", ("closure", "k7_boost_nonzero"), 0),
        ("Q7", ("frame_binding", "block_size"), 5),
        ("Q7", ("frame_binding", "header_quadruples"), 16),
        ("Q7", ("frame_binding", "list_length_failures"), 1),
        ("inputs", ("inputs", "strata_sha256"), "0" * 64),
        ("inputs", ("inputs", "modules", "gororoba_quantum/cd_core.py"), "0" * 64),
        ("values", ("jacobians", "det_header"), "2"),
        ("values", ("jacobians", "det_weight"), "4096"),
        ("values", ("jacobians", "minor_original"), "-2"),
        ("values", ("series", "psi_linear_det"), "1"),
        ("values", ("series", "u_linear_nonzero"), 5),
        ("values", ("k1_torus_generator", "skew"), False),
        ("values", ("nilpotency", 0, "k2_inverse_congruence_failures"), 12),
        ("values", ("k3_boost", "first_order_failures"), 13),
        ("values", ("closure", "k5_w8_generators"), 4),
        ("values", ("closure", "k5_w8_nonzero"), [0, 0, 0, 0, 0, 1]),
        ("values", ("closure", "k7_boost_nonzero"), 4),
    ]
    for name, path, value in mutants:
        if name in expected:
            continue
        mutant = copy.deepcopy(record)
        node = mutant
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        if name not in verdicts(mutant):
            problems.append(f"{name} accepts {'.'.join(str(p) for p in path)} = {value!r}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each verdict rejects its mutant")
    mode.add_argument("--accept-deviations", action="store_true", help="write result.json with failed predictions")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("iso_nm_polynomial_chart self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = verdicts(record)
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    rendered = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same = RECORD.read_text(encoding="utf-8") == rendered
        print("iso_nm_polynomial_chart:", "record reproduced" if same else "record differs", "; failed", failed)
        return 0 if same else 1
    if failed and not a.accept_deviations:
        (HERE / "result-failed.json").write_text(rendered, encoding="utf-8")
        print("iso_nm_polynomial_chart: predictions failed, wrote result-failed.json:", failed)
        return 1
    RECORD.write_text(rendered, encoding="utf-8")
    print("iso_nm_polynomial_chart: wrote result.json ; failed", failed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
