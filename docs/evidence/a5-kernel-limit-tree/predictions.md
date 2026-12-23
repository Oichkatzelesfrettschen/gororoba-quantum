# Predictions for the kernel-limit tree record

The statements E1 to E7 below enter git in a commit of their own before the producer
`scripts/a5_kernel_limit_tree.py` exists. The producer tests them in exact arithmetic (Python integers, Fraction,
python-flint `fmpz_mat` and `fmpq_mat`, Gaussian rationals as pairs of Fractions); no random draw enters.

## Mechanism under test

For a zero divisor y_0 and a direction w, the Gram operator H(s) = L(s)^T L(s) of L(s) = L_(y_0) + s L_w is a
positive semidefinite operator whose zero space is ker L(s). The limit of ker L(s) as s -> 0 is read order by order on
K = ker L_(y_0), without approaching s = 0:

- first order: C1_w = K^T L_w K (the compression pencil of the
  [nullity-transitions record](../a5-nullity-transitions/README.md), statements 4 to 8); the limit is K ker C1_w
  when C1_w has the generic corank;
- second order, where C1_w = 0: C2_w = K^T L_w X_w with L_(y_0) X_w = -L_w K, and the limit is K ker C2_w.

This is the Kato and Schrieffer-Wolff reduction of degenerate perturbation theory, read on the kernel. The record
certifies each limit independently of the reduction: the s^0 coefficients of the polynomial kernel vectors of L(s) of
degree at most N span a subspace of the limit, and when their span has the dimension of ker L(s_1) at one rational
s_1, it is the limit.

## Exploratory runs before this file

Float runs on the build host on 2026-12-23 UTC (numpy SVD and matrix ranks at tolerance 1e-9, mpmath at 40 digits
for the arcs; no seed) prompted E1 to E7. Their three prediction files were written before their runs and read,
verbatim:

```text
# Exploratory known-answer test: kernel-limit map at e_1 + e_10 (written before the run)
Inputs: y0 = e_1 + e_10 in A_5 (cd_core), the 930 signed two-term directions w = e_i +- e_j (i<j, nonzero imaginary).
Method A (gap-free): K = orthonormal frame of ker L_y0 (dim 8); C_w = K^T L_w K (8x8 skew); limit plane = K ker(C_w).
Method B (direct): nullity of L_{y0+s w} at s = 1e-4 (SVD threshold 1e-9 relative), limit plane = span of its null vectors.
Predictions (retained statements 4, 7, 8 of a5-nullity-transitions):
 P1 rank C_w = 4 for exactly 32 directions; rank 8 or 0 elsewhere (rank values in {0,4,8}... any other rank counts against).
 P2 for those 32, method B reads nullity 4 at s = 1e-4 and its plane equals method A's (projector distance < 1e-3).
 P3 the 32 planes are exactly 6 distinct planes; pair traces tr(P P') take values in {0, 2, 4}, trace 0 on 3 antipodal pairs.
 P4 control: for a rank-8 direction, method B reads nullity 0 at s = 1e-4.
Against: any count other than 32 or 6, any A/B disagreement, a trace outside {0,2,4}.
```

```text
# Predictions written before the second run (exploratory)
## Second order at y0 = e_1 + e_10
Derivation: L(s) = L0 + s Lw is exact; L0 is skew for pure y0, so ker L0^T = ker L0 = span K. With C_w = K^T Lw K = 0
the order-2 solvability condition gives C2 = K^T Lw L0^+ Lw K, and the limit plane is K ker C2.
 Q1 rank C2 = 4 on exactly the 20 directions that read nullity 4 at s = 1e-4, rank 8 on the 200 of nullity 0, rank 0 on the 164 of nullity 8.
 Q2 on the 20, K ker C2 equals the direct kernel at s = 1e-4 (projector distance < 1e-3).
 Q3 every one of the 20 planes lies in the first-order family P = (I + n.E)/2, n a unit vector, E_k = 2 P(+e_k) - I
    (residual < 1e-8); the count of distinct planes among them is not predicted.
Against: any rank or count mismatch in Q1, a disagreement in Q2, a residual above 1e-8 in Q3.
## Prefix multi-controlled-Z form of the sign rows
Claim from recursion (R) and Lemma 1: f_m(y, xi) = f'_{m'}(y) + xi (N(m') + d0(y) + d_{m'}(y)) + alpha (1 + d0(y) + xi),
so f_m is affine plus at most 3 prefix point indicators per level (3(n-1) multi-controlled Z in all).
 R1 the recursive formula equals (1 - cd_sign)/2 on every (m, x) for n = 1..10.
 R2 control: dropping the d_{m'} term mismatches at some (m, x) for every n >= 2.
Against: any mismatch in R1, or R2 passing.
```

```text
# Predictions written before the W8 -> N- arc run (exploratory)
Inputs: the retained 15 x 15 C block of map-wm-qi.sing (via w8_nm_real_limits.c_block), arcs a, b, c and b-tangent of ARCS.
Observable: the singular values of C(s(r)) that vanish at r = 0 (rank 6 at 0, so 9 vanish; 5 stay 0 on a W8 arc, 4 depart),
exponents fitted between r = 1e-3 and 1e-4 at 40 digits; first-order block B1 = K^H (C(s'(0))) K on ker C(z_0), its rank.
 T1 departing exponents: a (1,1,1,1); b (1,1,3,3); c (1,1,3,3); b-tangent (1,1) with 7 staying at zero.
 T2 first-order block rank: a 4, b 2, c 2.
 T3 the exponents do not separate b from c (same multiset), matching the retained refutation that the ten-Pfaffian order
    does not stratify Gamma_0; the limiting 5-planes of b and c differ (projector distance > 0.1).
Against: any exponent multiset or rank other than the predicted one; b and c limit planes equal.
```

