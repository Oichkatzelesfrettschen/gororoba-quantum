# Gram-sampler frontier: the path sampler below x = n, between the floor and a proved bound

`result.json` is the output of [`scripts/cd_gram_sampler_frontier.py`](../../../scripts/cd_gram_sampler_frontier.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states Q0 to Q4 and entered git in commit 0e5fec21d, before the producer and before any cell
below the frontier was computed. The supports are identifiers of two retained records: the twelve supports at n = 5 to 7 of
[the moment-scaling record](../cd-gram-moment-scaling/README.md) and the four at n = 8 of
[the moment-levels record](../cd-gram-moment-levels/README.md); no new randomness enters.

## Why the record exists

The moment-scaling record computes the exact second moment of the monomial path sampler only at x = k lambda / m^2 of at least
10.38, above the frontier x = n, so the cost of the sampler below the frontier, where the identity-reducing words were
expected to carry the mass, was unmeasured. This record proves an upper bound on that cost and measures the exact second
moment at k = 8, 16 and 32, where every cell lies below x = n.

**Evidence class.** Exact: characteristic polynomials, power sums, truncation degrees, lambda brackets, block power sums and
second moments. Float, rounded before it is written: logarithms and x (units of 1e-6). Q0 is proved below; Q1 to Q4 are
computed.

## Proved bound (Q0)

Each sample of the monomial path sampler is X = N_J s tr(W) / 2^n, with s a sign and W a word of letters L_p^T L_q, each a
signed permutation matrix. A product of signed permutation matrices is one, so its trace has absolute value at most 2^n,
|tr W| / 2^n <= 1, and X^2 <= N_J^2 for every sample. Hence E[X^2] <= N_J^2 and the sample count for additive error eps is at
most S(eps) <= N_J^2 / eps^2. With ln N_J = c x, the sampler is polynomial in n wherever x = O(ln n / c). The floor bound
of the moment-levels record gives the other side, E[X^2] >= mu N_J^2 4^(-n) on every measured cell; the record measures where
the second moment falls between the two.

## Statements

1. **The proved bound holds and is loose by a bounded factor (Q1 holds).** On all 38 cells (16 supports; k = 8 and 16 on
   every support, k = 32 on the six supports of size 4n), E[X^2] / N_J^2 lies between 1.5e-4 and 0.0454, so log2 S(1/100)
   lies 4.4 to 7.8 bits below the proved bound at k = 8, 7.9 to 12.7 bits below at k = 16 and 8.9 to 12.6 bits below at
   k = 32.
2. **The floor is far from the second moment at the smallest degree and close to it by k = 32 (Q2, Q3 hold).** The ratio
   E[X^2] / (mu N_J^2 4^(-n)) lies in [10.1, 368] at k = 8, in [1.19, 9.92] at k = 16 and in [1.00, 1.54] at k = 32. It rises
   with n at k = 8 (10.1 to 23.3 at n = 5, 76.4 to 368 at n = 8): at the smallest x the identity-reducing words carry the
   second moment, and by x of 3 to 4.6, below the frontier, the floor term mu N_J^2 4^(-n) already carries it.
3. **The rate and the sample count below the frontier (Q4 holds).** ln N_J / x lies between 2.05 and 5.54 on every cell,
   within the range measured above the frontier. log2 S(1/100) lies between 18.3 and 22.5 at k = 8 (x from 0.74 to 2.19),
   between 25.1 and 36.3 at k = 16 (x from 1.48 to 4.38) and between 43.2 and 57.8 at k = 32 (x from 2.96 to 4.61). The
   fixed dimension mu is 2 on fifteen supports and 4 on one n = 8 support, as the moment-levels record found.

## Consequence

The sampler's sample count is S(eps) = rho mu N_J^2 4^(-n) / eps^2 with rho the measured ratio, between 1 and N_J^2 / eps^2 by
proof at one end and by the floor at the other. Below the frontier the measured cost is set by N_J, which grows like
exp(c x): the sampler stays polynomial in n wherever x = O(ln n), by the proved bound, and on the measured cells its cost
moves from the identity-dominated regime at x below 2 to the floor-dominated regime by x of 3 to 4.6. **Evidence class:**
the bound is proved; the regimes are computed on the measured cells and inferred between them.

## What the record does not decide

- Estimators other than the monomial sampler; the Chebyshev-rescaled estimator stays outside this record.
- Levels above 8, and any lower bound on a classical algorithm.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_sampler_frontier.py --check docs/evidence/cd-gram-sampler-frontier/result.json
"$PYTHON" -B -W error scripts/cd_gram_sampler_frontier.py --self-test
```

`--out` took 418 s and `--check` 409 s with four workers and one BLAS thread per worker; the self-test takes under 1 s.
