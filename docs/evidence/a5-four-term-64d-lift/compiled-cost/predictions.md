# Predictions: compiled cost of the folded and unfolded (O, +-O) block circuits (MATH-332, second half)

Written 2026-12-06T04:52Z, before any transpile. Exploratory; no QPU, no provider job, no random draw.

## Setting

The toy cases are the four-term block circuits of gororoba_quantum/pathion_four_term_block.py (pft): for a 4 x 4 signed
block B, two data qubits, two selector qubits, H on the selector, one diagonal f(k, n) on four qubits, CX s_i -> d_i, H
on the selector; the selector-00 branch carries B psi / 4. The same construction for an 8 x 8 block M of the 64D lift
(O, +-O) on c + V0 + <32> (row A5-754, PR 1174) uses three data and three selector qubits, the third pair carrying index
bit 5, and its selector-000 branch carries M psi / 8. The fold F = sqrt(2) (H on index bit 5) acts on the third data
qubit, so the folded operator H M H is realized by the unfolded circuit U with H on that data qubit before and after:
circuit V. Cost: transpile to basis {cz, rz, sx, x} at optimization level 3 with no coupling map (no layout or routing
pass, so no seed), counting cz, total size and depth.

## Predictions

- **C0 (correctness, phases included).** For every block, the selector-zero branch of U equals M / 8 and that of V equals
  H M H / 8 entry by entry, and each transpiled circuit equals its source operator exactly, global phase included
  (max entry difference below 1e-9).
- **C1 (folding moves the cost).** V has at least as many cz as U on every block of B12 and C8, (O, O) and (O, -O): the
  fold adds two single-qubit gates and removes no entangling work, because H M H does not split on bit 5 (L5 of the
  record). Counts against: a block where V has fewer cz than U.
- **C2 (folding would save work only on a split).** H M H is not block diagonal on bit 5 for any block; if it were, the
  bit-5 selector qubit could be dropped and the diagonal would act on five qubits. Counts against: a block whose H M H
  is block diagonal on bit 5.
- **C3 (one 8 x 8 circuit against two 4 x 4 circuits).** On every block, U costs more cz than the two pft circuits of its
  32D partners together, since a six-qubit diagonal synthesizes with about 2^6 controlled phases against about 2^4 for a
  four-qubit one. Counts against: a block where U costs at most twice the pft circuit.
- **C4 (determinism).** Two transpiles of the same circuit give identical gate counts.
