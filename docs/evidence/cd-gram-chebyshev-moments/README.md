# Gram moments of sparse Cayley-Dickson operands: spectra, defect operators, Chebyshev truncation, word contraction

`result.json` is the output of [`scripts/cd_gram_chebyshev_moments.py`](../../../scripts/cd_gram_chebyshev_moments.py)
`--out`; `--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states G1 to G7 and entered git in a commit of its own (2cd59d7bb) before the producer
and before the draw of the supports. Every decision is exact: integer matrices, characteristic polynomials,
factorizations and ranks in python-flint, power sums and partial sums in Python integers. The supports are the values
of one ANU draw, [draw-2026-12-23T041556Z.json](../anu_qrng/draw-2026-12-23T041556Z.json), read in index order (794
values read, 100 repeated indices skipped).

## Why the record exists

An outside analysis proposed normalized Chebyshev moments tr T_k(A / m^2) / 2^n, A = L_x^T L_x for an operand x of m
basis units, as a candidate for an advantage of the one-clean-qubit model at k polynomial in n: a block encoding of
L_x as a combination of m signed permutations carries the scale m, and the monomial coefficients of T_k have absolute
sum of order (1 + sqrt 2)^k, which defeats sampling of signed paths. It listed structural properties of the operators
in support. The fixed-degree classical bound is already statement 3 of
[kernel branching](../a5-kernel-branching/README.md). This record checks the listed properties that had no home here,
with fresh supports, and tests one consequence the analysis left out: the argument A / m^2 has a small spectrum, so
the degree that matters is far below k once m is large.

**Evidence class.** Exact for every computed statement, on the levels and supports the record names. The quantum
estimator is proposed; no circuit is compiled or run. The complexity reading under "Consequence" is an inference from
statements 6 and 7 and carries no lower bound.

## Conventions

The product is cd_core's, e_a e_b = cd_sign(2^n, a, b) e_(a xor b). A support S of m distinct indices gives
x = sum of e_p over S, L = L_x and A = L^T L, an integer matrix with every diagonal entry m. lambda is the largest
eigenvalue of A. The cut after t bits separates the low t bits of (row, column) from the rest.

## Statements

1. **Anticommuting support (G1, holds).** For S = {0, 1, 2, 4, ..., 2^(n-1)} with prime coefficients, L^T L is the sum
   of the squared coefficients times the identity at n = 3 to 8. The support has full rank over F_2, so the rank of a
   support does not by itself make its moments hard. Control: e_1 + e_10 in A_4 gives a non-scalar matrix.
2. **Norm witnesses (G2, holds).** The four operands of G2, with 2, 4, 8 and 16 terms at n = 4 to 7, have
   lambda = 2^(n-3) |x|^2: the value is a root of the characteristic polynomial, the polynomial shifted to it has no
   negative coefficient, and shifted to 1/16 less it has one. So sup |x y|^2 / (|x|^2 |y|^2) >= 2^(n-3) at these
   levels. The value is the supremum at every n >= 4: Biss, Christensen, Dugger and Isaksen (arXiv 0905.2987,
   [note](../../notes/0905.2987.md)) put every eigenvalue of L_x^T L_x / |x|^2 in [0, 2^(n-3)] for n >= 3 (Corollary
   4.8), and their Remark 4.9 with Theorem 8.3 attains every number of the interval for n >= 4. At n = 3 the ratio is 1.
3. **Fourfold spectra and cut ranks (G3, fails as stated).** The characteristic polynomial of A is a fourth power s^4
   on all eighteen drawn supports of size 2n. s is squarefree of degree 2^(n-2) on all six supports at n = 7, on
   4 of six at n = 6 and on 5 of six at n = 5. The rank of A^2 across the cut after t bits is
   min(4^t, 4^(n-t) / 2) on every support at n = 5 and 7 and on five of six at n = 6; the remaining one has ranks
   4, 16, 26, 8, 2. The prediction named all six supports at n = 6, so a support of 2n units is not always generic;
   six of six at n = 7 is a sample of six and bounds no rate.
4. **Defect operators (G4, holds).** S_ij = L_i^T L_j + L_j^T L_i is nonzero for 0, 42, 294, 1518 and 6942 pairs of
   units at n = 3 to 7, and the span of the S_ij with the identity has rank 1, 22, 127, 592 at n = 3 to 6. Each nonzero
   S_ij is a bit flip by i xor j times a diagonal D; the Walsh support of D has minimum Hamming weight 2 and minimum
   size 2 at n = 4 to 7 and maximum size 2, 6, 12, 24. The diagonal of A is constant, and no S_ij carries a
   single-bit phase.
5. **Group and algebra (G5, holds).** The unit left multiplications generate a group of order 128 at n = 3 and 4096
   at n = 4, 2^(2^(n-1) + n), whose span is the full matrix algebra (64 and 256).
   Both hold at every n >= 3. The order is in the literature: Kirshtein ([1207.4230](../../notes/1207.4230.md)) gives the
   left inner mapping group of the loop Q_n = {+-e_i} the order 2^(2^(n-1) - 1) (Theorem 34) and the left multiplication
   group |Q_n| = 2^(n+1) times that order (Lemma 10). The theorem is printed without n >= 3, fails at n = 2, and its upper
   bound needs the parity lemma that the linked note names. Q_n holds -1 and L_(e_i)^2 = -I for i > 0, so the matrix group is that
   group. The span follows from the closed form of the [sign](../cd-block-sign-parity/README.md). Put t = 2^(n-1) and
   0 < a' < t. The product L_(a xor a')^(-1) L_a L_(a') is diagonal, and its sign at e_b has the exponent
   D_a(b) = f(a', b) + f(a, a' xor b) + f(a xor a', b). The top bit of a enters f(a, b) through
   a_(n-1) (d(b mod t) + b_(n-1)) alone, so D_a + D_(a+t) = [b mod t = 0] + [b mod t = a'],
   and D_0 = 0 makes this function the sign D_t of one group element. For n >= 3 these signs tell any
   two values of b mod t apart: take a' equal to a nonzero one of them if the other is nonzero too, and a' different from the
   nonzero one if the other is 0. L_1 L_2 L_3 is diagonal since 1 xor 2 xor 3 = 0. For p = 1, 2, 3 and q < t the
   closed form gives
   f(p, q xor t) + f(p, q) = d(p) d(q) d(p xor q). Along q, q xor 3, q xor 1 the three terms sum to
   d(q) d(q xor 3) + d(q xor 3) d(q xor 1) + d(q xor 1) d(q) = 1 modulo 2, since at most one of the three arguments is 0, so
   L_1 L_2 L_3 takes opposite values at q and q xor t. The products of these diagonal sign matrices therefore tell all 2^n
   basis vectors apart. The products separate points and hold the identity, so their real span, an algebra of diagonal matrices, is every
   diagonal matrix. The L_a permute the basis vectors transitively up to sign, so with the diagonal matrix units the span of the
   whole group is the full matrix algebra. The [test](../../../tests/scripts/test_cd_sign_degree_and_group.py) reads the
   order by the rank of the diagonal exponents and their separation of the basis vectors at n = 3 to 5, and enumerates the group and its span at n = 3 and 4.
6. **Truncation degree (G6, holds).** The absolute monomial coefficients of T_k sum to p_k, p_k = 2 p_(k-1) + p_(k-2),
   for k < 60. At n = 8, with J the least degree from which every monomial partial sum of tr T_k(A / m^2) / 2^n stays
   within 1/1000 of its value:

   | m | lambda above | J at k = 224 | J m^2 / (k lambda) | J at k = 896 | J m^2 / (k lambda) |
   |---|---|---|---|---|---|
   | 14 | 758/16 | 136 | 2.508 | 546 | 2.517 |
   | 14 | 763/16 | 136 | 2.492 | 550 | 2.519 |
   | 28 | 1934/16 | 90 | 2.604 | 362 | 2.619 |
   | 28 | 1907/16 | 88 | 2.582 | 358 | 2.626 |
   | 56 | 3547/16 | 42 | 2.651 | 170 | 2.683 |
   | 56 | 3541/16 | 42 | 2.656 | 170 | 2.687 |
   | 112 | 5846/16 | 18 | 2.758 | 70 | 2.681 |
   | 112 | 5750/16 | 18 | 2.804 | 68 | 2.648 |

   lambda / m lies between 3.2 and 4.4 on the eight supports, and the ratio between 2.49 and 2.81 (the table shows the
   lower end of each exact bracket, 2.49 to 2.80). J moves in steps of 2, so at J = 18 one step changes the ratio by a
   ninth. lambda is bracketed by exact bisection on coefficient signs, which replaces the arb enclosure that
   predictions.md named. At m = 112 and k = 224 a polynomial of degree 18 replaces one of degree 224.
7. **Word contraction (G7, holds).** tr A^J is a sum over the words of 2J support indices with zero XOR; for each
   word the sum over the 2^n basis vectors is a product of n transfer steps, by the closed form of the sign
   ([sign parity](../cd-block-sign-parity/README.md#the-twist-in-closed-form)). The contraction equals the dense trace
   on six drawn cases at n = 8 and 10 with (m, J) = (4, 2), (4, 3), (6, 2); it gives 4^J 2^n on
   {0, 1, 2^(n-2), 2^(n-1)} for J = 1, 2, 3 at n = 16, 24, 32; and on nine drawn pairs at n = 16, 24, 32 it gives
   tr A^2 = 4 2^n + 8 N with N the closed form of the aligned-pair count. The joint state of a word holds
   at most 2J + 1 values at every n: the flags of a factor record whether u agrees, below the current bit, with one of
   the 2J indices along the cycle of the word, and u agrees with one class of them or with none. The record reads 3, 5
   and 7 for J = 1, 2, 3 and 5 on the pairs. A word therefore costs time linear in n at fixed J. Control: with the term
   a_i d(b|i) of the sign removed, the contraction differs from every dense trace.

   The two-term identity and the closed form are theorems of gororoba-math at
   `ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5`: `Tower.sum_sq_twoTermGram` in
   `lean/GororobaMath/CayleyDickson/TwoTermGramMoment.lean` (SHA-256
   `4a8dac88d2b161da0e82fb95e8717066ffce0a54005d863f6feea3d0638f0ad8`) and `Tower.alignedPairCount_eq_closedForm` in
   `lean/GororobaMath/CayleyDickson/AlignedPairClosedForm.lean` (SHA-256
   `869d420898d924c7ef6ce8555381a9993b986c37fcd8ed264e7bdd48cf887cd2`).

## Consequence

Statements 6 and 7 combine into a classical route: truncate T_k at degree J, about 2.6 k lambda / m^2 on the measured
supports, and compute the J power sums by contraction, m^(2J) words of cost linear in n. The diagonal of A is m, so
lambda >= m and J is at least of order k / m; on the drawn supports at n = 8 lambda / m stays between 3.2 and 4.4 as m
grows eightfold, and its dependence on n is not measured here. The
route is subexponential in n when J log m = o(n), that is when k lambda log m / m^2 = o(n). A claim that no
subexponential classical algorithm is known for these moments therefore needs the condition
k lambda log m / m^2 = Omega(n) beside k polynomial in n; the outside analysis adds a rank condition on the support's
defect operators, which this record does not test. **Evidence class:** hypothesis. What the record measures is the ratio of statement 6 at one level and
eight supports, and the word cost of statement 7 at J <= 3 and m <= 6; the contraction at the J that statement 6
demands was not run, since m^(2J) exceeds a dense diagonalization at every size tested (m = 14 and J = 136 at n = 8).
The word count is 10^73.8 at m = 112, J = 18 and 10^311.7 at m = 14, J = 136, so the word count m^(2J) falls below the dense dimension 2^n only for n above 2J log2 m (245 and 1,036 there),
where m is large against k. The route gains nothing on structured supports: the witnesses of statement 2 have
m = 2^(n-3) terms and lambda = m^2 at each level n = 4 to 7, so J is of order k. A moment rescaled by a bound on
lambda in place of m^2 has argument of order 1 and is outside this reading.

## What the record does not decide

- No hardness statement: neither a reduction to the one-clean-qubit class nor a classical lower bound is attempted.
- No law for the supports of statement 3 that fail to be generic.
- The ratio of statement 6 at other levels, at non-unit coefficients, or for supports chosen to make lambda / m large.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_chebyshev_moments.py --check docs/evidence/cd-gram-chebyshev-moments/result.json
"$PYTHON" -B -W error scripts/cd_gram_chebyshev_moments.py --self-test
```

The check takes 5 s with six workers on the build host.
