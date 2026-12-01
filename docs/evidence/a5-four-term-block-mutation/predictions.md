# Predictions: four-term coset blocks under the scalar mutations B_t (MATH-305)

Written 2026-11-30 (PST) before the first run of `scripts/a5_four_term_block_mutation.py`. Pool row MATH-305 comes
from red-team item 9 of [the SELECT sign-mutation review](../../archive/reviews/a5-select-sign-mutation/README.md); the
blocks are those of `gororoba_quantum/pathion_four_term_block.py` (`pft`), and the grid is the one of
[the SELECT sign-mutation record](../a5-select-sign-mutation/README.md) (t in {1/3, 1/2, 2, 3, -1/2, -1, -3}).

## Setting

A block of the two-flat operand O = e_(a_0) + e_(a_1) + e_(a_2) + e_(a_3) on the coset c0 + V0 has the sign table
f[k, n] = sign(e_(a_k) e_(x_n)) and the matrix B[n XOR k, n] = f[k, n]. Under B_t every basis product is
cd_sign(p, q) t^d e_(p XOR q) with d = 0 exactly when p = 0, q = 0 or p = q (A5-726). The B_t design builds the circuit
from the sign table f_t[k, n] = sign of e_(a_k) *_t e_(x_n) and recomputes every arm input (top, kernel, flipped top,
mutated table) from it, as `pft` does for A_5.

Three kinds of coset, since no term a_k is 0:

- **generic**: the input coset holds neither 0 nor a term; every entry has d = 1, so f_t = sign(t) f;
- **input-0**: the input coset is V0 itself (x_0 = 0); column n = 0 has d = 0, so at t < 0 f_t is -f with column 0
  restored, which is a column negation of B relative to a global sign;
- **term**: the input coset is the support a_0 + V0; the entries k = n have d = 0 (e_a e_a = -1), the row y = 0 of
  every selector block, so at t < 0 f_t is -f with row 0 restored.

## Predictions

- **F1.** At every t > 0 of the grid every arm law of every block (2 operands x 8 cosets) equals its A_5 law.
- **F2.** At every t < 0, every arm law of the generic and term cosets equals its A_5 law. A global sign leaves every
  probability; a row negation S_r B_s keeps each bin's modulus and the Gram matrix of B.
- **F3.** At every t < 0 on the input-0 coset, the arms T, D, D2, F, E0, E1 and N keep their A_5 laws (B' = B S with
  the input S psi gives B' S psi = B psi in every selector block), and the cocycle-free arm C, whose table stays all
  +1 while its input becomes the top vector S top of B', moves.
- **F4.** The 15 `ftb_*` members of the parallel-coset records (results/live/2026-11-07T042521.359670Z and
  2026-11-07T042346.084449Z), blocks B12 coset 2 and C8 coset 5, are generic: their recorded ideals equal the A_5 laws
  of `pft` and every arm keeps its law at every t of the grid.
- **F5 (mechanism).** f_t equals sign(t)^d f entry by entry with the degrees above, from the B_t product table of
  `a5_select_sign_mutation.b_table`, on all 16 blocks.
- **F6 (mutant).** Keeping the A_5 top vector as the T input on the input-0 coset at t < 0 (a design that reuses the
  A_5 inputs with the B_t table) moves T, so the invariance of F3 rests on recomputing the inputs.

Caveat written before the run: a block whose top Gram eigenvalue is degenerate has a basis-dependent top vector, so its
T, F, C and N inputs come from the eigensolver's basis; such blocks, if any, are recorded as outcomes, not predictions.

## Outcome of the first run (2026-11-30, PST)

F1, F2, F4 and F5 held. F3 and F6 failed.

- **No arm moves anywhere.** No arm of any of the 16 blocks moves at any t of the grid, the input-0 cosets B12 c0 and
  C8 c0 included.
- **The mechanism, found after the run.** On the input-0 coset, column 0 of B (the input e_0 = 1, whose products are
  the four terms themselves) is orthogonal to the other three columns, and its squared norm is 4. The Gram spectrum is
  (0, 4, 4, 8), so e_0 is an eigenvector of B^T B at 4, below the top eigenvalue 8. The top vector therefore has
  component 0 equal to 0, and the column negation S fixes it. The cocycle-free arm C then keeps its input, and the A_5
  top vector serves the B_t table as well (F6).
- **What the record checks for this mechanism.** The column-0 orthogonality and the zero top component are checked on
  both input-0 cosets. On every block, the C arm moves under a negated component 0 exactly when that component is
  nonzero.
- **Answer to red-team item 9.** Arm C would move only where the top vector has weight on e_0, and no block of these
  two operands has that weight.

## After review (2026-11-30, PST)

The agy red team found the general reason for the failure of F3, and the record now checks it.
- **The general reason.** The column-0 orthogonality follows from the skew-symmetry of right multiplication for every
  pure two-flat operand, so S G S = G. Arm C keeps its law on every input-0 coset, and so does every arm where the top
  eigenvalue is simple.
- **The census.** The record checks this on all 1085 pure two-flat operands of A_5 at t = -1. The Advisor's check
  shows that on the 455 operands with a degenerate top (G = 4 I) an input that S does not fix moves, so the arm inputs
  there depend on the eigensolver's basis.
- **The caveat.** The caveat above promised recorded outcomes for degenerate tops. The grid blocks have none, and the
  record requires that; the census compares laws without that requirement, since S G S = G holds exactly.
