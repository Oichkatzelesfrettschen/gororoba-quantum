# Review brief: every-level compression law, resolved head (gororoba-quantum PR 1390, head fcb3705df)

You review a public mathematics record. You see only this brief: every source you need is inlined below with its
repository-relative path. Write a Markdown report: one numbered finding per defect, each quoting the line it attacks,
the claim it refutes, your reasoning or computation, and a severity (blocking, important, nit). Then list any
structure the record misses, each with its cheapest test.

## Claims to attack, each with its falsifier

1. Statement 9 of the README: for every Cayley-Dickson level n >= 2, every zero divisor y (and y = 0) and every pure w,
   the compression of L_w to ker L_y has characteristic polynomial s(x^2)^2. Falsifier: a gap in the written argument.
2. Statement 6: the 30-unit anticommutant has the dimension of the commutant plus that of the 31-unit anticommutant at
   every point, because conjugation by J_K splits it. Falsifier: a step of the splitting that fails, e.g. conjugation
   by J_K not preserving the 30-unit anticommutant.
3. Statement 11 and K15: the roots of s are -(alpha_j^2 + w_h^2), so a change t of the e_h coefficient gives
   s_t(u) = s_0(u + t^2) and the discriminant depends on w' alone; s is squarefree exactly when every eigenspace of
   C_(w')^2, its kernel included when nonzero, has dimension 4. Falsifier: an eigenspace count or a multiplicity that
   the argument gets wrong, or a shift_check implementation that would pass a wrong shift.
4. K14 (statement 10): the second A_7 box reaches nullity 28, and the record reads the mechanism there. Falsifier: a
   scan range or first-point rule in the code that differs from the README text.
5. validate holds a require for every README number. Falsifier: a README number with no require in the script diff.
6. The research_state claim a5-compression-spectral-law and the pin move to gororoba-math ac1345cd6 state the evidence
   class correctly: published theorems, kernel-checked in part, plus a written step. Falsifier: wording that claims
   more than a written step from cited theorems, or a source the claim calls verified that the repository cannot
   verify.

## docs/evidence/a5-kernel-branching/README.md (current)

# Kernel branching in the Cayley-Dickson tower: layered sign width, bond dimension, doubled compression spectra

`result.json` is the output of [`scripts/a5_kernel_branching.py`](../../../scripts/a5_kernel_branching.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors. [predictions.md](predictions.md)
states K1 to K8 and entered git in a commit of its own (7cb8f5403) before the producer;
[predictions-revision.md](predictions-revision.md) records the failure of one control and its two replacements, each
committed before its test (762b44aef, 20be020fc), K9, the mechanism of statement 4, committed before its test
(eceebdf28), and K10 to K13, which replay that mechanism at every level checked and test squarefreeness for generic w,
committed before their run (3b2e5fa76), and K14, which reads that mechanism in an A_7 box with nullity 4 mod 8,
committed before its run (a4d7dbc3b), and K15, which shifts the e_h coefficient of w, committed before its run
(fd293a983). Every decision is exact: integer and rational ranks, kernels and characteristic polynomials in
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
proposed; no circuit is compiled or run. The bounds of statements 1 and 3, the step from published theorems to the law
of statement 9 and the polynomiality and root arguments of statement 11 are written arguments; the record checks their
consequences at the listed levels and points.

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
   pure w at every zero divisor of every level (statement 9); statement 11 says where the squarefree part holds.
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
   2, 4, 1, 1, 1 at the seven points (statement 9), the commutant's. The equality is forced: conjugation by J_K, an
   involution since J_K^2 = -I, preserves the 30-unit anticommutant and splits it into the operators that anticommute
   with J_K, which form the 31-unit anticommutant, and those that commute with it, onto which X -> J_K X carries the
   commutant. So the 30-unit anticommutant has the dimension of the commutant plus that of the 31-unit anticommutant,
   at every point.
7. **A_5 census (K7).** Of the 32,480 points e_1 +- e_a +- e_b +- e_c with 1 < a < b < c < 32, the 29,232 without the
   index 16 have nullity 0, 4, 8, 12 and 16 on 15,976, 8,568, 3,648, 1,016 and 24 points, the counts of the retained
   [sign census](../a5-nullity-transitions/sign-census.json), which the script reads and binds by digest, and the 3,248
   with the index 16 have nullity 0, as double purity requires ([strata](../a5-zero-divisor-strata/README.md),
   statement 1).
8. **A_6 census (K8).** The 302,560 points with 1 < a < b < c < 64 have nullity 0, 4, 8, 12, 16, 20, 24, 28, 32, 36
   and 40 on 122,848, 51,448, 61,896, 25,136, 26,872, 6,144, 6,184, 1,856, 72, 72 and 32 points, and each of the 32,480
   points with c < 32 has twice its A_5 nullity, as the doubling (a, 0)(c, d) = (a c, d a) gives: for pure a,
   x a = 0 exactly when a conj(x) = 0, so the right and left kernels of a have one dimension.
9. **Mechanism at every level (K9 to K11, K13).** Let h = 2^(n-1), J = L_(e_h) and C_n = span(e_0, e_h). The
   product of `cd_core` is (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)), the product of Biss, Dugger and Isaksen
   ([DDD], arXiv math/0511691, [reading note](../../notes/math-0511691.md)) and of the gororoba-math tower, and in it four
   theorems hold at every level n >= 2:
   (i) J(x, y) = (-conj(y), conj(x)), J^2 = -I, and L_y J = -J L_y for every y orthogonal to C_n ([DDD] Lemma 6.4;
   gororoba-math `rocq/quantum/KernelParity.v`, theorems `turn_pair`, `turn_twice` and `anticommute`);
   (ii) every zero divisor is doubly pure, y_0 = y_h = 0 ([DDD] Lemma 9.5; gororoba-math
   `rocq/open/theories/CDTowerZeroDivisors.v`, theorem `tower_zero_divisor_doubly_pure`);
   (iii) k = dim ker L_y is divisible by 4 ([DDD] Theorem 9.8, reproving Moreno's Corollary 1.17;
   `KernelParity.v`, theorem `kernel_codimension`);
   (iv) L_x^T = L_(conj x), so L_v is skew for pure v ([DDD] Lemma 3.4; gororoba-math
   `lean/GororobaMath/CayleyDickson/LeftMulMatrix.lean`, theorem `CayleyDickson.Tower.toMatrix_mulLeft_star`, claims-ledger row
   gororoba-open:C-414, status proved).
   The gororoba-math files are cited at commit ac1345cd6, on which rocq.yml passed, with sha256
   13897d47cd3ec1fcec2703c35ec6bc9206fa4ce7dcddc6d363110374acfc0687 (KernelParity.v),
   c3a115f28fbd7addc28d1204a6361a6c14b63a89d16e3891d5585d396df4a989 (CDTowerZeroDivisors.v) and
   b7666f1a49de9adabbb012d554134f8986beb361c4150f3fee2e7f260d1335fc (LeftMulMatrix.lean); `ci/gororoba_math.pin` names
   that commit, and claim `a5-compression-spectral-law` of [research_state.json](../../state/research_state.json) pins
   KernelParity.v, which `gororoba_quantum/math_sources.py` verifies.
   For a zero divisor y, (ii) and (i) make ker L_y J-stable. J is orthogonal, so it commutes with the orthogonal
   projector onto ker L_y, and J_K C_u + C_u J_K is the compression of J L_(e_u) + L_(e_u) J, which vanishes for every
   imaginary unit u != h, while J_K^2 = -I. Write a pure w as w' + w_h e_h. Then C_w = C_(w') + w_h J_K and
   C_w^2 = C_(w')^2 - w_h^2 I. By (iv), C_(w') is similar to a skew matrix, so C_(w')^2 is diagonalizable with
   eigenvalues -alpha^2 <= 0, and J_K and C_w preserve each eigenspace. On an eigenspace with alpha != 0, C_(w')/alpha
   and J_K are anticommuting complex structures, so its dimension is divisible by 4, and C_w, whose square is
   -(alpha^2 + w_h^2) there, has eigenvalues +- i (alpha^2 + w_h^2)^(1/2) of even multiplicity. On ker C_(w'), whose
   dimension is then congruent to k modulo 4 and so divisible by 4 by (iii), C_w = w_h J_K has eigenvalues +- i w_h,
   each with half that dimension. **Hence for every n >= 2, every zero divisor y of A_n and every pure w, the
   compression of L_w to ker L_y has characteristic polynomial s(x^2)^2.** The same argument covers y = 0, where
   ker L_y = A_n, k = 2^n and the law holds for L_w itself. Theorems (i) to (iv) are published and kernel-checked; the
   step from them to the law is a written argument.
   The record replays the theorems under its own implementation. K10: at n = 2 to 11 the table of `cd_sign` equals the
   table built from the doubling rule alone, S_n = [[S, S^T], [S G, -S^T G]] with G = diag(1, -1, ..., -1), and on it
   every L_(e_u), u != 0, is skew, conjugation reverses every product of units, and J anticommutes with every L_(e_u),
   u not in {0, h}. These are statements about basis units, so at each checked level they are (i) and (iv) themselves.
   K9 and K11: J-stability, (a) J_K^2 = -I, (b) J_K C_u + C_u J_K = 0 for every u != h, (c) C_w^2 = C_(w')^2 - w_h^2 I
   for w1 and w2, and the characteristic polynomial (x^2 + 1)^(k/2) of J_K (K13, which (a) forces, since x^2 + 1 is
   irreducible over Q) hold at the seven named A_5 points, the twelve A_6 points of statement 4 and the fifteen A_7
   points of statement 10; (d) the 30-unit anticommutant of
   statement 6. The first-point A_6 cases were read after their prediction, without one.
10. **A fresh level (K11).** In A_7 (h = 64), over the 14,848 points e_1 +- e_2 +- e_b +- e_c with 2 < b < 32 and
   64 <= c < 128, the 232 points with c = 64 have nullity 0, as (ii) requires, and the others have nullity 0, 8, 16, 24,
   32 and 48 on 9,784, 192, 2,784, 320, 1,056 and 480 points, each divisible by 4, as (iii) requires. e_1 + e_10 and
   e_3 + e_20 have nullity 32 and 48, twice their A_6 values, by the doubling of statement 8. At those two points and
   at the first point of each nonzero nullity, +e1 +e2 +e25 +e81 (8), +e1 +e2 +e9 +e66 (16), +e1 +e2 +e17 +e66 (24),
   +e1 +e2 +e11 +e68 (32) and +e1 +e2 +e19 +e68 (48), every check of statement 9 holds and the characteristic
   polynomial is s(x^2)^2 for w1 and w2; s is squarefree at all seven, read without a prediction. Every nullity of
   this box is divisible by 8, but A_7 does not force that. Over the 4,096 points with 32 < b < 41 and 64 <= c < 128
   (K14), the 64 with c = 64 have nullity 0. The others have nullity 0, 8, 16, 24, 28, 32, 40, 48 and 56 on 1,696, 448,
   400, 448, 144, 192, 176, 240 and 288 points. At the first point of each nonzero nullity, among them +e1 +e2 +e33
   +e66 at nullity 28, every check of statement 9 holds and the characteristic polynomial is s(x^2)^2 for w1 and w2,
   with s squarefree, again read without a prediction.
11. **Squarefree for generic w, not for every w (K12, K13, K15).** The characteristic polynomial is q(x^2) with q = s^2 monic,
   and the coefficients of the monic square root of a monic polynomial are polynomials in its coefficients, so the
   coefficients of s, and the discriminant D_y(w) of s, are polynomials in the coordinates of w. One w with s
   squarefree therefore makes s squarefree for every w off the proper algebraic hypersurface D_y = 0. At every
   four-term point of A_5 with nonzero nullity such a w exists: s has degree 1 at nullity 4, and s is squarefree for w1
   and for w2 at all 3,648 nullity-8 points (statement 4) and at all 1,016 nullity-12 and 24 nullity-16 points (K12).
   The hypersurface is not empty: at w = e_h the compression is J_K, and J_K^2 = -I forces the characteristic
   polynomial (x^2 + 1)^(k/2), which K13 replays as one line of evidence with K9 (a), so s = (t + 1)^(k/4) has a
   repeated root whenever k >= 8. The argument of statement 9 also places the hypersurface. The roots of s are
   -(alpha_j^2 + w_h^2), one for each eigenvalue -alpha_j^2 of C_(w')^2, with multiplicity a quarter of its eigenspace
   dimension, so a change of w_h moves every root by the same amount and D_y depends on w' alone: s is squarefree
   exactly when every eigenspace of C_(w')^2, its kernel included when nonzero, has dimension 4. K15 replays the
   shift: at the seven named A_5 points and at +e1 +e2 +e33 +e66 of A_7, for w1 and w2 and the e_h coefficient t in
   {0, 1, 7, w_h}, s_t(u) = s_0(u + t^2) over Q, and the squarefree flag is the same for every t; the same check on
   e_15 in place of e_16 fails at e_1 + e_10 (self-test). Squarefreeness holds for generic w and fails for some w at
   every zero divisor of nullity at least 8.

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
- K10 to K15 held as written. K14 was written after an exploratory tally of its box, whose counts it quotes as no test
  of itself, and K15 after a reviewer's derivation and before any run ([predictions-revision.md](predictions-revision.md),
  fifth and sixth revisions). Both came from the review of this extension
  ([record](../../archive/reviews/a5-doubling-unit-every-level/README.md)).

## What the record does not show

- Squarefreeness for generic w (statement 11) is shown at the four-term points of A_5 and at the named and first
  points of statements 4 and 10; whether D_y vanishes identically at some other zero divisor is open.
- Why every nullity of the box of statement 10 with 2 < b < 32 is divisible by 8 is open; the box with 32 < b < 41
  reaches 28.
- `math_sources.py` reads only `rocq/quantum` of gororoba-math, so CDTowerZeroDivisors.v and LeftMulMatrix.lean are
  cited by path, sha256 and commit alone.
- The step from theorems (i) to (iv) to the law of statement 9 is a written argument; a kernel-checked form would
  extend `KernelParity.v` in gororoba-math.
- The widths of statement 1 are read to n = 11 and the bond dimensions of the named points to n = 9; only the bounds
  10 and 3 m carry to every n, by their written arguments.
- Theorems (i) to (iii) are published ([DDD]; Moreno's Corollary 1.17) and kernel-checked in gororoba-math. The
  repository's reading notes of [DDD], of the eigentheory paper (arXiv 0905.2987, [note](../../notes/0905.2987.md)) and
  of Moreno's paper (arXiv q-alg/9710013, [note](../../notes/papers/q-alg-9710013.md)) state no law for the
  compression of L_w to ker L_y; the nearest statement is Proposition 3.20 of the eigentheory paper (every eigenspace of
  L_a^T L_a has dimension divisible by 4). The novelty of statements 9 and 11 is bounded by those three sources.

## Replay

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --check docs/evidence/a5-kernel-branching/result.json
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --self-test
```

The full run takes about 140 s with six workers and 2.1 GB at peak on the build host; gate
`core-a5-kernel-branching` replays it and `core-a5-kernel-branching-self-test` runs the controls.


## docs/evidence/a5-kernel-branching/predictions-revision.md, fifth and sixth revisions (each committed before its run)

## Fifth revision: an A_7 box with k = 4 mod 8, written before its test

The review of the fourth revision (agy, gemini-4-neon-low) noted that every nullity of the K11 scan is divisible by 8.
An exploratory run then tallied the box e_1 +- e_2 +- e_b +- e_c with 32 < b < 41 and 64 < c < 128 and found the
nullities 0, 8, 16, 24, 28, 32, 40, 48 and 56 on 1,696, 448, 400, 448, 144, 192, 176, 240 and 288 points, so the
8-divisibility belongs to the K11 box. Those counts were read before this prediction and count as no test of it. The
spectra of this box have not been computed.

- **K14.** Over the 4,096 points e_1 +- e_2 +- e_b +- e_c with 32 < b < 41 and 64 <= c < 128 of A_7: (a) the 64 points with
  c = 64 have nullity 0; (b) at the first point of each nonzero nullity in enumeration order, including nullity 28, where
  k = 4 mod 8, ker L_y is J-stable, J_K^2 = -I, J_K anticommutes with every unit compression other than e_64,
  C_w^2 = C_(w')^2 - w_64^2 I, the compression of L_(e_64) has characteristic polynomial (x^2 + 1)^(k/2), and the
  characteristic polynomial is s(x^2)^2 for w1 and w2. Falsifier: any failure of (a) or (b).

## Sixth revision: the squarefree locus is a cylinder over w_h, written before its test

The review of the fifth revision (agy, claude-sonnet-5-5-high) derived from the argument of statement 9 that the roots
of s are -(alpha_j^2 + w_h^2), where alpha_j^2 runs over the eigenvalues -alpha_j^2 of C_(w')^2 and w' is w without its
e_h term. A change of w_h then shifts every root by the same amount, so the discriminant D_y(w) depends on w' alone,
and s is squarefree exactly when every eigenspace of C_(w')^2 has dimension 4 (the kernel 0 or 4). No run has tested
this.

- **K15.** At the seven named points of A_5 and at +e1 +e2 +e33 +e66 of A_7 (nullity 28), for w in {w1, w2} and t in
  {0, 1, 7, w_h}, where w_h is the e_h coefficient of w and w_t = w' + t e_h: the characteristic polynomial of the
  compression of L_(w_t) is s_t(x^2)^2 with s_t(u) = s_0(u + t^2) as polynomials over Q, and s_t is squarefree for all
  four t or for none. Falsifier: a pair (point, w) at which some s_t differs from s_0(u + t^2) or the squarefree flag
  changes with t.


## git diff origin/main...HEAD -- scripts/a5_kernel_branching.py

```diff
diff --git a/scripts/a5_kernel_branching.py b/scripts/a5_kernel_branching.py
index d6d240544..3eb58863b 100644
--- a/scripts/a5_kernel_branching.py
+++ b/scripts/a5_kernel_branching.py
@@ -6,7 +6,10 @@ crossed pairing term does not (K2); left multiplications of basis units and of n
 operator-Schmidt rank across bit cuts (K3); the compression of a fixed operand L_w to a kernel ker L_y has a
 characteristic polynomial s(x^2)^2, so every eigenvalue has even multiplicity (K4), which three controls lack (K5) and
 which neither a common anticommuting operator nor the commutant explains (K6); the four-term censuses of A_5 and A_6
-give the counts of K7 and K8.
+give the counts of K7 and K8. predictions-revision.md adds K9, the doubling-unit mechanism, and K10 to K13: the
+doubling rule and the basis identities at levels 2 to 11, the mechanism in A_7, squarefreeness at every nullity-12 and
+nullity-16 point of A_5 and the doubling-unit compression (x^2 + 1)^(k/2); K14 reads the mechanism in a second A_7
+box, where nullity 28 occurs; K15 shifts the e_h coefficient of w and reads the roots of s move together.
 
 Arithmetic. Python integers and python-flint fmpz_mat, fmpq_mat and fmpq_poly: every rank, kernel, characteristic
 polynomial and factorization is exact. The layered widths count distinct rows of uint8 sign tables with numpy, an exact
@@ -62,6 +65,33 @@ NAMED_COMMUTANT: dict[str, int] = {name: c for name, c in zip(NAMED, (4, 1, 2, 4
 NAMED_ANTICOMMUTANT_30: dict[str, int] = {name: a for name, a in zip(NAMED, (4, 1, 2, 4, 1, 1, 1), strict=True)}
 NAMED_BOND: dict[str, int] = {name: b for name, b in zip(NAMED, (5, 8, 11, 6, 5, 6, 6), strict=True)}
 MUTANT_WIDTHS = (26, 64, 144, 406, 619, 1622, 2475)
+A7_B = tuple(range(3, 32))
+"""The A_7 scan of K11: e_1 +- e_2 +- e_b +- e_c with b in A7_B and 64 <= c < 128."""
+A7_NAMED_NULLITY = {"e1+e10": 32, "e3+e20": 48}
+A7_TALLY = {0: 9784, 8: 192, 16: 2784, 24: 320, 32: 1056, 48: 480}
+A7_WIDE_B = tuple(range(33, 41))
+"""The A_7 box of K14: e_1 +- e_2 +- e_b +- e_c with b in A7_WIDE_B and 64 <= c < 128; it reaches nullity 28."""
+A7_WIDE_TALLY = {0: 1696, 8: 448, 16: 400, 24: 448, 28: 144, 32: 192, 40: 176, 48: 240, 56: 288}
+A7_FIRST = {
+    8: "+1e1 +1e2 +1e25 +1e81",
+    16: "+1e1 +1e2 +1e9 +1e66",
+    24: "+1e1 +1e2 +1e17 +1e66",
+    32: "+1e1 +1e2 +1e11 +1e68",
+    48: "+1e1 +1e2 +1e19 +1e68",
+}
+A7_WIDE_FIRST = {
+    8: "+1e1 +1e2 +1e35 +1e83",
+    16: "+1e1 +1e2 +1e33 +1e73",
+    24: "+1e1 +1e2 +1e33 +1e81",
+    28: "+1e1 +1e2 +1e33 +1e66",
+    32: "+1e1 +1e2 +1e35 +1e81",
+    40: "+1e1 +1e2 +1e35 +1e73",
+    48: "+1e1 +1e2 +1e35 +1e116",
+    56: "+1e1 +1e2 +1e35 +1e68",
+}
+W_H_SHIFTS = (0, 1, 7)
+"""The e_h coefficients of K15 besides the coefficient of w itself; 0 comes first and gives s_0."""
+BASIS_IDENTITIES = ("doubling_rule", "unit_skew", "conjugation_reverses", "doubling_unit_anticommutes")
 A5_TALLY = {0: 15976, 4: 8568, 8: 3648, 12: 1016, 16: 24}
 SIGN_CENSUS = "docs/evidence/a5-nullity-transitions/sign-census.json"
 UNIT_BOND_VALUES = {2: {1}, 3: {2}}
@@ -138,10 +168,46 @@ def width_item(item: tuple[int, bool]) -> dict[str, Any]:
     if mutant:
         return {"max_top_down": max(top)}
     bottom = layered_widths(table, n, False)
+    signs = (1 - 2 * table.astype(np.int8)).astype(np.int8)
     return {
         "max_top_down": max(top),
         "max_bottom_up": max(bottom),
         "max_bottom_up_at_pair_boundaries": max(bottom[0::2]),
+        "doubling_rule": bool(np.array_equal(signs, doubling_table(n))),
+        **basis_identities(signs),
+    }
+
+
+def doubling_table(n: int, conjugate: bool = True) -> np.ndarray:
+    """Signs of e_p e_q from the rule (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)) alone, with no call to cd_core:
+    S_n = [[S, S^T], [S G, -S^T G]], G = diag(1, -1, ..., -1); conjugate=False drops G, a control."""
+    table = np.ones((1, 1), dtype=np.int8)
+    for _ in range(n):
+        g = np.full(table.shape[0], -1, dtype=np.int8)
+        g[0] = 1
+        if not conjugate:
+            g[:] = 1
+        table = np.block([[table, table.T], [table * g[None, :], -(table.T * g[None, :])]])
+    return table
+
+
+def basis_identities(signs: np.ndarray) -> dict[str, bool]:
+    """On a +-1 table signs[p, q] of e_p e_q: L_(e_u) is skew for u != 0 (signs[u, u xor x] = -signs[u, x]), conjugation
+    reverses unit products, and J = L_(e_h) anticommutes with L_(e_u) for u not in {0, h}; by linearity these are the
+    operator identities at that level."""
+    dim = signs.shape[0]
+    h = dim >> 1
+    index = np.arange(dim)
+    xor = index[:, None] ^ index[None, :]
+    conj = np.where(index == 0, 1, -1).astype(np.int8)
+    partner = np.take_along_axis(signs, xor, axis=1)
+    top = signs[h]
+    commutator = signs * top[xor] + top[None, :] * signs[:, index ^ h]
+    others = (index != 0) & (index != h)
+    return {
+        "unit_skew": bool(np.all(signs[1:] == -partner[1:])),
+        "conjugation_reverses": bool(np.all(conj[xor] * signs == conj[:, None] * conj[None, :] * signs.T)),
+        "doubling_unit_anticommutes": bool(np.all(commutator[others] == 0)),
     }
 
 
@@ -190,22 +256,54 @@ def compression(frame: fmpz_mat, rows: list[list[int]]) -> fmpq_mat:
     return gram.inv() * fmpq_mat(frame.transpose() * fmpz_mat(rows) * frame)
 
 
-def square_form(poly: fmpq_poly) -> dict[str, Any]:
-    """Whether poly = s(x^2)^2 for a rational s, with the degree of s and whether s is squarefree."""
+def square_root_form(poly: fmpq_poly) -> fmpq_poly | None:
+    """The rational s with poly = s(x^2)^2, or None when poly has no such form."""
     content, factors = poly.factor()
     numerator, denominator = int(content.p), int(content.q)
     if numerator <= 0 or math.isqrt(numerator) ** 2 != numerator or math.isqrt(denominator) ** 2 != denominator:
-        return {"square": False}
+        return None
     if any(exponent % 2 for _factor, exponent in factors):
-        return {"square": False}
+        return None
     root = fmpq_poly([math.isqrt(numerator)]) / math.isqrt(denominator)
     for factor, exponent in factors:
         root *= factor ** (exponent // 2)
     coefficients = root.coeffs()
     if any(coefficients[i] != 0 for i in range(1, len(coefficients), 2)):
+        return None
+    return fmpq_poly(coefficients[0::2])
+
+
+def squarefree(s: fmpq_poly) -> bool:
+    return bool(s.gcd(s.derivative()).degree() == 0)
+
+
+def square_form(poly: fmpq_poly) -> dict[str, Any]:
+    """Whether poly = s(x^2)^2 for a rational s, with the degree of s and whether s is squarefree."""
+    s = square_root_form(poly)
+    if s is None:
         return {"square": False}
-    s = fmpq_poly(coefficients[0::2])
-    return {"square": True, "degree": s.degree(), "squarefree": s.gcd(s.derivative()).degree() == 0}
+    return {"square": True, "degree": s.degree(), "squarefree": squarefree(s)}
+
+
+def shift_check(n: int, frame: fmpz_mat, w: Operand, unit: int) -> dict[str, bool]:
+    """For w_t = w' + t e_unit, with w' the part of w off e_unit and t in W_H_SHIFTS or the e_unit coefficient of w:
+    whether s_t(u) = s_0(u + t^2) for every t and whether s_t is squarefree for all t or for none."""
+    rest = tuple(term for term in w if term[0] != unit)
+    roots: list[tuple[int, fmpq_poly | None]] = []
+    for t in (*W_H_SHIFTS, dict(w)[unit]):
+        terms = tuple(sorted((*rest, (unit, t)))) if t else rest
+        roots.append((t, square_root_form(compression(frame, left_matrix(n, terms)).charpoly())))
+    base = roots[0][1]
+    shifted = base is not None and all(s is not None and s == base(fmpq_poly([t * t, 1])) for t, s in roots)
+    flags = {squarefree(s) for _t, s in roots if s is not None}
+    return {"shift": shifted, "squarefree_constant": len(flags) == 1}
+
+
+def shift_item(item: tuple[int, Operand]) -> dict[str, dict[str, bool]]:
+    """K15: shift_check on the doubling unit e_h for w1 and w2."""
+    n, operand = item
+    frame = kernel_frame(left_matrix(n, operand))
+    return {kind: shift_check(n, frame, operand_w(n, kind), 1 << (n - 1)) for kind in ("w1", "w2")}
 
 
 def spectrum_item(item: tuple[int, Operand]) -> dict[str, Any]:
@@ -234,6 +332,7 @@ def census5_item(second: int) -> dict[str, Any]:
     without: Counter[int] = Counter()
     with16: Counter[int] = Counter()
     eight: list[Operand] = []
+    higher: list[Operand] = []
     for point in four_term(5, second):
         k = nullity(5, point)
         if any(p == 16 for p, _c in point):
@@ -242,7 +341,26 @@ def census5_item(second: int) -> dict[str, Any]:
         without[k] += 1
         if k == 8:
             eight.append(point)
-    return {"without": dict(without), "with16": dict(with16), "eight": eight}
+        elif k in (12, 16):
+            higher.append(point)
+    return {"without": dict(without), "with16": dict(with16), "eight": eight, "higher": higher}
+
+
+def census7_item(b: int) -> dict[str, Any]:
+    """K11: nullities of e_1 +- e_2 +- e_b +- e_c in A_7 for 64 <= c < 128, with the first point of each nullity."""
+    tally: Counter[int] = Counter()
+    with64: Counter[int] = Counter()
+    first: dict[int, Operand] = {}
+    for c in range(64, 128):
+        for signs in itertools.product((1, -1), repeat=3):
+            point = ((1, 1), (2, signs[0]), (b, signs[1]), (c, signs[2]))
+            k = nullity(7, point)
+            if c == 64:
+                with64[k] += 1
+                continue
+            tally[k] += 1
+            first.setdefault(k, point)
+    return {"tally": dict(tally), "with64": dict(with64), "first": first}
 
 
 def census6_item(second: int) -> dict[str, Any]:
@@ -315,6 +433,7 @@ def mechanism_item(item: tuple[int, Operand]) -> dict[str, Any]:
         "kernel": k,
         "j_stable": fmpz_mat(rows) * fmpz_mat(doubling) * frame == fmpz_mat(1 << n, k),
         "j_squared_minus_identity": j * j == -identity,
+        "j_charpoly_power": j.charpoly() == fmpq_poly([1, 0, 1]) ** (k // 2),
         "anticommute": anticommute,
         "square_identity": square_identity,
     }
@@ -381,10 +500,21 @@ def build_result() -> dict[str, Any]:
     without: Counter[int] = Counter()
     with16: Counter[int] = Counter()
     eight: list[Operand] = []
+    higher: list[Operand] = []
     for chunk in census5:
         without.update(chunk["without"])
         with16.update(chunk["with16"])
         eight.extend(chunk["eight"])
+        higher.extend(chunk["higher"])
+    census7 = parallel.ordered_map(census7_item, list(A7_B), 1)
+    tally7: Counter[int] = Counter()
+    with64: Counter[int] = Counter()
+    first7: dict[int, Operand] = {}
+    for chunk in census7:
+        tally7.update(chunk["tally"])
+        with64.update(chunk["with64"])
+        for k, point in chunk["first"].items():
+            first7.setdefault(k, point)
     census6 = parallel.ordered_map(census6_item, list(range(2, 62)), 1)
     tally6: Counter[int] = Counter()
     first6: dict[int, Operand] = {}
@@ -405,6 +535,32 @@ def build_result() -> dict[str, Any]:
             family_summary[f"{kind} square"] += int(form["square"])
             family_summary[f"{kind} degree {form.get('degree')}"] += 1
             family_summary[f"{kind} squarefree"] += int(form.get("squarefree", False))
+    higher_rows = parallel.ordered_map(spectrum_item, [(5, point) for point in higher])
+    higher_summary: Counter[str] = Counter()
+    for row in higher_rows:
+        higher_summary[f"kernel {row['kernel']}"] += 1
+        for kind in ("w1", "w2"):
+            form = row[kind]
+            higher_summary[f"{kind} square"] += int(form["square"])
+            higher_summary[f"{kind} degree k/4"] += int(form.get("degree") == row["kernel"] // 4)
+            higher_summary[f"{kind} squarefree"] += int(form.get("squarefree", False))
+        higher_summary["squarefree for w1 or w2"] += int(
+            row["w1"].get("squarefree", False) or row["w2"].get("squarefree", False)
+        )
+    census7w = parallel.ordered_map(census7_item, list(A7_WIDE_B), 1)
+    tally7w: Counter[int] = Counter()
+    with64w: Counter[int] = Counter()
+    first7w: dict[int, Operand] = {}
+    for chunk in census7w:
+        tally7w.update(chunk["tally"])
+        with64w.update(chunk["with64"])
+        for k, point in chunk["first"].items():
+            first7w.setdefault(k, point)
+    a7_labels = list(A7_NAMED_NULLITY) + [f"first of nullity {k}: {label(first7[k])}" for k in sorted(first7) if k > 0]
+    a7_labels += [f"wide first of nullity {k}: {label(first7w[k])}" for k in sorted(first7w) if k > 0]
+    a7_points = [(7, NAMED[name]) for name in A7_NAMED_NULLITY] + [(7, first7[k]) for k in sorted(first7) if k > 0]
+    a7_points += [(7, first7w[k]) for k in sorted(first7w) if k > 0]
+    a7_spectra = dict(zip(a7_labels, parallel.ordered_map(spectrum_item, a7_points, 1), strict=True))
     named_points = [(5, NAMED[name]) for name in NAMED]
     a6_points = [(6, NAMED["e1+e10"]), (6, NAMED["e3+e20"])] + [(6, first6[k]) for k in sorted(first6) if k > 0]
     spectra = parallel.ordered_map(spectrum_item, named_points + a6_points, 1)
@@ -415,9 +571,14 @@ def build_result() -> dict[str, Any]:
     control_kinds = ["mutant", "skew", "coordinate", "dense", "kernel"]
     controls = dict(zip(control_kinds, parallel.ordered_map(control_item, control_kinds, 1), strict=True))
     symmetry = dict(zip(NAMED, parallel.ordered_map(symmetry_item, list(NAMED), 1), strict=True))
-    mechanism_points = [(5, NAMED[name]) for name in NAMED] + a6_points
-    mechanism_labels = [f"A5 {name}" for name in NAMED] + [f"A6 {name}" for name in a6_labels]
+    mechanism_points = [(5, NAMED[name]) for name in NAMED] + a6_points + a7_points
+    mechanism_labels = (
+        [f"A5 {name}" for name in NAMED] + [f"A6 {name}" for name in a6_labels] + [f"A7 {name}" for name in a7_labels]
+    )
     mechanism = dict(zip(mechanism_labels, parallel.ordered_map(mechanism_item, mechanism_points, 1), strict=True))
+    shift_points = [(5, NAMED[name]) for name in NAMED] + [(7, first7w[28])]
+    shift_labels = [f"A5 {name}" for name in NAMED] + [f"A7 wide first of nullity 28: {label(first7w[28])}"]
+    shift = dict(zip(shift_labels, parallel.ordered_map(shift_item, shift_points, 1), strict=True))
     return {
         "width": {str(n): row for n, row in zip(WIDTH_LEVELS, widths, strict=True)},
         "width_mutant": {
@@ -428,9 +589,20 @@ def build_result() -> dict[str, Any]:
         "spectra_a5_family": {"points": len(family), "summary": dict(sorted(family_summary.items()))},
         "spectra_named": named_spectra,
         "spectra_a6": a6_spectra,
+        "spectra_a5_higher": {"points": len(higher_rows), "summary": dict(sorted(higher_summary.items()))},
+        "spectra_a7": a7_spectra,
+        "census_a7": {
+            "tally": {str(k): v for k, v in sorted(tally7.items())},
+            "with_64": {str(k): v for k, v in sorted(with64.items())},
+        },
+        "census_a7_wide": {
+            "tally": {str(k): v for k, v in sorted(tally7w.items())},
+            "with_64": {str(k): v for k, v in sorted(with64w.items())},
+        },
         "controls_square": controls,
         "symmetry": symmetry,
         "mechanism": mechanism,
+        "shift_w_h": shift,
         "census_a5": {
             "without_16": {str(k): v for k, v in sorted(without.items())},
             "with_16": {str(k): v for k, v in sorted(with16.items())},
@@ -452,6 +624,8 @@ def validate(result: dict[str, Any]) -> None:
             require(row["max_bottom_up_at_pair_boundaries"] == 6, f"boundary width 6 at n = {n}")
         if n >= 5:
             require(row["max_top_down"] == 20 and row["max_bottom_up"] == 11, f"K1: widths 20 and 11 at n = {n}")
+        for key in BASIS_IDENTITIES:
+            require(row[key], f"K10: {key} at n = {n}")
     mutant = [result["width_mutant"][str(n)] for n in MUTANT_WIDTH_LEVELS]
     require(all(a < b for a, b in itertools.pairwise(mutant)), "K2: the mutant width increases strictly")
     require(tuple(mutant) == MUTANT_WIDTHS, "the mutant widths of the README")
@@ -506,11 +680,70 @@ def validate(result: dict[str, Any]) -> None:
         require(
             row["anticommutant_without_16"] == NAMED_ANTICOMMUTANT_30[name], f"K9 (d): 30-unit anticommutant at {name}"
         )
+        require(
+            row["anticommutant_without_16"] == row["commutant"] + row["anticommutant"],
+            f"conjugation by J_K splits the 30-unit anticommutant at {name}",
+        )
+    spectra7 = result["spectra_a7"]
     mechanism = result["mechanism"]
-    require(len(mechanism) == len(NAMED) + 12, "K9 at the seven A_5 points and the twelve A_6 points")
+    require(len(mechanism) == len(NAMED) + 12 + len(spectra7), "K9 and K11 at the A_5, A_6 and A_7 points")
     for name, row in mechanism.items():
         for key in ("j_stable", "j_squared_minus_identity", "anticommute", "square_identity"):
-            require(row[key], f"K9: {key} at {name}")
+            require(row[key], f"K9, K11 (c): {key} at {name}")
+        require(row["j_charpoly_power"], f"K13: the compression of the doubling unit is (x^2 + 1)^(k/2) at {name}")
+    census7 = result["census_a7"]
+    require(
+        sum(census7["tally"].values()) + sum(census7["with_64"].values()) == len(A7_B) * 64 * 8 == 14848,
+        "K11: the 14,848 points of the A_7 scan",
+    )
+    require(census7["with_64"] == {"0": 232}, "K11 (a): every scanned point with e_64 has nullity 0")
+    require(all(int(k) % 4 == 0 for k in census7["tally"]), "K11 (a): every A_7 nullity is divisible by 4")
+    require(census7["tally"] == {str(k): v for k, v in A7_TALLY.items()}, "the A_7 tally of the README")
+    wide = result["census_a7_wide"]
+    require(wide["with_64"] == {"0": 64}, "K14 (a): the 64 points with e_64 in the wide box have nullity 0")
+    require(wide["tally"] == {str(k): v for k, v in A7_WIDE_TALLY.items()}, "the wide A_7 tally of the README")
+    require(sum(wide["tally"].values()) + 64 == len(A7_WIDE_B) * 64 * 8 == 4096, "the 4,096 points of the wide A_7 box")
+    for name, k in A7_NAMED_NULLITY.items():
+        require(spectra7[name]["kernel"] == k, f"K11 (b): nullity {k} of {name} in A_7")
+    firsts7 = {
+        int(name.split(":")[0].removeprefix("first of nullity ")) for name in spectra7 if name.startswith("first")
+    }
+    require(firsts7 == {int(k) for k in census7["tally"]} - {0}, "K11 (c): a first point of every nonzero A_7 nullity")
+    wide_firsts = {
+        int(name.split(":")[0].removeprefix("wide first of nullity "))
+        for name in spectra7
+        if name.startswith("wide first")
+    }
+    require(wide_firsts == set(A7_WIDE_TALLY) - {0}, "K14 (b): a first point of every nonzero nullity of the wide box")
+    require(
+        spectra7.get("wide first of nullity 28: +1e1 +1e2 +1e33 +1e66", {}).get("kernel") == 28,
+        "K14 (b): the point with k = 4 mod 8 of the README is read",
+    )
+    require(
+        set(spectra7)
+        == set(A7_NAMED_NULLITY)
+        | {f"first of nullity {k}: {point}" for k, point in A7_FIRST.items()}
+        | {f"wide first of nullity {k}: {point}" for k, point in A7_WIDE_FIRST.items()},
+        "K11 (c) and K14 (b): the first points of the README",
+    )
+    shift = result["shift_w_h"]
+    require(len(shift) == len(NAMED) + 1, "K15: the seven named points of A_5 and the nullity-28 point of A_7")
+    for name, row in shift.items():
+        for kind in ("w1", "w2"):
+            require(row[kind]["shift"], f"K15: s_t(u) = s_0(u + t^2) for {kind} at {name}")
+            require(row[kind]["squarefree_constant"], f"K15: one squarefree flag for every t, {kind} at {name}")
+    for name, row in spectra7.items():
+        for kind in ("w1", "w2"):
+            require(row[kind]["square"] and row[kind]["degree"] == row["kernel"] // 4, f"K11 (c): {kind} at A_7 {name}")
+            require(row[kind]["squarefree"], f"{kind} squarefree at A_7 {name}")
+    higher = result["spectra_a5_higher"]
+    require(higher["points"] == A5_TALLY[12] + A5_TALLY[16] == 1040, "K12: every nullity-12 and nullity-16 point")
+    require(
+        higher["summary"]["kernel 12"] == A5_TALLY[12] and higher["summary"]["kernel 16"] == A5_TALLY[16],
+        "K12: the 1,016 nullity-12 and 24 nullity-16 points",
+    )
+    for key in ("w1 square", "w2 square", "w1 degree k/4", "w2 degree k/4", "w1 squarefree", "w2 squarefree"):
+        require(higher["summary"][key] == higher["points"], f"K12: {key} at every nullity-12 and nullity-16 point")
     require(retained_census() == A5_TALLY, "the constant tally equals the retained sign census")
     require(result["census_a5"]["without_16"] == {str(k): v for k, v in A5_TALLY.items()}, "K7: retained tally")
     require(sum(A5_TALLY.values()) == 29232 and 8 * math.comb(30, 3) == 32480, "A_5 point counts")
@@ -565,6 +798,32 @@ def self_test() -> None:
     )
     require(broken, "a unit other than the doubling unit fails to anticommute with some unit compression")
     require(mechanism_item((5, NAMED["e1+e10"]))["anticommute"], "the doubling unit anticommutes")
+    true_signs = np.array([[cd_core.cd_sign(16, p, q) for q in range(16)] for p in range(16)], dtype=np.int8)
+    require(np.array_equal(doubling_table(4), true_signs), "the doubling rule gives the cd_sign table at n = 4")
+    require(not np.array_equal(doubling_table(4, conjugate=False), true_signs), "the rule without conjugation differs")
+    require(all(basis_identities(true_signs).values()), "the basis identities hold on the true table")
+    opposite = true_signs.T.copy()
+    require(all(basis_identities(opposite).values()), "the opposite algebra keeps the three basis identities")
+    require(not np.array_equal(opposite, doubling_table(4)), "the doubling rule rejects the opposite algebra")
+    paired = true_signs.copy()
+    paired[3, 5] *= -1
+    paired[3, 6] *= -1
+    identities = basis_identities(paired)
+    require(
+        identities["unit_skew"] and not identities["conjugation_reverses"],
+        "a skew-preserving flip of (3, 5) and (3, 6) breaks the conjugation identity",
+    )
+    require(not identities["doubling_unit_anticommutes"], "the paired flip breaks the anticommutation identity")
+    frame = kernel_frame(left_matrix(5, NAMED["e1+e10"]))
+    w1 = operand_w(5, "w1")
+    require(shift_check(5, frame, w1, 16)["shift"], "K15 control: the e_16 shift moves the roots of s together")
+    require(not shift_check(5, frame, w1, 15)["shift"], "K15 control: a shift on e_15 does not")
+    for p, q in ((3, 5), (8, 6), (1, 9)):
+        flipped = true_signs.copy()
+        flipped[p, q] *= -1
+        require(not all(basis_identities(flipped).values()), f"a flipped entry ({p}, {q}) breaks a basis identity")
+    require(census7_item(3)["with64"] == {0: 8}, "the eight points e_1 +- e_2 +- e_3 +- e_64 have nullity 0")
+    require(nullity(7, NAMED["e1+e10"]) == 32, "e_1 + e_10 doubles twice into A_7")
     print("self-test passed")
```

## git diff origin/main...HEAD -- tests, ci, docs/state, findings ledger

```diff
diff --git a/ci/gates.json b/ci/gates.json
index 49b57497d..8c07af19e 100644
--- a/ci/gates.json
+++ b/ci/gates.json
@@ -6057,7 +6057,7 @@
       "cwd": ".",
       "cmd": "\"$PYTHON\" -B -W error scripts/a5_kernel_branching.py --check docs/evidence/a5-kernel-branching/result.json",
       "name": "core-a5-kernel-branching",
-      "seconds": 110.0,
+      "seconds": 140.0,
       "workers": "all",
       "replays": [
         "docs/evidence/a5-kernel-branching/result.json"
diff --git a/ci/gororoba_math.pin b/ci/gororoba_math.pin
index 126046f5e..94cd0ae62 100644
--- a/ci/gororoba_math.pin
+++ b/ci/gororoba_math.pin
@@ -1 +1 @@
-53ebc0759f0e4721fa43f46a83d48b37f3e96a68
+ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5
diff --git a/docs/evidence/a5-exceptional-fibers/ledger.tsv b/docs/evidence/a5-exceptional-fibers/ledger.tsv
index 34f361887..85f222eee 100644
--- a/docs/evidence/a5-exceptional-fibers/ledger.tsv
+++ b/docs/evidence/a5-exceptional-fibers/ledger.tsv
@@ -743,5 +743,7 @@ A5-767	structure	W8	odd	for x in A_5 with pure halves over a field with a square
 A5-768	structure	A_4 slices	char0	on the 399 sub-slices with at least two space directions of the seven clean slices of A_4 (time axis e_9 to e_15), 140 satisfy the so(n,1) relations and 84 have disjoint stars; the 56 others have three space directions, and there R^16 is two copies of the six-dimensional adjoint representation of so(3,1) and a trivial part of dimension 4; on the 280 three-dimensional sub-slices of the clean slices of A_5 the relations and disjoint stars agree	proved	exhaustive integer check of every sub-slice; on the 56 the Casimir operators Q = sum K_a^2 - sum R_a^2 and C = sum K_a R_a satisfy Q^2 = 4 Q, rank Q = 12 and C^2 = -Q, which leaves the modules (1,0) and (0,1) of the complexified algebra, and the three supports have no common index; larger spaces of A_5 were not enumerated	docs/evidence/a5-level-doubling/README.md;docs/evidence/a5-level-doubling/result.json;scripts/a5_level_doubling_checks.py;tests/scripts/test_a5_level_doubling_checks.py	none		2026-12-22
 A5-769	structure	W8 half points	char0	for a nonzero real zero divisor a of A_n and y = (a, 0) in A_(n+1), the span of the compressions of L_w to ker L_y over the pure w has dimension 2 D + 1, for D the dimension of the span of the compressions to ker L_a; at e_1 + e_10 the dimensions at A_4 to A_7 are 3, 7, 15 and 31	proved	the compression is a 2 x 2 block form with diagonal blocks +-B_(w_1) and off-diagonal blocks -B_(w_2) +- s G, B_w skew and the Gram form G symmetric; ranks over Z at the four levels and at all 84 signed two-term zero divisors of A_4 for A_4 and A_5; extends the values of A5-664 and gives the dimension 7 of A5-667 at the half points	docs/evidence/a5-level-doubling/README.md;docs/evidence/a5-level-doubling/result.json;scripts/a5_level_doubling_checks.py;tests/scripts/test_a5_level_doubling_checks.py	none		2026-12-22
 A5-770	structure	four-term coset blocks of two-flat operands, every A_n	char0	for every n and every subgroup H of (Z/2)^n of rank k >= 2 the signs of the Cayley-Dickson twist on (o + H) x (c + H) multiply to +1, so every 2^k x 2^k block of an operand with coefficients +-1 on one flat has an even number of minus signs; for k = 2 the three of the twelve classes of 4 x 4 sign matrices with product -1 never occur, and the nine classes of A5-178 occur at every n >= 5, so no four-term block class is new at A_6, A_7 or later; one wrong sign in a block always leaves the nine classes	proved	written proof from the closed form of the twist (one term for each bit) in the README; sign_parity.py --check compares the closed form with cd_sign on every pair through A_8 and the parity on every rank-2 subgroup and coset pair through A_7 and every rank-3 subgroup through A_5 (3,516 and 171 subgroups, 0 odd), and finds odd blocks at A_4 for 448 of 1,190 pairs of unequal subgroups; Lean proves the closed form, CayleyDickson.Tower.boolInd_negSign_eq_sum, and the parity law for every n and every subgroup with at least four elements, prod_sign_flat and prod_block_eq_one (gororoba-math:lean/GororobaMath/CayleyDickson/SignParity.lean at ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5, SHA-256 4a83d2daca6dd6203df33ebc644ba1d43572c21b6da8ece9d03bc848c6eedb6b); the census of twelve classes and the nine that occur have no machine-checked proof	docs/evidence/cd-block-sign-parity/README.md;docs/evidence/cd-block-sign-parity/result.json;docs/evidence/cd-block-sign-parity/sign_parity.py	a parallel pair of rank-2 flats at any n whose sixteen signs multiply to -1, or a four-term block at any n outside the nine classes		2026-12-22
-A5-771	structure	kernel compressions, A_5 and A_6	char0	for every pure w and every doubly pure y of A_5 or A_6 whose nullity k is divisible by 4, the compression (K^T K)^(-1) K^T L_w K of L_w to ker L_y has characteristic polynomial s(x^2)^2: J = L_(e_h), h = 2^(n-1), anticommutes with every other imaginary unit, so ker L_y is J-stable, J_K anticommutes with the compression of w minus its e_h term, and each nonzero eigenspace of that square is quaternionic; at A_5 this covers every zero divisor; for w1 (the u-th prime on e_u) and w2 (u^2 on e_u) s is squarefree of degree k/4 on all 3,648 nullity-8 points e_1 +- e_a +- e_b +- e_c of A_5, on the seven named points e_1 + e_10, e_1 + e_10 + e_3 + e_20, e_1 + e_10 + 2 (e_20 + e_31), gamma_1(1/2), e_3 + e_20 and both ends of gamma_3, and on twelve points of A_6 with k = 4 to 40; at the seven named points the 31-unit anticommutant is zero and the 30-unit anticommutant without e_16 has dimension 4, 1, 2, 4, 1, 1, 1	proved	written argument from the operator identities of the zero-divisor strata record (statement 1 there) and nullity-transitions statement 10, with J-stability, J_K^2 = -I, the anticommutation and C_w^2 = C_(w')^2 - w_h^2 I checked exactly at the seven named A_5 points and the twelve A_6 points (K9, predicted in predictions-revision.md before its test); squarefree s from exact factorizations over Q in python-flint; controls with no square: the mutant sign, an integer skew operator and the Vandermonde frame; the octonion frame gives (x^2 + 666)^4 by alternativity	docs/evidence/a5-kernel-branching/README.md;docs/evidence/a5-kernel-branching/result.json;scripts/a5_kernel_branching.py;tests/scripts/test_a5_kernel_branching.py	a doubly pure y of A_5 or A_6 and a pure w whose compression has an eigenvalue of odd multiplicity, or an imaginary unit other than e_h whose left table fails to anticommute with J; squarefreeness at a listed point failing on recomputation		2026-12-23
+A5-771	structure	kernel compressions, A_5 and A_6	char0	for every pure w and every doubly pure y of A_5 or A_6 whose nullity k is divisible by 4, the compression (K^T K)^(-1) K^T L_w K of L_w to ker L_y has characteristic polynomial s(x^2)^2: J = L_(e_h), h = 2^(n-1), anticommutes with every other imaginary unit, so ker L_y is J-stable, J_K anticommutes with the compression of w minus its e_h term, and each nonzero eigenspace of that square is quaternionic; at A_5 this covers every zero divisor; for w1 (the u-th prime on e_u) and w2 (u^2 on e_u) s is squarefree of degree k/4 on all 3,648 nullity-8 points e_1 +- e_a +- e_b +- e_c of A_5, on the seven named points e_1 + e_10, e_1 + e_10 + e_3 + e_20, e_1 + e_10 + 2 (e_20 + e_31), gamma_1(1/2), e_3 + e_20 and both ends of gamma_3, and on twelve points of A_6 with k = 4 to 40; at the seven named points the 31-unit anticommutant is zero and the 30-unit anticommutant without e_16 has dimension 4, 1, 2, 4, 1, 1, 1	superseded	written argument from the operator identities of the zero-divisor strata record (statement 1 there) and nullity-transitions statement 10, with J-stability, J_K^2 = -I, the anticommutation and C_w^2 = C_(w')^2 - w_h^2 I checked exactly at the seven named A_5 points and the twelve A_6 points (K9, predicted in predictions-revision.md before its test); squarefree s from exact factorizations over Q in python-flint; controls with no square: the mutant sign, an integer skew operator and the Vandermonde frame; the octonion frame gives (x^2 + 666)^4 by alternativity	docs/evidence/a5-kernel-branching/README.md;docs/evidence/a5-kernel-branching/result.json;scripts/a5_kernel_branching.py;tests/scripts/test_a5_kernel_branching.py	a doubly pure y of A_5 or A_6 and a pure w whose compression has an eigenvalue of odd multiplicity, or an imaginary unit other than e_h whose left table fails to anticommute with J; squarefreeness at a listed point failing on recomputation		2026-12-23
 A5-772	structure	sign table and basis left multiplications, every A_n	char0	the sign bit phi_n of e_a e_b has layered width at most 10 at every boundary between bit pairs read from bit 0 up, and every basis left multiplication L_(e_p) has rank at most 3 across every cut between the high and low bit pairs, at every n; measured: widths 20 top-down and 11 bottom-up at n = 5 to 11 (boundary 6 from n = 4), unit bonds 1 to 3 at n = 2 to 8, and a crossed-pairing mutant with widths 26 to 2,475 at n = 4 to 10	proved	written argument from the closed form of the twist (cd-block-sign-parity): after the low bits the remaining sum depends on (d(a|i), d(b|i), d(a|i + b|i)), five values, and a parity bit, and with p fixed on three states; exact counts and ranks in the record; a sum of m units has bond at most 3 m by subadditivity of rank	docs/evidence/a5-kernel-branching/README.md;docs/evidence/a5-kernel-branching/result.json;scripts/a5_kernel_branching.py;tests/scripts/test_a5_kernel_branching.py	a boundary width above 10 or a unit bond above 3 at any n		2026-12-23
+A5-773	structure	kernel compressions, every level	char0	for every n >= 2, every zero divisor y of A_n and every pure w, the compression (K^T K)^(-1) K^T L_w K of L_w to ker L_y has characteristic polynomial s(x^2)^2 with s of degree k/4: J = L_(e_h), h = 2^(n-1), satisfies J^2 = -I and anticommutes with L_y for y orthogonal to span(e_0, e_h), every zero divisor is doubly pure and k is divisible by 4, so J_K anticommutes with the compression of w minus its e_h term and every nonzero eigenspace of that square is quaternionic; the roots of s are -(alpha_j^2 + w_h^2) over the eigenvalues -alpha_j^2 of that square, so the discriminant of s does not depend on w_h	proved	theorems published and kernel-checked at every level: Biss, Dugger and Isaksen (arXiv math/0511691) Lemmas 3.4, 6.4 and 9.5 and Theorem 9.8; gororoba-math rocq/quantum/KernelParity.v (turn_pair, turn_twice, anticommute, kernel_codimension) and rocq/open/theories/CDTowerZeroDivisors.v:tower_zero_divisor_doubly_pure at commit ac1345cd6, rocq.yml green; the step to the law is a written argument (README statement 9); replayed exactly: the cd_sign table equals the doubling-rule table with skew units, reversing conjugation and an anticommuting doubling unit at n = 2 to 11 (K10), and J-stability, J_K^2 = -I, the anticommutation, C_w^2 = C_(w')^2 - w_h^2 I and s(x^2)^2 at seven A_5, twelve A_6 and fifteen A_7 points, nullity 28 among them (K9, K11, K14), and s_t(u) = s_0(u + t^2) for four values t of w_h at eight points (K15), predicted in predictions-revision.md before the run	docs/evidence/a5-kernel-branching/README.md;docs/evidence/a5-kernel-branching/result.json;scripts/a5_kernel_branching.py;tests/scripts/test_a5_kernel_branching.py	a zero divisor y and a pure w at some level whose compression has an eigenvalue of odd multiplicity; a basis identity of K10 failing at a level n <= 11 on recomputation	A5-771	2026-12-23
+A5-774	structure	kernel compressions, A_5 four-term points	char0	at every point e_1 +- e_a +- e_b +- e_c of A_5 with nonzero nullity, s is squarefree for every pure w off the proper algebraic hypersurface D_y(w) = 0, D_y the discriminant of s; the hypersurface is nonempty whenever k >= 8, since w = e_h gives the compression J_K with s = (t + 1)^(k/4)	proved	the coefficients of s are polynomials in w (monic square root of a monic polynomial), so one squarefree witness per point makes D_y a nonzero polynomial; witnesses w1 and w2 at all 3,648 nullity-8 points (K4) and all 1,016 nullity-12 and 24 nullity-16 points (K12), degree 1 at nullity 4; (x^2 + 1)^(k/2) for J_K, which J_K^2 = -I forces (K13, one line of evidence with K9), predicted in predictions-revision.md before the run	docs/evidence/a5-kernel-branching/README.md;docs/evidence/a5-kernel-branching/result.json;scripts/a5_kernel_branching.py;tests/scripts/test_a5_kernel_branching.py	a four-term point of A_5 with nonzero nullity at which s is squarefree for neither w1 nor w2 on recomputation; whether D_y vanishes identically at another zero divisor is open		2026-12-23
diff --git a/docs/state/research_state.json b/docs/state/research_state.json
index 03931439b..4ede8c2b6 100644
--- a/docs/state/research_state.json
+++ b/docs/state/research_state.json
@@ -19573,6 +19573,41 @@
       "depends_on": [],
       "supersedes": [],
       "superseded_by": null
+    },
+    {
+      "id": "a5-compression-spectral-law",
+      "statement": "For every Cayley-Dickson level n >= 2 under cd_core.cd_sign, every zero divisor y of A_n and every pure w, the compression of L_w to ker L_y has characteristic polynomial s(x^2)^2, where s has degree dim ker L_y / 4 and roots -(alpha_j^2 + w_h^2) over the eigenvalues -alpha_j^2 of the square of the compression of w', the part of w off the doubling unit e_h, h = 2^(n-1).",
+      "domain": "algebra",
+      "evidence_class": "mathematical claim",
+      "status": "established",
+      "proof_origin": "repository-written",
+      "boundary": "A written argument (docs/evidence/a5-kernel-branching/README.md, statement 9) from four published theorems: Biss, Dugger and Isaksen (arXiv math/0511691) Lemma 6.4 (J = L_(e_h) squares to -I and anticommutes with L_y for y orthogonal to span(e_0, e_h)), Lemma 9.5 (every zero divisor is doubly pure), Theorem 9.8 (dim ker L_y is divisible by 4) and Lemma 3.4 (L_x^T = L_(conj x)). Lemma 6.4 and Theorem 9.8 are kernel-checked in gororoba-math:rocq/quantum/KernelParity.v, the evidence entry; Lemma 9.5 in gororoba-math rocq/open/theories/CDTowerZeroDivisors.v (sha256 c3a115f28fbd7addc28d1204a6361a6c14b63a89d16e3891d5585d396df4a989) and Lemma 3.4 in gororoba-math lean/GororobaMath/CayleyDickson/LeftMulMatrix.lean (sha256 b7666f1a49de9adabbb012d554134f8986beb361c4150f3fee2e7f260d1335fc), both at gororoba-math commit ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5, lie outside rocq/quantum, so math_sources cites them by path and digest alone. The step from the theorems to the law is not kernel-checked. The retained record replays the theorems under cd_sign at n = 2 to 11 and the law at seven A_5, twelve A_6 and fifteen A_7 points (findings ledger A5-773); squarefreeness of s for generic w is the separate row A5-774.",
+      "evidence": [
+        {
+          "path": "gororoba-math:rocq/quantum/KernelParity.v",
+          "sha256": "13897d47cd3ec1fcec2703c35ec6bc9206fa4ce7dcddc6d363110374acfc0687"
+        },
+        {
+          "path": "docs/evidence/a5-kernel-branching/result.json",
+          "sha256": "7f10b4bd9c1649f040c78b50a8cb875a555b5978a3e47b419a94896ba8e32256"
+        }
+      ],
+      "documents": [
+        "docs/evidence/a5-kernel-branching/README.md",
+        "docs/notes/math-0511691.md"
+      ],
+      "gates": {
+        "core-a5-kernel-branching": "replay"
+      },
+      "acquisitions": [],
+      "assumptions": [
+        "cd_core.cd_sign doubling convention (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)), the product of math/0511691 and of the gororoba-math tower",
+        "w pure; y a zero divisor of A_n, n >= 2, or y = 0"
+      ],
+      "depends_on": [],
+      "supersedes": [],
+      "superseded_by": null,
+      "related_claims": []
     }
   ]
 }
diff --git a/tests/scripts/test_a5_kernel_branching.py b/tests/scripts/test_a5_kernel_branching.py
index 0c37c65e7..2c9e2aac8 100644
--- a/tests/scripts/test_a5_kernel_branching.py
+++ b/tests/scripts/test_a5_kernel_branching.py
@@ -39,6 +39,10 @@ def test_validate_rejects_mutated_records() -> None:
         ("census_a6", "tally", "0"),
         ("census_a5", "with_16", "0"),
         ("unit_bond", "3", "2"),
+        ("census_a7", "with_64", "0"),
+        ("census_a7", "tally", "8"),
+        ("census_a7_wide", "tally", "28"),
+        ("spectra_a5_higher", "summary", "kernel 12"),
     ]
     for outer, inner, key in mutations:
         mutant = copy.deepcopy(retained)
@@ -81,3 +85,27 @@ def test_census_chunk_with_the_last_second_index() -> None:
     chunk = record.census5_item(29)
     expect(chunk["without"], {0: 8})
     expect(chunk["with16"], {})
+
+
+def test_doubling_rule_matches_cd_sign_and_its_mutants_differ() -> None:
+    true_signs = np.array([[record.cd_core.cd_sign(32, p, q) for q in range(32)] for p in range(32)], dtype=np.int8)
+    expect(bool(np.array_equal(record.doubling_table(5), true_signs)), True)
+    expect(bool(np.array_equal(record.doubling_table(5, conjugate=False), true_signs)), False)
+    expect(
+        record.basis_identities(true_signs),
+        {
+            "unit_skew": True,
+            "conjugation_reverses": True,
+            "doubling_unit_anticommutes": True,
+        },
+    )
+    flipped = true_signs.copy()
+    flipped[5, 9] *= -1
+    expect(all(record.basis_identities(flipped).values()), False)
+
+
+def test_a7_scan_chunk_keeps_the_doubling_unit_points_at_nullity_zero() -> None:
+    chunk = record.census7_item(3)
+    expect(chunk["with64"], {0: 8})
+    expect(sum(chunk["tally"].values()), 63 * 8)
+    expect(all(k % 4 == 0 for k in chunk["tally"]), True)
```
