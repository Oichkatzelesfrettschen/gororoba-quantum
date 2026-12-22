# The two signature classes of A_4 over F_3

Write A_n(F; g_1, ..., g_n) for the n-fold Cayley-Dickson doubling (a, b)(c, d) = (ac + g_n conj(d) b, da + b conj(c)) with
nonzero parameters. Over F_3 the sixteen algebras A_4(F_3; g) with every g_i = 1 or -1 form exactly two isomorphism
classes, decided by g_4. The ranks of left multiplication over all elements separate the two classes.

[`result.json`](result.json) is the output of `signature_classes.py --out`; `--check` recomputes it.

## At most two classes

An octonion algebra over F_q contains, orthogonal to a composition subalgebra B of dimension 1, 2 or 4, a pure v with
v^2 = g for each nonzero g, since a nondegenerate quadratic form in two or more variables over F_q takes every nonzero
value. The span B + Bv is the double of B with parameter g; the middle Moufang identity gives (bv)(dv) = v(conj(b) d)v =
g conj(d) b. So A_3(F_q; g_1, g_2, g_3) is one algebra for all nonzero parameters. An isomorphism of A_3 that respects
conjugation extends to the doubles with a common g_4. The script builds the map for each of the sixteen signatures and
checks it on all 256 pairs of basis elements.

## At least two classes

An isomorphism carries L_x to a conjugate of L_(image of x), so it keeps the number of elements of each rank. The counts
cover all 3^16 - 1 nonzero elements, split by the norm N(x):

| N(x) | g_4 | rank 6 | rank 8 | rank 10 | rank 12 | rank 14 | rank 16 |
|---|---|---|---|---|---|---|---|
| 0 | -1 | 0 | 43,712 | 628,992 | 13,680,576 | 0 | 0 |
| 0 | 1 | 1,456 | 50,992 | 620,256 | 13,680,576 | 0 | 0 |
| 1, and the same at 2 | -1 | 0 | 0 | 0 | 176,904 | 3,538,080 | 10,631,736 |
| 1, and the same at 2 | 1 | 0 | 0 | 0 | 176,904 | 6,722,352 | 7,447,464 |

The row g_4 = -1 is computed twice, at (-1, -1, -1, -1) and at (1, -1, 1, -1), with equal results.

## Where rank 6 comes from at a square parameter

Let 2 be invertible and g_4 = e^2. For a pure octonion a, substitute u = c + e conj(d) and w = c - e conj(d). The equation
(a, a / e)(c, d) = 0 splits into a u + u a = 0 and a w - w a = 0: its first half reads a c + e conj(d) a = 0, and the
conjugate of e times its second half reads c a + e a conj(d) = 0; add and subtract. The nullity of (a, a / e) is therefore the dimension of
the elements that anticommute with a plus the dimension of those that commute with it. For a null and nonzero these are
6 and 4, for a pure of nonzero norm 6 and 2, by direct count over F_3. The first case gives rank 6. At g_4 = -1, which is no square in F_3, the count finds no element of rank 6; no argument here
excludes one over a larger field. There are
3^6 - 1 = 728 nonzero null pure octonions, two signs of e, and 2 * 728 = 1,456 elements: every element of rank 6 has
this form.

## Prior work

R. B. Brown, On generalized Cayley-Dickson algebras, Pacific J. Math. 20 (1967) 415-422, Theorem 2: for t = 4, 5, 6 and
characteristic other than 2 and 3, A_(t-1){g} and A'_(t-1){g'} are isomorphic if and only if A_(t-1) and A'_(t-1) are and
g = c^2 g'. For A_4 over F_q with q prime to 6 that theorem gives two classes; it leaves characteristic 3 out. The count above
decides F_3 without it. Whether Theorem 2 holds over every field of characteristic 3 stays open here.

## Predictions against results

[`predictions.md`](predictions.md) precedes the run (commit 9feaae933).

| Prediction | Result |
|---|---|
| SC-1: the maps preserve all basis products | holds for the 16 signatures |
| SC-2: the first and the third sampled signature have equal histograms | holds |
| SC-3: isotropic elements have rank 8, 10 or 12 alone | fails at g_4 = 1, where 1,456 elements have rank 6 |
| SC-4: the rank-8 counts at the two values of g_4 differ | holds: 43,712 and 50,992 |

The argument in `predictions.md` takes both halves of x to have nonzero norm and so misses the elements of rank 6. The
check of (a, a) and (a, -a) was added after the count and is no prediction.

The question came from a sample of 2,000 isotropic elements for each signature (gororoba-math
`docs/archive/reviews/reduced-coefficients-char-two-counts/record.md`, probe 4), with 14, 3 and 5 elements of rank 8.
The first and the third of those signatures are isomorphic, and the exact expected counts are 6.1, 7.1 and 6.1. One replay
of the sampler with its seed, whose script is not retained, drew 6,000 elements with the recorded histograms, and both
programs gave the same rank on each one. The binomial probability of 14 or more is 0.004, so 14 is a rare draw and no
property of the signature.

## Replay

    python3 docs/evidence/cd-signature-classes/signature_classes.py --check docs/evidence/cd-signature-classes/result.json
    python3 docs/evidence/cd-signature-classes/signature_classes.py --self-test

The check takes 125 CPU seconds, 24 seconds on six workers. The self-test compares the vectorized rank with
`rank_mod` on 400 elements for each signature, reads nullity 4 at 84 of the 210 two-term elements of dimension 16, and
rejects a table with one negated sign and a map onto the wrong g_4.
