"""Exact check of an outside identifiability analysis of the scalar mutations B_t of A_5: claims 1 to 11.

Claim. The owner-supplied analysis of 2026-11-29 states eleven facts about x *_t y = (xy + yx)/2 + t (xy - yx)/2 on
the 32-dimensional cd_core algebra A_5 and about the retained Garnet run 01a22041;
docs/evidence/a5-scalar-mutation-identifiability/predictions.md states each one as I1 to I11 with its falsifier, written
before the first run. The producer recomputes I1 to I10 from cd_core.cd_multiply_exact and imports nothing from
scripts/a5_scalar_mutation.py, so it is a second implementation beside that record. I10 recomputes the upper bound on
the zero-pair span (156 independent forms) and inherits the lower bound 868 of ledger row A5-692. I11 reads retained
JSON.

Arithmetic. Python Fraction for the products, python-flint fmpq_mat and fmpz_mat for ranks, characteristic
polynomials and traces. A complex matrix A + iB enters as the real matrix [[A, -B], [B, A]], whose nullity is twice the
complex nullity. No random draw enters. Independent items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_scalar_mutation_identifiability.py --out PATH
    "$PYTHON" -B -W error scripts/a5_scalar_mutation_identifiability.py --check PATH
    "$PYTHON" -B -W error scripts/a5_scalar_mutation_identifiability.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_mat, fmpq_poly, fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

DIMENSION = 32
Vector = list[Fraction]
Rows = list[list[Fraction]]
TS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(2), Fraction(-3))
"""The nonzero mutation parameters other than the unit; t = 1 is A_5."""
GRID_TS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(-3), Fraction(-1))
GRID_QS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(3), Fraction(-3))
"""The (t, q) grid of claims 3 and 5; the owner's table is t in {1/2, 1, 2, -3}, q in {1/2, 1, 2, 3}."""
OWNER_TABLE: dict[tuple[str, str], int] = {
    **{
        (t, q): n
        for t, row in {"1/2": (15, 1, 0, 0), "1": (0, 16, 0, 0), "2": (0, 1, 15, 0), "-3": (0, 1, 0, 15)}.items()
        for q, n in zip(("1/2", "1", "2", "3"), row, strict=True)
    },
}
"""The non-pure nullity table of the analysis, section 4, as received."""
PURE_OPERANDS: dict[str, dict[int, int]] = {
    **{f"e{i}": {i: 1} for i in range(1, DIMENSION)},
    "e1+e26": {1: 1, 26: 1},
    "e1+e10": {1: 1, 10: 1},
    "e3+e20": {3: 1, 20: 1},
    "e1-e10+e18+e25": {1: 1, 10: -1, 18: 1, 25: 1},
    "e1+e10+2(e20+e31)": {1: 1, 10: 1, 20: 2, 31: 2},
}
"""The 31 imaginary units, the two-term operands e_1 + e_26 (nullity 4), e_1 + e_10 (nullity 8, W8) and e_3 + e_20
(nullity 12, VB), the four-term nullity-16 witness and the type-C W8 point: 36 pure operands."""
ZERO_DIVISORS: dict[str, dict[int, int]] = {
    "e1+e26": {1: 1, 26: 1},
    "e1+e10": {1: 1, 10: 1},
    "e3+e20": {3: 1, 20: 1},
    "e1-e10+e18+e25": {1: 1, 10: -1, 18: 1, 25: 1},
}
"""Real zero divisors whose kernel frames supply zero tensors x (x) y for the vanishing check of claim 10."""
GARNET_JOB = "01a22041-00d1-773a-8a43-a19506a2dbf7"
STRATA_EXACT: dict[str, int] = {"s016": 16, "s412": 12, "s124": 4}
README_Z_PREDICTED: dict[str, str] = {"s016": "-1.73", "s412": "-0.92", "s124": "5.64"}
"""The z values from the case's noisy prediction that the record README states."""
TWIST: dict[int, Fraction] = {2: Fraction(7, 5), 3: Fraction(1, 5)}
"""The definite twist Q of claim 9 on (e_2, e_3); the identity on every other pure unit."""
TWIST_SWAPPED: dict[int, Fraction] = {2: Fraction(1, 5), 3: Fraction(7, 5)}
"""A mutated twist for the claim-9 control."""
TWIST_E1: dict[int, Fraction] = {2: Fraction(2)}
"""A definite twist whose e_1 Gram trace is 35, the mutant of the claim-5 control."""
MOMENT_POWERS: tuple[int, ...] = (1, 2, 3, 4)
SPAN = 868
"""Dimension of the span of the real zero-pair tensors, ledger row A5-692 (lower bound: rank modulo 32009)."""
ANALYSIS = ROOT / "results/iqm/runs/2026-11-28T034418Z-garnet-a5-complex-kernel-garnet-kernel/analysis.json"
CLASSIFICATION_SOURCE = ROOT / "docs/evidence/a5-scalar-mutation/README.md"
CLASSIFICATION_PHRASES: tuple[str, ...] = (
    "Conjugation maps B_t onto B_(-t)",
    "The family is classified up to isomorphism by |t|.",
)
"""Statement 4 of the scalar-mutation record, the text merged by PR 1057 (merge commit 36fa79c79)."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_scalar_mutation_identifiability: {message}")


def label(value: Fraction) -> str:
    return str(value)


def unit(index: int) -> Vector:
    return [Fraction(int(k == index)) for k in range(DIMENSION)]


def vector(terms: dict[int, int] | dict[int, Fraction]) -> Vector:
    out = [Fraction(0)] * DIMENSION
    for index, value in terms.items():
        out[index] = Fraction(value)
    return out


def conj(x: Vector) -> Vector:
    return [x[0], *(-value for value in x[1:])]


def cd(x: Vector, y: Vector) -> Vector:
    return list(cd_core.cd_multiply_exact(DIMENSION, x, y))


def flipped_cd(x: Vector, y: Vector) -> Vector:
    """The mutated tensor of the controls: every square e_i e_i of an imaginary unit becomes +1."""
    out = [Fraction(0)] * DIMENSION
    for p, xp in enumerate(x):
        if xp:
            for q, yq in enumerate(y):
                if yq:
                    sign = cd_core.cd_sign(DIMENSION, p, q)
                    out[p ^ q] += (-sign if p == q and p else sign) * xp * yq
    return out


def product(kind: str, t: Fraction, x: Vector, y: Vector) -> Vector:
    """x *_t y for kind "mut", the same mutation of the flipped tensor for "flip", and x <>_Q y for the twist kinds."""
    base = flipped_cd if kind == "flip" else cd
    xy, yx = base(x, y), base(y, x)
    symmetric = [(a + b) / 2 for a, b in zip(xy, yx, strict=True)]
    anti = [(a - b) / 2 for a, b in zip(xy, yx, strict=True)]
    if kind in ("twist", "twist2", "twist3"):
        diagonal = {"twist": TWIST, "twist2": TWIST_SWAPPED, "twist3": TWIST_E1}[kind]
        anti = [anti[0], *(diagonal.get(k, Fraction(1)) * anti[k] for k in range(1, DIMENSION))]
    else:
        anti = [t * value for value in anti]
    return [s + a for s, a in zip(symmetric, anti, strict=True)]


def left(kind: str, t: Fraction, x: Vector) -> Rows:
    columns = [product(kind, t, x, unit(q)) for q in range(DIMENSION)]
    return [[columns[q][row] for q in range(DIMENSION)] for row in range(DIMENSION)]


def mat(rows: Rows) -> fmpq_mat:
    return fmpq_mat(len(rows), len(rows[0]), [fmpq(v.numerator, v.denominator) for row in rows for v in row])


def realify(real: Rows, imaginary: Rows) -> Rows:
    top = [r + [-v for v in i] for r, i in zip(real, imaginary, strict=True)]
    bottom = [i + r for r, i in zip(real, imaginary, strict=True)]
    return top + bottom


def congruence_image(rows: Rows, t: Fraction) -> Rows:
    """t D_t^-1 L D_t^-1, with D_t the scaling of the real coordinate by t."""
    return [
        [t * value / (t if r == 0 else 1) / (t if c == 0 else 1) for c, value in enumerate(row)]
        for r, row in enumerate(rows)
    ]


def nullity(rows: Rows) -> int:
    return len(rows[0]) - mat(rows).rank()


def congruence_item(job: tuple[str, str, Fraction]) -> dict[str, Any]:
    """Claim 1: L^(t)_u against t D_t^-1 L_u D_t^-1, and the nullities, for one pure operand and one t."""
    kind, name, t = job
    x = vector(PURE_OPERANDS[name])
    base = left("mut", Fraction(1), x)
    mutated = left(kind, t, x)
    return {
        "congruent": mutated == congruence_image(base, t),
        "nullity": nullity(mutated),
        "nullity_unit": nullity(base),
    }


def proportional_off_real(a: Rows, b: Rows) -> bool:
    """Whether the pure-pure blocks of a and b are proportional (the only way a congruence by D_t can hold there)."""
    pairs = [(a[r][c], b[r][c]) for r in range(1, DIMENSION) for c in range(1, DIMENSION)]
    ratio = next((x / y for x, y in pairs if y), None)
    return ratio is not None and all(x == ratio * y for x, y in pairs)


def charpoly_item(job: tuple[str, Fraction]) -> dict[str, Any]:
    """Claim 2: the characteristic polynomial of J_t against (x^2 + 1)(x^2 + t^2)^15."""
    kind, t = job
    polynomial = mat(left(kind, t, unit(1))).charpoly()
    expected = fmpq_poly([1, 0, 1]) * fmpq_poly([fmpq((t * t).numerator, (t * t).denominator), 0, 1]) ** 15
    return {"matches": polynomial == expected}


def witness_item(job: tuple[str, Fraction, Fraction]) -> dict[str, Any]:
    """Claims 3 and 5 at one (t, q): complex nullity and Tr(L^dagger L) of x_q = 1 + (i/q) e_1."""
    kind, t, q = job
    real = left(kind, t, unit(0))
    imaginary = left(kind, t, vector({1: 1 / q}))
    frobenius = sum((v * v for row in real + imaginary for v in row), Fraction(0))
    return {"complex_nullity": nullity(realify(real, imaginary)) // 2, "gram_trace": str(frobenius)}


def moment_item(job: tuple[str, int, Fraction]) -> dict[str, Any]:
    """Claim 4 at one imaginary unit and one t: Tr(G^k) for k in MOMENT_POWERS, G = J^T J."""
    kind, index, t = job
    j = mat(left(kind, t, unit(index)))
    gram = j.transpose() * j
    power = fmpq_mat(DIMENSION, DIMENSION, [int(r == c) for r in range(DIMENSION) for c in range(DIMENSION)])
    traces: dict[str, str] = {}
    for k in range(1, max(MOMENT_POWERS) + 1):
        power = power * gram
        if k in MOMENT_POWERS:
            trace = fmpq(0)
            for r in range(DIMENSION):
                trace += power[r, r]
            traces[str(k)] = str(Fraction(int(trace.p), int(trace.q)))
    return traces


def kernel_vector_residual(kind: str, t: Fraction, sign: int) -> int:
    """Claim 6: the number of nonzero real coordinates of L^(t)_(e_1 + i e_2)(t e_0 + sign i e_3)."""
    real_x, imag_x = unit(1), unit(2)
    real_v, imag_v = vector({0: t}), vector({3: sign})
    real_part = [a - b for a, b in zip(product(kind, t, real_x, real_v), product(kind, t, imag_x, imag_v), strict=True)]
    imag_part = [a + b for a, b in zip(product(kind, t, real_x, imag_v), product(kind, t, imag_x, real_v), strict=True)]
    return sum(1 for value in real_part + imag_part if value)


def associator(kind: str, t: Fraction) -> Vector:
    """Claim 7: [e_1, e_1, e_2]_t = (e_1 e_1) e_2 - e_1 (e_1 e_2) in the product of kind."""
    e1, e2 = unit(1), unit(2)
    first = product(kind, t, product(kind, t, e1, e1), e2)
    second = product(kind, t, e1, product(kind, t, e1, e2))
    return [a - b for a, b in zip(first, second, strict=True)]


def conjugation_failures(job: tuple[Fraction, int]) -> int:
    """Claim 8: basis pairs with conj(e_a *_t e_b) != conj(e_a) *_(s t) conj(e_b), s = -1 (claim) or 1 (control)."""
    t, s = job
    return sum(
        1
        for a in range(DIMENSION)
        for b in range(DIMENSION)
        if conj(product("mut", t, unit(a), unit(b))) != product("mut", s * t, conj(unit(a)), conj(unit(b)))
    )


def gram_trace(kind: str, index: int) -> Fraction:
    """Claim 9: Tr(L^T L) of an imaginary unit in the twist of kind."""
    rows = left(kind, Fraction(1), unit(index))
    return sum((v * v for row in rows for v in row), Fraction(0))


def zero_tensors() -> list[list[Fraction]]:
    """Claim 10: x (x) y for each kernel vector y of L_x over ZERO_DIVISORS, as 1024-entry rows (index 32 a + b)."""
    tensors = []
    for terms in ZERO_DIVISORS.values():
        x = vector(terms)
        rows = left("mut", Fraction(1), x)
        basis, count = fmpz_mat([[int(v) for v in row] for row in rows]).nullspace()
        for column in range(count):
            y = [Fraction(int(basis[r, column])) for r in range(DIMENSION)]
            require(cd(x, y) == [Fraction(0)] * DIMENSION, "zero tensor: x y = 0")
            tensors.append([x[a] * y[b] for a in range(DIMENSION) for b in range(DIMENSION)])
    return tensors


def form_violations(forms: list[list[int]], tensors: list[list[Fraction]]) -> int:
    """Claim 10: the number of (form, zero tensor) pairs on which the form does not vanish."""
    return sum(1 for f in forms for z in tensors if sum((c * v for c, v in zip(f, z, strict=True) if c), Fraction(0)))


FORM_CHUNK = 13
"""Forms per pool item of the vanishing check: 156 forms in 12 items."""


@functools.cache
def cached_forms(kind: str) -> tuple[tuple[int, ...], ...]:
    """The forms of kind "record" (vanishing_forms) or "unsigned" (the control's mutant), built once per process."""
    forms = vanishing_forms() if kind == "record" else unsigned_forms()
    return tuple(tuple(row) for row in forms)


@functools.cache
def cached_tensors() -> tuple[tuple[Fraction, ...], ...]:
    return tuple(tuple(row) for row in zero_tensors())


def violation_item(job: tuple[str, int]) -> int:
    """Violations of the forms [start, start + FORM_CHUNK) of one kind on the zero tensors; one pool item."""
    kind, start = job
    forms = [list(row) for row in cached_forms(kind)[start : start + FORM_CHUNK]]
    return form_violations(forms, [list(row) for row in cached_tensors()])


def pooled_violations(kind: str) -> int:
    """Claim 10: the vanishing check of every form of one kind, mapped over the pool in form chunks."""
    jobs = [(kind, start) for start in range(0, len(cached_forms(kind)), FORM_CHUNK)]
    return sum(parallel.ordered_map(violation_item, jobs, min_items=2))


def unsigned_forms() -> list[list[int]]:
    """The mutant of the claim-10 control: the product coordinates without cd_sign, of the same rank."""
    forms = vanishing_forms()
    for k in range(1, DIMENSION):
        forms[k] = [int(a ^ b == k) for a in range(DIMENSION) for b in range(DIMENSION)]
    return forms


def vanishing_forms() -> list[list[int]]:
    """Claim 10: the 156 forms of A5-692 as 1024-entry rows over the monomials x_a y_b (index 32 a + b)."""
    forms = [[int(a == b) for a in range(DIMENSION) for b in range(DIMENSION)]]
    for k in range(1, DIMENSION):
        forms.append(
            [cd_core.cd_sign(DIMENSION, a, b) if a ^ b == k else 0 for a in range(DIMENSION) for b in range(DIMENSION)]
        )
    special = (0, 16)
    for a in range(DIMENSION):
        for b in range(DIMENSION):
            if a in special or b in special:
                forms.append([int((a2, b2) == (a, b)) for a2 in range(DIMENSION) for b2 in range(DIMENSION)])
    return forms


def form_rank(forms: list[list[int]]) -> int:
    return fmpz_mat(forms).rank()


def garnet_readback(stratum: str, analysis: dict[str, Any] | None = None) -> dict[str, Any]:
    """Claim 11: the null-subtracted and raw estimates of one stratum, their residuals from the exact nullity, the z
    values against the exact nullity and against the case's noisy prediction."""
    analysis = analysis if analysis is not None else json.loads(ANALYSIS.read_text())
    exact = STRATA_EXACT[stratum]
    estimate = analysis["analysis"]["subtracted"][stratum]
    raw = analysis["analysis"]["estimates"][stratum]
    residual = estimate["n_c"] - exact
    predicted = analysis["predicted_nullity_subtracted"][stratum]
    return {
        "estimate": f"{estimate['n_c']:.6f}",
        "se": f"{estimate['se']:.6f}",
        "residual": f"{residual:.6f}",
        "z_exact": f"{residual / estimate['se']:.2f}",
        "predicted_noisy": f"{predicted:.6f}",
        "z_predicted_noisy": f"{(estimate['n_c'] - predicted) / estimate['se']:.2f}",
        "raw_estimate": f"{raw['n_c']:.6f}",
        "raw_se": f"{raw['se_n_c']:.6f}",
        "z_raw_exact": f"{(raw['n_c'] - exact) / raw['se_n_c']:.2f}",
    }


def classification_text_present() -> bool:
    text = " ".join(CLASSIFICATION_SOURCE.read_text().split())
    return all(phrase in text for phrase in CLASSIFICATION_PHRASES)


def run_item(job: tuple[str, Any]) -> Any:
    name, payload = job
    functions: dict[str, Callable[[Any], Any]] = {
        "congruence": congruence_item,
        "charpoly": charpoly_item,
        "witness": witness_item,
        "moment": moment_item,
        "conjugation": conjugation_failures,
    }
    return functions[name](payload)


def expected_nullity(t: Fraction, q: Fraction) -> int:
    return int(q * q == 1) + 15 * int(q * q == t * t)


def build_result() -> dict[str, Any]:
    congruence_jobs = [("congruence", ("mut", name, t)) for name in PURE_OPERANDS for t in TS]
    charpoly_jobs = [("charpoly", ("mut", t)) for t in (*TS, Fraction(1))]
    witness_jobs = [("witness", ("mut", t, q)) for t in GRID_TS for q in GRID_QS]
    moment_jobs = [("moment", ("mut", i, t)) for i in range(1, DIMENSION) for t in (*TS, Fraction(1))]
    conjugation_jobs = [("conjugation", (t, -1)) for t in TS]
    jobs = congruence_jobs + charpoly_jobs + witness_jobs + moment_jobs + conjugation_jobs
    outputs = iter(parallel.ordered_map(run_item, jobs, min_items=8))
    congruence = {f"{name} t={label(t)}": next(outputs) for (_, (_, name, t)) in congruence_jobs}
    charpoly = {label(t): next(outputs)["matches"] for (_, (_, t)) in charpoly_jobs}
    witness = {f"t={label(t)} q={label(q)}": next(outputs) for (_, (_, t, q)) in witness_jobs}
    moments = {f"e{i} t={label(t)}": next(outputs) for (_, (_, i, t)) in moment_jobs}
    conjugation = {label(t): next(outputs) for (_, (t, _)) in conjugation_jobs}
    twist_e1e10 = left("twist", Fraction(1), vector(PURE_OPERANDS["e1+e10"]))
    result: dict[str, Any] = {
        "schema": "a5-scalar-mutation-identifiability/1",
        "claim1_congruence": congruence,
        "claim1_twist_proportional_at_e1+e10": proportional_off_real(
            twist_e1e10, left("mut", Fraction(1), vector(PURE_OPERANDS["e1+e10"]))
        ),
        "claim2_charpoly_matches": charpoly,
        "claim3_claim5_witness": witness,
        "claim4_moments": moments,
        "claim6_kernel_vector_residual": {
            f"t={label(t)} sign={sign:+d}": kernel_vector_residual("mut", t, sign)
            for t in (*TS, Fraction(1))
            for sign in (1, -1)
        },
        "claim7_associator": {
            label(t): {str(k): str(v) for k, v in enumerate(associator("mut", t)) if v}
            for t in (*TS, Fraction(1), Fraction(0))
        },
        "claim8_conjugation_failures": conjugation,
        "claim8_classification_text_present": classification_text_present(),
        "claim9_twist_gram_traces": {f"e{i}": str(gram_trace("twist", i)) for i in (1, 2, 3)},
        "claim10_form_count": len(vanishing_forms()),
        "claim10_form_rank": form_rank(vanishing_forms()),
        "claim10_zero_tensors": len(zero_tensors()),
        "claim10_form_violations": pooled_violations("record"),
        "claim11_garnet": {stratum: garnet_readback(stratum) for stratum in STRATA_EXACT},
        "claim11_job_id": json.loads(ANALYSIS.read_text())["job_id"],
        "claim11_verdict": json.loads(ANALYSIS.read_text())["analysis"]["verdict"],
    }
    validate(result)
    return result


def keys_of(t_values: tuple[Fraction, ...], signs: tuple[int, ...] | None = None) -> set[str]:
    if signs is None:
        return {label(t) for t in t_values}
    return {f"t={label(t)} sign={sign:+d}" for t in t_values for sign in signs}


TOP_KEYS = {
    "schema",
    "claim1_congruence",
    "claim1_twist_proportional_at_e1+e10",
    "claim2_charpoly_matches",
    "claim3_claim5_witness",
    "claim4_moments",
    "claim6_kernel_vector_residual",
    "claim7_associator",
    "claim8_conjugation_failures",
    "claim8_classification_text_present",
    "claim9_twist_gram_traces",
    "claim10_form_count",
    "claim10_form_rank",
    "claim10_zero_tensors",
    "claim10_form_violations",
    "claim11_garnet",
    "claim11_job_id",
    "claim11_verdict",
}


def validate(result: dict[str, Any]) -> None:
    """One require per prediction I1 to I11 and per README sentence; nothing is written before this returns."""
    require(set(result) == TOP_KEYS, "record: the top-level keys")
    require(result["schema"] == "a5-scalar-mutation-identifiability/1", "record: schema")
    congruence = result["claim1_congruence"]
    require(
        set(congruence) == {f"{name} t={label(t)}" for name in PURE_OPERANDS for t in TS},
        "I1: one row per pure operand and t",
    )
    for key, row in congruence.items():
        require(row["congruent"], f"I1: L^(t) = t D^-1 L D^-1 at {key}")
        require(row["nullity"] == row["nullity_unit"], f"I1: nullity kept at {key}")
    nullities = {row["nullity"] for row in congruence.values()}
    require({4, 8, 12, 16} <= nullities, "I1: the operands reach the nullities 4, 8, 12 and 16")
    require(not result["claim1_twist_proportional_at_e1+e10"], "I1: the twist is congruent to A_5 by no D_t")
    require(set(result["claim2_charpoly_matches"]) == keys_of((*TS, Fraction(1))), "I2: every t")
    require(all(result["claim2_charpoly_matches"].values()), "I2: charpoly (x^2 + 1)(x^2 + t^2)^15")
    witness = result["claim3_claim5_witness"]
    require(set(witness) == {f"t={label(t)} q={label(q)}" for t in GRID_TS for q in GRID_QS}, "I3: the 25 cells")
    for t in GRID_TS:
        for q in GRID_QS:
            row = witness[f"t={label(t)} q={label(q)}"]
            require(row["complex_nullity"] == expected_nullity(t, q), f"I3: N_t(q) at t={t}, q={q}")
            require(Fraction(row["gram_trace"]) == 32 + (2 + 30 * t * t) / (q * q), f"I5: trace at t={t}, q={q}")
    for (t_text, q_text), value in OWNER_TABLE.items():
        cell = witness[f"t={t_text} q={q_text}"]["complex_nullity"]
        require(cell == value, f"I3: owner table cell t={t_text}, q={q_text}")
    moments = result["claim4_moments"]
    require(
        set(moments) == {f"e{i} t={label(t)}" for i in range(1, DIMENSION) for t in (*TS, Fraction(1))},
        "I4: every unit and t",
    )
    for i in range(1, DIMENSION):
        for t in (*TS, Fraction(1)):
            row = moments[f"e{i} t={label(t)}"]
            require(set(row) == {str(k) for k in MOMENT_POWERS}, f"I4: the powers at e{i}, t={t}")
            for k in MOMENT_POWERS:
                require(Fraction(row[str(k)]) == 2 + 30 * t ** (2 * k), f"I4: Tr(G^{k}) at e{i}, t={t}")
            # The variance follows from the k = 1 and k = 2 laws; it is recorded as their consequence.
            variance = Fraction(row["2"]) / 32 - (Fraction(row["1"]) / 32) ** 2
            require(variance == Fraction(15, 256) * (1 - t * t) ** 2, f"I4: normalized variance at e{i}, t={t}")
    residuals = result["claim6_kernel_vector_residual"]
    require(set(residuals) == keys_of((*TS, Fraction(1)), (1, -1)), "I6: every t and sign")
    for key, residual in residuals.items():
        require((residual == 0) == key.endswith("sign=+1"), f"I6: t e_0 + i e_3 alone in the kernel ({key})")
    associators = result["claim7_associator"]
    require(set(associators) == keys_of((*TS, Fraction(1), Fraction(0))), "I7: every t")
    for t_label, terms in associators.items():
        t = Fraction(t_label)
        expected = {} if t * t == 1 else {"2": str(t * t - 1)}
        require(terms == expected, f"I7: [e1, e1, e2] = (t^2 - 1) e2 at t={t}")
    conjugation = result["claim8_conjugation_failures"]
    require(set(conjugation) == keys_of(TS), "I8: every t")
    require(all(v == 0 for v in conjugation.values()), "I8: conj maps B_t onto B_(-t)")
    require(result["claim8_classification_text_present"], "I8: statement 4 of the scalar-mutation record")
    traces = result["claim9_twist_gram_traces"]
    require(traces == {"e1": "32", "e2": "776/25", "e3": "824/25"}, "I9: twist traces 32, 31.04, 32.96")
    require(result["claim10_form_count"] == 156 and result["claim10_form_rank"] == 156, "I10: 156 independent forms")
    require(result["claim10_zero_tensors"] == 4 + 8 + 12 + 16, "I10: the zero tensors of the four zero divisors")
    require(result["claim10_form_violations"] == 0, "I10: every form vanishes on every zero tensor")
    require(DIMENSION * (DIMENSION * DIMENSION - SPAN) == 4992 and DIMENSION**2 - SPAN == 156, "I10: 32 x 156 = 4992")
    garnet = result["claim11_garnet"]
    require(set(garnet) == set(STRATA_EXACT), "I11: the three strata")
    require(result["claim11_job_id"] == GARNET_JOB, "I11: the retained job")
    require(result["claim11_verdict"] == "complex strata within tolerance", "I11: the retained A5-669 verdict")
    s124 = garnet["s124"]
    require(s124["estimate"] == "4.704785" and s124["se"] == "0.134095", "I11: retained s124 estimate and se")
    require(s124["residual"] == "0.704785" and s124["z_exact"] == "5.26", "I11: residual 0.704785 at 5.26 se")
    require(s124["predicted_noisy"] == "3.948193", "README: the case's noisy prediction for s124")
    require(s124["raw_estimate"] == "4.834440" and s124["z_raw_exact"] == "7.54", "README: raw s124 at 7.54 se")
    for stratum, z in README_Z_PREDICTED.items():
        require(garnet[stratum]["z_predicted_noisy"] == z, f"README: {stratum} at {z} se from the noisy prediction")
    for stratum, exact in STRATA_EXACT.items():
        require(abs(float(garnet[stratum]["residual"])) < 2.0, f"README: {stratum} within the tolerance 2.0 of {exact}")


def self_test() -> None:
    """Each control pairs a property that holds on the record's input with a mutant on which it fails."""
    controls = 0

    def control(baseline: bool, mutant_fails: bool, name: str) -> None:
        nonlocal controls
        require(baseline, f"self-test {name}: baseline")
        require(mutant_fails, f"self-test {name}: mutant")
        controls += 1

    half, two, one = Fraction(1, 2), Fraction(2), Fraction(1)
    control(
        congruence_item(("mut", "e1+e10", two))["congruent"],
        not congruence_item(("twist", "e1+e10", one))["congruent"]
        and not congruence_item(("twist", "e1+e10", two))["congruent"],
        "I1 congruence against the twist",
    )
    control(
        charpoly_item(("mut", half))["matches"],
        not charpoly_item(("flip", one))["matches"] and not charpoly_item(("twist", one))["matches"],
        "I2 spectrum against the flipped tensor and the twist",
    )
    # The flipped tensor changes only the exceptional block <1, e_1>, so the control reads the cell q^2 = 1.
    control(
        witness_item(("mut", one, one))["complex_nullity"] == 16,
        witness_item(("flip", one, one))["complex_nullity"] != 16,
        "I3 witness nullity against the flipped tensor",
    )
    control(
        Fraction(moment_item(("mut", 2, half))["2"]) == 2 + 30 * half**4,
        Fraction(moment_item(("twist", 2, one))["2"]) != 32,
        "I4 Gram moment against the twist",
    )
    # Q3 = diag(2) on e_2 moves the unit Gram trace of e_1 to 35, so the witness trace of x_q moves with it; the
    # record's Q keeps e_1 at 32 because (7/5)^2 + (1/5)^2 = 2.
    control(
        Fraction(witness_item(("mut", one, two))["gram_trace"]) == 32 + Fraction(32, 4),
        Fraction(witness_item(("twist3", one, two))["gram_trace"]) != 32 + Fraction(32, 4),
        "I5 witness trace against a twist that moves the e_1 Gram trace",
    )
    control(
        kernel_vector_residual("mut", half, 1) == 0,
        kernel_vector_residual("mut", half, -1) != 0 and kernel_vector_residual("twist", one, 1) != 0,
        "I6 kernel vector against the opposite sign and the twist",
    )
    control(
        associator("mut", half) == [Fraction(-3, 4) if k == 2 else Fraction(0) for k in range(DIMENSION)],
        associator("twist", one) != [Fraction(0)] * DIMENSION and associator("flip", half) != associator("mut", half),
        "I7 associator against the twist and the flipped tensor",
    )
    control(conjugation_failures((two, -1)) == 0, conjugation_failures((two, 1)) > 0, "I8 conjugation keeping t")
    control(
        gram_trace("twist", 2) == Fraction(776, 25),
        gram_trace("twist2", 2) != Fraction(776, 25),
        "I9 twist trace against the swapped twist",
    )
    control(
        form_rank(vanishing_forms()) == 156 and pooled_violations("record") == 0,
        form_rank(unsigned_forms()) == 156 and pooled_violations("unsigned") > 0,
        "I10 vanishing against the unsigned product coordinates of equal rank",
    )
    analysis = json.loads(ANALYSIS.read_text())
    doubled = json.loads(json.dumps(analysis))
    doubled["analysis"]["subtracted"]["s124"]["se"] *= 2
    control(
        garnet_readback("s124", analysis)["z_exact"] == "5.26",
        garnet_readback("s124", doubled)["z_exact"] != "5.26",
        "I11 readback against a doubled standard error",
    )
    result = build_result()
    for path, value in (
        (("claim3_claim5_witness", "t=1/2 q=1/2", "complex_nullity"), 14),
        (("claim6_kernel_vector_residual",), {}),
        (("claim11_garnet", "s124", "z_predicted_noisy"), "0.00"),
    ):
        tampered = json.loads(serialize(result))
        node = tampered
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        try:
            validate(tampered)
        except SystemExit:
            controls += 1
        else:
            require(False, f"self-test: validate accepts a tampered {'/'.join(path)}")
    print(f"a5_scalar_mutation_identifiability self-test: {controls} controls passed")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    text = serialize(build_result())
    if args.out:
        args.out.write_text(text)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text, f"{args.check} differs from the recomputed record")
        print(f"{args.check} matches")


if __name__ == "__main__":
    main()
