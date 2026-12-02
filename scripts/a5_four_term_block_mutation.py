"""Four-term coset blocks of A_5 under the scalar mutations B_t: the arm laws of the B_t design (MATH-305).

Claim. docs/evidence/a5-four-term-block-mutation/predictions.md states F1 to F6, written before the first run. Every
block of the two two-flat operands of gororoba_quantum/pathion_four_term_block.py (B12 and C8, eight cosets each) is
rebuilt from the sign table of the mutated product e_(a_k) *_t e_(x_n), with every arm input recomputed from that
table, and each arm's outcome law is compared with its A_5 law at every t of the SELECT sign-mutation grid. The coset
kind decides the comparison: on a generic coset the table is sign(t) times A_5's, on the input-0 coset column 0 keeps
its sign at t < 0, and on the term coset the entries k = n keep theirs.

Arithmetic. The products are exact (Fraction, through a5_select_sign_mutation.mutated, which multiplies by the doubling
formula and imports nothing from cd_core); the sign tables are integers. The arm laws are float64 statevector
probabilities of the four-qubit block circuits (Qiskit), as the retained records' ideals are; two laws are equal when
they differ by at most LAW_TOLERANCE in every bin, and the record stores only those comparisons. No random draw enters.
Items (block, t) map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_four_term_block_mutation.py --out PATH
    "$PYTHON" -B -W error scripts/a5_four_term_block_mutation.py --check PATH
    "$PYTHON" -B -W error scripts/a5_four_term_block_mutation.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import a5_select_sign_mutation as ssm  # noqa: E402

import parallel  # noqa: E402
import pathion_four_term_block as pft  # noqa: E402

TS = ssm.TS
RECORDS: dict[str, str] = {
    "parallel_coset_ibm_fez": "results/live/2026-11-07T042521.359670Z",
    "parallel_coset_ibm_kingston": "results/live/2026-11-07T042346.084449Z",
}
RETAINED_BLOCKS = ("B12_c2", "C8_c5")
LAW_TOLERANCE = 1e-9
RECORD_TOLERANCE = 1e-12
BASE_ARMS = {"T", "D", "F", "E0", "E1", "C", "N"}
INPUT0_SPECTRUM = [0, 4, 4, 8]
CENSUS_T = Fraction(-1)
CENSUS_DEGENERATE = (455, 455)
"""Recorded outcome: (operands with a degenerate top Gram eigenvalue, those on which the slot-0/1 probe moves)."""
"""The census of every pure two-flat operand runs at t = -1: the B_t table depends on t only through sign(t) (F5)."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_four_term_block_mutation: {message}")


def all_blocks() -> list[pft.FourBlock]:
    """Every coset of V0 for both operands, named by its least element as pft.select_blocks names them."""
    out = []
    for name, terms in pft.OPERANDS.items():
        base = pft.FourBlock(name, terms, 0)
        v0 = {0, base.u[0], base.u[1], base.u[0] ^ base.u[1]}
        for c0 in sorted({min(c ^ v for v in v0) for c in range(pft.DIM)}):
            out.append(pft.FourBlock(name, terms, c0))
    return out


def kind(block: pft.FourBlock) -> str:
    inputs = {pft.input_label(block, n) for n in range(4)}
    if 0 in inputs:
        return "input0"
    if inputs & set(block.terms):
        return "term"
    return "generic"


def term(block: pft.FourBlock, k: int) -> int:
    u1, u2 = block.u
    return block.terms[0] ^ ((k & 1) * u1) ^ ((k >> 1 & 1) * u2)


def mutated_sign(job: tuple[int, int, Fraction]) -> int:
    """Sign of the coefficient of e_(a XOR x) in e_a *_t e_x, from the exact mutated product."""
    a, x, t = job
    product = ssm.mutated(ssm.unit(a), ssm.unit(x), t)
    support = [r for r, v in enumerate(product) if v]
    require(support == [a ^ x], f"e{a} *_{t} e{x} is not a signed multiple of e{a ^ x}")
    return 1 if product[a ^ x] > 0 else -1


