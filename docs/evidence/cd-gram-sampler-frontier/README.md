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
most S(eps) <= N_J^2 / eps^2. That count is polynomial in n when ln N_J = O(ln n) and 1 / eps = poly(n); with
ln N_J = c x it needs x = O(ln n / c), and c is not constant: it rises with the support size (statement 3), so for m of order
n the condition is stronger than x = O(ln n). The bound counts samples only; the truncation degree J grows as eps falls,
and each sample costs a word evaluation. The floor of the moment-levels record gives the other side, E[X^2] >= mu N_J^2 4^(-n)
on every measured cell, and the record measures where the second moment falls between the two.

## Statements

1. **The proved bound holds, with a measured gap (Q1 holds).** On all 38 cells (16 supports; k = 8 and 16 on
   every support, k = 32 on the six supports of size 4n), E[X^2] / N_J^2 lies between 1.5e-4 and 0.0454, so log2 S(1/100)
   lies 4.4 to 7.8 bits below the proved bound at k = 8, 7.9 to 12.7 bits below at k = 16 and 8.9 to 12.6 bits below at
   k = 32; nothing here bounds that gap as n grows.
2. **The floor is far from the second moment at the smallest degree and close to it by k = 32 (Q2, Q3 hold).** The ratio
   E[X^2] / (mu N_J^2 4^(-n)) lies in [10.1, 368] at k = 8, in [1.19, 9.92] at k = 16 and in [1.00, 1.54] at k = 32. It rises
   with n at k = 8 (10.1 to 23.3 at n = 5, 76.4 to 368 at n = 8): at the smallest x the identity-reducing words carry the
   second moment. On the six cells at k = 32 (x from 2.96 to 4.61, supports of size 4n at n = 5 to 7) the floor term
   mu N_J^2 4^(-n) carries it to within a factor 1.54; the crossover depends on more than x, since at k = 16 the two n = 8
   supports of size 14 still read a ratio of 4.16 to 5.21 at x from 4.14 to 4.38.
3. **The rate and the sample count below the frontier (Q4 holds).** ln N_J / x lies between 2.05 and 5.54 on every cell,
   inside the predicted band [2.0, 6.0] of Q4 and wider on both ends than the range [2.40, 5.28] that the moment-scaling
   record measured above the frontier; its range shifts upward with the support size (2.05 to 3.54 at m <= 2n, 3.34 to 5.54 at m > 2n; the two ranges overlap). log2 S(1/100) lies between 18.3 and 22.5 at k = 8 (x from 0.74 to 2.19),
   between 25.1 and 36.3 at k = 16 (x from 1.48 to 4.38) and between 43.2 and 57.8 at k = 32 (x from 2.96 to 4.61). The
   fixed dimension mu is 2 on fifteen supports and 4 on one n = 8 support, as the moment-levels record found.

## Consequence

Two intervals hold on every measured cell, separately: the ratio rho = E[X^2] / (mu N_J^2 4^(-n)) lies in [1, 4^n / mu], the
lower end measured and the upper end from the proved bound, and the sample count S(eps) lies in
[mu N_J^2 4^(-n) / eps^2, N_J^2 / eps^2]. Below the frontier N_J sets the cost: the proved bound keeps the sample count polynomial
in n wherever ln N_J = O(ln n) and 1 / eps = poly(n) (the total work also carries J and the cost of a word), and on the measured cells the second moment moves from the
identity-dominated regime at the smallest x toward the floor term as k grows, at a crossover that depends on the support as
well as on x. **Evidence class:** the bound is proved; the regimes are computed on the measured cells.

## How the verdicts read the record

The frontier check and Q4 read the conservative ends of the exact x bracket, Q4 taking every cell whose bracket reaches 1 (lambda between exact_floor / 1024 and
(exact_floor + 1) / 1024), and Q3 and Q4 refuse an empty set of cells; Q1 to Q3 compare exact brackets. The stored x and
rate fields are bracket midpoints rounded to 1e-6. These rules changed after the first output (commit 2c3379412) was read,
each toward a stricter reading: the frontier check and Q4 then read midpoints, Q4 dropped a cell whose bracket straddles
1, and Q3 and Q4 passed on an empty set. On the 38 cells the verdicts are the same under both rules, and the rerun changed
only the producer digest of the record.

Two phrases of the predictions, which stay unchanged, are looser than the record: Q0 states the polynomial sample count
without the condition 1 / eps = poly(n), and Q4 calls its band 2.0 to 6.0 the range measured above the frontier, where the
moment-scaling record measured 2.40 to 5.28.

## What the record does not decide

- Estimators other than the monomial sampler; [the rescaling record](../cd-gram-rescaled-sampler/README.md) retains the
  Chebyshev-rescaled one.
- Levels above 8, and any lower bound on a classical algorithm.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_sampler_frontier.py --check docs/evidence/cd-gram-sampler-frontier/result.json
"$PYTHON" -B -W error scripts/cd_gram_sampler_frontier.py --self-test
```

`--out` took 418 s and `--check` 409 s with four workers and one BLAS thread per worker; the self-test takes about 4 s.
