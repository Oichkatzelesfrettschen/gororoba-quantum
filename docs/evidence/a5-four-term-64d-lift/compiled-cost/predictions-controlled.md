# Predictions: compiled cost of the bit-5-controlled (O, 0) block pair (MATH-332, second half, controlled case)

Written 2026-12-06T05:07Z, before any transpile. Exploratory; no random draw, no provider job.

## Setting

On c + V0 + <32>, L_(O, 0) is diag(B_c, R_c): B_c on the low coset and R_c, the right-multiplication table s(x, a) on
the high coset (L1 of the 64D record). The controlled circuit is the pft block circuit with a third data qubit b (index
bit 5) left unshifted by the selector: two selector qubits, H on them, one diagonal f(k, n, b) on five qubits (f = the
B_c table at b = 0 and the R_c table at b = 1), CX s_i -> d_i for i = 0, 1, H on the selector. Its selector-00 branch is
diag(B_c, R_c) / 4. The folded variant adds H on b before and after. Cost as in predictions.md beside this file.

## Predictions

- **K0 (correctness, phases included).** The selector-00 branch equals diag(B_c, R_c) / 4 (and the folded one
  (H x I) diag(B_c, R_c) (H x I) / 4) entry by entry, and every transpiled circuit equals its source operator to 1e-9.
- **K1 (the control is free on generic cosets).** On a generic coset R_c = -B_c, so f(k, n, b) = (-1)^b f(k, n) and
  the diagonal is Z on b times the four-qubit diagonal: the controlled circuit has the cz count of the pft circuit of
  B_c. Counts against: a generic coset where it has more.
- **K2 (the control costs on the input-0 and term cosets).** There R_c differs from -B_c by restored entries (column 0
  on V0, the entries k = n on a_0 + V0), so the diagonal does not factor and the controlled circuit has more cz than the
  pft circuit. Counts against: one such coset where it has no more.
- **K3 (folding moves the cost).** The folded variant has the unfolded cz count on every coset (an identity of the
  realization, recorded for completeness).
