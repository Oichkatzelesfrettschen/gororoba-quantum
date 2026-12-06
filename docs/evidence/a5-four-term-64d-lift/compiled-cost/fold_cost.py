"""Exploratory: compiled cost of the folded and unfolded (O, +-O) block circuits (MATH-332). See predictions.md.

The block construction is that of gororoba_quantum/pathion_four_term_block.py, extended to three data and three selector
qubits for the 8 x 8 blocks of the 64D lifts (O, O) and (O, -O) in scripts/a5_four_term_64d_lift.py. The folded circuit
puts H on the bit-5 data qubit before and after. No coupling map, so the transpiler runs no layout or routing pass.

    "$PYTHON" -B docs/evidence/a5-four-term-64d-lift/compiled-cost/fold_cost.py

with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 set, as for every Qiskit run here.
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import DiagonalGate
from qiskit.quantum_info import Operator

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import a5_four_term_64d_lift as rec  # noqa: E402
import parallel  # noqa: E402

import pathion_four_term_block as pft  # noqa: E402

HADAMARD = np.array([[1, 1], [1, -1]]) / np.sqrt(2)


def circuit(m: list[list[int]], fold: bool = False) -> QuantumCircuit:
    """Data qubits 0..d-1 (index n), selector qubits d..2d-1 (term k); the diagonal index is n + 2^d k."""
    d = {4: 2, 8: 3}[len(m)]
    size = 1 << d
    f = [[m[n ^ k][n] for n in range(size)] for k in range(size)]
    if any(abs(v) != 1 for row in f for v in row):
        raise SystemExit("fold_cost: a block entry is not +-1")
    qc = QuantumCircuit(2 * d)
    selector = list(range(d, 2 * d))
    if fold:
        qc.h(d - 1)
    qc.h(selector)
    qc.append(DiagonalGate([float(f[k][n]) for k in range(size) for n in range(size)]), list(range(2 * d)))
    for i in range(d):
        qc.cx(d + i, i)
    qc.h(selector)
    if fold:
        qc.h(d - 1)
    return qc


def cost(qc: QuantumCircuit) -> tuple[QuantumCircuit, dict[str, int]]:
    t = transpile(qc, basis_gates=["cz", "rz", "sx", "x"], optimization_level=3)
    return t, {"cz": int(t.count_ops().get("cz", 0)), "size": int(t.size()), "depth": int(t.depth())}


def block_row(name: str, terms: tuple[int, ...], lift: str, c: int) -> dict[str, Any]:
    a0 = terms[0]
    v0 = rec.span((a0 ^ terms[1], a0 ^ terms[2]))
    w = rec.span((a0 ^ terms[1], a0 ^ terms[2], rec.HALF))
    m = rec.block(rec.operator(terms, lift), [c ^ a0 ^ v for v in w], [c ^ v for v in w])
    b = rec.block(rec.operator32(terms), [c ^ a0 ^ v for v in v0], [c ^ v for v in v0])
    matrix = np.array(m, dtype=float)
    fold = np.kron(HADAMARD, np.eye(4))
    folded = fold @ matrix @ fold
    unfolded_c, folded_c, partner_c = circuit(m), circuit(m, fold=True), circuit(b)
    ou, ov = Operator(unfolded_c).data, Operator(folded_c).data
    branch_err = max(np.abs(ou[:8, :8] - matrix / 8).max(), np.abs(ov[:8, :8] - folded / 8).max())
    (tu, cu), (tv, cv), (tp, cp) = cost(unfolded_c), cost(folded_c), cost(partner_c)
    _, cu2 = cost(unfolded_c)
    transpile_err = max(
        np.abs(Operator(tu).data - ou).max(),
        np.abs(Operator(tv).data - ov).max(),
        np.abs(Operator(tp).data - Operator(partner_c).data).max(),
    )
    split = bool(np.allclose(folded[:4, 4:], 0) and np.allclose(folded[4:, :4], 0))
    return {
        "operand": name,
        "lift": lift,
        "coset": c,
        "c0_branch_err": float(branch_err),
        "transpile_err": float(transpile_err),
        "U": cu,
        "V": cv,
        "pft": cp,
        "HMH_splits": split,
        "deterministic": cu == cu2,
    }


def block_item(item: tuple[str, tuple[int, ...], str, int]) -> dict[str, Any]:
    return block_row(*item)


def main() -> None:
    start = time.time()
    items = [
        (name, terms, lift, c)
        for name, terms in pft.OPERANDS.items()
        for lift in ("OpO", "OmO")
        for c in rec.cosets(rec.span((terms[0] ^ terms[1], terms[0] ^ terms[2], rec.HALF)), rec.DIM)
    ]
    rows: list[dict[str, Any]] = parallel.ordered_map(block_item, items)
    out = {
        "rows": rows,
        "C0": all(r["c0_branch_err"] < 1e-9 and r["transpile_err"] < 1e-9 for r in rows),
        "C1": all(r["V"]["cz"] >= r["U"]["cz"] for r in rows),
        "C2_no_split": all(not r["HMH_splits"] for r in rows),
        "C3": all(r["U"]["cz"] > 2 * r["pft"]["cz"] for r in rows),
        "C4": all(r["deterministic"] for r in rows),
        "seconds": round(time.time() - start, 1),
    }
    Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}))
    print(Counter((r["U"]["cz"], r["V"]["cz"], r["pft"]["cz"], r["HMH_splits"]) for r in rows))


if __name__ == "__main__":
    main()
