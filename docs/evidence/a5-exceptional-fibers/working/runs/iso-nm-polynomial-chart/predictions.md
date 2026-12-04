# Predictions for the polynomial chart of the Iso -> N- local product

Written before `iso_nm_polynomial_chart.py` exists or runs. Read first, and no more: parts L and the statement of
[theorem.md](../iso-nm-induced-map/theorem.md); the signature and hypotheses of the Lean theorem
`pfaffianFourClass_mul_fromBlocks_mul_congr` of gororoba-math; the function names and docstrings of
`weight_slice_fiber_relations.py` (`_derivation_matrix`, `_phase_matrix`, `torus_generators`, `build_slice`); the keys
of `kernel-equivariance-result.json`, whose orbit table gives rank 6 for the nilpotent derivations at N-; and the
A5-415 statement that each G_2 derivation X in original coordinates is skew and solves the equivariance identity with
R = X. No product, power, determinant or series of the six matrices below was computed.

## Why

Part L3 of the theorem gets the chart z(s) = g(s) z_H(psi(s)) from the inverse function theorem, so psi is analytic
and part L6 must carry classes from analytic rings back to algebraic ones. A nilpotent derivation has a polynomial
exponential. With six nilpotent derivations whose tangent vectors span the orbit directions at z_0, the chart map

    Phi(u, t) = E_1(u_1) E_2(u_2) ... E_6(u_6) z_H(t),    E_a(u) = exp(u X_a),

is a polynomial map C^6 x C^9 -> C^15 with invertible Jacobian at the origin. It then induces an isomorphism of
completed local rings by the formal inverse function theorem, which is algebra, and the fiber-cone statement needs
only the flat map O -> O^ of L6. The analytic statement of the theorem keeps its existing argument.

## Setting

D_k is the k-th derivation, counted from 1, of the basis `verify_regularity_independent.DERS` that
`weight_slice_fiber_relations._derivation_matrix(k - 1)` lifts to both halves; `torus_generators` fixes this
count (its d7 is index 6). X = phase M phase^-1 is the matrix in original coordinates. The six motions, as reported
by the owner through a peer session and not checked here before writing:

    X_1 = D1 + D2,  X_2 = D1 - D2,  X_3 = D1 + D12,  X_4 = D2 + D7,  X_5 = D3 + D6,  X_6 = D4 + D9.

## Predictions

- **Q1 (nilpotency).** X_1^2 = 0 and X_2^2 = 0. For a = 3, 4, 5, 6: X_a^3 = 0 and X_a^2 != 0. Falsifier: any other
  pattern. A mismatch is recorded as a deviation; the basis and the count are not changed to obtain a match.
- **Q2 (group identity).** Each X_a is skew. With E_a(u) = I + u X_a + (u^2 / 2) X_a^2, as polynomial identities in
  u: E_a(u) E_a(-u) = I; E_a(u)^T E_a(u) = I; and C(E_a(u) e_k) = E_a(u) C(e_k) E_a(u)^T for the 15 basis
  directions. Expected failures: 0 of 6 x (2 + 15).
- **Q3 (closure ideal).** Each X_a annihilates each of the four generators of the Iso closure ideal
  (`closure_ideals()["Iso"]` of the strata record, in the coordinates of that record): the Lie derivative is the
  zero polynomial, 0 nonzero of 24. So each E_a(u) carries the ideal of Y to itself, with no appeal to reducedness.
- **Q4 (common basepoint).** z_H(0) = z_W(0) on all 15 coordinates.
- **Q5 (Jacobians).** The six vectors X_a z_0 together with the nine directions of the header slice have nonzero
  15 x 15 determinant, and so do the six with the nine normal vectors of the weight slice.
- **Q6 (the reported minor).** The owner reports a Jacobian minor equal to -2 "from the retained tangent columns",
  without naming it. Four candidates are computed and all four values recorded: (a) the 6 x 6 minor of
  [X_a z_0] on the six coordinates that the header slice fixes, in original coordinates; (b) the same minor in
  split coordinates, with the phases removed; (c) the 15 x 15 determinant of Q5 with the header directions; (d)
  the 15 x 15 determinant of Q5 with the weight normals. Prediction: (b) = -2. If no candidate equals -2 the
  record says so and searches no further normalization. Only "nonzero" enters the proof.
- **Q7 (frame binding).** The hypotheses of the Lean theorem, read on T = FH^T C(z_H(t)) FH = [[B, X], [-X^T, D]]
  over the completed local ring: B and D alternating (C is skew); det B a unit (Pf(B_H)(0) != 0); every entry of
  the Schur complement in the maximal ideal (S_FH(0) = 0); and the congruence matrix
  P' = FH^-1 g^T FH, g = E_1(u_1) ... E_6(u_6), equal to the identity at u = 0, so P' = I modulo the maximal ideal.
  Expected: all hold; the first three are values of the A5-743 record and are compared with it.

## Controls

- **K1:** D7, a torus generator, in place of X_1: Q1 fails (no power up to the third vanishes).
- **K2:** the inverse congruence, C(E(u) e_k) against E(-u) C(e_k) E(-u)^T: Q2 fails for every a.
- **K3:** the boost generator in place of X_1: the equivariance identity of Q2 fails at first order.
- **K4:** X_6 replaced by X_1 + X_2 (a dependent sixth column): both determinants of Q5 vanish.
- **K5:** the four generators of the W8 closure ideal in place of Iso in Q3 pass as well if G_2 fixes them; this
  control is informative only, and its outcome is recorded, not predicted.

## Series solve (a control, not a proof input)

Solve Phi(u(s), psi(s)) = z_W(s) for power series u(s), psi(s) modulo degree 4 in s by Newton iteration over Q(i).
Expected: the residual vanishes to that order, the linear part of psi is invertible, and the four closure generators
pulled back to the header slice and composed with psi reduce to zero modulo J0 and degree 4. A truncated solve
cannot prove the chart; it can refute a wrong one.

## Deductions the record will state and not compute

The formal inverse function theorem for a polynomial map with unit Jacobian; that a ring isomorphism carrying one
ideal onto another induces an isomorphism of fiber cones, hence carries relations to relations in every degree;
and flat base change O -> O^. Each is to be searched in Mathlib before a Lean target is stated. The status of
A5-743 does not move in this record.
