# Gram-sampler rescaling: the Chebyshev-rescaled path sampler beside the monomial one

`result.json` is the output of [`scripts/cd_gram_rescaled_sampler.py`](../../../scripts/cd_gram_rescaled_sampler.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states R0 to R4 and entered git in commit 371a96b9e, before the producer ran;
[predictions-addendum.md](predictions-addendum.md) states R5 and R6 for the Pauli-grouped sampler and entered git in commit
ed8b5755e, after the first output and its first reader and before any second moment of that sampler. The supports are
the identifiers of [the sampler-frontier record](../cd-gram-sampler-frontier/README.md) (twelve at n = 5 to 7 from the
moment-scaling record, four at n = 8 from the moment-levels record); no new randomness enters. The monomial values beside
each cell are read from the sampler-frontier and [moment-scaling](../cd-gram-moment-scaling/README.md) records.

## Why the record exists

Exploratory sampling norms of the Gram-moment follow-up found the Chebyshev-rescaled estimator with a lower rate ln N / x than
the monomial sampler, with no second moment computed and no retained record. This record computes its exact second moment and
sample count on 62 cells (38 below the frontier x = n, 24 above it at k = 112 and 224) and compares it with the monomial one.

**Evidence class.** Exact: characteristic polynomials, power sums, the Chebyshev coefficients gamma_l, traces of T_l(B), the
truncation, N and the second moment. Float, rounded before it is written: logarithms and x (units of 1e-6). R0 is proved below;
R1 to R4 are computed.

## Estimator

With h = exact_floor / 2048, half the exact lower end of lambda, and B = (A - h I) / h, the moment is
tr T_k(A / m^2) / 2^n = sum_l gamma_l tr T_l(B) / 2^n exactly, gamma_l the Chebyshev coefficients of
t -> T_k((h / m^2)(t + 1)); the sum is truncated at the least L from which every partial sum stays within 1/1000 of the exact
moment. h lies below half the top eigenvalue lambda by at most 1/2048 of it, so the top eigenvalue of B exceeds 1 by at most
2 / exact_floor (1.000043 at most here); the identity of the full sum is exact for every h > 0, and the exploratory h = lambda / 2
gives the same L on all 62 cells. The exploratory script also computed a spectrum-free tail rule L_sup; the record keeps only the
partial-sum rule, which needs the exact moment the record has. The sampler draws l, then a degree i of T_l, then i letters of B, each with probability proportional to its absolute
weight: the identity with weight (m - h) / h and each defect letter L_p^T L_q, both orders, with weight 1 / h. Its
normalization is N = sum_l |gamma_l| sum_i |t_(l,i)| alpha^i, alpha = (|m - h| + 2 #pairs) / h, and its second moment
E[X^2] = N^2 sum_l sum_i |gamma_l| |t_(l,i)| alpha^i q_i / N, with q_i = E[(tr W / 2^n)^2] over words of i letters drawn by
weight, computed by a weighted block route: the block of sector d is |m - h| I + sum of the defect letters l (x) l, scaled to
integers.

## Proved bound (R0)

Every word is a product of the identity and signed permutation matrices, so |tr W| / 2^n <= 1, X^2 <= N^2 and
S(eps) = E[X^2] / eps^2 <= N^2 / eps^2, as for the monomial sampler, with this estimator's N. The self-test runs on a support at n = 4 (m - h > 0) and
one at n = 5 (m - h < 0). It checks that m I plus the defect letters rebuild A, that every truncation uses h = exact_floor / 2048
with tr B / 2^n = (m - h) / h, that the full sum over l = 0 to k equals the moment at k = 8 and 16, that the block route and
the Pauli route give the q_1 and q_2 of word enumeration, that the Pauli strings rebuild A, and that N equals
sum |gamma_l| |T_l(i alpha)| by an independent recurrence. Degrees 112 and 224 and powers above 2 rest on the exactness of
the routes and on --check.

## Statements

1. **The bound holds (R1) and the truncation reproduces the moment (R4).** E[X^2] / N^2 lies between 3.6e-4 and 0.0970 below
   the frontier and between 1.2e-4 and 0.00197 above it; every truncated sum lies within 1/1000 of the exact moment, with L
   from 2 to 5 below the frontier and 8 to 35 above it.
2. **The rescaled estimator is cheaper than the monomial one on every cell.** R2 and R3 certify the 57 cells whose x bracket
   reaches 1; the same inequalities hold on the five k = 8 cells with x below 1. Its rate ln N / x lies between 1.59 and 3.68 below
   the frontier and between 1.30 and 2.15 above it, against 2.05 to 5.54 and 2.40 to 5.21 for the monomial sampler on the same
   cells. Its log2 S(1/100) lies below the monomial one on all 62 cells, by 1.6 to 2.8 bits at k = 8, 4.5 to 12.1 at k = 16,
   15.3 to 27.3 at k = 32, 81 to 130 at k = 112 and 174 to 281 at k = 224: from 16.6 to 19.9 at k = 8 against 18.3 to 22.5,
   and from 66.6 to 127.7 at k = 112 against 155.3 to 245.6.

## The Pauli-grouped sampler (R5, R6)

The addendum's sampler groups the defect letters by shift z = p xor q and expands each summed defect vector d_z in Walsh
characters, so B becomes a weighted sum of the identity and the Pauli strings X^z Z^chi with weight |Walsh(d_z)(chi)| / (2^n h);
pairs that share a shift cancel or merge in that sum, and its alpha_P = (|m - h| + sum |Walsh| / 2^n) / h can lie on either side
of alpha. Every Pauli string is a signed permutation matrix, so the R0 proof gives X^2 <= N_P^2. Its q_i come from the same
block route: on block d, P (x) P acts as (-1)^(chi.d) times the translation by z, so each block is an element of the group algebra
of GF(2)^n whose eigenvalues are a two-dimensional Walsh transform of the weight table. The self-test checks q_1 and q_2 against
word enumeration at n = 4 and 5 and checks that the strings rebuild A.

3. **R5 holds.** E[X^2] / N_P^2 lies between 1.2e-4 and 0.266 on all 62 cells.
4. **R6 fails on one support, the tie.** alpha_P < alpha on the two supports of size 20 at n = 5 and the two of size 24 at
   n = 6, and the Pauli-grouped sampler has the lower log2 S(1/100) on all 20 of their cells, by 0.36 to 41.5 bits; alpha_P >
   alpha on eleven supports, and the rescaled sampler is lower on all 38 of their cells, by 0.11 to 45.0 bits. On the support
   (10, 16, 26, 24, 4, 6, 9, 19, 21, 7) at n = 5, alpha_P = alpha exactly, so N_P = N, and the Pauli-grouped second moment is
   the lower one: at k = 8, 16 and 112 it is 0.0401, 0.00377 and 0.0019531 against 0.0421, 0.00446 and 0.0019532, so the
   Pauli-grouped sampler is lower by 0.069, 0.242 and 0.00007 bits, against the prediction; at k = 224 the exact sample
   counts favor it by 3e-8 bits, below the micro-bit of the written logarithms. **Mechanism:** alpha fixes N, and at equal N the order rests on the q_i, which alpha does not predict.

## Consequence

The best retained estimator per cell is the lower of the two Chebyshev samplers: the Pauli-grouped one on 24 cells, the rescaled
one on 38, decided by exact comparison of E[X^2] N^2. The rescaled sampler has lower log2 S(1/100) than the monomial sampler on every cell, and the Pauli-grouped one on 61 of
62 (at n = 8, m = 14, k = 8 it is 0.076 bits higher); the best of the two is lower by at least 1.83 bits on every cell. Of the two, the
rescaled sampler has ln N / x between 1.30 and 3.68, and the Pauli-grouped one wins where shared shifts cancel weight in the Walsh
sum: on the four densest supports here (m^2 / 2^n of 9 and 12.5, against at most 6.125 elsewhere), and on the tie support
(density 3.125), where its N equals the rescaled N and its second moment is lower. Both proved bounds read
S(eps) <= N^2 / eps^2. L and N are taken at the truncation tolerance 1/1000, so a target eps below it needs a larger L and a
larger N; the bound is polynomial in n wherever ln N = O(ln n) at that L and 1 / eps = poly(n), with L (at most 35 here) and the
cost of one word. Above the frontier each of the three computed estimators needs more samples than any feasible run (log2 S above 51 at k = 112), so
none makes the moment classically cheap there. **Evidence class:** the bounds are proved; the comparison is computed on the
measured cells.

## What the record does not decide

- The centered expansion and the Pauli-grouped monomial expansion of the exploratory script: both sample signed-permutation words,
  so the bound carries over with their own N, and the record retains neither. Their exploratory rates (2.94 and 5.02, means over
  n = 7 to 9 at m = 14 and k = 3584) lie above both Chebyshev variants.
- A rule that picks the better Chebyshev sampler at equal alpha, and which wins on denser or larger supports than these.
- Levels above 8, and any lower bound on a classical algorithm.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --check docs/evidence/cd-gram-rescaled-sampler/result.json
"$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --self-test
```

`--out` took 1,280 s and `--check` 1,288 s with four workers and one BLAS thread per worker; the self-test takes about 2 s.
