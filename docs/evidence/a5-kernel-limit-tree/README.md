# Kernel-limit tree at A_5: limits of ker L order by order on the kernel

[result.json](result.json) is the output of [`scripts/a5_kernel_limit_tree.py`](../../../scripts/a5_kernel_limit_tree.py)
`--out`; `--check` recomputes it and compares bytes, and `--self-test` runs seven controls in normal and `-O` modes.
[predictions.md](predictions.md) states E1 to E7 and entered git in a commit of its own (577cb44a0) before the
producer. Ledger rows A5-781 to A5-785 of [the claim ledger](../a5-exceptional-fibers/ledger.tsv) carry the
statements.

**Evidence class.** Every statement is **exact**: Python integers, Fraction and python-flint ranks and kernels,
Gaussian rationals as pairs of rational matrices. The float runs that chose the statements are quoted in
predictions.md and enter no claim. No circuit is compiled or run.

## Mechanism

Along y_0 + s w the Gram operator L(s)^T L(s) of L(s) = L_(y_0) + s L_w is positive semidefinite with zero space
ker L(s). Its limit as s -> 0 is read on K = ker L_(y_0) by the reduction of degenerate perturbation theory (Kato,
Schrieffer-Wolff), without approaching s = 0:

- **First order.** L_(y_0) is skew for a pure y_0, so its left kernel is K^T and the solvability condition at order 1
  is C1_w a = 0 with C1_w = K^T L_w K, the compression pencil of the
  [nullity-transitions record](../a5-nullity-transitions/README.md) (statements 4 to 8). When the corank of C1_w is
  the generic nullity, the limit is K ker C1_w.
- **Second order.** Where C1_w = 0, every kernel vector extends to order 1, with X_w the solution of
  L_(y_0) X_w = -L_w K in the complement of K; the condition at order 2 is C2_w a = 0 with C2_w = K^T L_w X_w. The
  producer computes X_w = -L_(y_0)^T (L_(y_0) L_(y_0)^T + K K^T)^(-1) L_w K and checks L_(y_0) X_w = -L_w K exactly.
  Both forms hold for a linear pencil, as on every line here. A quadratic coefficient A_2 adds K^T A_2 K at order 2,
  so they do not decide a polynomial matrix: diag(J, s^2 J), J = [[0, 1], [-1, 0]], has A_1 = 0 and limit 0 inside
  the 2-dimensional ker A_0 (self-test control). The arcs of E7 are polynomial, and the record reads their limits from
  the certificate, not from these forms.

The tree is the sequence of these orders: a direction leaves it at the first order whose form has the generic
corank.

## Certificate

The limit is certified apart from the reduction. The s^0 coefficients of polynomial kernel vectors of A(s) lie in
the limit of ker A(s), and k polynomial kernel vectors with independent s^0 coefficients are independent over
Q(s), so their span has dimension at most the generic nullity. The nullity of A(s_1) at one rational s_1 bounds the
generic nullity from above. When the span of the s^0 coefficients of the kernel of the block system of degree N
reaches that nullity, it is the limit, and the generic nullity equals it. The producer searches N = 0 to 8.

On the arcs the same certificate fixes the generic nullity g, and the jet kernels give the valuations: the truncated
map on jets modulo r^(N + 1) has complex kernel dimension g (N + 1) + sum of min(v, N + 1) over the positive finite
valuations v of the invariant factors at r = 0, read for N = 0 to 5; the last increment equals g, so no finite
valuation exceeds 5.

## Results

y_0 = e_1 + e_10, directions w = e_i + sigma e_j with 1 <= i < j <= 31 and sigma = +-1, s_1 = 1/7.

- **E1.** L_(y_0) is skew and ker L_(y_0) has dimension 8.
- **E2.** rank C1_w is 8 on 514 directions, 0 on 384 and 4 on 32. On the 514 the nullity at s_1 is 0, so the line
  leaves the zero-divisor locus at first order.
- **E3.** On the 32 the nullity at s_1 is 4 and the certificate (degree 0 on every one) spans K ker C1_w. The 32
  planes are 6 distinct planes, any two of which have tr P P' in {0, 2}, and exactly 3 pairs satisfy P + P' = P(K). The directions
  e_9 + e_26 and e_2 + e_17 of statement 3 of the nullity-transitions record have rank 4, and their planes are one of
  the 3 pairs: the orthogonal limiting planes whose sum is the kernel.
