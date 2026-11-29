Written 2026-11-29 before the first run of `scripts/a5_scalar_mutation_identifiability.py`. The claims are the
eleven of the owner-supplied identifiability analysis of 2026-11-29 (pool row MATH-300 of the infrastructure
handoff), numbered as in its checklist. Notation follows [the scalar-mutation record](../a5-scalar-mutation/README.md):
A_5 is the 32-dimensional cd_core algebra, x *_t y = (xy + yx)/2 + t (xy - yx)/2, B_t = (R^32, *_t),
L^(t)_x y = x *_t y, J_t = L^(t)_(e_1), G_t = J_t^T J_t, D_t multiplies the real coordinate by t, and i is the
external complex scalar. The twist Q is diag(7/5, 1/5) on (e_2, e_3) and the identity on the other pure units;
x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2). Each line states the predicted outcome, its mechanism and what refutes it.

- I1 (claim 1): for every imaginary unit u = e_i, every pure operand of the producer, and t in {1/2, 2, -3},
  L^(t)_u = t D_t^-1 L_u D_t^-1 and the nullities agree; the twist Q satisfies the congruence for no t at e_1 + e_10.
  Mechanism: for pure u, u *_t (a + v) = a u - B(u, v) + t (uv + B(u, v)). Refuted by one operand and t off the
  congruence, or by the twist on it.
- I2 (claim 2): the characteristic polynomial of J_t is (x^2 + 1)(x^2 + t^2)^15 for t in {1/2, 2, -3, 1}. Mechanism: J_t
  maps e_k to +-e_(1 xor k), fixes the pair <1, e_1> as in A_5 and scales the other 15 pairs by t. Refuted by another
  polynomial. The twist's J has another polynomial at t = 1.
- I3 (claim 3): over Q(i), x_q = 1 + (i/q) e_1 has complex nullity [q^2 = 1] + 15 [q^2 = t^2] in B_t for
  t in {1/2, 1, 2, -3, -1} and q in {1/2, 1, 2, 3, -3}; the owner's four-row table is the subtable t in
  {1/2, 1, 2, -3}, q in {1/2, 1, 2, 3}. Mechanism: L^(t)_(x_q) = I + (i/q) J_t vanishes on the eigenspace of J_t at
  i q. Refuted by any cell off by one.
- I4 (claim 4): for every imaginary unit e_j and t in {1/2, 2, -3, 1}, Tr((J^T J)^k) = 2 + 30 t^(2k) for k = 1 to 4
  with J = L^(t)_(e_j), and Tr(G_t^2)/32 - (Tr(G_t)/32)^2 = (15/256)(1 - t^2)^2. Mechanism: G_t has eigenvalue 1
  twice and t^2 thirty times. Refuted by a mismatch at t = 1/2, 2 or -3. The twist breaks the moment law at e_2.
- I5 (claim 5): with dagger the conjugate transpose, Tr[(L^(t)_(x_q))^dagger L^(t)_(x_q)] = 32 + (2 + 30 t^2)/q^2
  for the t and q of I3. Mechanism: J_t is real and skew, so the cross term (2i/q) Tr(J_t) vanishes and the square
  term is -Tr(J_t^2)/q^2 = Tr(G_t)/q^2. Refuted by a mismatch.
- I6 (claim 6): L^(t)_(e_1 + i e_2)(t e_0 + i e_3) = 0 for t in {1/2, 1, 2, -3}, and t e_0 - i e_3 is not in the
  kernel. Mechanism: if e_1 e_3 = -e_2 and e_2 e_3 = e_1 in cd_core, then u e_3 = i u for u = e_1 + i e_2, so
  u *_t (a + b e_3) = (a + i t b) u. Refuted by a nonzero product; the opposite cd_core sign makes t e_0 - i e_3 the
  kernel vector, and the record then names that vector.
- I7 (claim 7): [e_1, e_1, e_2]_t = (t^2 - 1) e_2 for t in {1/2, 1, 2, -3, 0}. Mechanism: e_1 *_t e_1 = -1 and
  e_1 *_t (e_1 *_t e_2) = t^2 e_1 (e_1 e_2) = -t^2 e_2, whatever the sign of e_1 e_2. Refuted by another value. The
  twist gives -18/25 e_2 at t = 1.
- I8 (claim 8): conj(x *_t y) = conj(x) *_(-t) conj(y) on all 1,024 basis pairs for t in {1/2, 2, -3}, and the README of
  the scalar-mutation record at the merge commit of PR 1057 (36fa79c79) states that conjugation maps B_t onto B_(-t)
  and that the family is classified up to isomorphism by |t|. Refuted by one pair, or by the statement's absence.
- I9 (claim 9): the unit Gram traces of <>_Q at e_1, e_2, e_3 are 32, 776/25 = 31.04 and 824/25 = 32.96. Refuted by
  other traces.
- I10 (claim 10): the 156 bilinear forms on R^32 x R^32 named by ledger row A5-692 (B, the 31 cross-product
  coordinates, and the 124 monomials x_a y_b with a or b in {0, 16}) are linearly independent over Q, so the
  vanishing space of the zero pairs is 32 x 156 = 4,992-dimensional exactly when their span is 868 = 1024 - 156.
  Evidence class: exact rank of the forms here; the lower bound 868 on the span is the modular rank of A5-692,
  inherited and not recomputed. Refuted by a rank other than 156.
- I11 (claim 11): the retained analysis.json of job 01a22041 holds the null-subtracted s124 estimate 4.704785 with
  standard error 0.134095, a residual of 0.704785 from the exact 4 at 5.26 standard errors (two decimals). Evidence
  class: readback of retained JSON. Refuted by other retained values.
