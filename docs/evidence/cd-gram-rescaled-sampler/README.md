# Gram-sampler rescaling: the Chebyshev-rescaled path sampler beside the monomial one

`result.json` is the output of [`scripts/cd_gram_rescaled_sampler.py`](../../../scripts/cd_gram_rescaled_sampler.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states R0 to R4 and entered git in commit 371a96b9e, before the producer ran. The supports are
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
moment. The sampler draws l, then a degree i of T_l, then i letters of B, each with probability proportional to its absolute
weight: the identity with weight (m - h) / h and each defect letter L_p^T L_q, both orders, with weight 1 / h. Its
normalization is N = sum_l |gamma_l| sum_i |t_(l,i)| alpha^i, alpha = (|m - h| + 2 #pairs) / h, and its second moment
E[X^2] = N^2 sum_l sum_i |gamma_l| |t_(l,i)| alpha^i q_i / N, with q_i = E[(tr W / 2^n)^2] over words of i letters drawn by
weight, computed by a weighted block route: the block of sector d is |m - h| I + sum of the defect letters l (x) l, scaled to
integers.

## Proved bound (R0)

Every word is a product of the identity and signed permutation matrices, so |tr W| / 2^n <= 1, X^2 <= N^2 and
S(eps) <= N^2 / eps^2, as for the monomial sampler, with this estimator's N. The self-test checks two identities exactly: the
full sum over l = 0 to k equals the moment, and the weighted block route gives the q_i of word enumeration at n = 4.

## Statements

1. **The bound holds (R1) and the truncation reproduces the moment (R4).** E[X^2] / N^2 lies between 3.6e-4 and 0.0970 below
   the frontier and between 1.2e-4 and 0.00197 above it; every truncated sum lies within 1/1000 of the exact moment, with L
   from 2 to 5 below the frontier and 8 to 35 above it.
2. **The rescaled estimator is the cheaper one on every cell (R2, R3).** Its rate ln N / x lies between 1.59 and 3.68 below
   the frontier and between 1.30 and 2.15 above it, against 2.05 to 5.54 and 2.40 to 5.21 for the monomial sampler on the same
   cells. Its log2 S(1/100) lies below the monomial one on all 62 cells, by 1.6 to 2.8 bits at k = 8, 4.5 to 12.1 at k = 16,
   15.3 to 27.3 at k = 32, 81 to 130 at k = 112 and 174 to 281 at k = 224: from 16.6 to 19.9 at k = 8 against 18.3 to 22.5,
   and from 66.6 to 127.7 at k = 112 against 155.3 to 245.6.

## Consequence

Of the two estimators with retained records, the Chebyshev-rescaled one has the lower sample count on every measured cell
(supports of 10 to 28 units), and
its proved bound S(eps) <= N^2 / eps^2 holds with ln N about 1.3 to 3.7 times x; the bound is polynomial in n wherever
ln N = O(ln n) and 1 / eps = poly(n), with L, which stays at most 35 here, and the cost of a word outside it. Above the frontier
both estimators need more samples than any feasible run (log2 S above 66 at k = 112), so neither makes the moment classically
cheap there. **Evidence class:** the bound is proved; the comparison is computed on the measured cells.

## What the record does not decide

- The centered expansion and the two Pauli-grouped expansions of the exploratory script: all sample signed-permutation
  words, so the bound carries over with their own N, and the record retains none. At m = 14, the size nearest these cells,
  their exploratory rates (2.94 centered, 5.02 Pauli-grouped monomial, 1.73 Pauli-grouped Chebyshev) lie above the rescaled
  1.39; at m = 56 and 112, sizes outside these cells, the Pauli-grouped Chebyshev rate falls below the rescaled one (2.04
  against 2.09 and 2.06 against 2.61), so the best estimator on larger supports stays open.
- Levels above 8, and any lower bound on a classical algorithm.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --check docs/evidence/cd-gram-rescaled-sampler/result.json
"$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --self-test
```

`--out` took 1,511 s and `--check` 1,549 s with four workers and one BLAS thread per worker; the self-test takes about 2 s.
