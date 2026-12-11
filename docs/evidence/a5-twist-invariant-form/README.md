# Common invariant forms of the twisted left multiplications

`result.json` is the output of [`scripts/a5_twist_invariant_form.py`](../../../scripts/a5_twist_invariant_form.py)
`--out`; [predictions.md](predictions.md) holds F1 to F5, committed before the producer existed, the outcome of the
first run, the follow-up prediction G1 and the outcome of the review round. Notation follows [the twist-invariant record](../a5-twist-invariants/README.md):
n = 2^k, a twist is a linear map Q of the pure subspace, x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2), Q = t I is B_t,
L^Q_u is left multiplication by u in that product and A_u v is the pure part of uv. Symmetry of Q is not assumed here.

For a twist Q, F(Q) is the space of symmetric n x n matrices M with (L^Q_(e_i))^T M + M L^Q_(e_i) = 0 for every pure
basis unit e_i: the symmetric bilinear forms under which every such left multiplication is skew. G(Q) is the same
space without the symmetry of M.

## Findings-ledger row

- A5-745: F(Q) is R I when Q is scalar and 0 otherwise, at every level k >= 2.

## Statement and proof (prose, every level k >= 2)

**F(Q) is nonzero exactly when Q = t I, and then F(Q) = R I.** Write M = [[a, b^T], [b, D]] on R 1 + the pure space.
For a pure basis unit u, L^Q_u = [[0, -u^T], [u, Q A_u]] (step 2 of the proof of A5-736, which does not use the
symmetry of Q).

1. The scalar block of the equation is 2 b^T u = 0 for every basis unit, so b = 0.
2. The mixed block is then D u = a u for every basis unit, so D = a I.
3. The pure block is then a (Q A_u - A_u Q^T) = 0, using A_u^T = -A_u (step 1 of A5-736). A nonzero M has a != 0, so Q A_u = A_u Q^T.
4. The kernel of A_(e_i) on the pure space is R e_i (basis alternativity, step 1 of A5-736). So
   A_(e_i) Q^T e_i = Q A_(e_i) e_i = 0 puts Q^T e_i on the line of e_i, and Q is diagonal.
5. For diagonal Q = diag(q), step 3 at e_i applied to e_j (j != i) reads q_(i XOR j) = q_j, since
   A_(e_i) e_j = +-e_(i XOR j). Two distinct pure indices j, l are joined by i = j XOR l, so Q = t I.
6. Conversely, at Q = t I (t = 0 included) every L^Q_(e_i) is skew, so I lies in F(Q), and steps 1 and 2 give
   F(Q) = R I.

The proof uses neither positivity of M, nor definiteness of Q, nor symmetry of Q. It is the commutation step of
A5-736 applied at every basis unit, in place of two units and a variance: with all units, definiteness is no longer
needed, and the indefinite half twist on which J(e_1, e_2) vanishes has F = 0.

**Step 4 is a statement about basis units.** For a nonzero pure u the kernel of A_u on the pure space is R u + ker L_u (a
pure v orthogonal to u with A_u v = 0 has uv = 0, and a kernel vector of L_u is pure and orthogonal to u). At a
zero divisor it is larger than a line, so "Q^T fixes the line of every pure u" does not follow from step 3.

## What the record checks, exactly

Python int and Fraction, python-flint `fmpz_mat` ranks of the integer linear systems, levels k = 2 to 5.

- **F1.** dim F(t I) = 1 and I in F(t I) for t = 0, 1/2, 1, 2, -3.
- **F2.** dim F(Q) = 0 at every level for 3 I + T, diag(1 below n/2, 2 above), the indefinite diag(+1, -1) halves,
  and two non-symmetric twists (the shear I + E on (e_2, e_3) and a rotation block on (e_2, e_3)); and at k = 5 for
  Q1 to Q4 and qind of [the twist-moment record](../a5-twist-moments/README.md).
- **F3.** At k = 5, for B_t with s = t^2, the squared coefficient of variation of the eigenvalues of L_(e_1)^T L_(e_1) is
  R(s) = 60 (1 - s)^2 / (2 + 30 s)^2 (the variance of claim 4 of
  [the identifiability record](../a5-scalar-mutation-identifiability/README.md) over the squared mean). The operator
  at t = 3, k = 5 gives 15/289, and R(1/2) = R(9) = 15/289. On six points the record checks
  R(s) = R((1 + 7 s)/(15 s - 7)), an involution of s > 7/15 with the single fixed point s = 1. So R separates B_t
  from B_1 whenever t^2 != 1, is free of the operator's overall scale, and does not identify |t|.
- **F4.** With the kernel mutant of A5-729 and Q = I, dim F = 2 at every level: the check "dim F = 1 at a scalar
  twist" fails when the sign table loses the top unit.
- **F5.** The kernel of A_u on the pure space has dimension 1 at e_1 (every level), 5 at e_1 + e_10 for k = 4 and 9
  for k = 5, each equal to 1 + nullity(L_u).
- **G (recorded; G1 predicted after the first run).** dim G(Q) = dim F(Q) on every twist of the test set except the
  associative members of the scalar family: dim G = 4 at k = 2 for t = 1 (the quaternions) and t = -1 (their
  opposite algebra). At a scalar twist the operators are skew, so G is their commutant, which for the quaternions is
  the four right multiplications.
