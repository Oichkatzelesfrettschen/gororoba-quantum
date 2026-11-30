"""Retained check of the SELECT sign network of the hardware rows under the scalar mutations B_t of A_5.

Claim. docs/evidence/a5-select-sign-mutation/predictions.md states P1 to P11, written before the first run. For
x *_t y = (xy + yx)/2 + t (xy - yx)/2 on the 32-dimensional cd_core algebra A_5, every basis product is a signed
monomial c t^d (P2), so the sign patterns of L^(t)_x at pure operands and of K = L_i^T (tau L_j) equal A_5's for t > 0
and equal them up to the diagonal gauge S = diag(-1, 1, ..., 1) for t < 0 (P3 to P6). The law of every two-term member
circuit of the five retained IBM kernel-map and coset-map records follows in closed form from two sign sources, the
SELECT table and the K signs of the orientation oracle (P7); the B_t design built by the same rule reads A_5's law for
every t of the grid on every member with a signed SELECT, and the cocycle-free controls depart from it at t < 0 (P8 and
its recorded deviation); a B_t table in the SELECT alone, a one-entry sign flip and the cocycle-free table change the
law (P9); the compiled circuits of isa.qpy reproduce the recorded ideal laws region by region (P10); and the retained
ideal contrasts of the Tuna-17 coin series carry the closed-form signs (P11).

Arithmetic. Python int and Fraction for the products, signs, closed-form laws and contrasts; python-flint fmpq_mat for
the ranks. The basis product comes from a doubling product written here,
(a, b)(c, d) = (ac - conj(d) b, da + b conj(c)), which imports nothing from cd_core and is compared with cd_core.cd_sign
on all 1024 pairs (P1). P10 and the comparison
with the recorded ideal laws use double precision (Qiskit Statevector of the compiled region circuits and the floats of
record.json); the record stores only the counts of those comparisons, so its bytes do not depend on floating-point
summation order. No random draw enters. Independent items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --out PATH
    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --check PATH
    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpq, fmpq_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402
import pathion_coset_block as pcb  # noqa: E402
import pathion_kernel_map as pkm  # noqa: E402
import pathion_parallel_coset as ppc  # noqa: E402
from select_lcu import joint_select_signs  # noqa: E402

DIMENSION = 32
TS: tuple[Fraction, ...] = (
    Fraction(1, 3),
    Fraction(1, 2),
    Fraction(2),
    Fraction(3),
    Fraction(-1, 2),
    Fraction(-1),
    Fraction(-3),
)
"""The mutation parameters of the grid; t = 1 is A_5 and t = 0 the Jordan product."""
COLUMN_TS: tuple[Fraction, ...] = (Fraction(0), Fraction(1), *TS)
Operand = tuple[int, int, int]
HARDWARE_OPERANDS: tuple[Operand, ...] = (*pkm.OPERANDS, *(twin for twin, _ in pkm.TWINS))
"""The six operands e_i + e_j of the retained maps and the two twins e17 - e10 and e17 - e2."""
TWIN_PAIRS: tuple[tuple[Operand, Operand], ...] = tuple(pkm.TWINS)
RUNS: dict[str, str] = {
    "kernel_map_ibm_fez": "results/live/2026-11-06T183538.809814Z",
    "coset_map_ibm_fez": "results/live/2026-11-06T201037.234804Z",
    "coset_map_ibm_marrakesh": "results/live/2026-11-06T200832.558771Z",
    "parallel_coset_ibm_fez": "results/live/2026-11-07T042521.359670Z",
    "parallel_coset_ibm_kingston": "results/live/2026-11-07T042346.084449Z",
}
"""The retained IBM records behind ledger rows A5-180, A5-182 and A5-192."""
TUNA_CASES = "results/quantum_inspire/cases/pathion_coset_coin_tuna_17"
"""The Tuna-17 coin series behind ledger row A5-184; each batch's cases.json holds the compiled ideal contrasts."""
FOUR_TERM_PREFIX = "ftb_"
EXPECTED_MEMBERS: dict[str, int] = {
    "kernel_map_ibm_fez": 24,
    "coset_map_ibm_fez": 65,
    "coset_map_ibm_marrakesh": 65,
    "parallel_coset_ibm_fez": 97,
    "parallel_coset_ibm_kingston": 97,
}
"""Two-term members of each record, one isolated reference included; a silent skip changes the count."""
IDEAL_TOLERANCE = 1e-12
COMPILED_TOLERANCE = 1e-9
TUNA_TOLERANCE = 0.01
Table = tuple[tuple[int, ...], ...]
"""A 32 by 32 sign table: entry [p][q] is the sign of e_p *_t e_q."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_select_sign_mutation: {message}")


def label(value: Fraction) -> str:
    return str(value)


def sgn(value: Fraction | int) -> int:
    return (value > 0) - (value < 0)


# P1: the doubling product, independent of cd_core.


def conj(v: list[Any]) -> list[Any]:
    return [v[0], *(-c for c in v[1:])]


def doubling(a: list[Any], b: list[Any], convention: str = "record") -> list[Any]:
    """(a, b)(c, d) = (ac - conj(d) b, da + b conj(c)); the mutant convention takes ad in place of da."""
    n = len(a)
    if n == 1:
        return [a[0] * b[0]]
    h = n // 2
    x0, x1, y0, y1 = a[:h], a[h:], b[:h], b[h:]
    low = [p - q for p, q in zip(doubling(x0, y0, convention), doubling(conj(y1), x1, convention), strict=True)]
    first = doubling(y1, x0, convention) if convention == "record" else doubling(x0, y1, convention)
    high = [p + q for p, q in zip(first, doubling(x1, conj(y0), convention), strict=True)]
    return low + high


def unit(index: int) -> list[Fraction]:
    v = [Fraction(0)] * DIMENSION
    v[index] = Fraction(1)
    return v


def product_row(job: tuple[int, str]) -> tuple[int, ...]:
    """Row p of the sign table: the coefficient of e_(p XOR q) in e_p e_q for every q."""
    p, convention = job
    row = []
    for q in range(DIMENSION):
        out = doubling([int(k == p) for k in range(DIMENSION)], [int(k == q) for k in range(DIMENSION)], convention)
        require(sum(abs(c) for c in out) == 1 and abs(out[p ^ q]) == 1, f"e{p} e{q} is not a signed unit")
        row.append(out[p ^ q])
    return tuple(row)


@functools.cache
def product_table(convention: str = "record") -> Table:
    return tuple(parallel.ordered_map(product_row, [(p, convention) for p in range(DIMENSION)], min_items=2))


def table_mismatches(table: Table) -> int:
    return sum(table[p][q] != cd_core.cd_sign(DIMENSION, p, q) for p in range(DIMENSION) for q in range(DIMENSION))


def mutated(x: list[Fraction], y: list[Fraction], t: Fraction) -> list[Fraction]:
    xy, yx = doubling(x, y), doubling(y, x)
    return [(a + b) / 2 + t * (a - b) / 2 for a, b in zip(xy, yx, strict=True)]


def unit_columns(job: tuple[int, Fraction]) -> tuple[tuple[int, Fraction], ...]:
    """Column c of L^(t)_(e_k) as (k XOR c, its entry there); every other entry is zero, and the entry is zero only
    at t = 0 for distinct imaginary units."""
    k, t = job
    out = []
    for c in range(DIMENSION):
        column = mutated(unit(k), unit(c), t)
        support = [r for r, v in enumerate(column) if v]
        require(set(support) <= {k ^ c}, f"column {c} of L^({t})_e{k} has support {support}")
        require(bool(support) or t == 0, f"column {c} of L^({t})_e{k} vanishes")
        out.append((k ^ c, column[k ^ c]))
    return tuple(out)


Columns = dict[Fraction, dict[int, tuple[tuple[int, Fraction], ...]]]


def all_columns() -> Columns:
    jobs = [(k, t) for t in COLUMN_TS for k in range(DIMENSION)]
    values = parallel.ordered_map(unit_columns, jobs, min_items=8)
    columns: Columns = {t: {} for t in COLUMN_TS}
    for (k, t), value in zip(jobs, values, strict=True):
        columns[t][k] = value
    return columns


def monomial_form(columns: Columns) -> dict[str, Any]:
    """P2: e_p *_t e_q = c t^d e_(p XOR q), read from t = 0 and t = 1 and recomputed at every t of the grid."""
    table = product_table()
    bad_form = bad_degree = bad_sign = bad_affine = 0
    degree_one = 0
    for p in range(DIMENSION):
        for q in range(DIMENSION):
            (r0, v0), (r1, v1) = columns[Fraction(0)][p][q], columns[Fraction(1)][p][q]
            require(r0 == r1 == p ^ q, f"e{p} *_t e{q} leaves e{p ^ q}")
            sym, anti = v0, v1 - v0
            if (sym == 0) == (anti == 0):
                bad_form += 1
                continue
            degree = 0 if sym else 1
            degree_one += degree
            bad_degree += degree != (0 if p == 0 or q == 0 or p == q else 1)
            bad_sign += sgn(sym or anti) != table[p][q] or abs(sym or anti) != 1
            for t in TS:
                row, value = columns[t][p][q]
                bad_affine += row != p ^ q or value != sym + t * anti
    return {
        "pairs": DIMENSION * DIMENSION,
        "pairs_of_degree_one": degree_one,
        "both_or_neither_part": bad_form,
        "degree_off_rule": bad_degree,
        "coefficient_off_cd_sign": bad_sign,
        "grid_values_off_affine_form": bad_affine,
    }


def b_table(t: Fraction) -> Table:
    """The sign of e_p *_t e_q from P2: cd_sign times sgn(t) when p, q are distinct imaginary units."""
    table = product_table()
    flip = -1 if t < 0 else 1
    return tuple(
        tuple(table[p][q] * (flip if p and q and p != q else 1) for q in range(DIMENSION)) for p in range(DIMENSION)
    )


def dense(columns: Columns, t: Fraction, terms: dict[int, int]) -> list[list[Fraction]]:
    rows = [[Fraction(0)] * DIMENSION for _ in range(DIMENSION)]
    for k, coefficient in terms.items():
        for c, (r, value) in enumerate(columns[t][k]):
            rows[r][c] += coefficient * value
    return rows


def pattern(rows: list[list[Fraction]]) -> list[list[int]]:
    return [[sgn(v) for v in row] for row in rows]


def gauge(signs: list[list[int]], scale: int) -> list[list[int]]:
    """scale * S P S with S = diag(-1, 1, ..., 1)."""
    s = [-1] + [1] * (DIMENSION - 1)
    return [[scale * s[r] * s[c] * v for c, v in enumerate(row)] for r, row in enumerate(signs)]


def operand_terms(operand: Operand) -> dict[int, int]:
    i, j, tau = operand
    return {i: 1, j: tau}


def pure_operands() -> dict[str, dict[int, int]]:
    out = {f"e{k}": {k: 1} for k in range(1, DIMENSION)}
    out |= {pkm.operand_tag(o): operand_terms(o) for o in HARDWARE_OPERANDS}
    return out


def l_patterns(columns: Columns) -> dict[str, Any]:
    """P3 over the pure operands and the grid."""
    out: dict[str, Any] = {}
    for t in TS:
        equal = gauged = 0
        for terms in pure_operands().values():
            base, now = pattern(dense(columns, Fraction(1), terms)), pattern(dense(columns, t, terms))
            equal += now == base
            gauged += now == gauge(base, -1)
        out[label(t)] = {"operands": len(pure_operands()), "equal_to_a5": equal, "equal_to_gauge": gauged}
    return out


def k_signs(columns: Columns, t: Fraction, operand: Operand) -> dict[tuple[int, int], int]:
    """The nonzero entries of K = L_i^T (tau L_j) as signs, from the sparse unit columns."""
    i, j, tau = operand
    row_of_i = {r: c for c, (r, _) in enumerate(columns[t][i])}
    out = {}
    for k, (r, value) in enumerate(columns[t][j]):
        k_prime = row_of_i[r]
        out[(k_prime, k)] = sgn(tau * columns[t][i][k_prime][1] * value)
    return out


def aligned(signs: dict[tuple[int, int], int], m: int) -> int:
    return sum(1 for k in range(DIMENSION) if k < k ^ m and signs[(k ^ m, k)] == signs[(k, k ^ m)])


def nullity(columns: Columns, t: Fraction, operand: Operand) -> int:
    rows = [[fmpq(v.numerator, v.denominator) for v in row] for row in dense(columns, t, operand_terms(operand))]
    return DIMENSION - int(fmpq_mat(rows).rank())


def k_item(job: tuple[Fraction, Columns]) -> dict[str, Any]:
    """P4 and P6 at one t: every unit pair and every hardware operand."""
    t, columns = job
    s = [-1] + [1] * (DIMENSION - 1)
    pairs = [(i, j, 1) for i in range(1, DIMENSION) for j in range(i + 1, DIMENSION)]
    operands = list(dict.fromkeys(pairs + list(HARDWARE_OPERANDS)))
    equal = gauged = aligned_same = flips_ok = 0
    for operand in operands:
        i, j, _ = operand
        m = i ^ j
        base, now = k_signs(columns, Fraction(1), operand), k_signs(columns, t, operand)
        require(set(base) == set(now), f"K support moves at t = {t}")
        equal += now == base
        gauged += all(now[key] == s[key[0]] * s[key[1]] * value for key, value in base.items())
        flipped = sorted(key for key in base if now[key] != base[key])
        flips_ok += flipped == ([] if t > 0 else sorted([(m, 0), (0, m)]))
        aligned_same += aligned(now, m) == aligned(base, m)
    hardware = {}
    for operand in HARDWARE_OPERANDS:
        i, j, _ = operand
        now = k_signs(columns, t, operand)
        hardware[pkm.operand_tag(operand)] = {"aligned": aligned(now, i ^ j), "nullity": nullity(columns, t, operand)}
    twins = {}
    for twin, primary in TWIN_PAIRS:
        st, sp = k_signs(columns, t, twin), k_signs(columns, t, primary)
        mt, mp = twin[0] ^ twin[1], primary[0] ^ primary[1]
        twins[pkm.operand_tag(twin)] = [x for x in range(DIMENSION) if st[(x ^ mt, x)] != -sp[((x ^ 16) ^ mp, x ^ 16)]]
    return {
        "operands": len(operands),
        "equal_to_a5": equal,
        "equal_to_gauge": gauged,
        "flips_as_predicted": flips_ok,
        "aligned_equal_to_a5": aligned_same,
        "hardware": hardware,
        "twin_relation_failing_states": twins,
    }


def builder_tables(columns: Columns) -> dict[str, Any]:
    """P5: select_lcu.joint_select_signs against the column signs of L^(t)_(e_i) and L^(t)_(e_j)."""
    out = {}
    for t in TS:
        counts = {}
        for operand in HARDWARE_OPERANDS:
            i, j, _ = operand
            builder = joint_select_signs(DIMENSION, i, j)
            require(all(columns[t][m][x][0] == m ^ x for m in (i, j) for x in range(DIMENSION)), "SELECT row moved")
            ours = [sgn(columns[t][m][x][1]) for m in (i, j) for x in range(DIMENSION)]
            agree = [index for index, (b, o) in enumerate(zip(builder, ours, strict=True)) if int(b) == o]
            on_zero_and_m = agree == sorted([0, i, DIMENSION, DIMENSION + j])
            counts[pkm.operand_tag(operand)] = {"mismatches": 64 - len(agree), "agree_on_0_and_m_a": on_zero_and_m}
        out[label(t)] = counts
    return out


# P7 to P9: closed-form laws of the member circuits.


def member_specs() -> dict[str, dict[str, Any]]:
    """Every two-term member name of the five retained IBM records with its design."""
    specs: dict[str, dict[str, Any]] = {}
    for prefix, operand, variant in (
        *((f"kmap_{pkm.operand_tag(o)}", o, "plain") for o in pkm.OPERANDS),
        *((f"kmap_twin_{pkm.operand_tag(o)}", o, "plain") for o, _ in pkm.TWINS),
        *((f"kmap_xor_{pkm.operand_tag(o)}", o, "xor") for o in pkm.COCYCLE_FREE),
        (f"kmap_flip{pkm.FLIP_INPUT}_{pkm.operand_tag(pkm.FLIP_OPERAND)}", pkm.FLIP_OPERAND, "flip"),
    ):
        for arm in ("minus", "plus"):
            specs[f"{prefix}_{arm}"] = {"design": "map", "operand": operand, "variant": variant, "plus": arm == "plus"}
    specs["kmap_skeleton"] = {"design": "map", "operand": pkm.SKELETON_OPERAND, "variant": "skeleton", "plus": False}
    blocks = [(f"cmap_{pkm.operand_tag(o)}", o, "plain", False) for o in pkm.OPERANDS]
    blocks += [(f"cmap_{kind}_{pkm.operand_tag(o)}", o, kind, False) for kind, o in pcb.COSET_MAP_CONTROLS]
    blocks += [(f"cflip_{pkm.operand_tag(o)}", o, "plain", True) for o in ppc.CONTROL_OPERANDS]
    blocks += [(f"crep_{pkm.operand_tag(o)}", o, "plain", False) for o in ppc.CONTROL_OPERANDS]
    for prefix, operand, kind, complemented in blocks:
        basis = pcb.default_basis(operand)
        for k0 in pcb.cosets(basis):
            for arm in ("minus", "plus"):
                specs[f"{prefix}_k{k0}_{arm}"] = {
                    "design": "block",
                    "operand": operand,
                    "variant": "xor" if kind == "xor" else "plain",
                    "plus": arm == "plus",
                    "basis": basis,
                    "coset": k0,
                    "complemented": complemented,
                }
    return specs


def labels(spec: dict[str, Any]) -> tuple[list[int], list[int]]:
    """Input and output algebra labels; for a map both are 0..31, for a block those of pathion_coset_block."""
    if spec["design"] == "map":
        return list(range(DIMENSION)), list(range(DIMENSION))
    i = spec["operand"][0]
    members = pcb.span(spec["basis"])
    return [spec["coset"] ^ v for v in members], [spec["coset"] ^ i ^ v for v in members]


def closed_law(
    spec: dict[str, Any], select: Table, oracle: Table, *, variant: str | None = None, flip_at: int | None = None
) -> list[Fraction]:
    """The outcome law, index y + n s, from the SELECT table and the oracle's K signs (P7).

    The oracle is +1 on the lower member k of each XOR pair {k, k ^ m} and -s_k (minus arm) or +s_k (plus arm) on the
    upper, with s_k = tau sign(e_i e_(k ^ m)) sign(e_j e_k) the sign K puts on k; the amplitude at output label o and
    selector s is (T_0(i ^ o) O(i ^ o) + (-1)^s tau T_1(j ^ o) O(j ^ o)) / (2 sqrt n) for n input labels."""
    i, j, tau = spec["operand"]
    m = i ^ j
    variant = variant or spec["variant"]
    inputs, outputs = labels(spec)
    n = len(inputs)
    if variant == "skeleton":
        return [Fraction(1, n) if s == 0 else Fraction(0) for s in (0, 1) for _ in outputs]
    orientation = {}
    for k in range(DIMENSION):
        if k < k ^ m:
            s_k = tau * oracle[i][k ^ m] * oracle[j][k]
            orientation[k], orientation[k ^ m] = 1, (s_k if spec["plus"] else -s_k)

    def table(a: int, x: int) -> int:
        if variant == "xor":
            return 1
        value = select[(i, j)[a]][x]
        if a == 1 and (x == flip_at or (variant == "flip" and x == pkm.FLIP_INPUT)):
            value = -value
        return value

    law = []
    for s in (0, 1):
        for o in outputs:
            amplitude = table(0, i ^ o) * orientation[i ^ o] + (-1) ** s * tau * table(1, j ^ o) * orientation[j ^ o]
            law.append(Fraction(amplitude * amplitude, 4 * n))
    if spec.get("complemented"):
        mask = len(law) - 1
        law = [law[index ^ mask] for index in range(len(law))]
    return law


def alignment_law(spec: dict[str, Any], table: Table, *, flip_pair: int | None = None) -> list[Fraction]:
    """The law of a signed member from the alignment bits of K alone (the structural reason of P8).

    With the oracle built from the SELECT's own table, the two amplitude terms at output o have the relative sign
    sigma (sigma = +1 on the plus arm, -1 on the minus arm) when the selector-0 input i ^ o is the upper member of its
    XOR pair, and sigma a_k when it is the lower member k, where a_k = K[k, k ^ m] K[k ^ m, k]; a single-flip member
    negates the term of the selector-1 input FLIP_INPUT. Then P(o, s) = (1 + (-1)^s R) / (2 n). flip_pair negates
    a_k for that lower member k, the mutant."""
    i, j, tau = spec["operand"]
    m = i ^ j
    inputs, outputs = labels(spec)
    n = len(inputs)
    sigma = 1 if spec["plus"] else -1
    law = []
    for s in (0, 1):
        for o in outputs:
            x0, x1 = i ^ o, j ^ o
            if x0 > x0 ^ m:
                relative = sigma
            else:
                bit = (tau * table[i][x0] * table[j][x0 ^ m]) * (tau * table[i][x0 ^ m] * table[j][x0])
                relative = sigma * bit * (-1 if x0 == flip_pair else 1)
            if spec["variant"] == "flip" and x1 == pkm.FLIP_INPUT:
                relative = -relative
            law.append(Fraction(1 + (-1) ** s * relative, 2 * n))
    if spec.get("complemented"):
        mask = len(law) - 1
        law = [law[index ^ mask] for index in range(len(law))]
    return law


def deviation(law: list[Fraction], ideal: list[float]) -> float:
    return max(abs(float(a) - b) for a, b in zip(law, ideal, strict=True))


def changed_labels(spec: dict[str, Any], first: list[Fraction], second: list[Fraction]) -> list[int]:
    """Output labels whose bins differ; a complemented member is read back through its outcome complement."""
    _, outputs = labels(spec)
    n = len(outputs)
    mask = 2 * n - 1 if spec.get("complemented") else 0
    return sorted({outputs[(index ^ mask) % n] for index in range(2 * n) if first[index] != second[index]})


def member_item(job: tuple[str, dict[str, Any], list[float], Table]) -> dict[str, Any]:
    """P7 to P9 for one recorded member: the deviation from its ideal and the exact comparisons over the grid."""
    _name, spec, ideal, a5 = job
    i, j, _ = spec["operand"]
    base = closed_law(spec, a5, a5)
    out: dict[str, Any] = {"ideal_reproduced": deviation(base, ideal) <= IDEAL_TOLERANCE}
    out["bt_design_equal"] = [closed_law(spec, b_table(t), b_table(t)) == base for t in TS]
    if spec["variant"] == "xor":
        _, outputs = labels(spec)
        expected = sorted({i, j} & set(outputs))
        out["bt_design_xor_changed"] = [
            changed_labels(spec, closed_law(spec, b_table(t), b_table(t)), base) == expected for t in TS if t < 0
        ]
        out["bt_design_xor_moves"] = not all(e for e, t in zip(out["bt_design_equal"], TS, strict=True) if t < 0)
    if spec["variant"] in ("plain", "flip"):
        inputs, outputs = labels(spec)
        expected = sorted({i, j} & set(outputs))
        changed = [changed_labels(spec, closed_law(spec, b_table(t), a5), base) for t in TS if t < 0]
        out["select_only_changed_as_predicted"] = [c == expected for c in changed]
        out["select_only_moved"] = any(changed)
        out["alignment_law_equal"] = all(
            alignment_law(spec, table) == closed_law(spec, table, table) for table in (a5, *(b_table(t) for t in TS))
        )
        lower = min(i ^ o for o in outputs if (i ^ o) < (i ^ o) ^ (i ^ j))
        out["alignment_mutant_departs"] = alignment_law(spec, a5, flip_pair=lower) != base
        flip_at = min(x for x in inputs if x not in (0, j, pkm.FLIP_INPUT))
        mutant = closed_law(spec, a5, a5, flip_at=flip_at)
        out["one_flip_mutant_departs"] = mutant != base and deviation(mutant, ideal) > 0.5 / len(inputs)
    if spec["variant"] in ("xor", "flip"):
        plain = closed_law(spec, a5, a5, variant="plain")
        out["plain_law_departs"] = deviation(plain, ideal) > 0.5 / len(labels(spec)[0])
    return out


def recorded_members(run: str) -> dict[str, list[float]]:
    record = json.loads((ROOT / run / "record.json").read_text())
    (group,) = record["groups"]
    return {m["name"]: m["ideal"] for m in group["members"]}


def spec_of(specs: dict[str, dict[str, Any]], name: str) -> dict[str, Any]:
    """The design of a member; an isolated reference is its member's circuit alone on one region."""
    return specs[name.removesuffix("_isolated")]


