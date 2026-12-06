# Predictions: phase-referenced readout of the A_5 twist

Written before the first run of `scripts/a5_twist_phase_reference.py`. Notation follows the
[twist-moment record](../a5-twist-moments/README.md): A_5 is the 32-dimensional cd_core algebra, P its 31-dimensional
pure subspace, Q a symmetric map of P, and x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2) the twisted product of
`a5_twist_moments.twisted_product`. The twists are I (`scalar:1`), -I (`scalar:-1`), q1 (diag(7/5, 1/5) on e_2, e_3),
q3 (symmetric off-diagonal 1/5 at e_2, e_3) and qind (-1 on e_10).

## Readout

For a pure unit e_k choose the least a in 1..31 with b = a xor k outside {0, a}, and put x = e_a, y = e_a + e_b. Then
x <>_Q y = -e_0 + sigma Q e_k with sigma = cd_sign(32, a, b), since e_a e_a = -1 is symmetric and e_a e_b = sigma e_k is
antisymmetric. Normalize w = x <>_Q y by S = |w|^2 and read three projection probabilities: p_0 onto e_0 and p_+-
onto (e_0 +- e_l)/sqrt 2. Then p_+ - p_- = -2 sigma Q[l, k] / S and p_0 = 1 / S, so

    Q[l, k] = -(p_+ - p_-) / (2 sigma p_0).

The scalar coefficient -1 is fixed by the product, so it serves as the amplitude reference, and the common
normalization S cancels. One product reads a whole column of Q.

## Predictions

- R1 (recovery): with w computed by `twisted_product` from cd_core, the readout returns every entry Q[l, k] of I, -I,
  q1, q3 and qind exactly: 961 entries per twist, 4,805 in all. Refuted by one mismatch.
- R2 (Gram-blind pair): the Gram quadratic form h_Q(u) = Tr((L^Q_u)^T L^Q_u) on P takes the same value at all 31 pure
  units for I and qind, and at k = 10 the unreferenced coordinate intensities |w_m|^2 / S agree for all 32 m; the
  referenced contrast p_+ - p_- at l = 10 has opposite signs for I and qind. Refuted by a differing Gram value or
  intensity, or by equal contrasts.
- R3 (reference control, must fail): a readout without the e_0 reference, which uses only the coordinate intensities
  of w, assigns I and qind the same column at k = 10, so it cannot recover the sign that R1 recovers. Refuted if the
  intensity-only readout separates them.
- R4 (product control, must fail): the readout applied to the untwisted product (Q = I in `twisted_product`) while
  the expected matrix is qind disagrees at exactly one entry, Q[10, 10]. Refuted by agreement, or by a different
  count, which would mean the readout does not depend on the product.
- R5 (scope): -I is recovered as -I in the fixed cd_core basis; since conjugation maps B_t onto B_(-t) (scalar-mutation
  identifiability record, I8), the recovered sign is a statement about the labelled basis, not an isomorphism
  invariant. The record states this and claims no basis-free sign.

Hardware is out of scope: the record establishes the identity and the controls in exact arithmetic, and a compiled
circuit must derive the product rather than prepare w.