- **E4.** On the 384 with C1_w = 0, (rank C2_w, nullity at s_1) is (0, 8) on 164, (8, 0) on 200 and (4, 4) on 20.
  On the 164 the certificate spans K (degree 0 on 4, 1 on 8 and 2 on 152), so the generic nullity is 8 and the limit
  is the whole kernel; on the 200 the nullity 0 at s_1 bounds the generic nullity to 0. Twenty imaginary units have
  zero compression, and 380 of the 384 are signed pairs of them, the lines of statement 15 of the nullity-transitions
  record. The other 4 are e_1 + e_10, e_2 - e_9, e_17 + e_26 and e_18 - e_25, pairs whose compressions cancel; on
  them, and on no other of the 164, L_w K = 0, so the kernel is constant along the line. The first is y_0 itself.
- **E5.** On the 20 the certificate spans K ker C2_w, at degree 0 on 4 directions and degree 3 on 16. The 20 planes
  are 2 distinct planes, both among the 6 of E3, and they are complementary: P + P' = P(K). L_w annihilates the plane on exactly 4 of the 20, so on 16 the
  kernel moves along the line and only its limit is one of the 6.
- **E6.** With m = (m', alpha), x = (y, xi) split at the top bit and N = 1 + d_0,
  f_m(y, xi) = f_(m')(y) + xi (N(m') + d_0(y) + d_(m')(y)) + alpha (1 + d_0(y) + xi) holds at every (m, x) for
  n = 1 to 10, and so does its unrolled form: an affine function plus the prefix point indicators
  [x mod 2^j = p], where a level k = 2 to n whose low part m mod 2^(k-1) is nonzero adds two of length j = k, and a level
  whose low part is zero and whose bit k - 1 is set adds one of length j = k - 1. At most 2 (n - 1) indicators occur,
  so the sign factor D of L_(e_m) = X^m D is realized by at most 2 (n - 1) multi-controlled Z gates on the low qubits after X conjugations, and for n >= 2 the
  maximum is attained exactly by the odd m. Dropping d_(m') from the recursion mismatches on 2^(2n-1) pairs at each
  n = 1 to 10. This is recursion (R) with Lemma 1 of [cd_phase_degree.md](../../notes/cd_phase_degree.md) written as
  a circuit, not a new identity; the exhaustive check covers n <= 10, the unrolling of (R) gives the identity, the
  indicator count and the odd-m maximum at every n, and the mutant count is measured at n <= 10 alone.
- **E7.** On the retained C(s) of
  [map-wm-qi.sing](../a5-exceptional-fibers/working/runs/w8-induced-slice-map/map-wm-qi.sing) and the arcs of
  [w8_nm_real_limits.py](../a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py) (A5-741), over
  Q(i): the coefficients of C(s(r)) are skew and K^T C(z_0) = 0 for the kernel K of C(z_0), which has rank 6. The generic nullity is 5 on a, b and c and 7 on b-tangent, certified at degrees 1, 3, 2
  and 2. The positive valuations are {1, 1, 1, 1} on a, {1, 1, 3, 3} on b and c and {1, 1} on b-tangent, and half
  their sum is the retained ten-Pfaffian order 2, 4, 4 of a, b, c. The bilinear first-order block K^T C_1 K has
  complex rank 4 on a and 2 on b, c and b-tangent. The limit 5-planes of b and c differ, and so do those of a and b.
  The valuations do not separate b from c, which A5-741 records as reaching C_20 n C_30 and C_30: the invariant-factor orders refine the
  ten-Pfaffian order that A5-741 refutes as a stratification, and the limit plane separates them.

## Deviations from the predictions

- E6 predicted equality of the indicator count with 2 (n - 1) exactly for odd m at every n. At n = 1 the bound is 0
  and m = 0 attains it too; the record states the equality set for n >= 2 and lists both rows at n = 1.
- E3 predicted that tr P P' takes the values 0, 2 and 4 on the planes. The value 4 occurs only for P = P'; on
  distinct planes the values are 0 and 2, which the record now states and checks.
- The first run of the producer applied the dropped-partner mutant to the unrolled form, where it differs from the
  recursion at levels with m' = 0, and its count missed 2^(2n-1) at n = 1. The prediction names the recursion, which
  the record now mutates; the unrolled form is checked as a second identity.

## Controls (`--self-test`)

1. The frame has dimension 8 at e_1 + e_10 and 0 at the invertible e_1 + e_9.
2. The certificate of e_2 + e_17 spans a plane other than that of e_9 + e_26.
3. The recursion and its unrolled form hold on row 11 of A_5, and the dropped-partner recursion fails there.
4. A flipped affine coefficient breaks the unrolled form.
5. The sesquilinear block K^H C_1 K on arc b has complex rank 3, odd, which no complex skew form has; the left kernel
   of a complex skew matrix is K^T.
6. On diag(J, s^2 J) the 2-dimensional ker A_0 meets A_1 = 0, while diag(J, J) has rank 4, so the limit is 0; the
   term K^T A_2 K has rank 2. The forms of a linear pencil do not decide a polynomial matrix.
7. Arc b-flip, which leaves the W8 germ, has nullity 3 at r = 3/7, so its generic nullity is at most 3, not 5.

## Relation to retained records

E1 and the six planes of E3, with their traces and pairing, are statements 4, 5 and 8 of the nullity-transitions
record; E3 adds the certificate and the 514/384/32 census. E4 and E5 extend statement 15, which reads the 380 lines at
two parameters and certifies the 20: the record adds the four cancelling pairs, certificates on the 164 and the
split of the 20 into 4 constant and 16 moving kernels. E6 is (R) with Lemma 1. E7 is new against A5-741: the
valuations, the bilinear block and the separation of b and c by their limit planes.

## Scope and limits

- The tree reads limit planes and valuations. The fiber cone's scheme structure (the nilradical of the E8-bar relation
  ideal, multiplicities) is outside it.
- Real kernels are the same in every scalar mutation B_t (A5-684, A5-685), so these limits are stratum geometry
  shared by the B_t; they do not test the multiplication.
- E2 to E5 cover the 930 signed two-term directions at one W8 point; E7 covers four arcs at one N- basepoint, and
  the iso arc of A5-741 is outside them.
- Open: whether every second-order form C2_w on the 384 lies in the 7-dimensional pencil span (statement 23 of the
  nullity-transitions record shows it for arcs of effective order at most 3), and whether the 164/200/20 split is the
  rank stratification of one quartic Pfaffian on the compression kernel.

## Proposed: a quantum readout of the tree

**Proposed**, with no circuit compiled. E6 gives L_(e_m) as X^m times single-qubit Z gates (the affine part) and at
most 2 (n - 1) prefix multi-controlled Z gates. Hypothesis: a k-term operand has a linear-combination block encoding
of k such terms, poly(n) in size when k is. The first-order limit is the kernel of P_0 L_w P_0, with P_0 the
projector onto ker L_(y_0), read at s = 0 without the vanishing gap of the pencil; the gap that a projector circuit
for P_0 needs is the smallest nonzero singular value of L_(y_0), and neither it, the gap of P_0 L_w P_0 nor the
subnormalization of the encoding has a bound in n here. A swap test on the normalized plane states P/d reads
tr P P' / d^2, at most 1/d, so with d = 2^(n-2) at e_1 + e_10 it needs of order 4^n shots; an overlap readout needs a
probe other than the maximally mixed plane state. At A_5 the whole producer runs in 7.3 s with two workers on one host, so a device
run answers nothing new there. An advantage needs a dimension 2^n beyond classical storage and an operand whose
support spans F_2^n, since a sparse operand splits into coset blocks that classical sampling reads at the same cost.

## Replay

    "$PYTHON" -B -W error scripts/a5_kernel_limit_tree.py --check docs/evidence/a5-kernel-limit-tree/result.json
    "$PYTHON" -B -W error scripts/a5_kernel_limit_tree.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_kernel_limit_tree.py --self-test

Gates `core-a5-kernel-limit-tree` and `core-a5-kernel-limit-tree-self-test` in [ci/gates.json](../../../ci/gates.json)
run them. The record binds the producer, cd_core, the slice script and the arc source by sha256.
