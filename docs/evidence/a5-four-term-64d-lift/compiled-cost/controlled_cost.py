"""Exploratory: compiled cost of the bit-5-controlled (O, 0) block pair (MATH-332). See predictions-controlled.md.

Data qubits 0, 1 carry the coset index n, qubit 2 carries index bit 5 (b), qubits 3, 4 are the selector. The diagonal
index is n + 4 b + 8 k, and the selector-00 branch is diag(B_c, R_c) / 4.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import DiagonalGate
from qiskit.quantum_info import Operator

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import a5_four_term_64d_lift as rec  # noqa: E402
import fold_cost  # noqa: E402
import parallel  # noqa: E402

import pathion_four_term_block as pft  # noqa: E402


def controlled(low: list[list[int]], high: list[list[int]], fold: bool = False) -> QuantumCircuit:
    f = [[[(low, high)[b][n ^ k][n] for n in range(4)] for b in range(2)] for k in range(4)]
    if any(abs(v) != 1 for kk in f for row in kk for v in row):
        raise SystemExit("controlled_cost: a block entry is not +-1")
    qc = QuantumCircuit(5)
    if fold:
        qc.h(2)
    qc.h([3, 4])
    qc.append(DiagonalGate([float(f[k][b][n]) for k in range(4) for b in range(2) for n in range(4)]), list(range(5)))
    qc.cx(3, 0)
    qc.cx(4, 1)
    qc.h([3, 4])
    if fold:
        qc.h(2)
    return qc


def factored(low: list[list[int]]) -> QuantumCircuit:
    """Post hoc: when R_c = -B_c the diagonal is Z on b times the four-qubit diagonal of B_c."""
    qc = QuantumCircuit(5)
    qc.z(2)
    qc.compose(fold_cost.circuit(low), qubits=[0, 1, 3, 4], inplace=True)
    return qc


def row(name: str, terms: tuple[int, ...], c: int) -> dict[str, Any]:
    a0 = terms[0]
    v0 = rec.span((a0 ^ terms[1], a0 ^ terms[2]))
    full = rec.operator(terms, "O0")
    low = rec.block(full, [c ^ a0 ^ v for v in v0], [c ^ v for v in v0])
    high = rec.block(full, [rec.HALF + (c ^ a0 ^ v) for v in v0], [rec.HALF + (c ^ v) for v in v0])
    m = np.zeros((8, 8))
    m[:4, :4], m[4:, 4:] = low, high
    h = np.kron(fold_cost.HADAMARD, np.eye(4))
    u, v = controlled(low, high), controlled(low, high, fold=True)
    ou, ov = Operator(u).data, Operator(v).data
    branch_err = max(np.abs(ou[:8, :8] - m / 4).max(), np.abs(ov[:8, :8] - h @ m @ h / 4).max())
    (tu, cu), (tv, cv), (_, cp) = fold_cost.cost(u), fold_cost.cost(v), fold_cost.cost(fold_cost.circuit(low))
    terr = max(np.abs(Operator(tu).data - ou).max(), np.abs(Operator(tv).data - ov).max())
    minus = bool(np.array_equal(np.array(high), -np.array(low)))
    fac = None
    if minus:
        fq = factored(low)
        require_close = np.abs(Operator(fq).data - ou).max()
        if require_close > 1e-9:
            raise SystemExit("controlled_cost: the factored circuit differs from the controlled one")
        fac = fold_cost.cost(fq)[1]
    kind = "input0" if c == 0 else "term" if c == a0 else "generic"
    return {
        "operand": name,
        "coset": c,
        "kind": kind,
        "high_is_minus_low": minus,
        "factored": fac,
        "c0_branch_err": float(branch_err),
        "transpile_err": float(terr),
        "U": cu,
        "V": cv,
        "pft_low": cp,
    }


def row_item(item: tuple[str, tuple[int, ...], int]) -> dict[str, Any]:
    return row(*item)


def main() -> None:
    start = time.time()
    items = [
        (name, terms, c)
        for name, terms in pft.OPERANDS.items()
        for c in rec.cosets(rec.span((terms[0] ^ terms[1], terms[0] ^ terms[2])), rec.HALF)
    ]
    rows = parallel.ordered_map(row_item, items)
    gen = [r for r in rows if r["kind"] == "generic"]
    spec = [r for r in rows if r["kind"] != "generic"]
    out = {
        "rows": rows,
        "K0": all(r["c0_branch_err"] < 1e-9 and r["transpile_err"] < 1e-9 for r in rows),
        "K1": all(r["U"]["cz"] == r["pft_low"]["cz"] for r in gen),
        "K1_premise_high_is_minus_low_on_generic": all(r["high_is_minus_low"] for r in gen),
        "K2": all(r["U"]["cz"] > r["pft_low"]["cz"] for r in spec),
        "K3": all(r["U"]["cz"] == r["V"]["cz"] for r in rows),
        "post_hoc_factored_equals_pft": all(r["factored"]["cz"] == r["pft_low"]["cz"] for r in gen),
        "seconds": round(time.time() - start, 1),
    }
    Path(__file__).with_name("result-controlled.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}))
    for r in rows:
        print(
            r["operand"], r["coset"], r["kind"], r["high_is_minus_low"], r["U"]["cz"], r["V"]["cz"], r["pft_low"]["cz"]
        )


if __name__ == "__main__":
    main()
