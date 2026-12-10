# The maximum of the quartic alternativity moment on A_5

[scripts/cd_alternativity_moment_max.py](../../../scripts/cd_alternativity_moment_max.py) writes [record.json](record.json).
[PREDICTIONS.md](PREDICTIONS.md) holds the hypothesis, the controls and the falsifiers, committed before the first run,
with an erratum to one multiplicity written before any result was read. The test is
[test_cd_alternativity_moment_max.py](../../../tests/scripts/test_cd_alternativity_moment_max.py), and the review is
[cd-alternativity-moment-max/record.md](../../archive/reviews/cd-alternativity-moment-max/record.md). Notation follows
[cd-left-gram-spectrum](../cd-left-gram-spectrum/README.md): A_n is the Cayley-Dickson algebra of dimension d = 2^n
under `cd_core.cd_sign`, L_a is left multiplication by a, M_a = L_a^T L_a, and R(a) = tr M_a^2 / |a|^4. The
alternativity moment of [cd-random-defect-spectral](../cd-random-defect-spectral/README.md) is R(a)/d - 1, since
a(ab) - (aa)b = (|a|^2 I - M_a) b.

## The question

A top-dimensional zero divisor of A_n has M_a spectrum {0^(d - 4n + 4), 1^8, (2^k)^4 for 1 <= k <= n - 3}
([BCDI](../../notes/0905.2987.md), arXiv 0905.2987, Theorem 8.2), so R = 8 + (4^(n-1) - 16)/3: 24 at d = 16, 88 at
d = 32 and 344 at d = 64. The hypothesis under test: the top-dimensional zero divisors maximize R at every d >= 16. A
value above 88 at d = 32 refutes it.

## Upper bounds from the spectrum (proved from cited propositions)

BCDI gives four facts about the eigenvalues of M_a for unit a and n >= 3:
- 1 is an eigenvalue (Proposition 3.13);
- they sum to d (Proposition 3.17);
- every eigenspace has dimension a multiple of 4 (Proposition 3.20);
- every eigenvalue lies in [0, d/8] (Corollary 4.8).

So the spectrum is d/4 blocks of four equal values, one block equal to 1, the others in [0, d/8] with sum d/4 - 1.
tr M_a^2 is convex in the block values, so its maximum on that polytope sits at a vertex: one block at d/8, one at
d/8 - 1, the rest at 0. That gives

R(a) <= 4 (1 + (d/8)^2 + (d/8 - 1)^2) = d^2/8 - d + 8:

- 24 at d = 16, a second proof of the sedenion maximum (the first is BCDI Corollary 7.3 with Proposition 3.10);
- 104 at d = 32;
- 456 at d = 64.

The gap between 104 and 88 at d = 32 is the open part of the hypothesis. A sketch of a proof of R <= 88 on A_5 by a
quartic identity in four octonion blocks is under check: the [review record](../../archive/reviews/cd-alternativity-moment-max/record.md)
holds it, and nothing here relies on it.

## Method

- **Local search.** L-BFGS maximizes R with the analytic gradient grad tr M_a^2 = 4 <L_a M_a, L_k>_F. A
  central-difference check in the self-test guards the gradient. The search starts from three kinds of point at each d:
  - Gaussian directions;
  - equal-weight sign vectors on random supports of 2, 4, ..., d basis units;
  - two-blades (e_i +- e_j)/sqrt 2: all of them through d = 32 and a seeded 256 at d = 64.
  The sign vectors and two-blades carry a seeded 1e-3 perturbation, so a start on a stationary point leaves it by the
  seed and not by the platform's rounding.
- **Second order.** At the best point the record takes the analytic Riemannian Hessian B^T (H - 4 f I) B, where H is
  the Euclidean Hessian of f = tr M_a^2 and B is an orthonormal basis of the tangent space. The self-test checks it
  against central differences.
- **Exact certificate.** The best point, rounded coordinate by coordinate to denominators at most 1e9, is evaluated in
  integers. A value above the bound would refute the hypothesis. A value at or below it is consistent with it.
- **Exact witnesses (exploratory, beyond the predictions).** R in integers for every vector with entries +-1 on four
  basis units: 14560 vectors at d = 16 and 287680 at d = 32.

## Results

Every prediction holds (`verdicts` in the record): C1, C2, P1, P2, P3 (`P3_bound` and `P3_reach`) and P4.

- **Controls.** At d = 4 and 8 every start returns R = d to within 6e-15, the Hurwitz value. At d = 16 every start
  ends at 24, the proved maximum.
- **The test at d = 32.** All 2114 starts end at 88, and none exceeds it by more than 1e-13. Every end point
  has the zero-divisor spectrum {0^16, 1^8, 2^4, 4^4} to within 1e-14.
