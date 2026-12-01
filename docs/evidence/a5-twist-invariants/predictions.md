# Predictions: Phi at every level and the single-pair invariant J (MATH-306)

Written 2026-11-30 (PST) before the first run of `scripts/a5_twist_invariants.py`. The two leads come from the agy
red team of gororoba-quantum PR 1109 (`docs/archive/reviews/a5-twist-moments/README.md`, "Leads").

## Scratch runs before these predictions

Four float probes ran on the compute workstation before this file (not retained):

- The closed forms of the pair moments M0 to M6 of (e_1, e_2) for a diagonal twist, as polynomials in the 31 weights
  (SymPy). They show a block of three weights and seven quartets, from which a hand argument (AM-GM on each quartet)
  gives that a diagonal definite twist matching some B_t on these seven moments is scalar.
- Least squares over all symmetric Q (float64, scipy): non-diagonal definite twists (eigenvalues in [0.905, 0.951] and
  [0.13, 0.33]) whose seven pair moments match some B_t to a residual of 1e-15. Float evidence only; no exact witness.
- The same with one off-diagonal entry: residuals of 1e-2 to 3e-4, and one semidefinite boundary solution.

These probes concern the pair moments of A5-730, not J. The predictions below concern Phi and J.

## Lead 1: Phi at every level

With n = 2^k, m = n - 1 pure units and Phi the map from a symmetric H on the pure space to the coefficients of
u -> Tr(H A_u A_u^T) (`a5_twist_moments.py`, `phi_row`):

- **R1.** At k = 2 to 6, Phi has no entry between a diagonal pair (c, c) and an off-diagonal pair. The diagonal block is
  J - I (m x m), and the off-diagonal block X is congruent to the identity modulo 2: in row (c, d) the unpaired index
  w = c XOR d puts an entry of odd value on column (c, d), and every other column receives two terms of value +-1.
- **R2.** Hence det(J - I) = (-1)^(m-1) (m - 1) != 0 and det X is odd, so rank Phi = m (m + 1) / 2 at k = 2 to 6
  (6, 28, 120, 496, 2016), checked by fmpz_mat rank. The argument uses only that e_p e_q = +-e_(p XOR q), so it proves
  full rank at every level k >= 2. At k = 1 (m = 1) J - I = 0, and Phi has rank 0.
- **R3 (mutant).** The kernel mutant of A5-729 (structure constants with the top unit set to 0) breaks the parity of
  R1 at k = 2 to 6, and its rank falls below full.

## Lead 2: the invariant J

For a pure unit u and the twisted product with symmetric Q, L_u = L^Q_u, S(u) = Tr(L_u^T L_u) + Tr(L_u^2) and
V(u) = (Tr((L_u^T L_u)^2) - 2)/(n - 2) - ((Tr(L_u^T L_u) - 2)/(n - 2))^2, and J = S(e_1) + S(e_2) + V(e_1)^2 + V(e_2)^2.

- **J1.** At k = 2 to 6, A_(e_i)^2 = -P_(e_i^perp) for every pure basis unit e_i (A_u v the pure part of u v on pure v).
- **J2.** S(u) = (1/2) ||[Q, A_u]||_F^2 for u = e_1, e_2 on every twist of the test set at k = 2 to 6.
- **J3.** At every B_t, J = 0 identically in t (S and V as polynomials in t) at k = 2 to 6.
- **J4.** J > 0 on every non-scalar definite twist of the test set: the twists Q1, Q2, Q3, Q4 of A5-729 and A5-730 at
  k = 5, and at each k = 2 to 6 a non-diagonal definite twist and the two-value twist diag(1 on the units below n/2,
  2 above).
- **J5 (controls).** J = 0 on the scalar twists 2 I and (1/2) I and on the indefinite twist diag(+1 below n/2, -1 above);
  so definiteness is needed. The mutant J_S = S(e_1) + S(e_2) without V vanishes on the definite two-value twist, so V
  is needed.
- **J6 (proof).** S = 0 forces [Q, A_u] = 0, hence Q u in R u and L_u^T L_u = I_2 + Q^2 restricted to u^perp; V(u) is then
  the variance of the n - 2 eigenvalues of Q^2 on u^perp, which vanishes only when Q = t_u I there for a definite Q; the
  units e_1 and e_2 share a nonzero orthogonal complement for n >= 4, so t_1 = t_2 and Q = t I. The record checks J1,
  J2 and the block form of L_u^T L_u at a commuting twist; the deduction is prose.

## Outcome of the first run (2026-11-30, PST)

R1, R2, R3, J1 to J4 and J6 held at every level; J5 held at levels 3 to 6 and failed at level 2.

- The deviation: the two half twists split the units by the top index bit, and at level 2 (n = 4) that bit is the
  bit e_2 flips, so neither half twist commutes with A_(e_2). There J is 4 on the indefinite half twist, the V-free
  J_S is 1 on the two-value twist, and the block form of J6 holds at e_1 only. At level 2 no indefinite twist can zero
  J: S(e_1) = S(e_2) = 0 makes Q commute with both rotations of the three pure units, which forces Q scalar without
  definiteness. The record states the level-2 values as recorded outcomes.
- The kernel mutant ranks are 0, 9, 64, 303 and 1294 at levels 2 to 6 (recorded, not predicted).