def table_at(block: pft.FourBlock, t: Fraction) -> np.ndarray:
    table = np.zeros((4, 4))
    for k in range(4):
        for n in range(4):
            table[k, n] = mutated_sign((term(block, k), pft.input_label(block, n), t))
    return table


def predicted_table(block: pft.FourBlock, t: Fraction) -> np.ndarray:
    """F5: sign(t)^d times the A_5 table, d = 0 exactly when x_n = 0 or a_k = x_n."""
    base = pft.sign_table(block)
    out = base.copy()
    for k in range(4):
        for n in range(4):
            x = pft.input_label(block, n)
            degree = 0 if x == 0 or x == term(block, k) else 1
            if t < 0 and degree == 1:
                out[k, n] = -out[k, n]
    return out


def mutated_table_of(block: pft.FourBlock, table: np.ndarray) -> np.ndarray:
    """pft.mutated_table for a given sign table: the one entry whose negation moves the top-vector level most."""
    top = pft.top_vector(pft.block_matrix(block, table))
    base = pft.level(pft.block_matrix(block, table), top)
    best, best_gap = table, -1.0
    for k in range(4):
        for n in range(4):
            candidate = table.copy()
            candidate[k, n] = -candidate[k, n]
            gap = abs(pft.level(pft.block_matrix(block, candidate), top) - base)
            if gap > best_gap + pft.ZERO:
                best, best_gap = candidate, gap
    return best


def arm_inputs_of(block: pft.FourBlock, table: np.ndarray) -> dict[str, tuple[np.ndarray | None, np.ndarray]]:
    """pft.arm_inputs for a given sign table (arm -> input vector, the table the arm's circuit carries)."""
    matrix = pft.block_matrix(block, table)
    top = pft.top_vector(matrix)
    return {
        "T": (top, table),
        "D": (pft.kernel_vector(matrix), table),
        "D2": (pft.second_kernel_vector(matrix), table),
        "F": (pft.flipped_top(matrix), table),
        "E0": (np.array([1.0, 0.0, 0.0, 0.0]), table),
        "E1": (np.array([0.0, 1.0, 0.0, 0.0]), table),
        "C": (top, np.ones((4, 4))),
        "N": (top, mutated_table_of(block, table)),
    }


def circuit_law(block: pft.FourBlock, table: np.ndarray, psi: np.ndarray) -> np.ndarray:
    return pft.law(pft.template(block, table).assign_parameters(pft.binding(psi)))


def arm_laws(block: pft.FourBlock, table: np.ndarray) -> dict[str, np.ndarray]:
    return {
        arm: circuit_law(block, own, psi) for arm, (psi, own) in arm_inputs_of(block, table).items() if psi is not None
    }


def equal(first: np.ndarray, second: np.ndarray) -> bool:
    return float(np.max(np.abs(first - second))) <= LAW_TOLERANCE


def top_degenerate(table: np.ndarray, block: pft.FourBlock) -> bool:
    values = np.sort(pft.gram_spectrum(pft.block_matrix(block, table)))
    return bool(abs(values[-1] - values[-2]) < 1e-6)


def gram_integers(block: pft.FourBlock, table: np.ndarray) -> list[int]:
    """Eigenvalues of the integer Gram matrix B^T B, rounded; required integral (each block's are)."""
    values = np.sort(pft.gram_spectrum(pft.block_matrix(block, table)))
    rounded = [round(float(v)) for v in values]
    require(all(abs(v - r) < 1e-9 for v, r in zip(values, rounded, strict=True)), f"{block.tag}: non-integral Gram")
    return rounded