def law_comparison(a5: Table) -> dict[str, Any]:
    specs = member_specs()
    out: dict[str, Any] = {}
    jobs = []
    for key, run in RUNS.items():
        ideals = recorded_members(run)
        names = sorted(n for n in ideals if not n.startswith(FOUR_TERM_PREFIX))
        require(all(n.removesuffix("_isolated") in specs for n in names), f"{key}: a member outside the designs")
        out[key] = {
            "members": len(names),
            "isolated_references": sum(n.endswith("_isolated") for n in names),
            "four_term_excluded": sum(n.startswith(FOUR_TERM_PREFIX) for n in ideals),
        }
        jobs += [(key, (n, spec_of(specs, n), ideals[n], a5)) for n in names]
    results = parallel.ordered_map(member_item, [job for _, job in jobs], min_items=8)
    for key in RUNS:
        rows = [r for (k, _), r in zip(jobs, results, strict=True) if k == key]
        out[key] |= {
            "ideal_reproduced": sum(r["ideal_reproduced"] for r in rows),
            "bt_design_equal_all_t": sum(all(r["bt_design_equal"]) for r in rows),
            "bt_design_equal_positive_t": sum(
                all(e for e, t in zip(r["bt_design_equal"], TS, strict=True) if t > 0) for r in rows
            ),
            "cocycle_free_members": sum("bt_design_xor_changed" in r for r in rows),
            "cocycle_free_moved_at_negative_t": sum(r.get("bt_design_xor_moves", False) for r in rows),
            "cocycle_free_changed_labels_as_expected": sum(all(r.get("bt_design_xor_changed", [False])) for r in rows),
            "signed_members": sum("select_only_changed_as_predicted" in r for r in rows),
            "select_only_changed_as_predicted": sum(
                all(r.get("select_only_changed_as_predicted", [False])) for r in rows
            ),
            "select_only_moved": sum(r.get("select_only_moved", False) for r in rows),
            "alignment_law_equal": sum(r.get("alignment_law_equal", False) for r in rows),
            "alignment_mutant_departs": sum(r.get("alignment_mutant_departs", False) for r in rows),
            "one_flip_mutant_departs": sum(r.get("one_flip_mutant_departs", False) for r in rows),
            "control_members": sum("plain_law_departs" in r for r in rows),
            "control_plain_law_departs": sum(r.get("plain_law_departs", False) for r in rows),
        }
    return out


