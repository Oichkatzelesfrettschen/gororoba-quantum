"""Exploratory: compiled cost of the folded and unfolded (O, +-O) block circuits (MATH-332). See predictions.md."""
import json, sys, time
from pathlib import Path
import numpy as np
WT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(WT / "scripts")); sys.path.insert(0, str(WT / "gororoba_quantum"))
import a5_four_term_64d_lift as rec
import pathion_four_term_block as pft
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import DiagonalGate
from qiskit.quantum_info import Operator

def circuit(m, fold=False):
    d = {4: 2, 8: 3}[len(m)]
    size = 1 << d
    f = [[m[n ^ k][n] for n in range(size)] for k in range(size)]
    for k in range(size):
        for n in range(size):
            if abs(f[k][n]) != 1:
                raise SystemExit("entry not +-1")
    qc = QuantumCircuit(2 * d)
    sel = list(range(d, 2 * d))
    if fold:
        qc.h(d - 1)
    qc.h(sel)
    qc.append(DiagonalGate([float(f[k][n]) for k in range(size) for n in range(size)]), list(range(2 * d)))
    for i in range(d):
        qc.cx(d + i, i)
    qc.h(sel)
    if fold:
        qc.h(d - 1)
    return qc

def cost(qc):
    t = transpile(qc, basis_gates=["cz", "rz", "sx", "x"], optimization_level=3)
    ops = t.count_ops()
    return t, {"cz": int(ops.get("cz", 0)), "size": int(t.size()), "depth": int(t.depth())}

H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
rows = []
t0 = time.time()
for name, terms in pft.OPERANDS.items():
    full32 = rec.operator32(terms)
    a0 = terms[0]
    v0 = rec.span((a0 ^ terms[1], a0 ^ terms[2]))
    w = rec.span((a0 ^ terms[1], a0 ^ terms[2], rec.HALF))
    for lift in ("OpO", "OmO"):
        full = rec.operator(terms, lift)
        for c in rec.cosets(w, rec.DIM):
            m = rec.block(full, [c ^ a0 ^ v for v in w], [c ^ v for v in w])
            b = rec.block(full32, [c ^ a0 ^ v for v in v0], [c ^ v for v in v0])
            M = np.array(m, dtype=float)
            Hd = np.kron(H, np.eye(4))  # H on data bit 2 (index bit 2 is the most significant of n)
            G = Hd @ M @ Hd
            split = bool(np.allclose(G[:4, 4:], 0) and np.allclose(G[4:, :4], 0))
            u, v, p = circuit(m), circuit(m, fold=True), circuit(b)
            ou, ov = Operator(u).data, Operator(v).data
            c0 = max(np.abs(ou[:8, :8] - M / 8).max(), np.abs(ov[:8, :8] - G / 8).max())
            (tu, cu), (tv, cv), (tp, cp) = cost(u), cost(v), cost(p)
            _, cu2 = cost(u)
            exact = max(np.abs(Operator(tu).data - ou).max(), np.abs(Operator(tv).data - ov).max(), np.abs(Operator(tp).data - Operator(p).data).max())
            rows.append({"operand": name, "lift": lift, "coset": c, "c0_branch_err": float(c0), "transpile_err": float(exact),
                         "U": cu, "V": cv, "pft": cp, "HMH_splits": split, "deterministic": cu == cu2})
out = {
    "rows": rows,
    "C0": all(r["c0_branch_err"] < 1e-9 and r["transpile_err"] < 1e-9 for r in rows),
    "C1": all(r["V"]["cz"] >= r["U"]["cz"] for r in rows),
    "C2_no_split": all(not r["HMH_splits"] for r in rows),
    "C3": all(r["U"]["cz"] > 2 * r["pft"]["cz"] for r in rows),
    "C4": all(r["deterministic"] for r in rows),
    "seconds": round(time.time() - t0, 1),
}
Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "rows"}))
from collections import Counter
print(Counter((r["U"]["cz"], r["V"]["cz"], r["pft"]["cz"], r["HMH_splits"]) for r in rows))