def two_flats() -> list[tuple[int, int, int, int]]:
    """Every pure two-flat operand: four distinct nonzero indices with a_0 ^ a_1 ^ a_2 ^ a_3 = 0, a_0 least."""
    out = []
    for a0 in range(1, pft.DIM):
        for a1 in range(a0 + 1, pft.DIM):
            for a2 in range(a1 + 1, pft.DIM):
                a3 = a0 ^ a1 ^ a2
                if a3 > a2:
                    out.append((a0, a1, a2, a3))
    return out


def census_item(terms: tuple[int, int, int, int]) -> dict[str, Any]:
    """The input-0 coset of one pure two-flat operand at t = -1: column-0 orthogonality, S G S = G, and the arm laws."""
    block = pft.FourBlock("census", terms, 0)
    require(kind(block) == "input0", f"{terms}: the coset of 0 is not the input-0 coset")
    a5_table, table = pft.sign_table(block), table_at(block, CENSUS_T)
    matrix = pft.block_matrix(block, a5_table).astype(int)
    gram = matrix.T @ matrix
    flip = np.diag([-1, 1, 1, 1])
    a5_laws, laws = arm_laws(block, a5_table), arm_laws(block, table)
    values = np.sort(np.linalg.eigvalsh(gram.astype(float)))
    # Decisive check of a degenerate top: an input with weight on slot 0 and slot 1, which S does not fix.
    probe = np.array([1.0, 1.0, 0.0, 0.0]) / np.sqrt(2.0)
    return {
        "column0_orthogonal": all(int(matrix[:, 0] @ matrix[:, n]) == 0 for n in range(1, 4)),
        "gram_commutes_with_s": bool(np.array_equal(flip @ gram @ flip, gram)),
        "same_arms": set(a5_laws) == set(laws),
        "top_simple": bool(values[-1] - values[-2] > 1e-6),
        "moved": sorted(arm for arm in a5_laws if arm in laws and not equal(a5_laws[arm], laws[arm])),
        "probe_moves": not equal(circuit_law(block, a5_table, probe), circuit_law(block, table, probe)),
    }


def census() -> dict[str, Any]:
    operands = two_flats()
    rows = parallel.ordered_map(census_item, operands, min_items=8)
    simple = [r for r in rows if r["top_simple"]]
    degenerate = [r for r in rows if not r["top_simple"]]
    return {
        "operands": len(operands),
        "column0_orthogonal": sum(r["column0_orthogonal"] for r in rows),
        "gram_commutes_with_s": sum(r["gram_commutes_with_s"] for r in rows),
        "same_arms": sum(r["same_arms"] for r in rows),
        "top_simple": len(simple),
        "simple_moved": sum(bool(r["moved"]) for r in simple),
        "degenerate_moved": sum(bool(r["moved"]) for r in degenerate),
        "degenerate_probe_moves": sum(r["probe_moves"] for r in degenerate),
    }


def block_item(job: tuple[str, int, str]) -> dict[str, Any]:
    name, coset, t_text = job
    block = pft.FourBlock(name, pft.OPERANDS[name], coset)
    t = Fraction(t_text)
    a5_table = pft.sign_table(block)
    table = table_at(block, t)
    a5_laws, laws = arm_laws(block, a5_table), arm_laws(block, table)
    require(set(a5_laws) == set(laws), f"{block.tag} at t = {t_text}: the two designs carry different arms")
    moved = sorted(arm for arm in a5_laws if not equal(a5_laws[arm], laws[arm]))
    out: dict[str, Any] = {
        "block": block.tag,
        "kind": kind(block),
        "t": t_text,
        "arms": sorted(a5_laws),
        "moved_arms": moved,
        "table_equals_prediction": bool(np.array_equal(table, predicted_table(block, t))),
        "a5_table_from_product": bool(np.array_equal(table_at(block, Fraction(1)), a5_table)),
        "top_degenerate": top_degenerate(a5_table, block) or top_degenerate(table, block),
        "gram_spectrum": gram_integers(block, a5_table) if kind(block) == "input0" else None,
    }
    # F6: the B_t table with the A_5 top vector as the T input.
    reused = circuit_law(block, table, pft.top_vector(pft.block_matrix(block, a5_table)))
    out["reused_top_moves_t"] = not equal(reused, a5_laws["T"])
    # Mechanism found after the first run: on the input-0 coset column 0 (the input e_0 = 1) is orthogonal to the
    # other columns, so the top vector has component 0 equal to 0 and the column negation S fixes it.
    matrix = pft.block_matrix(block, a5_table).astype(int)
    out["column0_orthogonal"] = all(int(matrix[:, 0] @ matrix[:, n]) == 0 for n in range(1, 4))
    top = pft.top_vector(pft.block_matrix(block, a5_table))
    out["top_component0_zero"] = bool(abs(top[0]) < pft.ZERO)
    flipped = top.copy()
    flipped[0] = -flipped[0]
    out["column_negation_moves_c"] = not equal(
        circuit_law(block, np.ones((4, 4)), flipped), circuit_law(block, np.ones((4, 4)), top)
    )
    return out


