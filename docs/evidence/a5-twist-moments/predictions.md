Written 2026-11-30 before the first run of `scripts/a5_twist_moments.py` (pool rows MATH-301 and MATH-302 of the
infrastructure handoff). Notation follows [the scalar-mutation record](../a5-scalar-mutation/README.md), statement 5:
A_5 is the 32-dimensional cd_core algebra, B is the Euclidean form on the 31-dimensional pure subspace P, and for pure
u, v the product is uv = -B(u, v) + A_u v with A_u v pure. A definite twist is a symmetric definite map Q of P and
x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2); Q = t I is B_t. h_Q(u) = Tr((L^Q_u)^T L^Q_u) is the Gram quadratic form on P,
and Phi maps a symmetric H on P (496 coordinates) to the 496 coefficients of the quadratic form u -> Tr(H A_u A_u^T).
The twists of the records are Q1 = diag(7/5, 1/5) on (e_2, e_3) and Q2 = diag(7/5, 1/5) on (e_4, e_5), the identity
elsewhere; Q3 = I + (1/5)(E_23 + E_32) is a non-diagonal definite twist. Each line states the predicted outcome, its
mechanism and what refutes it.

- T1 (Gram form of a twist): h_Q(u) = 2 B(u, u) + Tr(Q^2 A_u A_u^T), coefficient by coefficient, for Q in {Q1, Q2, Q3,
  2 I, (1/2) I}, with h_Q computed from the 32 x 32 matrices L^Q_(e_a) through their Frobenius products. Mechanism:
  L^Q_u sends 1 to u and v to -B(u, v) + Q A_u v. Refuted by one coefficient; the forms with Q in place of Q^2, or
  without the term 2 B(u, u), differ.
- T2 (rank): Phi has rank 496 over Q, so h_Q determines Q^2. Mechanism: the lead of the PR 1081 review, computed there
  and not retained. Mutant: the structure constants of A_5 with every product that involves e_31 set to zero, which
  makes the 31 coordinates H_(31, b) invisible, so its rank is at most 465. Refuted by a rank below 496, or by the
  mutant reaching 496.
- T3 (isotropy forces B_t): Phi(I) is 30 times the coefficients of B, and the preimage of the line of B under Phi is the
  line of I. So an isotropic Gram form (h_Q = c B) forces Q^2 = lambda I, and a definite Q with Q^2 = lambda I is
  +-sqrt(lambda) I, a B_t. Refuted by Phi(I) != 30 B or by a preimage of dimension above 1.
- T4 (one level down): the same rank at dimensions 4, 8 and 16 equals the symmetric dimension 6, 28 and 120. Hypothesis;
  the outcome is recorded either way.
- T5 (mixed moments): for distinct imaginary units u = e_i, v = e_j (465 pairs) the record computes, as exact
  polynomials in t for B_t and as numbers for Q1 and Q2:
  M0 = Tr(L_u^T L_u), M1 = Tr(L_u^T L_v), M2 = Tr(L_u L_v), M3 = Tr(L_u^T L_u L_v^T L_v), M4 = Tr(L_u L_v L_u L_v),
  M5 = Tr(L_u L_u L_v L_v), M6 = Tr(L_u^T L_v L_u^T L_v).
  A moment separates a twist from {B_t} when no real t equals it on every pair (the gcd over pairs of
  M_(B_t) - M_twist has no real root); a single pair witnesses the separation when its own difference has no real root.
  Predicted: M1 = M2 = 0 at every B_t and twist (a left multiplication by a unit is a weighted signed permutation
  k -> i XOR k, and the trace needs i XOR j XOR k = k), so neither separates; M3 = 1 + 2 t^2 + 29 t^4 on every pair at
  B_t; M0 and M3 separate Q1 and Q2. M4, M5, M6 and the single-pair witness counts are recorded either way.

Outcome rule: the record passes only when every firm prediction holds; T4 and the unpredicted parts of T5 are recorded as
computed. A failed prediction stays in this file and the README reports it as the finding.

## Changes after the first run

Recorded 2026-11-30 after the review; the predictions above keep their text, and each change below is a recorded
outcome, not a prediction.

- M0 is compared on all 31 units, since the pairs i < j never put e_31 first.
- The small twist Q4 = diag(11/10) on e_2 joins T5; its outcome (joint separation, no single-pair witness) is recorded.
- The indefinite twist qind = -1 on e_10 joins T1 as the control of the definiteness hypothesis: its Gram form is
  isotropic, as Q^2 = I predicts.
- T1 records, for each map, a pair of units whose Gram coefficients fit no B_t (the corollary of T2 and T3), and none for
  the isotropic maps.
