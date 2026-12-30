# Kernel branching in the Cayley-Dickson tower: layered sign width, bond dimension, doubled compression spectra

`result.json` is the output of [`scripts/a5_kernel_branching.py`](../../../scripts/a5_kernel_branching.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors. [predictions.md](predictions.md)
states K1 to K8 and entered git in a commit of its own (7cb8f5403) before the producer;
[predictions-revision.md](predictions-revision.md) records the failure of one control and its two replacements, each
committed before its test (762b44aef, 20be020fc), K9, the mechanism of statement 4, committed before its test
(eceebdf28), and K10 to K13, which replay that mechanism at every level checked and test squarefreeness for generic w,
committed before their run (3b2e5fa76), and K14, which reads that mechanism in an A_7 box with nullity 4 mod 8,
committed before its run (a4d7dbc3b), and K15, which shifts the e_h coefficient of w, committed before its run
(fd293a983), and K16 to K19, which test the nullity value of statement 12 and the repeated root of statement 13,
committed before their runs (a1f9407a1, 9b85b7af4). Every decision is exact: integer and rational ranks, kernels and characteristic polynomials in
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
   that commit, and claim `a5-compression-spectral-law` of [research_state_resolved.json](../../state/research_state_resolved.json) pins
   KernelParity.v, which `gororoba_quantum/math_sources.py` verifies.
   For a zero divisor y, (ii) and (i) make ker L_y J-stable. J is orthogonal, so it commutes with the orthogonal
   projector onto ker L_y, and J_K C_u + C_u J_K is the compression of J L_(e_u) + L_(e_u) J, which vanishes for every
   imaginary unit u != h, while J_K^2 = -I. Write a pure w as w' + w_h e_h. Then C_w = C_(w') + w_h J_K and
   C_w^2 = C_(w')^2 - w_h^2 I. By (iv), C_(w') is similar to a skew matrix, so C_(w')^2 is diagonalizable with
   eigenvalues -alpha^2 <= 0, and J_K and C_w preserve each eigenspace. On an eigenspace with alpha != 0, C_(w')/alpha
   and J_K are anticommuting complex structures, so its dimension is divisible by 4, and C_w, whose square is
   -(alpha^2 + w_h^2) there, has eigenvalues +- i (alpha^2 + w_h^2)^(1/2) of even multiplicity. On ker C_(w'), whose
   dimension is then congruent to k modulo 4 and so divisible by 4 by (iii), C_w = w_h J_K has characteristic polynomial
   (x^2 + w_h^2) to the power of half that dimension, x to that dimension when w_h = 0. Every eigenvalue of C_w thus has
   even multiplicity, so its characteristic polynomial p is r^2 with r monic; the coefficients of the monic square root
   are polynomials in those of p (statement 11), so r is rational, and r is even because the eigenvalues +- i beta of
   C_w come in pairs of equal multiplicity and the eigenvalue 0, where it occurs, has multiplicity divisible by 4, so
   r = s(x^2) with s in Q[t]. **Hence for every n >= 2, every zero divisor y of A_n and every pure w, the
   compression of L_w to ker L_y has characteristic polynomial s(x^2)^2.** At y = 0, where ker L_y = A_n, the law
   is Proposition 3.20 of the eigentheory paper (arXiv 0905.2987) for nonzero pure w: L_w^T L_w = -L_w^2 has every
   eigenspace of dimension divisible by 4; w = 0 gives x^(2^n). Theorems (i) to (iv) are published and kernel-checked.
   Lean also checks the law over the reals, for every n >= 2, every y and every pure w:
   `CayleyDickson.Tower.exists_charpoly_compression` in gororoba-math
   `lean/GororobaMath/CayleyDickson/KernelCompression.lean` at commit ed5d9aef95330e1367f3a6f486081c68c92b51fa, sha256
   71b4bcddda9c4f45f16c224287a1e6110bff65637f5c842001a92e5526782256. The theorem gives s(x^2)^2 with s monic, every root of s real
   and at most -w_h^2, and the coefficients of s in every subfield that holds those of the characteristic polynomial,
   so in Q for rational y and w. The formula -(alpha_j^2 + w_h^2) for the roots, and the anticommutation of J_K with
   C_(w') as a statement of its own, rest on the written argument.
   The record replays the theorems under its own implementation. K10: at n = 2 to 11 the table of `cd_sign` equals the
   table built from the doubling rule alone, S_n = [[S, S^T], [S G, -S^T G]] with G = diag(1, -1, ..., -1), and on it
   every L_(e_u), u != 0, is skew, conjugation reverses every product of units, and J anticommutes with every L_(e_u),
   u not in {0, h}. These are statements about basis units: at each checked level skewness is (iv) and the
   anticommutation is (i), and conjugation reversal is the anti-automorphism property of the involution, a further
   identity of the product.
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
   this box with c > 64 is divisible by 8 by statement 12, and those with c = 64 are 0; A_7 alone does not force that. Over the 4,096 points with 32 < b < 41 and 64 <= c < 128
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
   {0, 1, 7, w_h}, s_t(u) = s_0(u + t^2) over Q, so s_t, a translate of s_0, is squarefree for every t or for none
   (the record's second flag restates that); the same check on
   e_15 in place of e_16 fails at e_1 + e_10 (self-test). Squarefreeness holds for generic w at every point where a
   witness was read, and fails for some w at every zero divisor of nullity at least 8. Statement 13 gives two zero
   divisors with no such witness.
12. **Nullity divisible by 8 (K16, K17, K19).** Let m >= 2, h = 2^m, p a nonzero pure element of A_m and q a basis unit
   other than e_0 of A_(m+1), and write N(a) = dim ker L_a. **If |p| != 1, then 8 divides the nullity of
   y = p + e_(2h) q in A_(m+2)**, with the value below. The record evaluates p + e_(2h + s) = (p, e_s); since
   e_(2h) e_s = -e_(2h + s), that is y at q = -e_s, and the value is the same for q and -q.
   - 2 dim ker L_(p + e_h e_r), taken in A_(m+1), for q = e_r in A_m, also at |p| = 1 when p is not orthogonal to e_r;
   - 2 (N(p + e_r) + N(p - e_r)), taken in A_m, for q = e_(h + r), r != 0;
   - 2 dim ker(R_p^2 + 1), taken in A_m, for q = e_h. The record computes ker(L_p^2 + 1), of the same dimension, since
     conjugation carries R_p to -L_p for pure p.

   The proof is [nullity-eight-proof.md](nullity-eight-proof.md). It reduces ker L_y
   to ker(S^2 + 1), S = L_q R_p on A_(m+1), and compares two kernels that differ only through u z = -z u, valid for
   pure u and every z orthogonal to 1 and u. For q = e_r the two halves have dimensions divisible by 4 that differ by at most 3; for q = e_(h + r) the
   half has even dimension within 1 of a multiple of 4; for q = e_h the two kernels coincide. The condition on |p| is what
   removes the last linear condition in each count. In the K11 box p = e_1 +- e_2 +- e_b lies in A_5 with |p|^2 = 3, so
   every nullity there is divisible by 8, for either sign of e_c: the nullity is read from S^2, and S changes
   sign with q. In the K14 box b >= 32 puts p outside A_5, and nullity 28
   occurs. The value agrees with the exact nullity at all 7,308 points of the K11 box with c > 64 and e_c of coefficient +1, at the 6,510
   points p = e_a + 2 e_b of A_6, at 2,540 points of A_8 that all have nullity 0, and at 762 points of A_8 of which 448
   have nullities 8 to 80. The condition is needed: at |p| = 1, over p = e_a in A_4 and every unit q = e_s of A_5, 126 points of A_6 have
   nullity 4, 84 have 12, 84 have 20 and 156 have 28; the 15 points with s = a have nullity 0, the value of the first
   case. This refutes the conjecture of the earlier review that p in A_m alone
   forces the factor 8.
13. **Zero divisors where s is never squarefree (K18).** Let C_u be the compression of L_(e_u) to ker L_y in A_6. At
   y = e_1 + e_10 + e_23 + e_24, of nullity 8, C_u C_v + C_v C_u is a scalar matrix for all u, v outside {0, 32}, so
   C_(w')^2 is scalar and s has a double root for every pure w. At y = e_1 - e_12 + e_24 + e_43, of nullity 8, C_u = 0
   for every u outside {0, 32}, so s = (t + w_32^2)^2 for every pure w. **D_y therefore vanishes identically at both
   points**, and squarefreeness for generic w is no property of every zero divisor. e_1 + e_10, the control, fails the
   scalar test. The first point has every index below 32, so it is the double (a, 0) of a zero divisor a of A_5 with
   nullity 4, where s has degree 1. The [repeated-root record](../cd-repeated-roots/README.md) decides the property at
   every zero divisor of A_5, where it never holds, at nullity 8 of every level, and at the four-term points of A_6.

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
- K16 to K19 held as written, after exploratory runs that the seventh revision names. The A_8 box of K17 (b) has nullity 0
  at every point and tests the zero case alone; K19 was added for that reason, before its run.

## What the record does not show

- Squarefreeness for generic w (statement 11) is shown at the four-term points of A_5 and at the named and first
  points of statements 4 and 10, and is refuted at the two A_6 points of statement 13. The
  [repeated-root record](../cd-repeated-roots/README.md) proves it at every zero divisor of A_5; which zero divisors
  of nullity 12 and above have D_y identically zero is open from A_6 on.
- The three values and the divisibility of statement 12 are kernel-checked for the product of the gororoba-math tower (file and digest in
  [nullity-eight-proof.md](nullity-eight-proof.md)). The reading of the K11 box and the nullities at |p| = 1 are exact computations outside
  that proof. The statement gives a sufficient condition and says nothing when p has a component outside A_m or when q is no multiple of
  a basis unit.
- `math_sources.py` reads only `rocq/quantum` of gororoba-math, so CDTowerZeroDivisors.v, LeftMulMatrix.lean,
  KernelCompression.lean and HalfSupportNullity.lean are cited by path, sha256 and commit alone.
- The kernel-checked law of statement 9 is over the reals for the product of the gororoba-math tower. That `cd_sign` is
  the same product is checked at n = 2 to 11 (K10). The root formula of statement 9, and with it the independence of D_y
  from w_h in statement 11, is a written argument.
- The widths of statement 1 are read to n = 11 and the bond dimensions of the named points to n = 9; only the bounds
  10 and 3 m carry to every n, by their written arguments.
- Theorems (i) to (iii) are published ([DDD]; Moreno's Corollary 1.17) and kernel-checked in gororoba-math. The
  repository's reading notes of [DDD], of the eigentheory paper (arXiv 0905.2987, [note](../../notes/0905.2987.md)) and
  of Moreno's paper (arXiv q-alg/9710013, [note](../../notes/papers/q-alg-9710013.md)) state no law for the
  compression of L_w to ker L_y; the nearest statement is Proposition 3.20 of the eigentheory paper (every eigenspace of
  L_a^T L_a has dimension divisible by 4), which for pure w is the case y = 0 of statement 9. The novelty of statements 9 and 11 is bounded by those three sources.

## Replay

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --check docs/evidence/a5-kernel-branching/result.json
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --self-test
```

The full run takes 130 to 170 s with six workers and 2.1 GB at peak on the build host; gate
`core-a5-kernel-branching` replays it and `core-a5-kernel-branching-self-test` runs the controls.