# P10: the compiled circuits.


def region_law(isa: Any, register: str, qubits: list[int]) -> np.ndarray:
    """The noiseless law of one replica region of a compiled circuit, indexed by the clbits of its register."""
    from qiskit import QuantumCircuit  # noqa: PLC0415
    from qiskit.quantum_info import Statevector  # noqa: PLC0415

    position = {q: index for index, q in enumerate(qubits)}
    circuit = QuantumCircuit(len(qubits))
    measured: dict[int, int] = {}
    for instruction in isa.data:
        physical = [isa.find_bit(q).index for q in instruction.qubits]
        inside = set(physical) & set(position)
        if instruction.operation.name == "barrier" or not inside:
            continue
        require(inside == set(physical), f"{instruction.operation.name} on {physical} crosses the region of {register}")
        if instruction.operation.name == "measure":
            ((reg, index),) = isa.find_bit(instruction.clbits[0]).registers
            require(reg.name == register, f"a measurement on {physical} writes outside {register}")
            require(index not in measured, f"{register} bit {index} is written twice")
            measured[index] = position[physical[0]]
            continue
        require(
            not set(measured.values()) & {position[q] for q in physical}, f"a gate follows a measurement in {register}"
        )
        circuit.append(instruction.operation, [position[q] for q in physical])
    require(sorted(measured) == list(range(len(qubits))), f"{register} does not measure every region qubit")
    probabilities = Statevector(circuit).probabilities()
    law = np.zeros(1 << len(measured))
    for state, p in enumerate(probabilities):
        law[sum(((state >> measured[b]) & 1) << b for b in measured)] += p
    return law


