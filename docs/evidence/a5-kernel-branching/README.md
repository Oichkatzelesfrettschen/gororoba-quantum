# Kernel branching in the Cayley-Dickson tower: layered sign width, bond dimension, doubled compression spectra

`result.json` is the output of [`scripts/a5_kernel_branching.py`](../../../scripts/a5_kernel_branching.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors. [predictions.md](predictions.md)
states K1 to K8 and entered git in a commit of its own (7cb8f5403) before the producer;
[predictions-revision.md](predictions-revision.md) records the failure of one control and its two replacements, each
committed before its test (762b44aef, 20be020fc), and K9, the mechanism of statement 4, committed before its test
(eceebdf28). Every decision is exact: integer and rational ranks, kernels and characteristic polynomials in
python-flint, and counts of distinct rows of 0-1 sign tables. No random draw enters.

## Why the record exists

A proposed quantum route maps the branching at a junction of the A_5 strata: along y_0 + s w the kernel of L_(y_0)
splits into directions that persist and directions that leave
([nullity transitions](../a5-nullity-transitions/README.md), statements 3 to 5), and the fraction that persists is a
Born weight on the kernel. The route block-encodes L_y as a combination of signed bit flips
([quantum contracts](../a5-quantum-contracts/README.md)), filters the kernel with a polynomial in L_y^T L_y and reads
normalized traces with one clean qubit. Its phase oracle costs O(n) gates because the sign of e_a e_b needs only a
bounded state per bit pair. The same bounded state bounds the bond dimension of L_y as a tensor chain over the bit
pairs, so at fixed support and fixed polynomial degree a classical contraction computes the same traces exactly, in
time linear in n: with m support terms, B = L_y^T L_y has bond dimension at most (3 m)^2, and a polynomial of degree d
in B at most the sum over j <= d of (3 m)^(2 j). A degree that grows with n, as a shrinking spectral gap would demand,
leaves that bound; whether a quantum filter then wins is not decided here. This record measures both bounds and the
census the branching question reads, and it records the spectral law that the census exposed, with its mechanism.

**Evidence class.** Exact for every computed statement below, on the inputs the loops name. The quantum estimator is
proposed; no circuit is compiled or run. The bounds of statements 1 and 3 and the law of statement 4 for every w are
written arguments; the record checks their consequences at the listed levels and points.

## Conventions

The product is cd_core's, e_a e_b = cd_sign(2^n, a, b) e_(a xor b), and phi_n(a, b) in F_2 is its sign bit. The
interleaved order reads the bit pairs (a_i, b_i) from the top bit down or from bit 0 up; the layered width after a
prefix is the number of distinct subfunctions once the prefix variables are fixed. The bond dimension of an operator
on 2^n coordinates is its rank across the cut between the top t bit pairs of (row, column) and the rest. For an
operand y, K is a rational basis of ker L_y and M_w = (K^T K)^(-1) K^T L_w K is the compression of L_w to that kernel,
similar to the compression in an orthonormal frame. w1 puts the u-th prime on e_u, w2 puts u^2, over every imaginary
unit of the level. h = 2^(n-1) is the doubling unit, J = L_(e_h), and an element is doubly pure when its e_0 and e_h
coordinates vanish.

## Statements

1. **Layered width (K1).** The maximum width of phi_n is 20 top-down and 11 bottom-up at every n = 5 to 11; at the
   boundaries between bit pairs the bottom-up width is 6 from n = 4 on. The closed form of the twist
   ([sign parity](../cd-block-sign-parity/README.md#the-twist-in-closed-form)) bounds the boundary width by 10 at
   every n: after the bits below i, the rest of the sum depends only on (d(a|i), d(b|i), d(a|i + b|i)), which takes five
   values, and on the parity so far.
2. **Mutant (K2).** phi_n + sum a_i b_(n-1-i) has maximum top-down width 26, 64, 144, 406, 619, 1,622 and 2,475 at
   n = 4 to 10. A crossed pairing term breaks the bounded state.
3. **Bond dimension (K3).** Every basis unit e_p has bond dimension at most 3 at every cut, read for all units at
   n = 2 to 8 (value 1 at n = 2, value 2 at n = 3, values 2 and 3 from n = 4 on). By the same closed form with p fixed,
   the state after the low bits is one of (q|i = 0), (q|i = p|i != 0) and (q|i nonzero and different), and r = p xor q
   is fixed bit by bit. The sign is a product of one factor per bit pair, so the sign of the low bits multiplies the low
   tensor factor and adds no state, and the bound holds at every n; a sum of m units has bond dimension at most 3 m. At
   n = 5 to 9 the named points have constant bond dimensions: e_1 + e_10 and e_3 + e_20 5 (e_1 + e_10 also at n = 4),
   gamma_1(1/2) and both ends of gamma_3 6, e_1 + e_10 + e_3 + e_20 8, e_1 + e_10 + 2 (e_20 + e_31) 11.
4. **Doubled compression spectra (K4).** For w1 and w2 the characteristic polynomial of M_w is s(x^2)^2 with s of
   degree k/4, k the kernel dimension, so every eigenvalue of the compression has even multiplicity, and its square has
   k/4 distinct eigenvalues each four times. This holds on all 3,648 nullity-8 points of the four-term family of
   statement 7, on the seven named points of statement 6 in A_5 (k = 8, 8, 8, 4, 12, 16, 16), and on 12 points of A_6:
   e_1 + e_10 (16), e_3 + e_20 (24) and the first point of each nonzero nullity 4 to 40 of statement 8. s for w1 and
   for w2 is squarefree at every one of these points. The square law, without the squarefree part, holds for every
   pure w at every doubly pure y whose nullity is divisible by 4, at A_5 and at every level where the anticommutation
   of statement 9 holds (statement 9).
5. **Controls (K5).** At e_1 + e_10 the characteristic polynomial is no square for L_(w1) built from the mutant sign of
   statement 2 on the true kernel frame, for the integer skew operator ((7 i + 13 j) mod 11) - ((7 j + 13 i) mod 11)
   and for the Vandermonde frame (i + 1)^j of rank 8. The coordinate frame e_0 to e_7 gives (x^2 + 666)^4: it spans the
   octonion subalgebra, where the compression is L_v for the pure octonion part v of w1 and alternativity gives
   L_v^2 = -|v|^2 I (666 = |v|^2). That control was predicted to be no square and failed, which
   [predictions-revision.md](predictions-revision.md) records with the replacement.
6. **Symmetry (K6).** At the seven named points of A_5 the common anticommutant of the compressions of all 31 imaginary
   units is zero, and the commutant has dimension 4 at e_1 + e_10 and gamma_1(1/2), 2 at e_1 + e_10 + 2 (e_20 + e_31)
   and 1 at the others: no quaternion commutant explains the doubling where the commutant is the scalars. The zero
   anticommutant does not exclude a common anticommuting operator for the other 30 units: J_K, the compression of
   e_16, commutes with itself and anticommutes with all the others, and the 30-unit anticommutant has dimension 4, 1,
   2, 4, 1, 1, 1 at the seven points (statement 9).
7. **A_5 census (K7).** Of the 32,480 points e_1 +- e_a +- e_b +- e_c with 1 < a < b < c < 32, the 29,232 without the
   index 16 have nullity 0, 4, 8, 12 and 16 on 15,976, 8,568, 3,648, 1,016 and 24 points, the counts of the retained
   [sign census](../a5-nullity-transitions/sign-census.json), which the script reads and binds by digest, and the 3,248
   with the index 16 have nullity 0, as double purity requires ([strata](../a5-zero-divisor-strata/README.md),
   statement 1).
8. **A_6 census (K8).** The 302,560 points with 1 < a < b < c < 64 have nullity 0, 4, 8, 12, 16, 20, 24, 28, 32, 36
   and 40 on 122,848, 51,448, 61,896, 25,136, 26,872, 6,144, 6,184, 1,856, 72, 72 and 32 points, and each of the 32,480
   points with c < 32 has twice its A_5 nullity, as the doubling (a, 0)(c, d) = (a c, d a) gives: for pure a,
   x a = 0 exactly when a conj(x) = 0, so the right and left kernels of a have one dimension.
9. **Mechanism (K9).** Let J = L_(e_h). J is orthogonal, J^2 = -I, and J L_(e_u) + L_(e_u) J = 0 for every imaginary
   unit u != h: exact at A_5 for all 30 units ([strata](../a5-zero-divisor-strata/README.md), operator identity 1), at
   levels 16, 32 and 64 for the lower half ([nullity transitions](../a5-nullity-transitions/README.md), statement 10),
   and at A_5 and A_6 on every listed kernel by K9 (b) below. For doubly pure y, L_y is a sum of such units, so it
   anticommutes with J and ker L_y is J-stable; J then commutes with the orthogonal projector onto ker L_y, so
   J_K C_u + C_u J_K is the compression of J L_(e_u) + L_(e_u) J, which vanishes, and J_K^2 = -I. Write a pure w as
   w' + w_h e_h. Then C_w = C_(w') + w_h J_K and C_w^2 = C_(w')^2 - w_h^2 I. C_(w') is similar to a skew matrix, so
   C_(w')^2 is diagonalizable with eigenvalues -alpha^2 <= 0, and J_K and C_w preserve each eigenspace. On an eigenspace
   with alpha != 0, C_(w')/alpha and J_K are anticommuting complex structures, so its dimension is divisible by 4, and
   C_w, whose square is -(alpha^2 + w_h^2) there, has eigenvalues +- i (alpha^2 + w_h^2)^(1/2) of even multiplicity.
   On ker C_(w'), whose dimension is then congruent to k modulo 4, C_w = w_h J_K has eigenvalues +- i w_h, each of half
   that dimension. So for k divisible by 4 the characteristic polynomial is s(x^2)^2 for every pure w. Every zero divisor
   of A_5 is doubly pure with nullity 4, 8, 12 or 16 ([strata](../a5-zero-divisor-strata/README.md), statements 1 and
   2), so the law holds on the whole zero-divisor set of A_5 for every pure w. The record checks J-stability, (a)
   J_K^2 = -I, (b) J_K C_u + C_u J_K = 0 for every u != h, (c) C_w^2 = C_(w')^2 - w_h^2 I for w1 and w2, at the seven
   named A_5 points and the twelve A_6 points of statement 4, and (d) the 30-unit anticommutant of statement 6. The
   first-point A_6 cases were read after the prediction, without one.

## Deviations from the predictions

- The exploratory float run quoted in [predictions.md](predictions.md) predicted that the quaternion commutant
  produces the doubled spectrum (Kramers pairs). It failed on 2,256 points with commutant dimension 1 and 864 with
  dimension 2; statement 6 is the exact form of that failure.
- K8 in [predictions.md](predictions.md) gives the A_6 point count as 317,688, which is 8 C(63, 3); the indices 2 to 63
  give 8 C(62, 3) = 302,560, the sum of the predicted tally, so the tally falsifier is unaffected.
- K5 (c) failed as written (statement 5), and its first replacement could not be tested because its frame has rank
  below 8. Both outcomes keep their texts in [predictions-revision.md](predictions-revision.md).
- The first version of statement 6 inferred that no common anticommuting operator explains the doubling. The review
  (record [a5-kernel-branching](../../archive/reviews/a5-kernel-branching/README.md)) found J_K among the 31 units,
  and K9 confirmed the mechanism; statements 6 and 9 replace that inference.

## What the record does not show

- The squarefree part of statement 4 is read at two fixed operands w per point; the square law itself follows for
  every pure w by statement 9, a corollary of the recorded operator identities that the census reached first. The
  anticommutation of statement 9 is checked at levels 16 to 64; at higher levels it is a hypothesis.
- The widths of statement 1 are read to n = 11 and the bond dimensions of the named points to n = 9; only the bounds
  10 and 3 m carry to every n, by their written arguments.
- No literature search on the even multiplicity is recorded; the novelty is a repository statement.

## Replay

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --check docs/evidence/a5-kernel-branching/result.json
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --self-test
```

The full run takes about 110 s with six workers and 2.1 GB at peak on the build host; gate
`core-a5-kernel-branching` replays it and `core-a5-kernel-branching-self-test` runs the controls.
