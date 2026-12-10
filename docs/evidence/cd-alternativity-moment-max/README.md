# The maximum of the quartic alternativity moment on A_5

[scripts/cd_alternativity_moment_max.py](../../../scripts/cd_alternativity_moment_max.py) writes [record.json](record.json).
[PREDICTIONS.md](PREDICTIONS.md) holds the hypothesis, the controls and the falsifiers, committed before the first run,
with an erratum to one multiplicity written before any result was read. The test is
[test_cd_alternativity_moment_max.py](../../../tests/scripts/test_cd_alternativity_moment_max.py). Notation follows
[cd-left-gram-spectrum](../cd-left-gram-spectrum/README.md): A_n is the Cayley-Dickson algebra of dimension d = 2^n
under `cd_core.cd_sign`, L_a is left multiplication by a, M_a = L_a^T L_a, and R(a) = tr M_a^2 / |a|^4. The
alternativity moment of [cd-random-defect-spectral](../cd-random-defect-spectral/README.md) is R(a)/d - 1, since
a(ab) - (aa)b = (|a|^2 I - M_a) b.

## The question

A top-dimensional zero divisor of A_n has M_a spectrum {0^(d - 8 - 4(n - 3)), 1^8, (2^k)^4 for 1 <= k <= n - 3}
(BCDI, arXiv 0905.2987, Theorem 8.2), so R = 8 + (4^(n-1) - 16)/3: 24 at d = 16, 88 at d = 32 and 344 at d = 64. At
d = 16 the value 24 is the maximum by hand. BCDI Corollary 7.3 gives R/16 - 1 = tr(G)^2 - tr(G^2) <= 1/2 for the Gram
matrix G of the imaginary octonion halves; [the paper note](../../notes/papers/openai-2026-exotic-four-spheres.md)
derives it. The hypothesis under test: the top-dimensional zero divisors maximize R at every d >= 16. A value above 88
at d = 32 refutes it.

## Method

- **Local search.** L-BFGS maximizes R with the analytic gradient grad tr M_a^2 = 4 <L_a M_a, L_k>_F. A
  central-difference check in the self-test guards the gradient. The search starts from three kinds of point at each d:
  - Gaussian directions;
  - equal-weight sign vectors on random supports of 2, 4, ..., d basis units;
  - two-blades (e_i +- e_j)/sqrt 2 with a 1e-3 perturbation: all of them at d = 16 and a seeded 256 at d = 32 and 64.
- **Second order.** A central-difference Hessian of the analytic gradient at the best point, projected on the tangent
  space of the sphere. The maximizers form continuous families, so most tangent eigenvalues are zero; the test reads
  the largest one.
- **Exact certificate.** The best point, rounded coordinate by coordinate to denominators at most 1e9, is evaluated in
  integers. A value above the bound would refute the hypothesis. A value at or below it is consistent with it.
- **Exact witnesses (exploratory, beyond the predictions).** R in integers for every vector with entries +-1 on four
  basis units: 14560 vectors at d = 16 and 287680 at d = 32.

## Results

Every prediction holds (`verdicts` in the record): C1, C2, P1, P2, P3 and P4.

- **Controls.** At d = 4 and 8 every start returns R = d, the Hurwitz value. At d = 16 the maximum found is 24, the
  proved maximum, and no start exceeds it.
- **The test at d = 32.** No start of 1440 exceeds 88. Every
  Gaussian start ends at 88. The best point has spectrum {0^16, 1^8, 2^4, 4^4}, the zero-divisor spectrum.
- **The next level.** At d = 64 no start exceeds 344, and every Gaussian start ends there with spectrum
  {0^44, 1^8, 2^4, 4^4, 8^4}.

| d | bound | Gaussian at bound | mixed at bound | two-blade at bound | above bound | spectrum distance | largest tangent Hessian eigenvalue | certificate deficit |
|---|---|---|---|---|---|---|---|---|
| 16 | 24 | 256/256 | 96/128 (49 stayed at their start) | 210/210 | 0 | 1.8e-15 | 3.2e-7 | 1.4e-16 |
| 32 | 88 | 1024/1024 | 97/160 (34 stayed at their start) | 256/256 | 0 | 1.5e-15 | 2.5e-6 | 1.0e-14 |
| 64 | 344 | 256/256 | 122/192 (32 stayed at their start) | 256/256 | 0 | 7.1e-15 | 1.1e-5 | 6.9e-15 |

The spectrum distance is the largest gap to the predicted zero-divisor spectrum, sorted. The Hessian bound of P4 is
1e-6 R, so 2.4e-5 at d = 16, 8.8e-5 at 32 and 3.4e-4 at 64. The certificate deficit is the bound minus the exact R of
the rounded best point. A mixed start that stays at its start sits on a stationary point, where the gradient
vanishes. The other mixed starts below the bound end at stationary values listed under `end_values` (for example
60.8 at d = 32). The record keeps those values and leaves their Hessians uncomputed.

**Exact attainment.** At d = 32, 168 sign vectors on 42 four-element supports
reach R = 88 exactly in integers, for example a = e_1 + e_10 + e_18 - e_25. At d = 16, 1764 vectors on
231 supports reach 24. No four-blade sign vector exceeds the bound. So 88 is attained
exactly, and the local search finds nothing above it.

## Reading

- **Survives.** The hypothesis survives a search that finds its candidate from every Gaussian start at d = 16, 32
  and 64. That every random start reaches the bound suggests no competing local maximum captures a random start. The
  record proves no upper bound beyond the starts taken.
- **Exact.** The certificates show R(a) <= bound at each rational best point. The witnesses show that the bound is
  attained, so the maximum of R on the unit sphere of A_5 is at least 88 exactly.
- **Open.** An upper bound R <= 8 + (4^(n-1) - 16)/3 for every unit a. The fourfold multiplicity (BCDI Proposition
  3.20) and tr M_a = d alone allow more: two blocks of 4 at eigenvalue 4 give tr M_a^2 = 128 at d = 32. A proof needs
  further structure of the spectrum.
- **Lead (inference, unchecked).** The count of four-element supports that reach the bound is 42 at d = 32, the count
  of sedenion assessor pairs. Whether each such support lifts one assessor pair is unchecked.

## Replay

- **Full.** `"$PYTHON" -W error ../scripts/cd_alternativity_moment_max.py --replay-full`, from `gororoba_quantum/`
  (gate `core-cd-alternativity-max`), recomputes the record from the seed. It compares every float within 1e-6 of
  max(1, abs(value)) and every integer and fraction exactly, in about 5 seconds on four workers.
- **Partial.** `--check` recomputes the parts at or below d = 16 and every certificate in integers.
- **Self-test.** `--self-test` checks the gradient against central differences, the Hurwitz value at d = 8, the
  zero divisor e_1 + e_10 at d = 16, and that a sign-flipped table fails.
- **Platform.** The floats are L-BFGS end points, whose last bits follow the platform's BLAS.