def compiled_item(job: tuple[str, int, bool]) -> dict[str, int]:
    """P10 for one replica region of one record; swap_arms compares each arm with the other arm's ideal (a control)."""
    run, replica, swap_arms = job
    from qiskit import qpy  # noqa: PLC0415

    record = json.loads((ROOT / run / "record.json").read_text())
    (group,) = record["groups"]
    ideals = {m["name"]: m["ideal"] for m in group["members"]}
    with (ROOT / run / "isa.qpy").open("rb") as handle:
        circuits = qpy.load(handle)
    require(len(circuits) == len(record["execution_pubs"]), f"{run}: circuits and PUBs differ in number")
    qubits = group["replicas"][replica]["physical_qubits"]
    compared = within = references = 0
    for pub, circuit in zip(record["execution_pubs"], circuits, strict=True):
        (component,) = pub["components"]
        name = component["member"]
        register = f"{component['register_prefix']}r{replica}_c"
        if name.startswith(FOUR_TERM_PREFIX) or register not in {r.name for r in circuit.cregs}:
            continue
        if swap_arms and component["reference"]:
            continue
        if swap_arms:
            name = name.replace("_plus", "_MINUS").replace("_minus", "_plus").replace("_MINUS", "_minus")
        law = region_law(circuit, register, qubits)
        compared += 1
        references += bool(component["reference"])
        within += float(np.max(np.abs(law - np.asarray(ideals[name])))) <= COMPILED_TOLERANCE
    return {"compared": compared, "within": within, "references": references}