def retained_item(record: str) -> dict[str, Any]:
    """F4: the recorded ideals of the ftb_ members against the A_5 laws of pft."""
    data = json.loads((ROOT / record / "record.json").read_text())
    (group,) = data["groups"]
    members = {m["name"]: np.asarray(m["ideal"]) for m in group["members"] if m["name"].startswith("ftb_")}
    reproduced = 0
    for tag in RETAINED_BLOCKS:
        name, coset = tag.split("_c")
        block = pft.FourBlock(name, pft.OPERANDS[name], int(coset))
        for arm, law in arm_laws(block, pft.sign_table(block)).items():
            key = f"ftb_{tag}_{arm}"
            if key in members:
                reproduced += float(np.max(np.abs(members[key] - law))) <= RECORD_TOLERANCE
    return {"members": len(members), "reproduced": reproduced}


def build_result() -> dict[str, Any]:
    jobs = [(b.name, b.coset, ssm.label(t)) for b in all_blocks() for t in TS]
    rows = parallel.ordered_map(block_item, jobs, min_items=8)
    retained = parallel.ordered_map(retained_item, list(RECORDS.values()), min_items=2)
    return {
        "grid": [ssm.label(t) for t in TS],
        "blocks": rows,
        "retained": dict(zip(RECORDS, retained, strict=True)),
        "census_t_minus_1": census(),
    }


