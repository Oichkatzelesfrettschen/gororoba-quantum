# Predictions: common invariant forms of the twisted left multiplications

Written 2026-12-03 (PST) before the producer `scripts/a5_twist_invariant_form.py` exists. No scratch run preceded
this file: the statements below come from a hand derivation, and the collision of F3 from hand arithmetic.

Notation follows [the twist-invariant record](../a5-twist-invariants/README.md): n = 2^k, m = n - 1 pure units, a
twist is a linear map Q of the pure subspace (symmetry is not assumed here),
x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2), L^Q_u is left multiplication by u in that product, and A_u v is the pure
part of uv for pure u, v. For a twist Q, F(Q) is the space of symmetric n x n matrices M with
(L^Q_(e_i))^T M + M L^Q_(e_i) = 0 for every pure basis unit e_i, and G(Q) is the same space without the symmetry of M.

## Derivation the predictions rest on (prose, at every level k >= 2)

Write M = [[a, b^T], [b, D]] on R 1 + pure space. For a pure basis unit u, L^Q_u = [[0, -u^T], [u, Q A_u]].

1. The scalar block of the equation is 2 b^T u = 0 for every basis unit, so b = 0.
2. The mixed block is then D u = a u for every basis unit, so D = a I.
3. The pure block is then a (Q A_u - A_u Q^T) = 0. When M is nonzero, a is nonzero and Q A_u = A_u Q^T.
4. A_(e_i) has kernel R e_i on the pure space (A5-736, step 1), so A_(e_i) Q^T e_i = Q A_(e_i) e_i = 0 puts
   Q^T e_i on the line of e_i: Q is diagonal.
5. For diagonal Q, step 3 at e_i and e_j (j different from i) reads q_(i XOR j) = q_j, and every pair of distinct pure
   basis lines is joined by one such relation, so Q = t I.
6. Conversely Q = t I (t = 0 included) makes every L^Q_(e_i) skew, and steps 1 to 3 leave F(Q) = R I.

Neither positivity of M nor definiteness or symmetry of Q enters.

## Predictions

Levels k = 2, 3, 4, 5 throughout.

- **F1 (scalar twists).** dim F(t I) = 1 for t in {0, 1/2, 1, 2, -3}, and the identity matrix lies in F(t I).
- **F2 (non-scalar twists).** dim F(Q) = 0 for:
  - at every level, the symmetric twists 3 I + T (T the path adjacency matrix), diag(1 below n/2, 2 above) and the
    indefinite diag(+1 below n/2, -1 above);
  - at every level, two non-symmetric twists: the shear I + E_(e_2, e_3) (one off-diagonal entry) and the twist that
    replaces the identity block on (e_2, e_3) by the rotation [[0, -1], [1, 0]];
  - at k = 5, Q1, Q2, Q3, Q4 and the indefinite qind of the twist-moment record.
  The indefinite half twist is the contrast with A5-736: J(e_1, e_2) vanishes on it at k >= 3, and F is predicted
  zero because every basis unit enters.
- **F3 (variance ratio).** With s = t^2, R(s) = 60 (1 - s)^2 / (2 + 30 s)^2 is the squared coefficient of variation
  of the eigenvalues of (L_(e_1))^T L_(e_1) at B_t. R(1/2) = R(9) = 15/289, and the operator at t = 3, k = 5 gives
  15/289. The collision is general: R(s) = R(s') for s' = (1 + 7 s) / (15 s - 7) whenever s > 7/15, an involution
  with the single fixed point s = 1. So R separates B_t from B_1 for every t^2 different from 1 and does not
  identify |t|.
- **F4 (rejecting control).** With the kernel mutant of A5-729 (every structure constant that involves the top unit
  set to 0) and Q = I, dim F >= 2: the matrix unit at the top index solves the equation, so the check "dim F = 1 at
  a scalar twist" fails on the mutant.
- **F5 (zero divisors).** The kernel of A_u on the pure space has dimension 1 + nullity(L_u) for pure u: 1 at every
  basis unit, 5 at e_1 + e_10 for k = 4 and 9 at e_1 + e_10 for k = 5. So step 4 holds at basis units and fails as
  an argument "at every pure u" from k = 4.

## Recorded without a prediction

- dim G(Q) (M not assumed symmetric) on the same test set.

## Falsifiers

- F1 or F2: any dimension other than the stated one.
- F3: an operator value other than 15/289 at t = 3, or a pair (s, s') of the stated family with different R.
- F4: dim F = 1 on the mutant.
- F5: any other kernel dimension.

## Outcome of the first run (2026-12-03, PST)

F1 to F5 held at every level; the run took 117.5 s on the compute workstation.

- dim G(Q) (no prediction) equals dim F(Q) on every twist of the test set except one: G(I) has dimension 4 at k = 2.
- Mutant dimensions (recorded): dim F = dim G = 2 at k = 2 to 5.

## Follow-up prediction, written after the first run and before the second

At a scalar twist every L^Q_(e_i) is skew, so G(t I) is the commutant of the left multiplications. At k = 2 and
t = 1 the algebra is the quaternions, associative, and its commutant is the four right multiplications.

- **G1.** At t = -1 the product is the opposite algebra, associative at k = 2: dim G(-I) = 4 at k = 2 and 1 at
  k = 3, 4, 5, with dim F(-I) = 1 at every level. Falsifier: any other dimension.

## Outcome of the review round (2026-12-03, PST)

- The hypothesis recorded after the second run, G(Q) = 0 for every non-scalar Q, is false at k = 2: for a unit pure
  b and mu outside {0, 1, -1}, Q = mu b b^T + (1/mu)(I - b b^T) has F(Q) = 0 and a nonzero skew form in G(Q). Three
  reviewers found the family independently; the record computes dim G = 1 on three members (section
  `g_reciprocal`) and dim G = 0 for the same twist at k = 3, 4, 5.
- F3 as written above holds at k = 5 only: at level k the ratio is
  2 (2^k - 2)(1 - s)^2 / (2 + (2^k - 2) s)^2. The line "Levels k = 2, 3, 4, 5 throughout" does not apply to F3.
- F5 as written above needs u nonzero.