def compiled_comparison() -> dict[str, Any]:
    jobs = []
    for key, run in RUNS.items():
        record = json.loads((ROOT / run / "record.json").read_text())
        jobs += [(key, (run, r, False)) for r in range(len(record["groups"][0]["replicas"]))]
    results = parallel.ordered_map(compiled_item, [job for _, job in jobs], min_items=2)
    out: dict[str, Any] = {}
    for key in RUNS:
        rows = [r for (k, _), r in zip(jobs, results, strict=True) if k == key]
        out[key] = {
            "regions": len(rows),
            "member_regions": sum(r["compared"] for r in rows),
            "isolated_reference_regions": sum(r["references"] for r in rows),
            "within_tolerance": sum(r["within"] for r in rows),
        }
    return out


# P11: the Tuna-17 coin series.


def contrast(plus: list[Fraction], minus: list[Fraction]) -> list[Fraction]:
    half = len(plus) // 2

    def conditional(law: list[Fraction]) -> list[Fraction]:
        return [law[y] / (law[y] + law[y + half]) if law[y] + law[y + half] else Fraction(0) for y in range(half)]

    return [p - q for p, q in zip(conditional(plus), conditional(minus), strict=True)]


def tuna_templates() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for path in sorted((ROOT / TUNA_CASES).glob("batch-*/cases.json")):
        for name, template in json.loads(path.read_text())["templates"].items():
            require(out.setdefault(name, template) == template, f"{path}: template {name} differs between batches")
    return out