def validate(result: dict[str, Any]) -> None:
    require(result["grid"] == [ssm.label(t) for t in TS], "grid differs")
    rows = result["blocks"]
    expected_jobs = [(b.tag, ssm.label(t)) for b in all_blocks() for t in TS]
    require([(r["block"], r["t"]) for r in rows] == expected_jobs, "block and t set differs")
    kinds: dict[str, str] = {}
    arms: dict[str, list[str]] = {}
    for row in rows:
        kinds.setdefault(row["block"], row["kind"])
        require(arms.setdefault(row["block"], row["arms"]) == row["arms"], f"arm set of {row['block']} varies")
        require(BASE_ARMS <= set(row["arms"]), f"{row['block']} lacks a base arm")
        where = f"{row['block']} at t = {row['t']}"
        require(row["a5_table_from_product"], f"F5: A_5 table of {where} differs from the product")
        require(row["table_equals_prediction"], f"F5: B_t table of {where}")
        require(not row["top_degenerate"], f"caveat: degenerate top eigenvalue at {where}")
        # F1 and F2 held. F3 and F6 failed (predictions.md, "Outcome"): no arm moves on the input-0 coset either,
        # because its top vector has component 0 equal to 0, which the column negation leaves.
        require(row["moved_arms"] == [], f"F1 to F3: {where} moves {row['moved_arms']}")
        require(not row["reused_top_moves_t"], f"F6 outcome: the reused top moves T at {where}")
        require(row["column_negation_moves_c"] == (not row["top_component0_zero"]), f"C detector at {where}")
        if row["kind"] == "input0" or row["block"] in ("B12_c3", "C8_c3"):
            require(row["column0_orthogonal"] and row["top_component0_zero"], f"mechanism at {where}")
        if row["kind"] == "input0":
            require(row["gram_spectrum"] == INPUT0_SPECTRUM, f"input-0 Gram spectrum at {where}")
    require(sorted(k for k, v in kinds.items() if v == "input0") == ["B12_c0", "C8_c0"], "input-0 cosets")
    require(sorted(k for k, v in kinds.items() if v == "term") == ["B12_c1", "C8_c1"], "term cosets")
    detectors = {r["block"] for r in rows if r["column_negation_moves_c"]}
    require(len(detectors) == 12, f"slot-0 detector fires on {len(detectors)} blocks, not 12")
    require(set(result["retained"]) == set(RECORDS), "retained record set")
    pop = result["census_t_minus_1"]
    n = pop["operands"]
    require(n == 1085, f"census: {n} pure two-flat operands, not 1085")
    for key in ("column0_orthogonal", "gram_commutes_with_s", "same_arms"):
        require(pop[key] == n, f"census: {key} holds on {pop[key]} of {n}")
    require(pop["simple_moved"] == 0, f"census: {pop['simple_moved']} simple-top operands move an arm")
    degenerate = n - pop["top_simple"]
    # Recorded outcome (Advisor check): on a degenerate top the eigensolver picks the arm inputs, and an input that
    # S does not fix moves under the B_t table, so the degenerate operands carry no structural claim.
    require((degenerate, pop["degenerate_probe_moves"]) == CENSUS_DEGENERATE, f"census: degenerate counts {pop}")
    for tag in RETAINED_BLOCKS:
        require(kinds.get(tag) == "generic", f"F4: {tag} is not generic")
    for key, row in result["retained"].items():
        require(row["members"] == 15 and row["reproduced"] == 15, f"F4: {key} reproduces {row['reproduced']} of 15")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def self_test() -> None:
    controls = 0

    def control(holds: bool, fails: bool, label: str) -> None:
        nonlocal controls
        require(holds, f"self-test: {label} fails on the record input")
        require(not fails, f"self-test: {label} passes on its mutant")
        controls += 1

    zero = next(b for b in all_blocks() if kind(b) == "input0")
    t = Fraction(-1)
    table = table_at(zero, t)
    control(
        np.array_equal(table, predicted_table(zero, t)),
        np.array_equal(table, -pft.sign_table(zero)),
        "input-0 table keeps column 0 against a global sign",
    )
    a5_laws, laws = arm_laws(zero, pft.sign_table(zero)), arm_laws(zero, table)
    top = pft.top_vector(pft.block_matrix(zero, pft.sign_table(zero)))
    moved = top.copy()
    nonzero = int(np.argmax(np.abs(top) > pft.ZERO))
    moved[nonzero] = -moved[nonzero]
    control(
        equal(a5_laws["C"], laws["C"]),
        equal(circuit_law(zero, np.ones((4, 4)), moved), a5_laws["C"]),
        "C kept on the input-0 coset against a negated nonzero component of its input",
    )
    term_block = next(b for b in all_blocks() if kind(b) == "term")
    term_table = table_at(term_block, t)
    control(
        np.array_equal(term_table, predicted_table(term_block, t)),
        np.array_equal(term_table, -pft.sign_table(term_block)),
        "term table keeps the entries k = n against a global sign",
    )
    result = build_result()
    validate(result)
    tampered = json.loads(serialize(result))
    tampered["blocks"][0]["moved_arms"] = ["T"]
    try:
        validate(tampered)
    except SystemExit:
        controls += 1
    else:
        require(False, "self-test: validate accepts a tampered arm list")
    print(f"a5_four_term_block_mutation self-test: {controls} controls passed")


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
