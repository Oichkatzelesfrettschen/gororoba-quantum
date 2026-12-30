# Predictions, second record: general linear subspaces of A_6

Recorded 2026-12-21 UTC after the basis-span results of P1 and before any general-subspace run.

## P7. Largest norm-multiplicative linear subspace of A_6

- Inputs: A_6 from cd_core.py; an orthonormal family a_1..a_k of imaginary elements; the defect
  F = sum over i <= j of || L_{a_i} L_{a_j} + L_{a_j} L_{a_i} + 2 delta_ij I ||_F^2, minimized over the Stiefel
  manifold by gradient descent in float64 from 40 seeded starts per k.
- Prediction: k = 10 (span dimension 11) reaches F below 1e-20 from some start; k = 11 (span dimension 12, the
  Hurwitz-Radon value) stays above 1e-6 at every start, so 11 is the general maximum, not only the basis-span maximum.
- Confidence: 55 percent. The alternative elements of A_n for n >= 4 form a variety whose maximal linear subspaces
  need not be coordinate subspaces.
- Control: the same optimizer reaches F below 1e-20 at k = 9 on A_5 (span 10, attained) and stays above 1e-6 at
  k = 10 on A_5 (span 11 exceeds rho(32) = 10, impossible).
- Against: any start at k = 11 on A_6 with F below 1e-12 (a 12-dimensional subspace exists; follow with an exact
  rational reconstruction), or failure of the positive control at k = 9 on A_5 (the optimizer cannot be trusted).