- **The next level.** At d = 64 all 704 starts end at 344, each with the spectrum {0^44, 1^8, 2^4, 4^4, 8^4}
  to within 2e-14.

| d | bound | Gaussian at bound | mixed at bound | two-blade at bound | largest excess | largest spectrum distance | top tangent Hessian eigenvalue | tangent nullity | lowest tangent eigenvalue | certificate deficit |
|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 24 | 256/256 | 128/128 | 210/210 | 2.1e-14 | 3.1e-15 | 1.3e-7 | 11 | -64 | 1.4e-16 |
| 32 | 88 | 1024/1024 | 160/160 | 930/930 | 7.1e-14 | 7.1e-15 | 8.7e-8 | 11 | -320 | 1.9e-16 |
| 64 | 344 | 256/256 | 192/192 | 256/256 | 2.3e-13 | 1.2e-14 | 1.9e-7 | 11 | -1344 | 3.5e-15 |

The excess is the end value minus the bound, over every start. The spectrum distance is the largest gap from an end
point's sorted spectrum to the zero-divisor spectrum, over every start that ends at the bound. The nullity counts
tangent eigenvalues within 1e-6 times the bound. The certificate deficit is the bound minus the exact R of the rounded
best point.

**Second order.** The best point is a numerical local maximum at every d. Its tangent Hessian has 11 eigenvalues within
1e-6 times the bound of zero (the largest 1.9e-7), and all the others are negative: they lie in [-64, -32] at d = 16, [-320, -128] at 32 and [-1344, -512] at 64.
- Inference: the maximizers through the best point form an 11-dimensional family. The unit sedenion zero divisors
  (u, v), with u and v orthogonal imaginary octonions of equal norm, form a Stiefel manifold V_2(R^7) of dimension 11,
  and Theorem 8.2 lifts each of them upward.
- Falsifier: a maximizer whose zero set has another dimension.
- Observation (three points, no prediction): the lowest tangent eigenvalue equals -4(R - 8) at d = 16, 32 and 64. It
  predicts -5440 at d = 128, an untested value.

**Exact attainment.** At d = 32, 168 sign vectors on 42 four-element
supports reach R = 88 exactly in integers, for example a = e_1 + e_10 + e_18 - e_25. No four-blade sign vector exceeds
the bound, so 88 is attained exactly.
- The 42 supports are exactly the supports {i, j, j + 8, i + 24} of the Theorem 8.2 lifts (a, +-i_4 a) of the 42
  sedenion assessor pairs a = e_i +- e_j (1 <= i <= 7, 9 <= j <= 15, j != i + 8). The record checks this set equality
  in integers; the check was added after the first record, at a reviewer's suggestion.
- At d = 16, 1764 vectors on 231 supports reach 24.

## Reading

- **Survives.** The hypothesis survives a search in which every start, of every kind, ends at the bound at d = 16,
  32 and 64.
- **Proved.** R <= d^2/8 - d + 8 (104 at d = 32), from the cited propositions (claim
  `cd-alternativity-spectral-bound`). The maximum on A_5 lies in [88, 104]. The witnesses settle the lower end.
- **Proved since.** The upper bound 88 at d = 32: [the four-block record](../cd-alternativity-four-block/README.md)
  proves that the maximum on A_5 is 88 (claim `cd-alternativity-a5-maximum`).
- **Open.** The upper bound 344 at d = 64.

## Record history

The first record (commit 5de090424) used unperturbed sign-vector starts and a seeded 256 of the 930 two-blades at
d = 32, short of the predictions' "all of them through d = 32". Of its 1440 starts at d = 32, 1377 ended at 88 and
the others at stationary values below it, for example 304/5 = 60.8. Its replay failed on a second platform for two
reasons:
- unperturbed starts on stationary points escaped or stayed by the platform's rounding;
- the replay compared the certificate numerators of the best point exactly.

The present record perturbs those starts, runs every two-blade through d = 32 and checks the stored certificates
exactly in integers. Its replay compares the rest. No prediction changed.

## Replay

- **Full.** `"$PYTHON" -W error ../scripts/cd_alternativity_moment_max.py --replay-full`, from `gororoba_quantum/`
  (gate `core-cd-alternativity-max`), recomputes the record from the seed. It compares every float within 1e-6 of
  max(1, abs(value)) and every integer, flag and exact fraction exactly. The exceptions are the certificate numerators
  and values. `recheck_certificates` verifies those exactly in integers, and ties each certificate to the search
  through its R and its spectrum. Both `--check` and `--replay-full` run it. It takes about 9 seconds on two workers.
- **Partial.** `--check` recomputes the parts at or below d = 16.
- **Self-test.** `--self-test` checks:
  - the gradient and the tangent Hessian against central differences;
  - the Hurwitz value at d = 8;
  - the zero divisor e_1 + e_10 at d = 16;
  - that a sign-flipped table fails.