def tuna_comparison(a5: Table, flip_record: bool = False) -> dict[str, Any]:
    out = {}
    for name, template in sorted(tuna_templates().items()):
        operand = tuple(template["operand"])
        spec = {
            "design": "block",
            "operand": operand,
            "basis": tuple(template["basis"]),
            "coset": template["coset"],
            "variant": "xor" if template["cocycle_free"] else "plain",
        }
        recorded = list(template["ideal_c"])
        if flip_record:
            recorded[0] = -recorded[0]
        agree = []
        for table in (a5, *(b_table(t) for t in TS)):
            plus = closed_law(spec | {"plus": True}, table, table)
            minus = closed_law(spec | {"plus": False}, table, table)
            c = contrast(plus, minus)
            agree.append(
                all(sgn(v) == sgn(Fraction(recorded[y])) for y, v in enumerate(c) if v)
                and max(abs(float(v) - recorded[y]) for y, v in enumerate(c)) < TUNA_TOLERANCE
            )
        out[name] = {"operand": pkm.operand_tag(operand), "bins": len(recorded), "agrees_a5_and_every_t": all(agree)}
    return out


def build_result() -> dict[str, Any]:
    a5 = product_table()
    columns = all_columns()
    k_rows = parallel.ordered_map(k_item, [(t, columns) for t in TS], min_items=2)
    return {
        "grid": [label(t) for t in TS],
        "p1_independent_product": {
            "record_convention_mismatches": table_mismatches(a5),
            "mutant_convention_mismatches": table_mismatches(product_table("mutant")),
        },
        "p2_monomial_form": monomial_form(columns),
        "p3_l_patterns": l_patterns(columns),
        "p4_p6_k_patterns": {label(t): row for t, row in zip(TS, k_rows, strict=True)},
        "p5_builder_table_mismatches": builder_tables(columns),
        "p7_p9_member_laws": law_comparison(a5),
        "p10_compiled": compiled_comparison(),
        "p11_tuna_coin": tuna_comparison(a5),
    }