Outcomes:

- P1 to P4 held: ranks 514, 384 and 32 at 8, 0 and 4; 32 of 32 planes agree with the direct kernel; 6 planes,
  traces 0, 2 and 4, three antipodal pairs; the rank-8 control reads nullity 0.
- Q1 to Q3 held: (direct nullity, rank C2) is (8, 0) on 164, (0, 8) on 200 and (4, 4) on 20; 20 of 20 agree; the
  20 planes are 2 distinct planes, both first-order planes, residual 1.8e-15 against the family (I + n.E)/2.
- R1 and R2 held: 0 mismatches at n = 1 to 10; the control mismatches on 2^(2n-1) pairs (m, x) at each n.
- T1 and T3 held: departing exponents a (1, 1, 1, 1), b and c (1, 1, 3, 3), b-tangent (1, 1); plane distances b to
  c 0.356 and a to b 0.248.
- T2 failed as first computed: the sesquilinear compression K^H C_1 K read rank 3 on all four arcs, an odd rank that
  a skew form cannot have. The left kernel of the complex skew matrix C(z_0) is K^T, not K^H; with the bilinear form
  K^T C_1 K the ranks read 4, 2, 2, 2 as predicted. The record keeps K^H as a control.
- A further float read with no prediction: L_w annihilates the second-order plane on 4 of the 20 directions and not
  on 16, so most second-order limits are not constant kernels along the line.

## Statements tested by the record

Notation: y_0 = e_1 + e_10 in A_5 (cd_core), K a rational basis of ker L_(y_0), the 930 directions
w = e_i + sigma e_j with 1 <= i < j <= 31 and sigma = +-1, s_1 = 1/7. P(V) is the orthogonal projector onto V.

- **E1 (frame).** L_(y_0) is skew and ker L_(y_0) has dimension 8. Falsifier: another dimension.
- **E2 (first-order census).** rank_Q C1_w is 8 on 514 directions, 0 on 384 and 4 on 32. Falsifier: another rank or
  count.
- **E3 (first-order limits).** On each of the 32, the polynomial-kernel certificate spans K ker C1_w, of dimension 4,
  equal to the nullity of L_(y_0 + s_1 w). The 32 planes are 6 distinct planes; tr P P' takes the values 0, 2 and 4;
  exactly 3 pairs satisfy P + P' = P(ker L_(y_0)). The directions e_9 + e_26 and e_2 + e_17 of statement 3 of the
  nullity-transitions record are among the 32, and their planes form one of the 3 pairs. Falsifier: a certificate
  span other than K ker C1_w, another count, trace or pairing.
- **E4 (second-order census).** On the 384 directions with C1_w = 0, (rank C2_w, nullity of L_(y_0 + s_1 w)) is
  (0, 8) on 164, (8, 0) on 200 and (4, 4) on 20. Falsifier: another pair or count.
- **E5 (second-order limits).** On each of the 20, the certificate spans K ker C2_w. The 20 planes are 2 distinct
  planes, each one of the 6 of E3, and L_w K ker C2_w = 0 on exactly 4 of the 20. Falsifier: a certificate span other
  than K ker C2_w, another count, a plane outside the 6.
- **E6 (prefix form of the sign rows).** With m = (m', alpha) and x = (y, xi) split at the top bit,
  f_m(y, xi) = f_(m')(y) + xi (N(m') + d_0(y) + d_(m')(y)) + alpha (1 + d_0(y) + xi), N = 1 + d_0, holds at every
  (m, x) for n = 1 to 10. Unrolled, f_m is an affine function plus a sum of indicators of prefix points
  [x mod 2^k = p], at most 2 per level k = 1 to n - 1, so at most 2 (n - 1) multi-controlled Z gates on the low
  qubits, with equality exactly for odd m. Dropping d_(m') mismatches on 2^(2n - 1) pairs at each n. This is
  recursion (R) with Lemma 1 of [cd_phase_degree.md](../../notes/cd_phase_degree.md) written as a circuit, not a new
  identity. Falsifier: a mismatch, another indicator maximum or equality set, another control count.
- **E7 (W8 -> N- arcs).** On the retained C(s) of
  [map-wm-qi.sing](../a5-exceptional-fibers/working/runs/w8-induced-slice-map/map-wm-qi.sing) and the arcs a, b, c
  and b-tangent of [w8_nm_real_limits.py](../a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py),
  over Q(i): C(z_0) has rank 6; the generic nullity of C(s(r)) is 5, 5, 5 and 7, certified by polynomial kernel
  vectors and the rank at r = 3/7; the positive valuations of the invariant factors at r = 0 are {1, 1, 1, 1},
  {1, 1, 3, 3}, {1, 1, 3, 3} and {1, 1}; half their sum equals the retained ten-Pfaffian order 2, 4, 4 of a, b, c;
  the bilinear first-order block K^T C_1 K has rank 4, 2, 2, 2; the limit 5-planes of b and c differ, and so do
  those of a and b. The valuations do not separate b from c, as A5-741 records for the ten-Pfaffian order. Falsifier:
  another rank, valuation multiset, order or block rank, or equal limit planes for b and c.