- **Reciprocal twists (found in review, after the first two runs).** At k = 2, for a unit pure b and mu outside
  {0, 1, -1}, the twist Q = mu b b^T + (1/mu)(I - b b^T) is not scalar, has F(Q) = 0 (proved above), and has G(Q) nonzero: the skew
  matrix [[0, b^T], [-b, mu A_b]] solves the equation, since Q(u x mu b) = u x b when Q is 1/mu on the plane
  orthogonal to b. The record computes dim G = 1 at mu = 2 and mu = -3 at b = e_1, mu = 2 at b = (e_1 + 2 e_2 + 2 e_3)/3, and
  the control diag(2, 1/2, 1/3) outside the family (dim G = 0). At k = 3, 4, 5 the twist
  diag(mu, 1/mu, ..., 1/mu) at mu = 2 has dim G = 0.

## Open

- **Refuted at k = 2: "G(Q) = 0 for every non-scalar Q".** The first version of this record held it as a hypothesis
  on 25 twists; the reciprocal twists above are counterexamples at the quaternion level. Without the symmetry of
  M = [[a, b^T], [c, D]] the scalar and mixed blocks give c = -b and D = a I + A_w with w = Q^T b, and the pure block
  becomes a (Q A_u - A_u Q^T) + A_w Q A_u - A_u Q^T A_w + b u^T - u b^T = 0 for every basis unit u. The b = 0 branch
  is the proof above; the reciprocal twists solve the b != 0 branch at k = 2. Since each A_u is skew, the term
  a (Q A_u - A_u Q^T) is symmetric and the remaining terms are skew, so the two parts vanish separately: a != 0
  forces Q scalar by steps 4 and 5, and every form of a non-scalar twist has a = 0.
- **Hypothesis: G(Q) = F(Q) for every Q at every level k >= 3.** Supported by every twist of the record at k = 3 to
  5, the reciprocal twist included. Falsifier: a twist at k >= 3 with a solution of the b != 0 branch.
- **Hypothesis: G(t I) is larger than R I only at k = 2, t = +-1.** Checked for six values of t (0, 1/2, 1, 2, -3, -1) at k = 2 to 5.

## Scope

- F(Q) concerns one bilinear form shared by all 2^k - 1 basis-unit operators. A single operator L^Q_u of a
  non-scalar twist can still be skew for a form of its own; the statement says nothing about one operator.
- The operators are exact matrices of the twisted product. No circuit, device reading or physical model enters.
- The adjoint identity L_x^T = L_conj(x) and the associator identities that this record relies on are proved in
  gororoba-math (`dot_mul_adjoint`, `toMatrix_mulLeft_neg`, the `Associator` modules) and are not regenerated here.
- The pair moments of A5-730 and their open witness question are a separate matter.
- The outside analyses that prompted the record are checked claim by claim in the
  [verification table](../../archive/reviews/a5-twist-invariant-form/pasted-claims-verification.md); the local
  review round is reconciled in
  [its record](../../archive/reviews/a5-twist-invariant-form/local-review-reconciliation.md). The two prior works
  named in that review are read in the
  [prior-art reading](../../archive/reviews/a5-twist-invariant-form/prior-art-reading.md), and the Advisor round on
  that reading is settled in [its record](../../archive/reviews/a5-twist-invariant-form/advisor-review-1169.md).

## Hermitian forms under a complex twist at k = 3

[scripts/a5_twist_hermitian_form.py](../../../scripts/a5_twist_hermitian_form.py) writes [hermitian.json](hermitian.json); the
prediction is [predictions-hermitian.md](predictions-hermitian.md). For a complex diagonal Q, H(Q) is the space of Hermitian
8 x 8 matrices H with (L^Q_(e_i))^dagger H + H L^Q_(e_i) = 0 for the seven pure basis units. The system has 64 real
unknowns (36 symmetric, 28 antisymmetric entries of H = S + i A), and its rank over Q comes from python-flint.

| Q | unknowns | rank | dim H(Q) | identity invariant |
|---|---|---|---|---|
| I | 64 | 63 | 1 | yes |
| 3 I | 64 | 63 | 1 | yes |
| i I | 64 | 64 | 0 | no |
| (1 + 2 i) I | 64 | 64 | 0 | no |
| diag(i, 1, 1, 1, 1, 1, 1) | 64 | 64 | 0 | no |
| diag(1 + i, 2, 1 - i, 1, 1, 1, 1) | 64 | 64 | 0 | no |

- The result agrees with A5-745 on all six cases when "scalar" reads "real scalar". The non-real scalars i I and
  (1 + 2 i) I give dimension 0, so the scalar half of the criterion needs the real reading in the Hermitian setting.
- Scope: six cases at k = 3, computed in exact integer arithmetic. The record proves no statement about other levels,
  non-diagonal Q or non-Hermitian forms. The prose proof above covers the real symmetric case only.
- Replay: `"$PYTHON" -B -W error scripts/a5_twist_hermitian_form.py --check docs/evidence/a5-twist-invariant-form/hermitian.json`
  (gate `core-a5-twist-hermitian-form`, about 11 seconds); the self-test includes a corrupted operator that must remove
  the kernel at Q = I.

## Reproduce

On a compute host (not the build host), from the repository root:

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_twist_invariant_form.py --check docs/evidence/a5-twist-invariant-form/result.json
"$PYTHON" -B -W error scripts/a5_twist_invariant_form.py --self-test
"$PYTHON" -B -W error -O scripts/a5_twist_invariant_form.py --self-test
```

The first run took 117.5 s of wall time on the compute workstation (32 threads); the self-test runs twelve controls.