def validate(result: dict[str, Any]) -> None:
    require(result["grid"] == [label(t) for t in TS], "grid differs")
    p1 = result["p1_independent_product"]
    require(p1["record_convention_mismatches"] == 0, "P1: the doubling product differs from cd_core")
    require(p1["mutant_convention_mismatches"] > 0, "P1: the mutant convention agrees with cd_core")
    p2 = result["p2_monomial_form"]
    require(p2["pairs"] == 1024 and p2["pairs_of_degree_one"] == 30 * 31, "P2: the degree-one count is not 930")
    for key in ("both_or_neither_part", "degree_off_rule", "coefficient_off_cd_sign", "grid_values_off_affine_form"):
        require(p2[key] == 0, f"P2: {key} = {p2[key]}")
    for t in TS:
        key, positive = label(t), t > 0
        row = result["p3_l_patterns"][key]
        n = row["operands"]
        require(n == 31 + len(HARDWARE_OPERANDS), "P3: operand count")
        require(row["equal_to_a5"] == (n if positive else 0), f"P3: L patterns at t = {key}")
        require(row["equal_to_gauge"] == (0 if positive else n), f"P3: gauged L patterns at t = {key}")
        k = result["p4_p6_k_patterns"][key]
        n = k["operands"]
        require(n == 465 + len(TWIN_PAIRS), "P4: operand count (the unit pairs and the two twins)")
        require(k["equal_to_a5"] == (n if positive else 0), f"P4: K patterns at t = {key}")
        require(k["equal_to_gauge"] == (0 if positive else n), f"P4: K gauge at t = {key}")
        require(k["flips_as_predicted"] == n, f"P4: K flips at t = {key}")
        require(k["aligned_equal_to_a5"] == n, f"P4: aligned counts at t = {key}")
        for operand in HARDWARE_OPERANDS:
            entry = k["hardware"][pkm.operand_tag(operand)]
            require(entry["aligned"] == entry["nullity"] == pkm.nullity(operand), f"P4: {operand} at t = {key}")
        for twin, primary in TWIN_PAIRS:
            m = twin[0] ^ twin[1]
            require(primary[0] ^ primary[1] == m, "P6: twin and primary differ in m")
            expected = [] if positive else sorted({0, m, 16, m ^ 16})
            require(k["twin_relation_failing_states"][pkm.operand_tag(twin)] == expected, f"P6: twin at t = {key}")
        for tag, entry in result["p5_builder_table_mismatches"][key].items():
            require(entry["mismatches"] == (0 if positive else 60), f"P5: {tag} at t = {key}")
            require(positive or entry["agree_on_0_and_m_a"], f"P5: {tag} at t = {key} agrees off 0 and m_a")
    laws = result["p7_p9_member_laws"]
    require(set(laws) == set(RUNS), "P7: run set")
    for key, row in laws.items():
        n = row["members"]
        require(n > 0 and row["ideal_reproduced"] == n, f"P7: {key} reproduces {row['ideal_reproduced']} of {n}")
        # P8 as predicted fails on the cocycle-free controls at t < 0 (predictions.md, "Deviation"): the record keeps
        # the measured pattern, every other member equal at every t and those controls moved in the bins i and j.
        xor, moved = row["cocycle_free_members"], row["cocycle_free_moved_at_negative_t"]
        require(row["bt_design_equal_positive_t"] == n, f"P8: {key} at t > 0")
        require(row["bt_design_equal_all_t"] == n - moved and 0 < moved <= xor, f"P8: {key} at t < 0")
        require(row["cocycle_free_changed_labels_as_expected"] == xor, f"P8 deviation: {key} bins")
        signed = row["signed_members"]
        require(signed > 0 and row["select_only_changed_as_predicted"] == signed, f"P9a: {key}")
        require(row["select_only_moved"] > 0, f"P9a: {key} moves no member")
        require(row["alignment_law_equal"] == signed, f"P8 mechanism: {key} alignment-bit law")
        require(row["alignment_mutant_departs"] == signed, f"P8 mechanism: {key} alignment mutant")
        require(n == EXPECTED_MEMBERS[key] and row["isolated_references"] == 1, f"P7: {key} member count {n}")
        compiled_row = result["p10_compiled"][key]
        expected_regions = (n - 1) * compiled_row["regions"] + 1
        require(compiled_row["member_regions"] == expected_regions, f"P10: {key} compares a member on too few regions")
        require(compiled_row["isolated_reference_regions"] == 1, f"P10: {key} isolated reference")
        require(row["one_flip_mutant_departs"] == signed, f"P9b: {key}")
        controls = row["control_members"]
        require(controls > 0 and row["control_plain_law_departs"] == controls, f"P9c: {key}")
    require(
        laws["parallel_coset_ibm_fez"]["four_term_excluded"] > 0, "P7: the parallel record lost its four-term blocks"
    )
    for key, row in result["p10_compiled"].items():
        require(row["member_regions"] > 0 and row["within_tolerance"] == row["member_regions"], f"P10: {key}")
    tuna = result["p11_tuna_coin"]
    require(sorted(tuna) == ["b0", "ba", "bb", "xor_ba"], "P11: template set")
    require(all(row["agrees_a5_and_every_t"] for row in tuna.values()), "P11: a Tuna-17 bin departs")


def self_test() -> None:
    a5 = product_table()
    controls = 0

    def control(holds: bool, fails: bool, name: str) -> None:
        nonlocal controls
        require(holds, f"self-test: {name} fails on the record input")
        require(not fails, f"self-test: {name} passes on its mutant")
        controls += 1

    control(
        table_mismatches(a5) == 0, table_mismatches(product_table("mutant")) == 0, "P1 against the mutant convention"
    )
    columns: Columns = {t: {k: unit_columns((k, t)) for k in (1, 18)} for t in (Fraction(1), Fraction(2), Fraction(-3))}
    base = pattern(dense(columns, Fraction(1), {1: 1, 18: 1}))
    negative = pattern(dense(columns, Fraction(-3), {1: 1, 18: 1}))
    control(negative == gauge(base, -1), negative == gauge(base, 1), "P3 gauge sign at t = -3 against +S P S")
    control(pattern(dense(columns, Fraction(2), {1: 1, 18: 1})) == base, negative == base, "P3 t = 2 against t = -3")
    t = Fraction(-3)
    direct = {k: [sgn(v) for _, v in unit_columns((k, t))] for k in (1, 18)}
    control(
        all(list(b_table(t)[k]) == direct[k] for k in direct),
        all(list(b_table(-t)[k]) == direct[k] for k in direct),
        "P2 table at t = -3 against the columns of L^(-3), the t = 3 table its mutant",
    )
    specs = member_specs()
    ideals = recorded_members(RUNS["kernel_map_ibm_fez"])
    name = f"kmap_{pkm.operand_tag((1, 18, 1))}_plus"
    law = closed_law(specs[name], a5, a5)
    wrong = product_table("mutant")
    control(
        deviation(law, ideals[name]) <= IDEAL_TOLERANCE,
        deviation(closed_law(specs[name], wrong, wrong), ideals[name]) <= IDEAL_TOLERANCE,
        "P7 closed form against the mutant convention's table",
    )
    flip = f"kmap_flip{pkm.FLIP_INPUT}_{pkm.operand_tag(pkm.FLIP_OPERAND)}_minus"
    control(
        deviation(closed_law(specs[flip], a5, a5), ideals[flip]) <= IDEAL_TOLERANCE,
        deviation(closed_law(specs[flip], a5, a5, variant="plain"), ideals[flip]) <= IDEAL_TOLERANCE,
        "P9c flip member against the plain table",
    )
    control(
        alignment_law(specs[name], a5) == law,
        alignment_law(specs[name], a5, flip_pair=0) == law,
        "P8 mechanism: the alignment-bit law against one flipped alignment bit",
    )
    control(
        closed_law(specs[name], b_table(t), b_table(t)) == law,
        closed_law(specs[name], b_table(t), a5) == law,
        "P8 B_t design against the B_t SELECT with the A_5 oracle",
    )
    block = "cmap_e1pe18_k0_plus"
    coset_ideals = recorded_members(RUNS["coset_map_ibm_fez"])
    flip_at = min(x for x in labels(specs[block])[0] if x not in (0, 18, pkm.FLIP_INPUT))
    control(
        deviation(closed_law(specs[block], a5, a5), coset_ideals[block]) <= IDEAL_TOLERANCE,
        deviation(closed_law(specs[block], a5, a5, flip_at=flip_at), coset_ideals[block]) <= IDEAL_TOLERANCE,
        "P9b coset block against a one-entry flip",
    )
    good = compiled_item((RUNS["kernel_map_ibm_fez"], 0, False))
    bad = compiled_item((RUNS["kernel_map_ibm_fez"], 0, True))
    control(good["within"] == good["compared"] > 0, bad["within"] == bad["compared"], "P10 arms against swapped arms")
    control(
        all(r["agrees_a5_and_every_t"] for r in tuna_comparison(a5).values()),
        all(r["agrees_a5_and_every_t"] for r in tuna_comparison(a5, flip_record=True).values()),
        "P11 Tuna-17 contrasts against one flipped recorded bin",
    )
    print(f"a5_select_sign_mutation self-test: {controls} controls passed")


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
    result = build_result()
    validate(result)
    text = serialize(result)
    if args.out:
        args.out.write_text(text)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text, f"{args.check} differs from the recomputed record")
        print(f"{args.check} matches")


if __name__ == "__main__":
    main()
